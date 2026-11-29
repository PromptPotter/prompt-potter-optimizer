"""The account's command log, ``.workspace/commands.jsonl`` under the account beside its grants and
charges: every door files on it, and no ledger move or delete reaches it (`domain/command_events.py`).

A read is its `LineIndex` fold, fed from the last byte it read: its
state only grows, every value versioned by the line that set it, so a book is that state read at
one line and no later line moves what it reads."""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Iterator
from pathlib import Path
from typing import Any, ClassVar, NamedTuple

from promptpotter.domain.command_effects import StandingEffect
from promptpotter.domain.command_events import (
    COMMAND_LOG_ADAPTER,
    COMMAND_TRANSITIONS,
    CommandAckRecord,
    CommandAckStatus,
    CommandLanded,
    CommandLogRow,
    CommandRecord,
    CommandStatus,
)
from promptpotter.domain.command_kinds import (
    UNARMED,
    CancelPayload,
    CommandKind,
    LookaheadAbreast,
    LookaheadPress,
    LoopPayload,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
    SubmitArmsPayload,
)
from promptpotter.domain.cycle_paths import Subject, WorkspaceDir
from promptpotter.infrastructure.holders import hold_released, producer_alive
from promptpotter.infrastructure.store.io import (
    WORKSPACE_STATE_DIR,
    HeldLock,
    append_line,
    appending,
    await_lock,
    take_lock,
)
from promptpotter.infrastructure.store.read_model import LineIndex
from promptpotter.shared.errors import ConflictError, FileKind, IdempotencyKeyReusedError
from promptpotter.shared.identity import Principal

COMMAND_LOG_FILE = "commands.jsonl"
# Under the jobs dir, one lock per command its filer holds from its filing through its end write.
ACTING_DIR = "acting"


def command_log_path(account: WorkspaceDir) -> Path:
    return account / WORKSPACE_STATE_DIR / COMMAND_LOG_FILE


class PauseAsk(NamedTuple):
    command_id: str
    issued_by: Principal
    at: str
    # The hold a pause stands for (`StandingEffect`); ``None`` on a `cancel`, which stands on its command.
    hold: str | None


class LookaheadAsk(NamedTuple):
    command_id: str
    press: LookaheadPress
    taken: bool = False


class Controls(NamedTuple):
    """A running loop's inbox: the loop commands on its cycle accepted and not yet taken."""

    # The first pause standing for each hold, in log order.
    pauses: tuple[PauseAsk, ...] = ()
    skips: tuple[str, ...] = ()
    lookahead: LookaheadAsk | None = None
    submissions: tuple[tuple[str, SubmitArmsPayload], ...] = ()

    @property
    def pause(self) -> PauseAsk | None:
        return self.pauses[0] if self.pauses else None

    def for_hold(self, hold: str | None) -> Controls:
        return self._replace(pauses=tuple(p for p in self.pauses if p.hold == hold))


class HeldLookahead(NamedTuple):
    """The press a run reads; ``followed`` where it is its enclosing run's Max speed."""

    press: LookaheadPress
    followed: bool = False


class LookaheadWindow(NamedTuple):
    """A press against the backend's ceiling: cells out per candidate, candidates sending at once."""

    cells: int
    abreast: LookaheadAbreast


def effective_lookahead(press: LookaheadPress, ceiling: int) -> LookaheadWindow:
    """The one clamp: the command records the request UNCLAMPED, the ceiling being the backend's."""
    cells = press.cells
    return LookaheadWindow(
        max(1, ceiling if cells == "max" else min(cells, ceiling)), press.abreast
    )


_Event = CommandRecord | CommandAckRecord


