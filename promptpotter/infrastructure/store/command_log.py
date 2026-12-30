"""The account's command log, ``.workspace/commands.jsonl`` under the account beside its grants and
charges: every door files on it, and no ledger move or delete reaches it (`domain/command_events.py`).

A read is its `lines.py::line_view` fold, fed from the last byte it read: its state only grows, every value versioned by the line
that set it, so a book is that state read at one line and no later line moves what it reads."""

from bisect import bisect_right
from collections.abc import Callable, Iterator, Sequence, Set
from functools import partial
from pathlib import Path
from typing import Any, ClassVar, Literal, NamedTuple

from promptpotter.domain.command_effects import StandingEffect
from promptpotter.domain.command_events import (
    COMMAND_LOG_ADAPTER,
    COMMAND_TRANSITIONS,
    CampaignRootRecord,
    CommandAckRecord,
    CommandAckStatus,
    CommandLanded,
    CommandLogRow,
    CommandRecord,
    CommandStatus,
    PressesCarried,
)
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CommandPayload,
    LoopPayload,
    PauseCyclePayload,
    SetSampleLookaheadPayload,
    SkipSearchpointPayload,
    SubmitArmsPayload,
)
from promptpotter.domain.cycle_paths import Subject, WorkspaceDir
from promptpotter.domain.draft_edit import UNARMED, LookaheadAbreast, LookaheadPress
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.strict_model import filed_json
from promptpotter.infrastructure.holders import hold_released, launched, producer_alive
from promptpotter.infrastructure.store.io import WORKSPACE_STATE_DIR
from promptpotter.infrastructure.store.lines import Log, line_view
from promptpotter.shared.errors import ConflictError, FileKind

COMMAND_LOG_FILE = "commands.jsonl"


def command_log_path(account: WorkspaceDir) -> Path:
    return account / WORKSPACE_STATE_DIR / COMMAND_LOG_FILE


class PauseAsk(NamedTuple):
    command_id: str
    at: str
    # The hold a pause stands for (`StandingEffect`); ``None`` on a `cancel`, which stands on its command.
    hold: str | None
    reason: str = ""  # a pause's filed reason; a cancel's is its target's, so it says none
    cancels: bool = False

    @property
    def said(self) -> str:
        """The stop it asks, in its command's words. A stop's readers are its cycle's, a follower of the exhibit among
        them, so who asked is the command's alone."""
        return self.reason or ("cancelled" if self.cancels else "no reason given")


class LoopAsk(NamedTuple):
    """A skip or an arms answer, by the hold it stands for (`standing_hold`) and when it was filed: an answer filed
    before its gate opened answers none (`RunControl.standing_submission`)."""

    command_id: str
    hold: str | None
    at: str


class LookaheadAsk(NamedTuple):
    command_id: str
    press: LookaheadPress
    # Its `standing_hold`: ``None`` for the `auto` mode, which stands for no run.
    hold: str | None
    taken: bool = False


class Controls(NamedTuple):
    """A running loop's inbox: the loop commands on its cycle accepted and not yet taken."""

    # The first pause standing for each hold, in log order.
    pauses: tuple[PauseAsk, ...] = ()
    skips: tuple[LoopAsk, ...] = ()
    lookahead: LookaheadAsk | None = None
    submissions: tuple[tuple[LoopAsk, SubmitArmsPayload], ...] = ()

    @property
    def pause(self) -> PauseAsk | None:
        return self.pauses[0] if self.pauses else None

    @property
    def holds(self) -> set[str | None]:
        """The hold each entry stands for."""
        asks = (*self.pauses, *self.skips, *(ask for ask, _ in self.submissions), self.lookahead)
        return {ask.hold for ask in asks if ask is not None}

    def for_holds(self, holds: Set[str | None]) -> Controls:
        """Each entry standing for a hold in *holds*, or for none: the `auto` mode stands for no run."""

        def kept(hold: str | None) -> bool:
            return hold is None or hold in holds

        ask = self.lookahead
        return Controls(
            pauses=tuple(p for p in self.pauses if kept(p.hold)),
            skips=tuple(s for s in self.skips if kept(s.hold)),
            lookahead=ask if ask is None or kept(ask.hold) else None,
            submissions=tuple(s for s in self.submissions if kept(s[0].hold)),
        )


