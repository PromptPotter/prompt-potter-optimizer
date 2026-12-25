"""A run's trace, sent to each viewer `TRACE_VIEWERS` names: from the ledger alone, off the run's own path, and from
where the last send of it stopped. What a viewer missed waits on the ledger, whose next send catches it up."""

import logging
import pickle
import re
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import cached_property
from pathlib import Path
from typing import Any, ClassVar, NamedTuple

from promptpotter.config.settings import settings
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.rounds import RoundEnteredRecord
from promptpotter.domain.records.run_phase import Running, RunPhaseRecord
from promptpotter.infrastructure.identity.accounts import is_host_account
from promptpotter.infrastructure.projections.run_trace import segments, trace_of
from promptpotter.infrastructure.projections.trace_viewers import Langfuse, Mlflow, Viewer
from promptpotter.infrastructure.store.io import (
    checkpoints_of,
    read_bytes_optional,
    take_lock,
    write_bytes,
    write_lock_name,
)
from promptpotter.infrastructure.store.layout import in_inner_tree
from promptpotter.infrastructure.store.read_model import Projection, fork_chain, money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError, ServerFaultError, UnavailableError

_VIEWERS: tuple[type[Viewer], ...] = (Langfuse, Mlflow)
# What a run's end waits for its last stretch to leave, and one send for another process's of the same ledger.
_LAST_SEND_S = 10.0
# To the last `@` of the word: a password may hold one, or a `/`.
_USER_PART = re.compile(r"//\S*@")

logger = logging.getLogger(__name__)


def named_viewers() -> list[type[Viewer]]:
    """THE gate of where a run's trace goes, a run's own send and `send-traces` alike."""
    return [viewer for viewer in _VIEWERS if viewer.name in settings.TRACE_VIEWERS]


def may_leave(stores: Stores) -> bool:
    """THE gate of whose runs leave: the install's host account's alone, whoever acts for it."""
    user = stores.users.load()
    return is_host_account(stores.identity.user_id, None if user is None else user.email)


class _Cursor(NamedTuple):
    """How far a viewer holds a ledger. Only a cache: every id is minted from the ledger's bytes, so a stretch sent
    again replaces itself, and a lost cursor costs a send and doubles nothing."""

    target: str
    # The first stretch not sent for good, and the byte its last send reached.
    at: int = 0
    through: int = 0


@contextmanager
def _cursor(ledger: Path, viewer: Viewer) -> Iterator[tuple[_Cursor, Callable[[_Cursor], None]]]:
    """Filed among the ledger's fold checkpoints, which its delete and its move take, and held for the whole send."""
    if (home := checkpoints_of(ledger.parent)) is None:
        raise ServerFaultError("its ledger is under no data root")
    kept = home / f"{ledger.name}.{viewer.name}-sent.pickle"
    if (lock := take_lock(kept.with_name(write_lock_name(kept.name)), wait_s=_LAST_SEND_S)) is None:
        raise UnavailableError("another process is still sending this run")
    with lock:
        raw = read_bytes_optional(kept)
        held = _Cursor(viewer.target) if raw is None else _Cursor(*pickle.loads(raw))
        yield (
            held if held.target == viewer.target else _Cursor(viewer.target),
            lambda moved: write_bytes(kept, pickle.dumps(tuple(moved))),
        )


def _send_ledger(stores: Stores, ledger: Path, viewer: Viewer, *, whole: bool) -> int:
    """Every stretch *viewer* does not hold as the ledger states it, its open last one only where *whole*."""
    sent = 0
    with _cursor(ledger, viewer) as (cursor, moved):
        for segment in segments(ledger, cursor.at):
            settled = segment.until is not None
            if not (settled or whole):
                break
            if (segment.start, segment.end) != (cursor.at, cursor.through):
                viewer.send(trace_of(segment, money_on(stores.charges.path)))
                sent += 1
            cursor = _Cursor(viewer.target, segment.end if settled else segment.start, segment.end)
            moved(cursor)
    return sent