class _Inbox:
    """One subject's loop commands in log order; a ``voided`` or ``cancelled`` one leaves it."""

    def __init__(self) -> None:
        self._held = Controls()
        self._asked: dict[str, CommandRecord] = {}
        self._kinds: dict[str, type[LoopPayload]] = {}

    def feed(self, event: _Event) -> None:
        match event:
            case CommandRecord():
                if isinstance(event.payload, LoopPayload):
                    self._asked[event.command_id] = event
            case CommandAckRecord(command_id=command_id, status="accepted", effect=effect):
                if asked := self._asked.pop(command_id, None):
                    assert isinstance(effect, StandingEffect), "a loop command is accepted standing"
                    self._arm(asked, effect.hold)
            case CommandAckRecord(command_id=command_id, status="rejected"):
                self._asked.pop(command_id, None)
            case CommandAckRecord(command_id=command_id, status="applied"):
                if asked := self._asked.pop(command_id, None):
                    # Applied with no accept before it: a look-ahead DISARM, nothing to take.
                    self._arm(asked, None)
                elif kind := self._kinds.pop(command_id, None):
                    self._take(command_id, kind, dropped=False)
            case CommandAckRecord(command_id=command_id):
                self._asked.pop(command_id, None)
                if kind := self._kinds.pop(command_id, None):
                    self._take(command_id, kind, dropped=True)

    def _arm(self, asked: CommandRecord, hold: str | None) -> None:
        command_id, held = asked.command_id, self._held
        payload = asked.payload
        assert isinstance(payload, LoopPayload), "only a loop payload is asked"
        match payload:
            case PauseCyclePayload():
                if any(p.hold == hold for p in held.pauses):
                    return
                ask = PauseAsk(command_id, asked.issued_by, asked.timestamp, hold)
                held = held._replace(pauses=(*held.pauses, ask))
            case SkipSearchpointPayload():
                held = held._replace(skips=(*held.skips, command_id))
            case SubmitArmsPayload() as submitted:
                held = held._replace(submissions=(*held.submissions, (command_id, submitted)))
            case SetSampleLookaheadPayload(cells=cells, abreast=abreast, auto=auto):
                if held.lookahead is not None:
                    self._kinds.pop(held.lookahead.command_id, None)
                press = LookaheadPress(cells=cells, abreast=abreast, auto=auto)
                held = held._replace(
                    lookahead=LookaheadAsk(command_id, press) if press.armed else None
                )
                if not press.armed:
                    self._held = held
                    return
        self._kinds[command_id] = type(payload)
        self._held = held

    def _take(self, command_id: str, kind: type[LoopPayload], *, dropped: bool) -> None:
        held = self._held
        if kind is PauseCyclePayload:
            held = held._replace(pauses=tuple(p for p in held.pauses if p.command_id != command_id))
        elif kind is SkipSearchpointPayload:
            held = held._replace(skips=tuple(s for s in held.skips if s != command_id))
        elif kind is SubmitArmsPayload:
            held = held._replace(
                submissions=tuple(s for s in held.submissions if s[0] != command_id)
            )
        else:
            ask = held.lookahead
            if ask is not None and ask.press.auto and not dropped:
                held = held._replace(lookahead=ask._replace(taken=True))
            else:
                held = held._replace(lookahead=None)
        self._held = held

    def value(self) -> Controls:
        return self._held


class _Versions[V]:
    """A value's every version, by the line that set it. Appended only, the line before the value:
    a read at a line before a version's never reaches it."""

    __slots__ = ("_at", "_held")

    def __init__(self) -> None:
        self._at: list[int] = []
        self._held: list[V] = []

    def set(self, line: int, value: V) -> None:
        self._at.append(line)
        self._held.append(value)

    def at(self, line: int) -> V | None:
        i = bisect_right(self._at, line)
        return self._held[i - 1] if i else None

    def upto(self, line: int) -> list[V]:
        return self._held[: bisect_right(self._at, line)]

    def __bool__(self) -> bool:
        return bool(self._at)


class _Moved(NamedTuple):
    status: CommandStatus
    # The status event that moved it there: its effect, or the refusal it kept.
    end: CommandAckRecord | None


