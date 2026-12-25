"""Walks in turn: one phase (`run_walks`) reads its race's calls one walk's turn at a time."""

import asyncio
import functools
import sys
from collections.abc import Callable, Hashable, Mapping, Sequence, Set
from dataclasses import dataclass, field
from functools import partial
from typing import Any, NamedTuple, Protocol

from promptpotter.application.run_phase_control import Flight, FlightGauge, run_control
from promptpotter.application.run_stop import budget_cut, budget_stop, clock_stop
from promptpotter.application.scoring.race_protocol import BATCH, Decider, Decision, RoundRace, View
from promptpotter.application.scoring.sample_measurement import NodeFigures, node_figures, sized
from promptpotter.application.scoring.walk import (
    Acquired,
    Walk,
    WalkOpening,
    WalkOutcome,
    file_untaken_bought,
    held_out,
    open_walk,
)
from promptpotter.application.session import Session
from promptpotter.domain.bank import Sample
from promptpotter.domain.command_payloads import MAX_SPEED
from promptpotter.domain.paired_reading import ArmKey, PassArm
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import WalkEnd
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.records.provider import FlightWaiting
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.scoring import GradedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.infrastructure.backend import CELL
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import SendBound, bound_book, filed, until_moved
from promptpotter.infrastructure.llm.telemetry import bound_round
from promptpotter.infrastructure.run_scope import held, run_scope
from promptpotter.infrastructure.store.command_log import LookaheadWindow, effective_lookahead
from promptpotter.infrastructure.store.io import Listening
from promptpotter.shared.errors import SendRefusedError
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


@dataclass(frozen=True)
class PhaseFigures:
    """Each point's per-node figures a phase sends, read once at its opening: its walks' by turn, its race's
    priors' by key (``None`` where no cell is held whole); its unit, the dearest cell among them."""

    turns: Mapping[int, NodeFigures | None]
    priors: Mapping[ArmKey, NodeFigures | None]

    @functools.cached_property
    def cell(self) -> SendBound | None:
        figures = (*self.turns.values(), *self.priors.values())
        return _dearest([None if f is None else f.cell for f in figures])


NEXT_CELL = "the next cell"


def _armed(session: Session, kind: MeasurementRole) -> LookaheadWindow:
    """Sample look-ahead is LIVE though it defaults off: any dataset, the moment the operator arms it."""
    ceiling = session.backend_client.connector.max_cells_in_flight
    fixed = PASSES[kind].max_speed
    asked = MAX_SPEED if fixed else run_control().sample_lookahead()
    return effective_lookahead(asked, ceiling, fixed=fixed)


@dataclass(frozen=True)
class Turn:
    """What a phase files of a walk at its turn: its rows through its budget, taken then untaken (``None``: no walk),
    the block it walks in where its race's decisions close blocks, and how many walks race."""

    order: Sequence[Sample] | None
    block: int | None
    racing: int

    def moved(self, held: Turn) -> bool:
        """Whether a decision moved the walk's rows: the field narrowing moves no arm."""
        ids = None if self.order is None else [s.id for s in self.order]
        was = None if held.order is None else [s.id for s in held.order]
        return ids != was


class PriorPass(NamedTuple):
    """A prior's own pass: its point, the arm it measures, why it ran and its walk."""

    point: JobSearchPoint
    arm: PassArm
    role: MeasurementRole
    walk: int


@dataclass(frozen=True)
class CatchUps:
    """A race's priors, each caught up on a cell a later arm takes that it lacks: every comparison
    its stop rule makes is on identical cells, one measurement per (prior, cell), each on the
    prior's own pass and walk (*passes*, by every key the race may admit)."""

    race: RoundRace
    passes: Mapping[ArmKey, PriorPass]


# A started catch-up: its call, the commit writing its row once a walk takes the cell, the discard, its
# send again on its own walk once the door handed its call back (`held_out`), and that walk, which asks.
type _CatchUp = tuple[
    asyncio.Future[Any], Callable[[], Sequence[GradedCell]], Callable[[], None], Callable[[], asyncio.Future[Any]], Walk
]


