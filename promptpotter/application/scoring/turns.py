"""Walks in turn: one phase (`run_walks`) reads its race's calls one walk's turn at a time."""

from __future__ import annotations

import asyncio
import sys
from collections.abc import Callable, Hashable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import partial
from typing import Any, NamedTuple

from promptpotter.application.run_phase_control import Flight
from promptpotter.application.run_stop import budget_cut, budget_stop
from promptpotter.application.scoring.race_protocol import (
    BATCH,
    Decider,
    Race,
    View,
    next_block,
)
from promptpotter.application.scoring.sample_measurement import cell_bound
from promptpotter.application.scoring.walk import (
    Acquired,
    Walk,
    WalkOpening,
    WalkOutcome,
    file_untaken_bought,
    open_walk,
)
from promptpotter.application.session import Session
from promptpotter.domain.bank import Sample
from promptpotter.domain.command_kinds import MAX_SPEED
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import WalkEnd
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.records.provider import FlightWaiting
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.records.sample_passes import RaceCatchUpRecord
from promptpotter.domain.scoring import (
    MAX_PASS_ROWS,
    GradedCell,
    WalkedCell,
)
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.backend import CELL
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.send_pacing import HELD_POLL_S
from promptpotter.infrastructure.llm.spend_book import (
    SendBound,
    filed,
)
from promptpotter.infrastructure.llm.telemetry import bound_round
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.command_log import LookaheadWindow, effective_lookahead
from promptpotter.shared.errors import (
    PayloadInvalidError,
    SendRefusedError,
)
from promptpotter.shared.measurement_context import MeasurementRole


def _dearest(bounds: Sequence[SendBound | None]) -> SendBound | None:
    """``None`` where no cell is held whole (``Connector.holds_own_sends``)."""
    if not (held := [b for b in bounds if b is not None]):
        return None
    outputs = [b.output_tokens for b in held]
    costs = [b.usd for b in held]
    return SendBound(
        input_tokens=max(b.input_tokens for b in held),
        output_tokens=None if None in outputs else max(o for o in outputs if o is not None),
        usd=None if None in costs else max(c for c in costs if c is not None),
        unpriced=tuple(dict.fromkeys(name for b in held for name in b.unpriced)),
    )


NEXT_CELL = "the next cell"


def _armed(session: Session, kind: MeasurementRole) -> LookaheadWindow:
    """Sample look-ahead is LIVE though it defaults off: any dataset, the moment the operator arms it."""
    ceiling = session.backend_client.connector.max_cells_in_flight
    asked = MAX_SPEED if PASSES[kind].max_speed else session.span.control.sample_lookahead()
    return effective_lookahead(asked, ceiling)


@dataclass(frozen=True)
class Turn:
    """What a phase files of a walk at its turn: its rows through its budget, taken then untaken
    (``None``: no walk), the block it walks in where its race's decisions close blocks, and how
    many walks race."""

    order: Sequence[Sample] | None
    block: int | None
    racing: int

    def moved(self, held: Turn) -> bool:
        """Whether it files anything *held* did not: its rows, or a block's field racing."""
        ids = None if self.order is None else [s.id for s in self.order]
        was = None if held.order is None else [s.id for s in held.order]
        return ids != was or (self.block is not None and self.racing != held.racing)


@dataclass(frozen=True)
class CatchUps:
    """A race's priors, each caught up on a cell a later arm takes that it lacks: every comparison
    its stop rule makes is on identical cells, one measurement per (prior, cell), each on the
    prior's own pass (*passes*, by every key the race may admit)."""

    race: Race
    member: str
    passes: Mapping[ArmKey, tuple[JobSearchPoint, MeasurementRole]]


class PhaseEnd(NamedTuple):
    """A phase's end: its budget stop where ``keep_cut`` kept one, and each prior's caught-up cells."""

    stop: StopLoop | None
    caught: Mapping[ArmKey, Sequence[GradedCell]]