class _State:
    """The log folded so far. Only grows: a book reads it at its line."""

    def __init__(self) -> None:
        self.filed: dict[str, tuple[int, CommandRecord]] = {}
        self.moved: dict[str, _Versions[_Moved]] = {}
        # The `cancel` standing on each command it names, while that command is filed.
        self.stopping: dict[str, _Versions[PauseAsk | None]] = {}
        self.landed: dict[str, tuple[int, str]] = {}
        self.drafts_onto: dict[str, list[str]] = {}
        self.events: dict[str, _Versions[_Event]] = {}
        self.inboxes: dict[str, tuple[_Inbox, _Versions[Controls]]] = {}

    def feed(self, line: int, row: CommandLogRow) -> None:
        if isinstance(row, CommandLanded):
            self._land(line, row.subject, row.onto)
        elif isinstance(row, CommandRecord):
            if row.command_id in self.filed:
                return
            self.filed[row.command_id] = (line, row)
            moved = self.moved[row.command_id] = _Versions()
            moved.set(line, _Moved("filed", None))
            self._add(line, row.subject, row)
        else:
            versions = self.moved.get(row.command_id)
            held = None if versions is None else versions.at(line)
            to = None if held is None else COMMAND_TRANSITIONS[held.status, row.status]
            if versions is None or to is None:
                return
            versions.set(line, _Moved(to, row))
            # Any move ends what a cancel stopped: no command is filed again.
            if (stop := self.stopping.get(row.command_id)) is not None:
                stop.set(line, None)
            asked = self.filed[row.command_id][1]
            if to == "applied" and isinstance(asked.payload, CancelPayload):
                target = asked.payload.command_id
                standing = self.moved.get(target)
                if standing is not None and (now := standing.at(line)) and now.status == "filed":
                    ask = PauseAsk(row.command_id, asked.issued_by, asked.timestamp, None)
                    self.stopping.setdefault(target, _Versions()).set(line, ask)
            self._add(line, asked.subject, row)

    def _add(self, line: int, subject: str, event: _Event) -> None:
        onto = self.landed.get(subject)
        spelled = subject if onto is None else onto[1]
        self.events.setdefault(spelled, _Versions()).set(line, event)
        inbox, held = self.inboxes.setdefault(spelled, (_Inbox(), _Versions()))
        was = inbox.value()
        inbox.feed(event)
        if (now := inbox.value()) is not was or not held:
            held.set(line, now)

    def _land(self, line: int, draft: str, onto: str) -> None:
        """What was filed on *draft* reads as *onto*'s from here, ahead of its own."""
        self.landed[draft] = (line, onto)
        self.drafts_onto.setdefault(onto, []).append(draft)
        inbox = _Inbox()
        for spelled in (draft, onto):
            for event in self.events.get(spelled, _Versions()).upto(line):
                inbox.feed(event)
        held = self.inboxes[onto][1] if onto in self.inboxes else _Versions[Controls]()
        self.inboxes[onto] = (inbox, held)
        held.set(line, inbox.value())