class HeldLookahead(NamedTuple):
    """The press a run reads; ``followed`` where it is its enclosing run's Max speed."""

    press: LookaheadPress
    followed: bool = False


class LookaheadWindow(NamedTuple):
    """A press against the backend's ceiling (cells out per candidate, candidates sending at once),
    and whether it ends as its round finishes scoring."""

    cells: int
    abreast: LookaheadAbreast
    expires: bool
    ceiling: int

    def most(self, sending: int) -> int:
        """The calls it lets out at once while *sending* candidates have some to send."""
        return min(self.cells * (max(sending, 1) if self.abreast == "all" else self.abreast), self.ceiling)


def effective_lookahead(press: LookaheadPress, ceiling: int) -> LookaheadWindow:
    """The one clamp: the command records the request UNCLAMPED, the ceiling being the backend's. A
    press expires with its round unless it stands every round."""
    cells = press.cells
    clamped = max(1, ceiling if cells == "max" else min(cells, ceiling))
    return LookaheadWindow(clamped, press.abreast, press.armed and not press.auto, max(1, ceiling))


_Event = CommandRecord | CommandAckRecord
# Why a press its log still reads accepted reads ``voided`` (`CommandBook.void_cause`); a reader words each.
type VoidCause = Literal["hold_released", "later_press"]
# The loop presses that ask something of the run itself, so go where its job goes; a skip names a walk and an arms
# answer a gate, which end with the cycle that opened them.
RUN_PRESSES = (PauseCyclePayload, SetSampleLookaheadPayload)
# What a filing reads ended on once its filer is gone, its end filed yet or not.
FILER_DIED = "its filer died before it ended"


def standing_hold(filed: CommandRecord, effect: StandingEffect) -> str | None:
    """The hold an accepted loop press stands for: its stamp, but an `auto` look-ahead's, a mode that stands for
    no run however its ack was stamped."""
    payload = filed.payload
    return None if isinstance(payload, SetSampleLookaheadPayload) and payload.auto else effect.hold