def _catch_up(
    session: Session, catch: CatchUps, sample: Sample, prior: ArmKey, figures: NodeFigures | None
) -> _CatchUp:
    # The PRIOR's own pass, never the triggering arm's, at its own figures. No stop rule: it recurses into the eliminator.
    sp, arm, role, ordinal = catch.passes[prior]
    opening = WalkOpening(sp, [sample], arm, walk=ordinal, draw="catch_up")
    walk = open_walk(opening, session, kind=role)
    walk.release()

    def send() -> asyncio.Future[Any]:
        walk.collect()
        # Filed under the window the round runs at, as its arm's own cells are: one cell is no press.
        return walk.launch(0, _armed(session, role))[1]

    def commit() -> Sequence[GradedCell]:
        walk.collect()
        # Its one row taken, it is done.
        walk.end(walk.take(walk.finished[sample.id], figures) or walk.judge() or WalkOutcome(), cancel=True)
        return walk.ctx.evaluator.graded(walk.results).cells

    def discard() -> None:
        # Collected first, so a cell already back releases its claim now rather than on a callback.
        walk.collect()
        walk.end(None, cancel=True)

    return send(), commit, discard, send, walk


async def run_walks[K: Hashable](
    walks: Mapping[K, Walk | None],
    session: Session,
    *,
    keep_cut: bool,
    catch_ups: CatchUps | None = None,
    race: Decider[K] | None = None,
    on_turn: Callable[[K, Turn], None] | None = None,
    on_decided: Callable[[K, Walk | None], None] | None = None,
) -> StopLoop | None:
    """Rows, cuts and events land where a SERIAL phase lands them: one walk's turn at a time, the
    calls its race's decisions sent read in the order its trigger names, a prior's catch-up on a
    cell beside the walk that took it; ``keep_cut`` returns a budget stop, its words whole."""
    # Every source is bounded where it is declared: a knob's `le=`, the held-out clamp, the mint
    # (`preflight.py::refuse_pass_too_large`).
    assert all(w is None or w.budget <= session.max_pass_rows(w.ctx.kind) for w in walks.values()), "pass_too_large"
    # Each point's figures read once: its walk's replays are metered at them, and the phase's unit is their dearest.
    turns = {i: walk.ctx.search_point for i, walk in enumerate(walks.values()) if walk is not None}
    priors = {} if catch_ups is None else {key: prior.point for key, prior in catch_ups.passes.items()}
    rows = list({s.id: s for walk in walks.values() if walk is not None for s in walk.order}.values())

    async def held_at(point: JobSearchPoint) -> NodeFigures | None:
        return await node_figures(session, sized(session, point.pipeline_params, rows))

    figures = PhaseFigures(
        turns={i: await held_at(sp) for i, sp in turns.items()},
        priors={key: await held_at(sp) for key, sp in priors.items()},
    )
    phase = _ScoringPhase(list(walks), list(walks.values()), session, catch_ups, race, on_turn, on_decided, figures)
    if phase.trigger.reads == "arrival":
        phase.replaying = phase.filed_reads()
    if phase.gauge is not None:
        phase.gauge.open(phase.reading)
    with session.backend_client.sending(phase):
        stop: BaseException | None = None
        try:
            walking_on = phase.first_turn()
            while walking_on:
                walking_on = await phase.step()
        except BaseException as raised:  # noqa: BLE001 -- held for the one exit below, which re-raises it
            stop = raised
        return await phase_exit(phase, stop, keep_cut=keep_cut)


class Exiting(Protocol):
    """What a phase's one exit reads of it: `_ScoringPhase` is the one that runs."""

    cancels: bool

    def cancel_out(self) -> None: ...
    async def land(self) -> None: ...
    def bank(self) -> None: ...
    def keep_cut(self) -> None: ...
    def discard(self) -> None: ...