class CommandBook:
    """The log as it stood at one line: each command's filing and where it stands, each subject's
    events in log order (a landed draft's ahead of its cycle's) and its inbox, and the ``cancel``
    asked of each command still acting, which its end drops."""

    __slots__ = ("_jobs_dir", "_line", "_state")

    def __init__(self, state: _State, line: int, jobs_dir: Path) -> None:
        self._state, self._line, self._jobs_dir = state, line, jobs_dir

    def filing(self, command_id: str) -> CommandRecord | None:
        held = self._state.filed.get(command_id)
        return held[1] if held is not None and held[0] <= self._line else None

    def _moved(self, command_id: str) -> _Moved | None:
        moved = self._state.moved.get(command_id)
        return None if moved is None else moved.at(self._line)

    def status(self, command_id: str) -> CommandStatus | None:
        """A filing with no end reads ``cancelled`` once its filer is gone: its act died with it.
        A pause standing for a hold released untaken reads ``voided``: no run will take it."""
        if (moved := self._moved(command_id)) is None:
            return None
        filed = self._state.filed[command_id][1]
        if moved.status == "filed" and not producer_alive(self._jobs_dir, filed.filer):
            return "cancelled"
        if moved.status == "accepted" and filed.kind == CommandKind.PAUSE:
            assert moved.end is not None and isinstance(moved.end.effect, StandingEffect)
            if hold_released(self._jobs_dir, moved.end.effect.hold):
                return "voided"
        return moved.status

    def end(self, command_id: str) -> CommandAckRecord | None:
        """The status event that last moved it: its effect, or the refusal it kept."""
        return None if (moved := self._moved(command_id)) is None else moved.end

    def stop(self, command_id: str) -> PauseAsk | None:
        """The ``cancel`` standing on *command_id* while it acts: what its pass reads as its pause."""
        stopping = self._state.stopping.get(command_id)
        return None if stopping is None else stopping.at(self._line)

    def subject_events(self, subject: Subject | str) -> tuple[_Event, ...]:
        spelled, state = self._spelled(subject), self._state
        events: list[_Event] = []
        for draft in list(state.drafts_onto.get(spelled, ())):
            if state.landed[draft][0] <= self._line:
                events += state.events.get(draft, _Versions()).upto(self._line)
        held = state.events.get(spelled)
        return tuple(events if held is None else [*events, *held.upto(self._line)])

    def controls(self, subject: Subject) -> Controls:
        """Less each pause whose hold is released: it stands for that hold alone."""
        held = self._state.inboxes.get(self._spelled(subject))
        controls = (None if held is None else held[1].at(self._line)) or Controls()
        live = tuple(p for p in controls.pauses if not hold_released(self._jobs_dir, p.hold))
        return controls if live == controls.pauses else controls._replace(pauses=live)

    def lookahead(self, subject: Subject) -> HeldLookahead:
        """*subject*'s own press; unpressed, an inner run follows its enclosing run's Max speed."""
        if (ask := self.controls(subject).lookahead) is not None:
            return HeldLookahead(ask.press)
        if subject.inside:
            outer = self.lookahead(Subject.of(subject.inside))
            if outer.press.max_speed:
                return HeldLookahead(outer.press, followed=True)
        return HeldLookahead(UNARMED)

    def untaken(self, subject: Subject, *, sparing: str | None = None) -> list[str]:
        """The loop commands on *subject* accepted and never taken, less an ``auto`` look-ahead,
        which is a mode, and less those standing for the hold *sparing* names: what a run
        boundary voids."""
        kept = self.controls(subject).lookahead
        keep = kept.command_id if kept is not None and kept.press.auto else None
        return [
            record.command_id
            for record in self.subject_events(subject)
            if isinstance(record, CommandRecord)
            and isinstance(record.payload, LoopPayload)
            and record.command_id != keep
            and self.status(record.command_id) == "accepted"
            and (sparing is None or self._standing_for(record.command_id) != sparing)
        ]

    def _standing_for(self, command_id: str) -> str | None:
        end = self.end(command_id)
        assert end is not None and isinstance(end.effect, StandingEffect), "accepted standing"
        return end.effect.hold

    def keyed(
        self, subject: str, kind: str, act_digest: str, idempotency_key: str
    ) -> tuple[CommandRecord, CommandAckRecord | None] | None:
        """The act a retry under *idempotency_key* names on *subject*, matched on (kind, act, key):
        its accepted end, or ``None`` while its filer still acts on it. A key *subject* holds for
        another act is refused, never replayed. A command never accepted satisfies no key; one
        accepted answers its retry after a void too."""
        found: tuple[CommandRecord, CommandAckRecord | None] | None = None
        asked: dict[str, CommandRecord] = {}
        for event in self.subject_events(subject):
            if isinstance(event, CommandRecord):
                if event.idempotency_key != idempotency_key or event.subject != subject:
                    continue
                if event.kind != kind or event.act_digest != act_digest:
                    raise IdempotencyKeyReusedError(
                        f"Key {idempotency_key!r} already names a {event.kind} command with "
                        f"another payload here; send this {kind} under a key of its own.",
                        details={"command_id": event.command_id},
                    )
                if self.status(event.command_id) == "filed":
                    found = event, None
                asked[event.command_id] = event
            elif event.status in ("accepted", "applied") and event.command_id in asked:
                found = asked[event.command_id], event
        return found

    def lines(self) -> Iterator[tuple[str, CommandRecord]]:
        """Every filing, under the subject it reads as."""
        for line, record in list(self._state.filed.values()):
            if line <= self._line:
                yield self._spelled(record.subject), record

    def _spelled(self, subject: Subject | str) -> str:
        spelled = subject if isinstance(subject, str) else subject.key
        onto = self._state.landed.get(spelled)
        return spelled if onto is None or onto[0] > self._line else onto[1]