class _Inbox:
    """One subject's loop commands in log order; a ``voided``, ``cancelled`` or ``rejected`` one leaves it."""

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
                    self._arm(asked, standing_hold(asked, effect))
            case CommandAckRecord(command_id=command_id, status="applied"):
                if self._asked.pop(command_id, None):
                    # Applied with no accept before it: a look-ahead DISARM, or a one-round press no run held, which
                    # ends the `auto` mode at its own ack: nothing to take, the slot empty.
                    self._unarm()
                elif kind := self._kinds.pop(command_id, None):
                    self._take(command_id, kind, dropped=False)
            case CommandAckRecord(command_id=command_id):
                self._asked.pop(command_id, None)
                if kind := self._kinds.pop(command_id, None):
                    self._take(command_id, kind, dropped=True)

    def drop(self, command_id: str) -> None:
        """*command_id* stands on another subject from here, an `auto` look-ahead already taken too."""
        if (ask := self._held.lookahead) is not None and ask.command_id == command_id:
            self._unarm()
        self.feed(CommandAckRecord(command_id=command_id, status="voided"))

    def _unarm(self) -> None:
        if (ask := self._held.lookahead) is not None:
            self._kinds.pop(ask.command_id, None)
            self._held = self._held._replace(lookahead=None)

    def _arm(self, asked: CommandRecord, hold: str | None) -> None:
        command_id, held = asked.command_id, self._held
        payload = asked.payload
        assert isinstance(payload, LoopPayload), "only a loop payload is asked"
        match payload:
            case PauseCyclePayload():
                if any(p.hold == hold for p in held.pauses):
                    return
                ask = PauseAsk(command_id, asked.timestamp, hold, payload.reason)
                held = held._replace(pauses=(*held.pauses, ask))
            case SkipSearchpointPayload():
                held = held._replace(skips=(*held.skips, LoopAsk(command_id, hold, asked.timestamp)))
            case SubmitArmsPayload() as submitted:
                answer = LoopAsk(command_id, hold, asked.timestamp)
                held = held._replace(submissions=(*held.submissions, (answer, submitted)))
            case SetSampleLookaheadPayload(cells=cells, abreast=abreast, auto=auto):
                self._unarm()
                press = LookaheadPress(cells=cells, abreast=abreast, auto=auto)
                held = self._held._replace(lookahead=LookaheadAsk(command_id, press, hold))
        self._kinds[command_id] = type(payload)
        self._held = held

    def _take(self, command_id: str, kind: type[LoopPayload], *, dropped: bool) -> None:
        held = self._held
        if kind is PauseCyclePayload:
            held = held._replace(pauses=tuple(p for p in held.pauses if p.command_id != command_id))
        elif kind is SkipSearchpointPayload:
            held = held._replace(skips=tuple(s for s in held.skips if s.command_id != command_id))
        elif kind is SubmitArmsPayload:
            held = held._replace(submissions=tuple(s for s in held.submissions if s[0].command_id != command_id))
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
        # Where each job a cut moved goes on, by the subject it left; and where each press it took along stands.
        self.goes_on: dict[tuple[str, str | None], str] = {}
        self.carried: dict[str, _Versions[str]] = {}
        # Each root's membership lines, by its subject.
        self.roots: dict[str, _Versions[CampaignRootRecord]] = {}

    def feed(self, line: int, row: CommandLogRow) -> None:
        if isinstance(row, CommandLanded):
            self._land(line, row.subject, row.onto)
        elif isinstance(row, PressesCarried):
            self._cut(line, row)
        elif isinstance(row, CampaignRootRecord):
            self.roots.setdefault(row.subject, _Versions()).set(line, row)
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
                    ask = PauseAsk(row.command_id, asked.timestamp, None, cancels=True)
                    self.stopping.setdefault(target, _Versions()).set(line, ask)
            self._add(line, asked.subject, row)

    def _add(self, line: int, subject: str, event: _Event) -> None:
        landed = self.landed.get(subject)
        spelled = subject if landed is None else landed[1]
        stands = self.stands(line, event.command_id, spelled)
        payload = self.filed[event.command_id][1].payload
        if isinstance(event, CommandAckRecord) and isinstance(event.effect, StandingEffect):
            # Accepted for a job a cut moved since its filing.
            while isinstance(payload, RUN_PRESSES) and (onto := self.goes_on.get((stands, event.effect.hold))):
                self._carry(line, event.command_id, stands, onto)
                stands = onto
        # Its own subject keeps every event of it, which its retry reads.
        for at in dict.fromkeys((spelled, stands)):
            self.events.setdefault(at, _Versions()).set(line, event)
        self._act(line, stands, lambda inbox: inbox.feed(event))

    def _act(self, line: int, spelled: str, act: Callable[[_Inbox], None]) -> None:
        inbox, held = self.inboxes.setdefault(spelled, (_Inbox(), _Versions()))
        was = inbox.value()
        act(inbox)
        if (now := inbox.value()) is not was or not held:
            held.set(line, now)

    def stands(self, line: int, command_id: str, spelled: str) -> str:
        """The subject whose loop takes *command_id*, filed on *spelled*."""
        carried = self.carried.get(command_id)
        return (None if carried is None else carried.at(line)) or spelled

    def _cut(self, line: int, cut: PressesCarried) -> None:
        """Each run press *cut* takes along: one not judged yet, a pause for its job, the look-ahead its slot holds."""
        self.goes_on[cut.subject, cut.hold] = cut.onto
        events = self.events.get(cut.subject, _Versions[_Event]()).upto(line)
        for command_id in dict.fromkeys(event.command_id for event in events):
            payload, moved = self.filed[command_id][1].payload, self.moved[command_id].at(line)
            assert moved is not None, "a filed command stands somewhere"
            if not isinstance(payload, RUN_PRESSES) or self.stands(line, command_id, cut.subject) != cut.subject:
                continue
            effect = None if moved.end is None else moved.end.effect
            if isinstance(payload, SetSampleLookaheadPayload):
                slot = self.inboxes[cut.subject][0].value().lookahead
                taken = slot is not None and slot.command_id == command_id and slot.hold in (None, cut.hold)
            else:
                taken = moved.status == "accepted" and isinstance(effect, StandingEffect) and effect.hold == cut.hold
            if taken or moved.status == "filed":
                self._carry(line, command_id, cut.subject, cut.onto)

    def _carry(self, line: int, command_id: str, left: str, onto: str) -> None:
        self.carried.setdefault(command_id, _Versions()).set(line, onto)
        self._act(line, left, lambda inbox: inbox.drop(command_id))
        for event in [e for e in self.events[left].upto(line) if e.command_id == command_id]:
            self.events.setdefault(onto, _Versions()).set(line, event)
            self._act(line, onto, partial(_Inbox.feed, event=event))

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
        """A filing with no end reads ``cancelled`` once its filer is gone with no job asked: its act died with it.
        A loop press its log still reads accepted reads ``voided`` where it has a `void_cause`."""
        if (moved := self._moved(command_id)) is None:
            return None
        filed = self._state.filed[command_id][1]
        if moved.status == "filed" and not producer_alive(self._jobs_dir, filed.filer):
            return "filed" if launched(self._jobs_dir, command_id) else "cancelled"
        return "voided" if self.void_cause(command_id) is not None else moved.status

    def void_cause(self, command_id: str) -> VoidCause | None:
        """Why a loop press its log still reads accepted stands for no run, before any ack says so: the hold it stands
        for released untaken, or, a look-ahead press, a later one ended it (its slot holds that one, or none where a
        press turning `auto` off emptied it)."""
        match self._moved(command_id):
            case _Moved(status="accepted", end=CommandAckRecord(effect=StandingEffect() as effect)):
                filed = self._state.filed[command_id][1]
                if hold_released(self._jobs_dir, standing_hold(filed, effect)):
                    return "hold_released"
                if isinstance(filed.payload, SetSampleLookaheadPayload):
                    held = self._state.inboxes.get(self._stands(filed))
                    slot = None if held is None else (held[1].at(self._line) or Controls()).lookahead
                    if slot is None or slot.command_id != command_id:
                        return "later_press"
        return None

    def end(self, command_id: str) -> CommandAckRecord | None:
        """The status event that last moved it: its effect, or the refusal it kept."""
        return None if (moved := self._moved(command_id)) is None else moved.end

    def stop(self, command_id: str) -> PauseAsk | None:
        """The ``cancel`` standing on *command_id* while it acts: what its pass reads as its pause."""
        stopping = self._state.stopping.get(command_id)
        return None if stopping is None else stopping.at(self._line)

    def acting[P: CommandPayload](self, subject: Subject, asks: type[P]) -> list[tuple[str, P]]:
        """Each command on *subject* asking an *asks* that its filer still acts on: its id and what it asked."""
        return [
            (event.command_id, event.payload)
            for event in self.subject_events(subject)
            if isinstance(event, CommandRecord)
            and isinstance(event.payload, asks)
            and self.status(event.command_id) == "filed"
        ]

    def subject_events(self, subject: Subject | str) -> tuple[_Event, ...]:
        spelled, state = self._spelled(subject), self._state
        events: list[_Event] = []
        for draft in list(state.drafts_onto.get(spelled, ())):
            if state.landed[draft][0] <= self._line:
                events += state.events.get(draft, _Versions()).upto(self._line)
        held = state.events.get(spelled)
        return tuple(events if held is None else [*events, *held.upto(self._line)])

    def controls(self, subject: Subject) -> Controls:
        """Less each press whose hold is released: it stands for that hold alone."""
        held = self._state.inboxes.get(self._spelled(subject))
        controls = (None if held is None else held[1].at(self._line)) or Controls()
        holds = controls.holds - {None}
        live = {hold for hold in holds if not hold_released(self._jobs_dir, hold)}
        return controls if live == holds else controls.for_holds(live)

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
        """The loop commands on *subject* accepted and never taken, less an ``auto`` look-ahead, which is a mode, and
        less those standing for the hold *sparing* names: what a run boundary settles. One whose hold released reads
        ``voided`` already, and the boundary's ack ends it on the log too."""
        kept = self.controls(subject).lookahead
        keep = kept.command_id if kept is not None and kept.press.auto else None
        return [
            record.command_id
            for record in self.subject_events(subject)
            if isinstance(record, CommandRecord)
            and isinstance(record.payload, LoopPayload)
            and record.command_id != keep
            and self._stands(record) == self._spelled(subject)
            and (moved := self._moved(record.command_id)) is not None
            and moved.status == "accepted"
            and (sparing is None or self._standing_for(record.command_id) != sparing)
        ]

    def _stands(self, filed: CommandRecord) -> str:
        """The subject whose loop takes *filed*: its own, or the fork a run's cut carried it to (`PressesCarried`)."""
        return self._state.stands(self._line, filed.command_id, self._spelled(filed.subject))

    def _standing_for(self, command_id: str) -> str | None:
        end, filed = self.end(command_id), self._state.filed[command_id][1]
        assert end is not None and isinstance(end.effect, StandingEffect), "accepted standing"
        return standing_hold(filed, end.effect)

    def keyed(
        self, subject: str, kind: str, act_digest: str, idempotency_key: str
    ) -> tuple[CommandRecord, CommandAckRecord | None] | None:
        """The act a retry under *idempotency_key* names on *subject*, matched on (kind, act, key): its accepted end, or
        ``None`` while its filer still acts on it. A key *subject* holds for another act is refused, never replayed. A
        refused command holds no key, so its correction is taken under it; one accepted answers its retry after a void
        too."""
        found: tuple[CommandRecord, CommandAckRecord | None] | None = None
        asked: dict[str, CommandRecord] = {}
        for event in self.subject_events(subject):
            if isinstance(event, CommandRecord):
                if event.idempotency_key != idempotency_key or event.subject != subject:
                    continue
                if (status := self.status(event.command_id)) == "rejected":
                    continue
                if event.kind != kind or event.act_digest != act_digest:
                    raise ConflictError(
                        f"Key {idempotency_key!r} already names a {event.kind} command with "
                        f"another payload here; send this {kind} under a key of its own.",
                        code="idempotency_key_reused",
                        details={"command_id": event.command_id},
                    )
                if status == "filed":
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

    def root_line(self, root: Subject) -> CampaignRootRecord | None:
        """*root*'s last membership line; ``None`` until its mint filed the first."""
        held = self._state.roots.get(root.key)
        return None if held is None else held.at(self._line)

    def standing_root(self, root: Subject) -> CampaignRootRecord | None:
        """That line where it joined *root*: the campaign it stands in and its name there."""
        last = self.root_line(root)
        return last if last is not None and last.state == "joined" else None

    def last_draw(self, campaign_name: str, origin: str, treatment: str) -> int:
        """The highest draw a line of *campaign_name* filed on *origin* and *treatment*, a left or deleted root's too."""
        rows = [row for held in list(self._state.roots.values()) for row in held.upto(self._line)]
        of = (campaign_name, origin, treatment)
        return max((row.draw or 0 for row in rows if (row.campaign_name, row.origin, row.treatment) == of), default=0)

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


