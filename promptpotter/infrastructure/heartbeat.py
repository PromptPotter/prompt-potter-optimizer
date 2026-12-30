import asyncio
import contextlib
import logging
import time
from collections.abc import AsyncIterator, Callable, Coroutine
from typing import Any, NamedTuple

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.records.llm_calls import LLMCallProgressRecord
from promptpotter.domain.records.passes import CellBeatRecord
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.io import KeyHold, cancelled_out, handed_unless
from promptpotter.shared.clock import SUSPEND_GRACE_S, sleep_measuring_suspend
from promptpotter.shared.errors import FileUnreadableError

logger = logging.getLogger(__name__)


HEARTBEAT_INTERVAL_S = 10.0
"""How often an open call beats. `run_state.py::RECENT_STEP_S` is
counted in beats; `webapp/lib/format.ts::fmtGap` reads the served `RECENT_STEP_S`, never this."""
assert SUSPEND_GRACE_S > HEARTBEAT_INTERVAL_S, "a late tick would read as a suspend"


class CallBeat(NamedTuple):
    call_id: str
    node: str


class CellBeat(NamedTuple):
    """A scoring cell's wait, by its bank row; its arm is the pass it is measured in."""

    position: int


@contextlib.asynccontextmanager
async def heartbeat(
    beat: CallBeat | CellBeat,
    *,
    round_num: int | None,
    start_monotonic: float | None = None,
    detail_fn: Callable[[], str | None] | None = None,
    inner_fn: Callable[[], CycleHop | None] | None = None,
    on_suspend: Callable[[float], None] | None = None,
) -> AsyncIterator[None]:
    """Beats while the block runs, from *start_monotonic* (else the entry), awaited out at its exit so no
    beat lands against a closed call. A beat's I/O fault is logged, never raised; any other fault ends the
    beats and never replaces the call's own end: it is a note on the block's raise, and raised only once
    the block returned. An unbound scope still ticks, so no ledger disarms ``on_suspend``."""
    started = time.monotonic() if start_monotonic is None else start_monotonic
    ledger = run_scope().ledger

    async def _beats() -> None:
        while True:
            lateness = await sleep_measuring_suspend(HEARTBEAT_INTERVAL_S)
            try:
                if on_suspend is not None and lateness > SUSPEND_GRACE_S:
                    on_suspend(lateness)
                if not isinstance(ledger, CycleEventLog):
                    continue
                elapsed_s = time.monotonic() - started
                detail, inner = _safe_read(detail_fn), _safe_read(inner_fn)
                match beat:
                    case CallBeat(call_id, node):
                        ledger.append(
                            LLMCallProgressRecord(
                                call_id=call_id, node=node, round=round_num, elapsed_s=elapsed_s, detail=detail
                            )
                        )
                    case CellBeat(position):
                        walked = run_scope().measured
                        arm = None if walked is None or not PASSES[walked.role].arm else walked
                        ledger.append(
                            CellBeatRecord(
                                round=round_num,
                                arm=None if arm is None else arm.arm.key,
                                position=position,
                                elapsed_s=elapsed_s,
                                detail=detail,
                                inner=inner,
                            )
                        )
            except OSError, FileUnreadableError:
                logger.exception("heartbeat %s failed a beat", beat)

    task = asyncio.create_task(_beats())
    try:
        yield
    except BaseException as raised:
        if (fault := await cancelled_out(task)) is not None:
            raised.add_note(f"heartbeat {beat} failed a beat: {fault!r}")
        raise
    if (fault := await cancelled_out(task)) is not None:
        raise fault


async def once_claimed(handed: Coroutine[Any, Any, KeyHold], beat: CallBeat | CellBeat, waiting: str) -> KeyHold:
    """A claim another walk or program holds, waited for in *beat*'s words until its holder lets go or dies, or a pause
    aborts the wait."""
    scope = run_scope()
    async with heartbeat(beat, round_num=scope.round, detail_fn=lambda: waiting):
        pause = scope.pause
        claim = await (handed if pause is None else handed_unless(handed, pause.pause_requested, *pause.rung_by))
    if claim is None:
        raise asyncio.CancelledError("claim wait aborted by a pause")
    return claim


def _safe_read[T](read: Callable[[], T | None] | None) -> T | None:
    """A beat's read can raise on another process's write; it must never fail the call."""
    if read is None:
        return None
    try:
        return read()
    except (OSError, ValueError, FileUnreadableError) as exc:
        logger.warning("heartbeat read unavailable — %s: %s", exc.__class__.__name__, exc)
        return None