# A started catch-up: its call, the commit writing its row once a walk takes the cell, the discard.
type _CatchUp = tuple[asyncio.Future[Any], Callable[[], Sequence[GradedCell]], Callable[[], None]]


def _catch_up(session: Session, catch: CatchUps, sample: Sample, prior: ArmKey) -> _CatchUp:
    # The PRIOR's own pass, never the triggering arm's. No stop rule: it recurses into the eliminator.
    sp, role = catch.passes[prior]
    walk = open_walk(WalkOpening(sp, [sample], prior), session, kind=role)
    walk.release()
    _, cell = walk.launch(0, LookaheadWindow(1, 1))

    def commit() -> Sequence[GradedCell]:
        walk.collect()
        # Its one row taken, it is done.
        verdict = walk.take(cell) or walk.judge() or WalkOutcome(walk.results)
        walk.end(verdict, cancel=True)
        return walk.ctx.scorer.graded(verdict.results).cells

    def discard() -> None:
        # Collected first, so a cell already back releases its claim now rather than on a callback.
        walk.collect()
        walk.end(None, cancel=True)

    return cell, commit, discard


async def run_walks[K: Hashable](
    walks: Mapping[K, Walk | None],
    session: Session,
    *,
    keep_cut: bool,
    catch_ups: CatchUps | None = None,
    race: Decider[K] | None = None,
    on_turn: Callable[[K, Turn], None] | None = None,
    on_decided: Callable[[K, Walk | None], None] | None = None,
) -> PhaseEnd:
    """Rows, cuts and events land where a SERIAL phase lands them: one walk's turn at a time, the
    calls its race's decisions sent read in the order its trigger names, a prior's catch-up on a
    cell beside the walk that took it; ``keep_cut`` returns a budget stop, its words whole."""
    if over := [w.budget for w in walks.values() if w is not None and w.budget > MAX_PASS_ROWS]:
        raise PayloadInvalidError(
            f"A pass scores at most {MAX_PASS_ROWS} rows, and this one asks for {max(over)}. "
            "Cut the set where it is defined: the dataset's split or the pass's sample size.",
            code="pass_too_large",
        )
    phase = _ScoringPhase(
        list(walks), list(walks.values()), session, catch_ups, race, on_turn, on_decided
    )
    if phase.trigger.reads == "arrival":
        phase.replaying = phase.filed_reads()
    phase.cell = _dearest(
        [
            await cell_bound(session, walk.ctx.search_point.pipeline_params)
            for walk in walks.values()
            if walk is not None
        ]
    )
    if phase.gauge is not None:
        phase.gauge.open(phase.reading)
    with session.backend_client.sending(phase):
        try:
            walking_on = phase.first_turn()
            while walking_on:
                walking_on = await phase.step()
            if not phase.cancels:
                await phase.land()
            return PhaseEnd(None, phase.caught)
        except BaseException as stop:
            budget = budget_cut(stop)
            # A pause or a spent ceiling first waits out the calls already sent, which bill anyway.
            if not phase.cancels and (isinstance(stop, KeyboardInterrupt) or budget is not None):
                await phase.land()
            phase.bank()
            if budget is None or not keep_cut:
                raise
            phase.keep_cut()
            return PhaseEnd(budget, phase.caught)
        finally:
            # Not awaited: an `await` here can swallow a CancelledError aimed at this coroutine.
            phase.discard()


@dataclass(frozen=True)
class _TurnState:
    head: asyncio.Task[Acquired] | None
    settle: Sample | None
    settled: bool
    cut: bool
    skip: bool
    pause: bool
    tripped: StopLoop | None
    keeping: bool

    @property
    def stopping(self) -> bool:
        return self.skip or self.pause or self.tripped is not None