class CommandLog(Log[CommandLogRow]):
    """One account's log; `build_stores` opens it once, as `Stores.commands`. *jobs_dir* holds
    the producers whose death ends a filing they never ended."""

    def __init__(self, account: WorkspaceDir, jobs_dir: Path) -> None:
        super().__init__(command_log_path(account), lambda row: filed_json(row).encode())
        self.jobs_dir = jobs_dir

    def book(self) -> CommandBook:
        state, line = line_view(self.path, _Book)
        return CommandBook(state, line, self.jobs_dir)

    def file(self, record: CommandRecord) -> None:
        """A filing's id and its key are the log's own: refused inside the write that would land a
        second one, so two calls under one id, or one matched key, never both act."""

        def check() -> None:
            book = self.book()
            if book.filing(record.command_id) is not None:
                raise ConflictError(
                    f"command {record.command_id} is already filed; send a new call under an id of its own",
                    code="command_id_reused",
                )
            matched = record.kind.retry_keyed
            key = record.subject, record.kind, record.act_digest, record.idempotency_key
            if matched and book.keyed(*key) is not None:
                raise ConflictError(
                    f"a call under key {record.idempotency_key!r} already acts here; retry it to read its answer",
                    code="idempotency_key_acting",
                )

        self.append(record, check=check)

    def ack(self, command_id: str, status: CommandAckStatus, detail: str = "", refusal: Refusal | None = None) -> None:
        self.append(CommandAckRecord(command_id=command_id, status=status, detail=detail, refusal=refusal))

    def void(self, command_ids: Sequence[str], detail: str) -> None:
        """Ends each of *command_ids* ``voided``: a run boundary's untaken presses (`CommandBook.untaken`) no bank
        names (`CampaignStore.settle_inbox`), the
        answers a gate closed on another (`RunControl.void_submissions`), or one asked before its gate opened
        (`RunControl.standing_submission`)."""
        if command_ids:
            self.append(*(CommandAckRecord(command_id=c, status="voided", detail=detail) for c in command_ids))

    def carry(self, subject: str, onto: str, hold: str) -> None:
        self.append(PressesCarried(subject=subject, onto=onto, hold=hold))