async def phase_exit(phase: Exiting, stop: BaseException | None, *, keep_cut: bool) -> StopLoop | None:
    """Every exit of a phase, one way: no call outlives it, so each files before the round's close reads
    it. A raise past *stop* (from `land` or `bank`, a second cancel among them) keeps *stop* as its
    context; a closed coroutine (`GeneratorExit`) awaits nothing, so its calls are only cancelled."""
    try:
        if isinstance(stop, GeneratorExit):
            raise stop
        if phase.cancels or isinstance(stop, asyncio.CancelledError):
            phase.cancel_out()
        await phase.land()
        if stop is None:
            return None
        phase.bank()
        if (budget := budget_cut(stop)) is None or not keep_cut:
            raise stop
        phase.keep_cut()
        return budget
    except BaseException as fault:
        if fault is not stop and fault.__context__ is None:
            fault.__context__ = stop
        raise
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
    # The share is spent with calls out: it sends nothing, and stops once none is out.
    awaiting: bool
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
    figures: PhaseFigures
    turn: int = -1
    # The decisions its race made past its first: a block's number where they close blocks.
    block: int = 0
    opened: bool = False
    draining: set[asyncio.Future[Any]] = field(default_factory=set)
    # By walk, what its turn last filed.
    handed: dict[int, Turn] = field(default_factory=dict)
    decided: set[int] = field(default_factory=set)
    kept: set[int] = field(default_factory=set)  # the walks a kept budget cut ended
    # By walk and sample id: each call a decision sent and no walk has read yet, in the order sent;
    # each in the order it returned; the reads a resume replays.
    sent: list[tuple[int, int]] = field(default_factory=list)
    returned: list[tuple[int, int]] = field(default_factory=list)
    replaying: list[tuple[int, int]] = field(default_factory=list)
    # The walks with no row whose turn has not passed, in walk order.
    unwalked: list[int] = field(default_factory=list)
    # By (prior, sample id), each catch-up started and not yet taken; by prior, the cells it SCORED,
    # kept as the race admits them so a turn costs priors, not rows.
    catching: dict[tuple[ArmKey, int], _CatchUp] = field(default_factory=dict)
    prior_scored: dict[ArmKey, set[str]] = field(default_factory=dict)
    # The book is asked for each grader's hold under it, one row's asks at a time, in the turns' read order (J16).
    entry: asyncio.Lock = field(default_factory=asyncio.Lock)

    def __post_init__(self) -> None:
        self.trigger = BATCH if self.race is None else self.race.trigger
        self.gauge = None if (flight := run_scope().flight) is None else held(flight, FlightGauge)
        self.client = self.session.backend_client
        self.cancels = self.client.connector.cancel_stops_billing
        self.payer = self.client.cells_paid_by(*(w.ctx.search_point.pipeline_params for w in self.walks if w))
        self.ceiling = self.client.connector.max_cells_in_flight
        self.book = bound_book()
        self.label = filed(CELL)
        # A pass the book's ceilings do not meter is neither admitted against them nor stopped by them.
        self.unbounded = self.book is not None and not self.book.binds(self.label.kind)

    @property
    def cell(self) -> SendBound | None:
        return self.figures.cell

    def affordable(self) -> int:
        # Calls out are counted here, not read off the book: a cell launched this step holds nothing yet.
        if self.book is None or self.cell is None or self.unbounded:
            return sys.maxsize
        return self.book.fits(self.cell, paid_by=self.payer, kind=self.label.kind) - self.out()

    def racing(self) -> dict[int, Walk]:
        return {i: walk for i, walk in enumerate(self.walks) if walk is not None and walk.outcome is None}

    def filed_reads(self) -> list[tuple[int, int]]:
        """The rows, by walk and sample id, its arms' walks read this round before a pause, as
        the ledger stands them (`StandingRounds.reads`): an ``arrival`` resume reads them so."""
        arms = {
            walk.ctx.recorded.arm.key: i
            for i, walk in enumerate(self.walks)
            if walk is not None and walk.ctx.recorded is not None and PASSES[walk.ctx.kind].arm
        }
        standing = self.session.store.campaigns.standing_rounds(self.session.hop, moment=None)
        return [(arms[arm], sid) for arm, sid in standing.reads.get(bound_round(), ()) if arm in arms]

    def owed(self, i: int) -> int:
        """The calls decisions sent walk *i* that it has not read."""
        return sum(j == i for j, _ in self.sent)

    def out(self) -> int:
        # A catch-up and a cancelled call still draining count too, or `max_cells_in_flight` understates peak RSS.
        cells = sum(len(walk.running) for walk in self.racing().values())
        return cells + len(self.draining) + len(self.catching_out())

    def outstanding(self) -> set[asyncio.Future[Any]]:
        """Every call `wait` and `land` await: cells, catch-ups and asks, which `out` never counts (no backend)."""
        racing = (call for walk in self.racing().values() for call in (*walk.running.values(), *walk.asks_out()))
        asking = (a for *_, walk in self.catching.values() for a in walk.asks_out())
        return {*(call for call in self.draining if not call.done()), *racing, *self.catching_out(), *asking}

    def reads(self) -> list[tuple[int, int]]:
        """The rows its turns will read, by walk and sample id, in the order they read them (J16)."""
        if self.trigger.reads != "arrival":
            return list(self.sent)
        return [*self.replaying, *(c for c in self.returned if c not in self.replaying and c in self.sent)]

    def ask_ready(self) -> None:
        """Each row's asks entered once its cell and every earlier read's cell, its owed catch-ups included, are
        back; after each row, its catch-ups' in prior order, the row its turn took and settles first of all. Where
        nothing sends, nothing starts."""
        if not any(walk.sends for walk in self.racing().values()):
            return
        turning = self.walks[self.turn]
        if turning is not None and turning.settling is not None and not self.ask_catch_ups(turning.settling):
            return
        for i, sid in self.reads():
            walk = self.walks[i]
            assert walk is not None
            if sid not in walk.asking:
                if sid not in walk.finished:
                    return
                walk.ask(sid, self.entry)
            if not self.ask_catch_ups(next(s for s in walk.order if s.id == sid)):
                return

    def ask_catch_ups(self, sample: Sample) -> bool:
        """The asks of *sample*'s catch-ups entered in prior order, as far as their cells are back: whether it owes none."""
        if self.owed_catch_ups(sample):
            return False
        for key in [] if self.catch_ups is None else list(self.catch_ups.race.priors):
            if (started := self.catching.get((key, sample.id))) is None:
                continue
            *_, prior = started
            if sample.id not in prior.asking:
                prior.collect()
                if sample.id not in prior.finished:
                    return False
                prior.ask(sample.id, self.entry)
        return True

    def decide(self) -> None:
        """The race's one call: the walks it cuts and those done are decided, and the calls it
        sends each survivor join the calls out."""
        keys = self.keys
        if not (racing := self.deciding()):
            return
        view = View({keys[i]: walk.view(self.owed(i)) for i, walk in racing.items()}, opening=not self.opened)
        # Raceless, every walk is sent each row its budget takes, in its own order.
        decision = (
            Decision({}, {key: w.untaken[w.out : w.left] for key, w in view.walks.items()})
            if self.race is None
            else self.race.decide(view)
        )
        for i, walk in racing.items():
            if (signal := decision.stops.get(keys[i])) is not None:
                verdict = WalkOutcome(ended_on=WalkEnd.STOP_RULE, stop_signal=signal)
            elif len(walk.results) == walk.budget:
                verdict = WalkOutcome()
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
                assert [s.id for s in order[:owed]] == [s.id for s in walk.order[head : head + owed]], (
                    "a decision moved a call already out"
                )
                walk.rank(order)
            sends = decision.sends.get(keys[i], ())
            assert [s.id for s in sends] == [s.id for s in walk.order[head + owed : head + owed + len(sends)]], (
                "a decision sends a walk's rows in the order it takes them"
            )
            self.sent += [(i, s.id) for s in sends]
            if i in self.handed:
                self.hand(i)
        assert self.sent or not self.deciding(), "a decision sent no call while a walk races"

    def deciding(self) -> dict[int, Walk]:
        """The walks its race decides: racing, a row to take."""
        return {i: walk for i, walk in self.racing().items() if i not in self.unwalked}

    def hand(self, i: int) -> None:
        """The turn callback, wherever what it files moved: at a walk's first seat, then at each
        decision that moves its rows."""
        walk = self.walks[i]
        turn = Turn(
            None if walk is None else list(walk.order),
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
        if (walk := self.walks[i]) is not None and (arm := walk.ctx.recorded) is not None:
            run_control().void_skips(arm.arm.key)

    def skip_asked(self, walk: Walk, skips: Set[str]) -> bool:
        """One of *skips*, the step's one read of them, names *walk*'s candidate while its round reads it walking: a
        re-read of one whose walk ended, or a pass that walks no arm, takes none."""
        if (arm := walk.ctx.recorded) is None or arm.arm.key not in skips:
            return False
        return self.session.store.campaigns.standing_rounds(self.session.hop, moment=None).walks_on(arm.arm.key)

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
            walk.end(WalkOutcome(ended_on=ended_on), cancel=cancel)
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
        # An ended walk's reads left the calls out: the rows back behind them are asked now, no call left to land.
        self.ask_ready()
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
        if self.trigger.reads == "arrival" and (held := self.walks[self.turn]) and held.settling is None:
            self.arrive()
        walk = self.walks[self.turn]
        assert walk is not None
        armed = _armed(self.session, walk.ctx.kind)
        if walk.skip_at is not None and len(walk.results) >= walk.skip_at:
            return self.ends(walk, WalkOutcome(ended_on=WalkEnd.SKIP))
        skips = run_control().skips_asked()
        now = self.turn_state(walk, skips)
        if now.stopping and (now.cut or not now.keeping):
            return self.honour_stop(walk, now)
        if now.settled and now.settle is not None:
            walk.settling = None
            self.commit_catch_ups(now.settle)
            return self.judged(walk)
        if now.head is not None:
            return self.take_head(walk, now.head)
        if not now.stopping and not now.awaiting:
            self.launch(walk, armed, skips)
        await self.wait(walk, armed)
        return True

    def turn_state(self, walk: Walk, skips: Set[str]) -> _TurnState:
        head = walk.head()
        settle = walk.settling
        started = [] if settle is None else self.catching_on(settle)
        asks = [] if settle is None else self.caught_asks(settle)
        unstarted = 0 if settle is None else len(self.owed_catch_ups(settle))
        # A cancelled call or ask is the pause's own doing: its row is cut, never taken.
        cut = (head is not None and (head.cancelled() or walk.head_cut())) or any(
            c.cancelled() for c in (*started, *(a for a in asks if a is not None))
        )
        skip = self.skip_asked(walk, skips)
        pause = cut or run_control().pause_requested()
        book = None if self.unbounded or walk.rereads_ahead(len(walk.results)) else self.book
        out = bool(self.outstanding())
        return _TurnState(
            head=head,
            settle=settle,
            settled=settle is not None
            and unstarted == 0
            and all(c.done() for c in started)
            and all(a is not None and a.done() for a in asks),
            cut=cut,
            skip=skip,
            pause=pause,
            tripped=None if book is None else (clock_stop if out else budget_stop)(book),
            awaiting=out and book is not None and book.exhausted() is not None,
            # A returned cell or a started catch-up is paid for, so it is kept before a stop is honoured.
            keeping=(settle is not None and unstarted == 0) or head is not None,
        )

    def honour_stop(self, walk: Walk, now: _TurnState) -> bool:
        if now.skip:
            assert walk.ctx.recorded is not None, "a skip names an arm's walk (`skip_asked`)"
            run_control().spend_skip(walk.ctx.recorded.arm.key)
            # Stamped where a searchpoint is actually cut, never at the press.
            self.session.act(ArmAct.SKIP)
            return self.ends(walk, WalkOutcome(ended_on=WalkEnd.SKIP))
        if now.pause or now.tripped is None:
            raise KeyboardInterrupt("graceful")
        raise now.tripped

    def take_head(self, walk: Walk, head: asyncio.Task[Acquired]) -> bool:
        sample = walk.order[len(walk.results)]
        self.read(self.turn, sample)
        if (verdict := walk.take(head, self.figures.turns[self.turn])) is not None:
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
            return self.ends(walk, WalkOutcome())
        if self.trigger.each_read:
            self.decide()
        return self.next_turn()

    def held(self, walk: Walk) -> int:
        """A walk's own calls out: its cells, and the catch-ups started on its cells not yet settled."""
        settling = walk.sent()[max(0, len(walk.results) - 1) :]
        return len(walk.running) + sum(not call.done() for sample in settling for call in self.catching_on(sample))

    def others(self) -> int:
        """Calls out on this machine that every other run's phase holds."""
        return self.client.cells_out() - self.out()

    def room(self, walk: Walk, armed: LookaheadWindow, ceiling: int) -> int:
        return min(armed.cells - self.held(walk), self.client.room(self) - (self.ceiling - ceiling))

    def abreast(self, armed: LookaheadWindow, skips: Set[str]) -> list[Walk]:
        """The live walks that send ahead, counted from the turn's in walk order; one a skip stands on sends no more."""
        n = len(self.walks)
        turning = [
            walk
            for k in range(n)
            if (walk := self.walks[(self.turn + k) % n]) is not None
            and walk.outcome is None
            and not self.skip_asked(walk, skips)
        ]
        return turning if armed.abreast == "all" else turning[: armed.abreast]

    def launch(self, walk: Walk, armed: LookaheadWindow, skips: Set[str]) -> None:
        if self.catch_ups is not None:
            room = min(self.room(walk, armed, self.ceiling), self.affordable())
            owing = [walk.settling] if walk.settling is not None else []
            owing += [sample for sample in walk.order if sample.id in walk.finished]
            for sample in owing:
                room -= self.start_catch_ups(sample, room)
        for ahead in self.abreast(armed, skips):
            # A walk behind the turn leaves it one slot, so its next cell never waits on another's.
            self.fill(ahead, armed, self.ceiling if ahead is walk else self.ceiling - 1)

    def fill(self, walk: Walk, armed: LookaheadWindow, ceiling: int) -> None:
        """Up to the press, on the rows its race's last decision ordered: its decided calls, then
        past them as far as the trigger lets the press."""
        i = next(i for i, w in enumerate(self.walks) if w is walk)
        decided = self.owed(i)
        if not (unsent := walk.unsent(armed.cells, decided, self.trigger)):
            return
        room = min(self.room(walk, armed, ceiling), max(self.affordable(), walk.rereads_ahead(unsent[0])))
        for idx in walk.sendable(armed.cells, decided, self.trigger):
            if room <= 0:
                break
            sample, cell = walk.launch(idx, armed)
            cell.add_done_callback(partial(self.came, (i, sample.id)))
            room -= 1
            if self.catch_ups is not None:
                room -= self.start_catch_ups(sample, min(room, self.affordable()))

    def came(self, call: tuple[int, int], cell: asyncio.Future[Any]) -> None:
        # A handed-back cell never returned: its row is sent again.
        if not held_out(cell):
            self.returned.append(call)

    async def freed(self) -> None:
        """Until another phase on this machine lands calls or leaves it, and room opens."""
        while self.client.room(self) <= 0:
            await self.client.freed.wait()

    async def wait(self, walk: Walk, armed: LookaheadWindow) -> None:
        calls = self.outstanding()
        full = self.client.room(self) <= 0
        polls: list[asyncio.Future[object]] = []
        if not calls and not full:
            # The door's own read: it raises the refusal `hold` would, naming the ceiling that binds, or answers the
            # sends of a run beside this one that fill the room, whose close rings this wait.
            book, cell, label, payer = self.book, self.cell, self.label, self.payer
            on = () if book is None or cell is None else book.reading(cell, label, what=NEXT_CELL, paid_by=payer)
            if not on:
                at = f"{len(walk.results)}/{walk.budget}"
                raise RuntimeError(f"scoring phase stalled: nothing out or to take at query {at}")
            assert book is not None and cell is not None, "a reading waits on sends of its book"
            pause = run_scope().pause
            closed = until_moved(book, cell, label, what=NEXT_CELL, paid_by=payer, waits_on=on, pause=pause)
            polls.append(asyncio.ensure_future(closed))
        watched = set[asyncio.Future[Any]](calls)
        rung_by = run_control().rung_by
        if rung_by and armed[:2] != effective_lookahead(MAX_SPEED, self.ceiling)[:2]:
            # A press is a command on its control's log, whose append rings this wait.
            pressed = partial(_armed, self.session, walk.ctx.kind)
            moved = Listening().until(lambda: pressed() != armed or None, *rung_by)
            polls.append(asyncio.ensure_future(moved))
        if full and self.others():
            polls.append(asyncio.ensure_future(self.freed()))
        watched.update(polls)
        try:
            await asyncio.wait(watched, return_when=asyncio.FIRST_COMPLETED)
        finally:
            for poll in polls:
                poll.cancel()
        self.collect()

    def collect(self) -> None:
        """Its landed calls leave the calls out, and any other phase held on the room reads it."""
        out = self.out()
        for walking in self.racing().values():
            walking.collect()
        self.draining.difference_update([call for call in self.draining if call.done()])
        if self.out() < out:
            self.client.freed.ring()
        self.ask_ready()

    def cancel_out(self) -> None:
        """Every call out: racing walks' cells, those decided walks left draining, catch-ups."""
        for call in self.outstanding():
            call.cancel()

    async def land(self) -> None:
        for walking in self.racing().values():
            walking.drop_claim_waits()
        if calls := self.outstanding():
            if self.gauge is not None:
                self.gauge.touch()
            await asyncio.wait(calls)
        self.collect()
        self.draining.clear()

    def prior_cells(self, key: ArmKey) -> set[str]:
        if key not in self.prior_scored:
            assert self.catch_ups is not None
            self.prior_scored[key] = {row.key for row in self.catch_ups.race.priors[key].scoreable}
        return self.prior_scored[key]

    def owed_catch_ups(self, sample: Sample) -> list[ArmKey]:
        """The race's priors owed *sample*: a prior holds a cell it SCORED, so an errored one is caught up again;
        one handed back unsent is owed until it is sent again."""
        if self.catch_ups is None:
            return []
        return [
            key
            for key in self.catch_ups.race.priors
            if sample.key not in self.prior_cells(key)
            and ((key, sample.id) not in self.catching or held_out(self.catching[(key, sample.id)][0]))
        ]

    def catching_on(self, sample: Sample) -> list[asyncio.Future[Any]]:
        return [call for (_, sid), (call, *_) in self.catching.items() if sid == sample.id and not held_out(call)]

    def caught_asks(self, sample: Sample) -> list[asyncio.Future[Any] | None]:
        """The asks of each catch-up started on *sample* whose map sends, ``None`` where not yet entered."""
        return [
            walk.asking.get(sid)
            for (_, sid), (call, *_, walk) in self.catching.items()
            if sid == sample.id and not held_out(call) and walk.sends
        ]

    def catching_out(self) -> list[asyncio.Future[Any]]:
        return [call for call, *_ in self.catching.values() if not call.done()]

    def start_catch_ups(self, sample: Sample, room: int) -> int:
        """Nothing is written or graded until the walk that took *sample* commits them."""
        catch = self.catch_ups
        assert catch is not None
        owed = self.owed_catch_ups(sample)[: max(room, 0)]
        for key in owed:
            if (handed := self.catching.get((key, sample.id))) is not None:
                # Sent again on its own walk, which filed its start once.
                _, commit, discard, send, walk = handed
                self.catching[(key, sample.id)] = (send(), commit, discard, send, walk)
            else:
                self.catching[(key, sample.id)] = _catch_up(self.session, catch, sample, key, self.figures.priors[key])
        return len(owed)

    def commit_catch_ups(self, sample: Sample) -> None:
        """In prior order, when a serial round would have measured them, so what reaches disk is
        the serial round's: each a scored cell of its prior's own pass."""
        catch = self.catch_ups
        assert catch is not None
        fitness = self.session.evaluator_setup.evaluator.part("fitness")
        for key in list(catch.race.priors):
            if (started := self.catching.pop((key, sample.id), None)) is not None:
                cells = started[1]()
                catch.race.catch_up(key, cells)
                self.prior_cells(key).update(c.key for c in cells if c.scored(fitness))

    def bank(self) -> None:
        for i, walk in self.racing().items():
            try:
                sure = walk.bank(self.trigger.sure(len(walk.results), self.owed(i)))
                self.bank_catch_ups([*sure, walk.settling] if walk.settling else sure)
            except KeyboardInterrupt, asyncio.CancelledError, SendRefusedError:
                raise
            except Exception as fault:  # noqa: BLE001 -- the stop that ended the walk stands
                said = "a stopped walk's returned cells were not banked"
                append_record(RoundWarningRecord.handled("cells_unbanked", fault, said=said, round=bound_round()))

    def bank_catch_ups(self, samples: Sequence[Sample]) -> None:
        """Written UNGRADED and never admitted: cells a stopped round's walks were sure to take, so
        the resume replays them unpaid."""
        wanted = {s.id for s in samples}
        for (key, sid), (call, commit, *_, walk) in list(self.catching.items()):
            landed = call.done() and not call.cancelled() and call.exception() is None
            # Never written ungraded: a catch-up whose asks are out stays, paid, for the resume.
            landed = landed and (not walk.sends or walk.asked(sid))
            if sid in wanted and landed:
                del self.catching[(key, sid)]
                commit()

    def keep_cut(self) -> None:
        for i in range(len(self.walks)):
            if i not in self.decided:
                self.kept.add(i)
                self.close_unread(i, WalkEnd.BUDGET, cancel=True)

    def discard(self) -> None:
        # Out only where `land` never ran or did not finish (a closed coroutine, any raise from `land`, a second
        # cancel among them) or `bank` raised: nothing is left running un-cancelled.
        self.cancel_out()
        for walk in self.racing().values():
            walk.end(None, cancel=True)
        # Paid and never written: a serial round would never have made these.
        for _call, _commit, discard, _send, _walk in self.catching.values():
            discard()
        self.catching.clear()
        # Every exit's; a kept cut's cells were banked for the resume, so they stay its own.
        file_untaken_bought(w for i, w in enumerate(self.walks) if i in self.decided - self.kept)
        if self.gauge is not None:
            self.gauge.close()

    def reading(self) -> Flight:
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
            samples = {s.id: s for walk in racing.values() for s in walk.order}
            launched = {s.id for walk in racing.values() for s in walk.sent()}
            owed = {sid: len(self.owed_catch_ups(s)) for sid, s in samples.items()}
            out_now += catching
            allowed += catching + sum(k for sid, k in owed.items() if sid in launched)
            most += catching + sum(owed.values())
        waiting = None
        if 0 <= self.turn < len(self.walks) and (holder := self.walks[self.turn]) is not None:
            rows, head = holder.order, len(holder.results)
            # Its head row is waited on while its cell or its asks are out.
            out = {*holder.running, *(sid for sid, a in holder.asking.items() if not a.done())}
            reading = rows[head] if head < len(rows) and rows[head].id in out else None
            held = holder.settling or reading
            # A walk writing no sample record holds no cell a reader can name.
            if held is not None and (recorded := holder.ctx.recorded) is not None:
                since = holder.launched_at[held.id]
                waiting = FlightWaiting(individual_id=recorded.arm.key, position=held.id, since=since)
        # The machine's calls out, every run's on it: what its ceiling bounds.
        others = self.others()
        return Flight(
            out_now + others,
            allowed + others,
            most,
            waiting,
            affordable=None if (room := self.affordable()) == sys.maxsize else max(0, room),
            cell_usd=None if self.book is None or self.cell is None else self.cell.usd,
        )