# By identity: the backend counts each phase sending on its machine once.
@dataclass(eq=False)
class _ScoringPhase[K: Hashable]:
    # By turn: the walk at index ``i`` is the one keyed ``keys[i]``.
    keys: list[K]
    walks: list[Walk | None]
    session: Session
    catch_ups: CatchUps | None
    # ``None``: no race, so one decision sends every walk its budget.
    race: Decider[K] | None
    on_turn: Callable[[K, Turn], None] | None
    on_decided: Callable[[K, Walk | None], None] | None
    cell: SendBound | None = None
    turn: int = -1
    # The decisions its race made past its first: a block's number where they close blocks.
    block: int = 0
    opened: bool = False
    draining: set[asyncio.Future[Any]] = field(default_factory=set)
    # By walk, what its turn last filed.
    handed: dict[int, Turn] = field(default_factory=dict)
    decided: set[int] = field(default_factory=set)
    # By walk and sample id: each call a decision sent and no walk has read yet, in the order sent;
    # each in the order it returned; the reads a resume replays.
    sent: list[tuple[int, int]] = field(default_factory=list)
    returned: list[tuple[int, int]] = field(default_factory=list)
    replaying: list[tuple[int, int]] = field(default_factory=list)
    # The walks with no row whose turn has not passed, in walk order.
    unwalked: list[int] = field(default_factory=list)
    # By (prior, sample id), each catch-up started and not yet taken; by prior, the cells it SCORED,
    # kept as the race admits them so a turn costs priors, not rows; each one's committed catch-ups.
    catching: dict[tuple[ArmKey, int], _CatchUp] = field(default_factory=dict)
    prior_scored: dict[ArmKey, set[str]] = field(default_factory=dict)
    caught: dict[ArmKey, list[GradedCell]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.trigger = BATCH if self.race is None else self.race.trigger
        self.gauge = self.session.span.flight
        self.client = self.session.backend_client
        self.cancels = self.client.connector.cancel_stops_billing
        self.payer = self.client.cells_paid_by(
            *(w.ctx.search_point.pipeline_params for w in self.walks if w)
        )
        self.ceiling = self.client.connector.max_cells_in_flight
        self.book = run_scope().book
        self.label = filed(CELL)
        # A pass the book's ceilings do not meter is neither admitted against them nor stopped by them.
        self.unbounded = self.book is not None and not self.book.binds(self.label.kind)

    def affordable(self) -> int:
        # Calls out are counted here, not read off the book: a cell launched this step holds nothing yet.
        book, cell = self.book, self.cell
        if book is None or cell is None or self.unbounded:
            return sys.maxsize
        return book.fits(cell, paid_by=self.payer, kind=self.label.kind) - self.out()

    def racing(self) -> dict[int, Walk]:
        return {
            i: walk
            for i, walk in enumerate(self.walks)
            if walk is not None and walk.outcome is None
        }

    def filed_reads(self) -> list[tuple[int, int]]:
        """The rows, by walk and sample id, its arms' walks read this round before a pause, as
        the ledger stands them (`StandingRounds.reads`): an ``arrival`` resume reads them so."""
        arms = {
            ArmKey(walk.ctx.recorded.individual_id): i
            for i, walk in enumerate(self.walks)
            if walk is not None and walk.ctx.recorded is not None and PASSES[walk.ctx.kind].arm
        }
        standing = self.session.store.campaigns.standing_rounds(self.session.hop, moment=None)
        return [
            (arms[arm], sid) for arm, sid in standing.reads.get(bound_round(), ()) if arm in arms
        ]

    def owed(self, i: int) -> int:
        """The calls decisions sent walk *i* that it has not read."""
        return sum(j == i for j, _ in self.sent)

    def out(self) -> int:
        # A catch-up and a cancelled call still draining count too, or `max_cells_in_flight` understates peak RSS.
        cells = sum(len(walk.running) for walk in self.racing().values())
        return cells + len(self.draining) + len(self.catching_out())

    def outstanding(self) -> set[asyncio.Future[Any]]:
        racing = (call for walk in self.racing().values() for call in walk.running.values())
        return {*(call for call in self.draining if not call.done()), *racing, *self.catching_out()}

    def decide(self) -> None:
        """The race's one call: the walks it cuts and those done are decided, and the calls it
        sends each survivor join the calls out."""
        keys = self.keys
        if not (racing := self.deciding()):
            return
        view = View(
            {keys[i]: walk.view(self.owed(i)) for i, walk in racing.items()},
            opening=not self.opened,
        )
        decision = (
            next_block(view, {}, sys.maxsize) if self.race is None else self.race.decide(view)
        )
        for i, walk in racing.items():
            if (signal := decision.stops.get(keys[i])) is not None:
                verdict = WalkOutcome(walk.results, ended_on=WalkEnd.STOP_RULE, stop_signal=signal)
            elif len(walk.results) == walk.budget:
                verdict = WalkOutcome(walk.results)
            else:
                continue
            self.draining.update(walk.end(verdict, cancel=self.cancels))
            self.conclude(i)
        if self.opened:
            self.block += 1
        self.opened = True
        for i, walk in self.deciding().items():
            head, owed = len(walk.results), self.owed(i)
            if (order := decision.order.get(keys[i])) is not None:
                assert [s.id for s in order[:owed]] == [
                    s.id for s in walk.order[head : head + owed]
                ], "a decision moved a call already out"
                walk.rank(order)
            sends = decision.sends.get(keys[i], ())
            assert [s.id for s in sends] == [
                s.id for s in walk.order[head + owed : head + owed + len(sends)]
            ], "a decision sends a walk's rows in the order it takes them"
            self.sent += [(i, s.id) for s in sends]
            if i in self.handed:
                self.hand(i)
        assert self.sent or not self.deciding(), "a decision sent no call while a walk races"

    def deciding(self) -> dict[int, Walk]:
        """The walks its race decides: racing, a row to take."""
        return {i: walk for i, walk in self.racing().items() if i not in self.unwalked}

    def hand(self, i: int) -> None:
        """The turn callback, wherever what it files moved: at a walk's first seat, then at each
        decision that moves its rows or, closing a block, the field racing."""
        walk = self.walks[i]
        turn = Turn(
            None if walk is None else walk.order[: walk.budget],
            self.block if self.race is not None and not self.trigger.each_read else None,
            len(self.racing()),
        )
        if (held := self.handed.get(i)) is not None and not turn.moved(held):
            return
        self.handed[i] = turn
        if self.on_turn is not None:
            self.on_turn(self.keys[i], turn)

    def conclude(self, i: int) -> None:
        self.decided.add(i)
        if self.on_decided is not None:
            self.on_decided(self.keys[i], self.walks[i])

    def first_turn(self) -> bool:
        self.unwalked = [i for i, w in enumerate(self.walks) if w is None or not w.budget]
        if self.trigger.each_read:
            self.pass_unwalked(len(self.walks))
        self.decide()
        return self.next_turn()

    def pass_unwalked(self, before: int) -> None:
        """A walk with no row is decided as the turn passes its place: where decisions close
        blocks, in walk order through the first; else before any call is sent."""
        while self.unwalked and self.unwalked[0] < before:
            self.close_unread(self.unwalked.pop(0), None, cancel=self.cancels)

    def close_unread(self, i: int, ended_on: WalkEnd | None, *, cancel: bool) -> None:
        """Walk *i* decided where no turn of its own reads it: it has no row, or a kept cut ends it."""
        if i not in self.handed:
            self.hand(i)
        if (walk := self.walks[i]) is not None:
            walk.end(WalkOutcome(walk.results, ended_on=ended_on), cancel=cancel)
        self.conclude(i)

    def next_turn(self) -> bool:
        """The turn passes to the walk whose call is read next, the first call out in the order
        sent; the race decides wherever no call is out."""
        while True:
            racing = self.racing()
            self.sent = [call for call in self.sent if call[0] in racing]
            if self.sent:
                break
            self.pass_unwalked(len(self.walks))
            if not self.racing():
                return False
            self.decide()
        self.pass_unwalked(self.sent[0][0])
        self.seat(self.sent[0][0])
        return True

    def seat(self, i: int) -> None:
        self.turn = i
        if i not in self.handed:
            self.hand(i)
        walk = self.walks[i]
        assert walk is not None
        walk.release()

    def arrive(self) -> None:
        """``arrival``: the turn passes to the call that returned first, or the one a resume
        replays next, its row re-seated at its walk's head."""
        out = set(self.sent)
        if self.replaying:
            assert self.replaying[0] in out, "a resume's next read is no call its decisions sent"
            call = self.replaying[0]
        elif not (came := [c for c in self.returned if c in out]):
            return
        else:
            call = came[0]
        i, sid = call
        walk = self.walks[i]
        assert walk is not None
        head = len(walk.results)
        if walk.order[head].id != sid:
            rows = walk.order[head:]
            walk.rank([s for s in rows if s.id == sid] + [s for s in rows if s.id != sid])
        self.seat(i)

    def read(self, i: int, sample: Sample) -> None:
        """A turn's row is read: it leaves the calls out."""
        call = (i, sample.id)
        self.sent.remove(call)
        if call in self.returned:
            self.returned.remove(call)
        if self.replaying and self.replaying[0] == call:
            self.replaying.pop(0)
        # The flight is filed at each read, the act that moves it in the run's own order.
        if self.gauge is not None:
            self.gauge.touch()

    async def step(self) -> bool:
        if (
            self.trigger.reads == "arrival"
            and (held := self.walks[self.turn])
            and held.settling is None
        ):
            self.arrive()
        walk = self.walks[self.turn]
        assert walk is not None
        armed = _armed(self.session, walk.ctx.kind)
        if walk.skip_at is not None and len(walk.results) >= walk.skip_at:
            return self.ends(walk, WalkOutcome(walk.results, ended_on=WalkEnd.SKIP))
        now = self.turn_state(walk)
        if now.stopping and (now.cut or not now.keeping):
            return self.honour_stop(walk, now)
        if now.settled and now.settle is not None:
            walk.settling = None
            self.commit_catch_ups(walk, now.settle)
            return self.judged(walk)
        if now.head is not None:
            return self.take_head(walk, now.head)
        if not now.stopping:
            self.launch(walk, armed)
        await self.wait(walk, armed)
        return True

    def turn_state(self, walk: Walk) -> _TurnState:
        session = self.session
        head = walk.head()
        settle = walk.settling
        started = [] if settle is None else self.catching_on(settle)
        unstarted = 0 if settle is None else len(self.owed_catch_ups(settle))
        cut = (head is not None and head.cancelled()) or any(c.cancelled() for c in started)
        # A cancelled call is the pause's own doing: the throttle wait polls the same flag.
        skip = session.span.control.skip_requested()
        pause = cut or session.span.control.pause_requested()
        tripped = (
            None
            if self.book is None or self.unbounded or walk.rereads_ahead(len(walk.results))
            else budget_stop(self.book)
        )
        return _TurnState(
            head=head,
            settle=settle,
            settled=settle is not None and unstarted == 0 and all(c.done() for c in started),
            cut=cut,
            skip=skip,
            pause=pause,
            tripped=tripped,
            # A returned cell or a started catch-up is paid for, so it is kept before a stop is honoured.
            keeping=(settle is not None and unstarted == 0) or head is not None,
        )

    def honour_stop(self, walk: Walk, now: _TurnState) -> bool:
        if now.skip:
            session = self.session
            if session.span.control.spend_skip():
                # Stamped where a searchpoint is actually cut, never at the press.
                session.act(ArmAct.SKIP)
            return self.ends(walk, WalkOutcome(walk.results, ended_on=WalkEnd.SKIP))
        if now.pause or now.tripped is None:
            raise KeyboardInterrupt("graceful")
        raise now.tripped

    def take_head(self, walk: Walk, head: asyncio.Task[Acquired]) -> bool:
        sample = walk.order[len(walk.results)]
        self.read(self.turn, sample)
        if (verdict := walk.take(head)) is not None:
            return self.ends(walk, verdict)
        if self.owed_catch_ups(sample) or self.catching_on(sample):
            walk.settling = sample
            return True
        return self.judged(walk)

    def ends(self, walk: Walk, verdict: WalkOutcome) -> bool:
        self.draining.update(walk.end(verdict, cancel=self.cancels))
        self.conclude(self.turn)
        return self.next_turn()

    def judged(self, walk: Walk) -> bool:
        if (verdict := walk.judge()) is not None:
            return self.ends(walk, verdict)
        if self.race is None and len(walk.results) == walk.budget:
            # No race decides it: it is done at its last row.
            return self.ends(walk, WalkOutcome(walk.results))
        if self.trigger.each_read:
            self.decide()
        return self.next_turn()

    def held(self, walk: Walk) -> int:
        """A walk's own calls out: its cells, and the catch-ups started on its cells not yet settled."""
        settling = walk.sent()[max(0, len(walk.results) - 1) :]
        return len(walk.running) + sum(
            not call.done() for sample in settling for call in self.catching_on(sample)
        )

    def others(self) -> int:
        """Calls out on this machine that every other run's phase holds."""
        return self.client.cells_out() - self.out()

    def room(self, walk: Walk, armed: LookaheadWindow, ceiling: int) -> int:
        return min(armed.cells - self.held(walk), self.client.room(self) - (self.ceiling - ceiling))

    def abreast(self, armed: LookaheadWindow) -> list[Walk]:
        """The live walks that send ahead, counted from the turn's in walk order."""
        n = len(self.walks)
        turning = [
            walk
            for k in range(n)
            if (walk := self.walks[(self.turn + k) % n]) is not None and walk.outcome is None
        ]
        return turning if armed.abreast == "all" else turning[: armed.abreast]

    def launch(self, walk: Walk, armed: LookaheadWindow) -> None:
        if self.catch_ups is not None:
            room = min(self.room(walk, armed, self.ceiling), self.affordable())
            owing = [walk.settling] if walk.settling is not None else []
            owing += [sample for sample in walk.order if sample.id in walk.finished]
            for sample in owing:
                room -= self.start_catch_ups(sample, room)
        for ahead in self.abreast(armed):
            # A walk behind the turn leaves it one slot, so its next cell never waits on another's.
            self.fill(ahead, armed, self.ceiling if ahead is walk else self.ceiling - 1)

    def fill(self, walk: Walk, armed: LookaheadWindow, ceiling: int) -> None:
        """Up to the press, on the rows its race's last decision ordered: its decided calls, then
        past them as far as the trigger lets the press."""
        i = next(i for i, w in enumerate(self.walks) if w is walk)
        decided = self.owed(i)
        if not (unsent := walk.unsent(armed.cells, decided, self.trigger)):
            return
        room = min(
            self.room(walk, armed, ceiling),
            max(self.affordable(), walk.rereads_ahead(unsent[0])),
        )
        for idx in walk.sendable(armed.cells, decided, self.trigger):
            if room <= 0:
                break
            sample, cell = walk.launch(idx, armed)
            cell.add_done_callback(partial(self.came, (i, sample.id)))
            room -= 1
            if self.catch_ups is not None:
                room -= self.start_catch_ups(sample, min(room, self.affordable()))

    def came(self, call: tuple[int, int], _: object) -> None:
        self.returned.append(call)

    @staticmethod
    async def until(moved: Callable[[], bool]) -> None:
        """Polled: a press is a command another process records on the ledger, and another run's
        cell lands on its own task, so neither reaches this phase as a signal."""
        while not moved():  # noqa: ASYNC110 — a cross-process ledger wait, another run's calls
            await asyncio.sleep(HELD_POLL_S)

    async def wait(self, walk: Walk, armed: LookaheadWindow) -> None:
        book, cell = self.book, self.cell
        calls = self.outstanding()
        full = self.client.room(self) <= 0
        if not calls and not full:
            if book is not None and cell is not None and self.affordable() == 0:
                # Raises the refusal `hold` would, naming the ceiling that binds, and holds nothing.
                book.refuse_unless_room((cell, cell), self.label.kind, NEXT_CELL, self.payer)
            raise RuntimeError(
                f"scoring phase stalled: nothing out and nothing to take at query "
                f"{len(walk.results)}/{walk.budget}"
            )
        watched = set[asyncio.Future[Any]](calls)
        polls: list[asyncio.Future[None]] = []
        if armed != effective_lookahead(MAX_SPEED, self.ceiling):
            pressed = partial(_armed, self.session, walk.ctx.kind)
            polls.append(asyncio.ensure_future(self.until(lambda: pressed() != armed)))
        if full and self.others():
            polls.append(asyncio.ensure_future(self.until(lambda: self.client.room(self) > 0)))
        watched.update(polls)
        try:
            await asyncio.wait(watched, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for poll in polls:
                poll.cancel()
        for walking in self.racing().values():
            walking.collect()
        self.draining.difference_update([call for call in self.draining if call.done()])

    async def land(self) -> None:
        for walking in self.racing().values():
            walking.drop_claim_waits()
        if calls := self.outstanding():
            if self.gauge is not None:
                self.gauge.touch()
            await asyncio.wait(calls)
        for walking in self.racing().values():
            walking.collect()
        self.draining.clear()
        # Every call has landed: what the ended walks bought and none took is the campaign's to name.
        file_untaken_bought(self.walks)

    def prior_cells(self, key: ArmKey) -> set[str]:
        if key not in self.prior_scored:
            assert self.catch_ups is not None
            self.prior_scored[key] = {row.key for row in self.catch_ups.race.priors[key].scoreable}
        return self.prior_scored[key]

    def owed_catch_ups(self, sample: Sample) -> list[ArmKey]:
        """The race's priors owed *sample*: a prior holds a cell it SCORED, so an errored one is
        caught up again."""
        if self.catch_ups is None:
            return []
        return [
            key
            for key in self.catch_ups.race.priors
            if sample.key not in self.prior_cells(key) and (key, sample.id) not in self.catching
        ]

    def catching_on(self, sample: Sample) -> list[asyncio.Future[Any]]:
        return [call for (_, sid), (call, *_) in self.catching.items() if sid == sample.id]

    def catching_out(self) -> list[asyncio.Future[Any]]:
        return [call for call, *_ in self.catching.values() if not call.done()]

    def start_catch_ups(self, sample: Sample, room: int) -> int:
        """Nothing is written or graded until the walk that took *sample* commits them."""
        catch = self.catch_ups
        assert catch is not None
        owed = self.owed_catch_ups(sample)[: max(room, 0)]
        for key in owed:
            self.catching[(key, sample.id)] = _catch_up(self.session, catch, sample, key)
        return len(owed)

    def commit_catch_ups(self, walk: Walk, sample: Sample) -> None:
        """In prior order, when a serial round would have measured them, so what reaches disk is
        the serial round's."""
        catch = self.catch_ups
        assert catch is not None
        taken: dict[ArmKey, Sequence[GradedCell]] = {}
        for key in list(catch.race.priors):
            if (started := self.catching.pop((key, sample.id), None)) is not None:
                cells = taken[key] = started[1]()
                catch.race.catch_up(key, cells)
                self.prior_cells(key).update(c.key for c in cells if c.scored)
                self.caught.setdefault(key, []).extend(cells)
        self.caught_up(walk, taken)

    def caught_up(self, walk: Walk, caught: Mapping[ArmKey, Sequence[GradedCell]]) -> None:
        """A catch-up records no pass of its own, so its cells reach the ledger here or nowhere."""
        if not caught or self.catch_ups is None:
            return
        arm = walk.ctx.recorded
        assert arm is not None, "a race settles arms, and every arm's pass is recorded"
        by_cell: dict[str, dict[ArmKey, WalkedCell]] = {}
        for prior, cells in caught.items():
            for cell in cells:
                if (address := cell.address) is not None:
                    by_cell.setdefault(cell.key, {})[prior] = address
        if not by_cell:
            return
        position_of = walk.ctx.session.bank.position_of
        append_record(
            *(
                RaceCatchUpRecord(
                    round=bound_round(),
                    arm=ArmKey(arm.individual_id),
                    member=self.catch_ups.member,
                    sample_key=key,
                    position=position_of[key],
                    cells=taken,
                )
                for key, taken in by_cell.items()
            )
        )

    def bank(self) -> None:
        for i, walk in self.racing().items():
            try:
                sure = walk.bank(self.trigger.sure(len(walk.results), self.owed(i)))
                self.bank_catch_ups(walk, [*sure, walk.settling] if walk.settling else sure)
            except (KeyboardInterrupt, asyncio.CancelledError, SendRefusedError):
                raise
            except Exception as fault:  # noqa: BLE001 -- the stop that ended the walk stands
                said = "a stopped walk's returned cells were not banked"
                append_record(
                    RoundWarningRecord.handled(
                        "cells_unbanked", fault, said=said, round=bound_round()
                    )
                )

    def bank_catch_ups(self, walk: Walk, samples: Sequence[Sample]) -> None:
        """Written UNGRADED and never admitted: cells a stopped round's walks were sure to take, so
        the resume replays them unpaid."""
        wanted = {s.id for s in samples}
        taken: dict[ArmKey, list[GradedCell]] = {}
        for (key, sid), (call, commit, _) in list(self.catching.items()):
            landed = call.done() and not call.cancelled() and call.exception() is None
            if sid in wanted and landed:
                del self.catching[(key, sid)]
                taken.setdefault(key, []).extend(commit())
        self.caught_up(walk, taken)

    def keep_cut(self) -> None:
        for i in range(len(self.walks)):
            if i not in self.decided:
                self.close_unread(i, WalkEnd.BUDGET, cancel=True)

    def discard(self) -> None:
        for walk in self.racing().values():
            walk.end(None, cancel=True)
        # Paid and never written: a serial round would never have made these.
        for _call, _commit, discard in self.catching.values():
            discard()
        self.catching.clear()
        if self.gauge is not None:
            self.gauge.close()

    def reading(self) -> Flight:
        book, cell = self.book, self.cell
        racing = self.racing()
        parts = [
            walk.flight(_armed(self.session, walk.ctx.kind).cells, self.owed(i), self.trigger)
            for i, walk in racing.items()
        ]
        winding = sum(1 for call in self.draining if not call.done())
        out_now = sum(p.out for p in parts) + winding
        allowed = sum(p.allowed for p in parts) + winding
        most = sum(p.most for p in parts) + winding
        if self.catch_ups is not None:
            catching = len(self.catching_out())
            samples = {s.id: s for walk in racing.values() for s in walk.order[: walk.budget]}
            launched = {s.id for walk in racing.values() for s in walk.sent()}
            owed = {sid: len(self.owed_catch_ups(s)) for sid, s in samples.items()}
            out_now += catching
            allowed += catching + sum(k for sid, k in owed.items() if sid in launched)
            most += catching + sum(owed.values())
        waiting = None
        if 0 <= self.turn < len(self.walks) and (holder := self.walks[self.turn]) is not None:
            rows, head = holder.order, len(holder.results)
            reading = rows[head] if head < len(rows) and rows[head].id in holder.running else None
            held = holder.settling or reading
            # A walk writing no sample record holds no cell a reader can name.
            if held is not None and (recorded := holder.ctx.recorded) is not None:
                since = holder.launched_at[held.id]
                who = recorded.individual_id
                waiting = FlightWaiting(individual_id=who, position=held.id, since=since)
        # The machine's calls out, every run's on it: what its ceiling bounds.
        others = self.others()
        return Flight(
            out_now + others,
            allowed + others,
            most,
            waiting,
            affordable=None if (room := self.affordable()) == sys.maxsize else max(0, room),
            cell_usd=None if book is None or cell is None else cell.usd,
        )