class _Book:
    """The log's line fold: a rewritten log is read whole into a fresh one, and a book read off the
    old state keeps it."""

    kind: ClassVar[FileKind] = FileKind.COMMAND_LOG
    at_offset = 0

    def __init__(self) -> None:
        self._state, self._line = _State(), 0

    def feed(self, line: dict[str, Any]) -> None:
        self._line = self.at_offset + 1
        self._state.feed(self._line, COMMAND_LOG_ADAPTER.validate_python(line))

    def value(self) -> tuple[_State, int]:
        return self._state, self._line


def _encoded(*rows: CommandLogRow) -> bytes:
    return b"\n".join(COMMAND_LOG_ADAPTER.dump_json(row) for row in rows)


class CommandLog:
    """One account's log; `build_stores` opens it once, as `Stores.commands`. *jobs_dir* holds
    the producers whose death ends a filing they never ended."""

    def __init__(self, account: WorkspaceDir, jobs_dir: Path) -> None:
        self.path, self.jobs_dir = command_log_path(account), jobs_dir

    def book(self) -> CommandBook:
        state, line = LineIndex.of(self.path, (_Book,)).view(_Book)
        return CommandBook(state, line, self.jobs_dir)

    def _acting(self, command_id: str) -> Path:
        return self.jobs_dir / ACTING_DIR / f"{command_id}.lock"

    def file(self, record: CommandRecord) -> HeldLock:
        """A filing's id and its key are the log's own: refused inside the write that would land a
        second one, so two calls under one id, or one matched key, never both act. Its lock is
        taken before it lands and held by its filer until its end is written (`HeldLock.retire`),
        which hands it to every `ended` waiter; a dead filer's the kernel drops."""
        acting = take_lock(self._acting(record.command_id), wait_s=0)
        try:
            with appending(self.path) as put:
                book = self.book()
                if acting is None or book.filing(record.command_id) is not None:
                    raise ConflictError(
                        f"command {record.command_id} is already filed; send a new call under an "
                        "id of its own",
                        code="command_id_reused",
                    )
                matched = not record.payload.unmatched
                key = record.subject, record.kind, record.act_digest, record.idempotency_key
                if matched and book.keyed(*key) is not None:
                    raise ConflictError(
                        f"a call under key {record.idempotency_key!r} already acts here; retry it "
                        "to read its answer",
                        code="idempotency_key_acting",
                    )
                put(_encoded(record))
        except BaseException:
            if acting is not None:
                acting.retire()
            raise
        assert acting is not None, "a filing under an acting id is refused above"
        return acting

    async def ended(self, command_id: str) -> None:
        """Until *command_id*'s filer wrote its end or died: handed its lock, off the loop."""
        (await await_lock(self._acting(command_id))).retire()

    def append(self, *rows: CommandLogRow) -> None:
        append_line(self.path, _encoded(*rows))

    def ack(self, command_id: str, status: CommandAckStatus, detail: str = "") -> None:
        self.append(CommandAckRecord(command_id=command_id, status=status, detail=detail))

    def void(self, subject: Subject, detail: str, *, sparing: str | None = None) -> None:
        """A run boundary: every loop command *subject* accepted and the run never took, less those
        standing for the hold *sparing* names."""
        untaken = self.book().untaken(subject, sparing=sparing)
        if untaken:
            self.append(
                *(CommandAckRecord(command_id=c, status="voided", detail=detail) for c in untaken)
            )