def send_run(stores: Stores, cycle_dir: Path, viewer: Viewer, *, whole: bool = True) -> int:
    """The one door a trace leaves by, a run's own and a finished run's alike: the cycle's ledger and those it was
    forked from. How many stretches left; an account that is not the host's sends none."""
    if not may_leave(stores):
        return 0
    chain = [span.path for span in fork_chain(cycle_dir) if not in_inner_tree(span.path)]
    return sum(_send_ledger(stores, ledger, viewer, whole=whole) for ledger in chain)


def fault_line(fault: Exception) -> str:
    """One line of *fault*, on a ledger others read: our own refusal as its sentence, else its class and its cause's
    alone, since a client's own text holds the address it asked, a password in it, or its response's headers. That
    text goes to the operator's own log or terminal, the address's user part out."""
    if isinstance(fault, PotterError):
        return " ".join(str(fault).split())
    cause = fault.__cause__ or fault.__context__
    said = " from ".join(f"{type(one).__name__}: {one}" for one in (fault, cause) if one is not None)
    logger.warning("A trace viewer failed: %s", _USER_PART.sub("//", " ".join(said.split())))
    if (status := getattr(fault, "status_code", None)) is not None:
        return f"it answered HTTP {status}"
    return type(fault).__name__ + ("" if cause is None else f", from {type(cause).__name__}")


class _SentTrace(Projection):
    """A viewer's copy of its ledger: a run's start and each round's entry send what is settled, the drain the rest,
    each on a thread no line waits for. A fault, a viewer lacking a setting or its package among them, is raised at
    the next line fed, so its ledger says it once (`LedgerIndex.shielded`)."""

    takes = (RunPhaseRecord, RoundEnteredRecord)
    viewer: ClassVar[type[Viewer]]

    def __init__(self, stores: Stores, cycle_dir: Path) -> None:
        self._stores, self._cycle_dir = stores, cycle_dir
        self._turn = threading.Lock()
        self._sending: threading.Thread | None = None
        self._fault: str | None = None

    def _send(self, whole: bool) -> None:
        with self._turn:
            try:
                send_run(self._stores, self._cycle_dir, self.viewer.opened(), whole=whole)
                self._fault = None
            except Exception as fault:  # noqa: BLE001 -- a viewer's client raises its own; none may reach the run
                self._fault = fault_line(fault)

    def _start(self, *, whole: bool) -> threading.Thread:
        self._sending = threading.Thread(target=self._send, args=(whole,), name=self.derives, daemon=True)
        self._sending.start()
        return self._sending

    def _raise(self) -> None:
        if self._fault is not None:
            raise OSError(f"{self._fault}; the next run or `send-traces` sends the rest")

    @cached_property
    def _leaves(self) -> bool:
        """An inner run's leaves with its outer cell's; an account's whose runs stay is told of no viewer."""
        return not in_inner_tree(self._cycle_dir) and may_leave(self._stores)

    def feed(self, record: CycleRecord) -> None:
        if not self._leaves:
            return
        match record:
            case RoundEnteredRecord() | RunPhaseRecord(state=Running()):
                if self._sending is None or not self._sending.is_alive():
                    self._start(whole=False)
        self._raise()

    def drain(self) -> None:
        if not self._leaves:
            return
        last = self._start(whole=True)
        last.join(_LAST_SEND_S)
        if last.is_alive():
            self._fault = f"it took nothing more within {_LAST_SEND_S:.0f} s"
        self._raise()


class LangfuseTrace(_SentTrace):
    derives = "the Langfuse trace"
    viewer = Langfuse


class MlflowTrace(_SentTrace):
    derives = "the MLflow trace"
    viewer = Mlflow


def viewer_projections() -> list[Callable[[Any], Projection]]:
    """Each named viewer's projection, made on a session."""

    def on(kind: type[_SentTrace]) -> Callable[[Any], Projection]:
        return lambda session: kind(session.store, session.store.campaigns.cycle_dir(session.hop))

    return [on(kind) for kind in (LangfuseTrace, MlflowTrace) if kind.viewer in named_viewers()]
