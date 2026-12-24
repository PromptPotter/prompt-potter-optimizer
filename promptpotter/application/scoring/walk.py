"""One walk: one point's rows of a pass, each cell sent, returned, filed once and taken in order."""

import asyncio
import contextvars
import time
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from itertools import takewhile
from typing import Any, NamedTuple

from promptpotter.application.datasets.loaders import archive_entry
from promptpotter.application.run_phase_control import Flight, run_control
from promptpotter.application.run_stop import is_budget_stop
from promptpotter.application.scoring.race_protocol import Trigger, WalkView
from promptpotter.application.scoring.replies import FailedAsk, ask
from promptpotter.application.scoring.sample_measurement import NodeFigures, emit_replayed_step_tokens, measure_sample
from promptpotter.application.session import Session
from promptpotter.domain.archive_row import ArchiveEntry, FiledAnswer
from promptpotter.domain.arms import degradation_reading
from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.evaluator import Evaluator, GraderAsk
from promptpotter.domain.fitness_fold import ArmFold
from promptpotter.domain.measurement_provenance import grade_answer
from promptpotter.domain.paired_reading import MeasuredPass, PassArm
from promptpotter.domain.pass_kinds import PASSES
from promptpotter.domain.phases import ERROR_CATEGORY_INFO, WalkEnd
from promptpotter.domain.records.passes import (
    Draw,
    FoldBasisRecord,
    SampleScoredRecord,
    SampleStartedRecord,
    UntakenBoughtRecord,
    cell_call_id,
)
from promptpotter.domain.scoring import CellSheet, GradedCell, MeasuredCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.stop import StopLoop
from promptpotter.domain.validators import BrokenSignal, StopRule, StopSignal
from promptpotter.infrastructure.heartbeat import CellBeat, heartbeat
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import HeldOut, bound_book
from promptpotter.infrastructure.llm.telemetry import bound_round, claim_campaign_price, current_round
from promptpotter.infrastructure.run_scope import scope_context
from promptpotter.infrastructure.store.command_log import LookaheadWindow
from promptpotter.infrastructure.store.io import KeyHold, handed_unless
from promptpotter.infrastructure.store.measurement_archive import ReplayFeed
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ErrorCategory
from promptpotter.shared.measurement_context import MeasurementRole

MAX_CONSECUTIVE_ERRORS: int = 3

SCORING_ERROR_ABORT = "scoring_error_abort"

_ABORTS_AT_ONCE: dict[ErrorCategory, WalkEnd] = {
    ErrorCategory.CLIENT: WalkEnd.CLIENT_ERROR,
    ErrorCategory.PARAMETER_REFUSED: WalkEnd.PARAMETER_REFUSED,
    ErrorCategory.PIPELINE: WalkEnd.PIPELINE_ERROR,
}
# The ends on errors the arm is charged for: each breaks it.
_BREAKS = frozenset({*_ABORTS_AT_ONCE.values(), WalkEnd.CONSECUTIVE_ERRORS})


@dataclass
class WalkOutcome:
    """A decided walk: ``ended_on`` is ``None`` once it took every cell."""

    ended_on: WalkEnd | None = None
    stop_signal: StopSignal | None = None


@dataclass
class WalkState:
    search_point: JobSearchPoint
    session: Session
    kind: MeasurementRole
    # ``None`` where nothing is archived or the walk re-measures on purpose.
    feed: ReplayFeed | None
    # ``None``: the walk writes no sample record — it is no pass a live surface draws.
    recorded: MeasuredPass | None
    # The arm's walk its lines name and how it drew them; ``None`` on a pass no arm walks.
    walk: int | None
    draw: Draw | None
    # Where its cells are filed (`filed_entry`).
    entry: ArchiveEntry
    # The cycle's fold, taken once a pass and fed as the run appends: a skip mid-pass moves it.
    line: CycleState
    # The archive's answers by sample key, first read when a row is first sent or taken, never at
    # open: a row the walk never reaches costs no read.
    filed: dict[str, FiledAnswer] | None = None
    # By sample id, whether its replay is priced nothing (`rereads`), as first asked.
    free: dict[int, bool] = field(default_factory=dict)

    def advance(self) -> dict[str, FiledAnswer]:
        """The archive's answers, what landed since the walk last read it folded in."""
        filed = self.filed = {} if self.filed is None else self.filed
        if self.feed is not None:
            filed.update(self.feed.advance())
        return filed

    def replay(self, sample: Sample) -> MeasuredCell | None:
        """Its archived answer, a deprecated one included: a pair is measured once. Rejoined, once, with what a
        compaction moved where a part reads it (`Evaluator.reads_cold`)."""
        filed = self.advance() if self.filed is None else self.filed
        if (held := filed.get(sample.key)) is None:
            return None
        if self.evaluator.reads_cold:
            held = filed[sample.key] = self.session.store.archive.whole(held)
        return held.cell

    def rereads(self, sample: Sample) -> bool:
        """A replay the bound meter prices nothing for: it waits on no ceiling, takes no spend stop."""
        if (free := self.free.get(sample.id)) is None:
            book, feed = bound_book(), self.feed
            free = self.free[sample.id] = (
                feed is not None
                and self.replay(sample) is not None
                and (book is None or book.replays_free(feed.cell_key(sample.key)))
            )
        return free

    @property
    def evaluator(self) -> Evaluator:
        return self.session.evaluator_setup.evaluator

    def file(self, cell: MeasuredCell) -> MeasuredCell:
        """Files a cell once, at whichever of its claim or take meets it first."""
        if cell.answer is not None:
            return cell
        session = self.session
        provenance = grade_answer(
            self.kind,
            cell,
            session.bound_resolution.chain,
            # Measured at the line's live round, at or past the act it holds: a fork's cut drops a
            # later one, and a rewind in place keeps the cycle's own.
            human_intervened=self.line.intervened_at is not None,
        )
        (answer,) = session.store.archive.file_answers(
            self.entry,
            [(cell, provenance)],
            role=self.kind,
            created_at=utcnow_iso(),
            output_keys={n.name: tuple(n.output_keys) for n in session.bound_resolution.chain.running_nodes},
        )
        return replace(cell, answer=answer)

    def call_id(self, position: int) -> str | None:
        """What the sends of the cell at *position* bill, as its lines name it; ``None`` where the walk files none."""
        if (recorded := self.recorded) is None:
            return None
        return cell_call_id(bound_round(), recorded.arm.key, recorded.role, self.walk, position)

    def sample_scored(self, cell: GradedCell, sample: Sample, idx: int, total: int) -> None:
        if (recorded := self.recorded) is None:
            return
        scored = SampleScoredRecord(
            round=bound_round(),
            individual_id=recorded.arm.key,
            role=recorded.role,
            walk=self.walk,
            draw=self.draw,
            sample_idx=idx,
            sample_total=total,
            position=sample.id,
            result=cell,
        )
        # Its basis first, where this ledger's last differs: every reader folds the row under it.
        basis = self.session.evaluator_setup.basis
        filing = () if self.line.filed_basis == basis else (FoldBasisRecord(basis=basis),)
        append_record(*filing, scored)

    def claim_price(self, sample: Sample) -> None:
        """A measured cell claims its campaign's reading of it: a later replay of it in its campaign meters nothing."""
        if self.feed is not None:
            claim_campaign_price(self.feed.cell_key(sample.key))


@dataclass
class Acquired:
    """Carries no side effect but a claimed cell's archive row, filed before its claim releases so a
    waiter replays it: every other append, persist and ledger write belongs to :meth:`Walk.take`.
    A claimed cell a cut discards stays filed, already paid. Ungraded: a row is graded once, at its take."""

    sample: Sample
    cell: MeasuredCell
    fresh: bool


def _returned_row(cell: asyncio.Task[Acquired]) -> MeasuredCell | None:
    if not cell.done() or cell.cancelled() or cell.exception() is not None:
        return None
    return cell.result().cell


# A row's asks out (J15): what each provider failed with, by request, once they are back.
type Asking = asyncio.Task[Mapping[str, FailedAsk]]


def _words(failed: Mapping[str, FailedAsk] | None) -> dict[str, str]:
    return {key: lost.words for key, lost in (failed or {}).items()}


def held_out(call: asyncio.Future[Any]) -> bool:
    """A cell the spend book's door handed back unsent (`HeldOut`): it holds nothing, and its
    phase sends its row again in its own order."""
    return call.done() and not call.cancelled() and isinstance(call.exception(), HeldOut)


def _read_end(call: asyncio.Future[Any]) -> None:
    # Every task a walk starts is read as it ends, so one no turn takes is not reported as unhandled.
    if not call.cancelled():
        call.exception()


async def _claim_cell(sample: Sample, feed: ReplayFeed, ctx: WalkState) -> tuple[MeasuredCell | None, KeyHold | None]:
    """Its claim, handed over as its holder lets go or dies (`ReplayFeed.claim_once_free`) unless a command on its
    control's log pauses it first; then the row its holder filed, the claim released, or none and the claim held."""
    if (claim := feed.claim(sample.key)) is None:
        control, waiting = run_control(), "another run is measuring this cell"
        async with heartbeat(CellBeat(sample.id), round_num=current_round(), detail_fn=lambda: waiting):
            claim = await handed_unless(feed.claim_once_free(sample.key), control.pause_requested, *control.rung_by)
        if claim is None:
            raise asyncio.CancelledError("claim wait aborted by a pause")
    try:
        ctx.advance()
        if (row := ctx.replay(sample)) is None:
            return None, claim
    except BaseException:
        claim.release()
        raise
    claim.release()
    return row, None


async def _acquire(sample: Sample, ctx: WalkState, claiming: set[int]) -> Acquired:
    cached = ctx.replay(sample)
    claim: KeyHold | None = None
    if cached is None and (feed := ctx.feed) is not None:
        claiming.add(sample.id)
        try:
            cached, claim = await _claim_cell(sample, feed, ctx)
        finally:
            claiming.discard(sample.id)
    if cached is not None:
        return Acquired(sample=sample, cell=cached.replayed(), fresh=False)

    try:
        result = await measure_sample(sample, ctx.session, ctx.search_point.pipeline_params)
        if claim is not None:
            # The holder files the answer under its claim: the waiter it released replays it.
            result = ctx.file(result)
    finally:
        if claim is not None:
            claim.release()
    return Acquired(sample=sample, cell=result, fresh=True)


LaunchEvent = tuple["Sample", LookaheadWindow]


@dataclass
class Walk:
    """A cell frees its slot when it RETURNS, not when taken; no walk reads another's state across an await."""

    # Every row the walk may take, in the order it takes them: those taken, then its untaken in the
    # order its race last chose. Its replay state covers them all.
    order: list[Sample]
    ctx: WalkState
    checks: Sequence[StopRule]
    # Copied once per cell: a cell's throttle give-back and envelope deadline bind to its task.
    context: contextvars.Context
    # Rows an operator's skip let this walk take, replayed on resumption.
    skip_at: int | None = None
    results: list[GradedCell] = field(default_factory=list)
    # Each cell out, then back, by its row's sample id: a decision that moves a row moves no cell.
    running: dict[int, asyncio.Task[Acquired]] = field(default_factory=dict)
    # Sample ids of running cells still on another process's claim: every stop cancels them.
    claiming: set[int] = field(default_factory=set)
    finished: dict[int, asyncio.Task[Acquired]] = field(default_factory=dict)
    # By sample id, each back row's asks, entered in the turns' read order (`turns.py::_ScoringPhase.ask_ready`).
    asking: dict[int, Asking] = field(default_factory=dict)
    launched_at: dict[int, float] = field(default_factory=dict)
    # Launch events of a walk measuring ahead of its turn; ``None`` once released.
    held: list[LaunchEvent] | None = field(default_factory=list)
    settling: Sample | None = None
    outcome: WalkOutcome | None = None
    # Its cells out or back when it ended: what of them was bought, none of its turns took.
    dropped: list[asyncio.Task[Acquired]] = field(default_factory=list)

    @property
    def budget(self) -> int:
        """How many rows it takes: every one, since a race reorders its rows and drops none (`rank`)."""
        return len(self.order)

    @property
    def sheet(self) -> CellSheet:
        """The rows it took, graded as it took them: a halted walk's are those before its halt."""
        return self.ctx.evaluator.graded(self.results)

    @property
    def scores(self) -> ArmFold:
        return self.ctx.session.evaluator_setup.basis.fold(self.results)

    @property
    def stopped(self) -> WalkEnd | None:
        """``None`` once it took every cell, whatever decided it there, and on a walk left undecided."""
        outcome = self.outcome
        return None if outcome is None or len(self.results) == self.budget else outcome.ended_on

    @property
    def failed_on(self) -> str | None:
        """The error it stopped on, charged or not: its last row's, or the words its grader's ask failed with."""
        if self.stopped not in {*_BREAKS, WalkEnd.UNMEASURED}:
            return None
        return (last := self.results[-1]).facts.error or last.ask_failed(self._fitness)

    @property
    def _fitness(self) -> str:
        return self.ctx.evaluator.part("fitness")

    @property
    def signal(self) -> StopSignal | None:
        """An end in ``_BREAKS`` is a CANDIDATE-scoped signal, never the round's."""
        outcome = self.outcome
        if outcome is None:
            return None
        if outcome.stop_signal is not None or outcome.ended_on not in _BREAKS:
            return outcome.stop_signal
        # An abort pads no synthetic tail, so the row that aborted the walk is the last error.
        real_errors = [cell.facts for cell in self.results if cell.facts.charged]
        return BrokenSignal(
            check_name=SCORING_ERROR_ABORT,
            outcome="broken",
            check_result=degradation_reading(
                source=SCORING_ERROR_ABORT,
                degraded_count=len(real_errors),
                total_scored=len(self.results),
                warning_types=Counter(str(facts.error_category) for facts in real_errors),
                dominant_warning=str(real_errors[-1].error),
            ),
        )

    def view(self, out: int) -> WalkView:
        """As its race decides on it, its first *out* untaken rows sent and not yet read."""
        return WalkView(self.results, self.order[len(self.results) :], out, self.budget)

    def rank(self, rows: Sequence[Sample]) -> None:
        """Its untaken rows in the order its race chose: the choice drops no row, and a cell out or
        back stays with its row, so a press re-buys and replays none."""
        head = len(self.results)
        # By slot, never by key: two rows of one content share a key.
        assert sorted(s.id for s in rows) == sorted(s.id for s in self.order[head:]), (
            "a race chose rows outside the walk's untaken pool"
        )
        # A copy: walks share the list they were opened on.
        self.order = [*self.order[:head], *rows]

    def unsent(self, cells: int, decided: int, trigger: Trigger) -> list[int]:
        """The rows it may still send, in the order it takes them: none taken, out or back, those
        *decided* past its taken ones, then as many past them as *trigger* lets a press of *cells*."""
        end = self.budget if self.skip_at is None else self.skip_at
        head, close = len(self.results), len(self.results) + decided
        out = {*self.running, *self.finished}
        rows = [i for i in range(head, end) if self.order[i].id not in out]
        past = sum(self.order[i].id in out for i in range(close, len(self.order)))
        return [i for i in rows if i < close] + [i for i in rows if i >= close][: trigger.ahead(cells, past)]

    def sent(self) -> list[Sample]:
        """The rows it took, then each one a cell is out or back on, in the order it takes them."""
        head, out = len(self.results), {*self.running, *self.finished}
        return [*self.order[:head], *(s for s in self.order[head:] if s.id in out)]

    def launch(self, idx: int, armed: LookaheadWindow) -> tuple[Sample, asyncio.Task[Acquired]]:
        sample = self.order[idx]
        # A row starts once: a handed-back cell sent again files nothing and keeps its first launch's time.
        if sample.id not in self.launched_at:
            # `armed` is the window the round RUNS at, never the in-flight count, empty at each candidate's start.
            event: LaunchEvent = (sample, armed)
            if self.held is not None:
                self.held.append(event)
            else:
                self._started(event)
            self.launched_at[sample.id] = time.time()
        cell = asyncio.create_task(
            _acquire(sample, self.ctx, self.claiming), name=f"scoring:{sample.id}", context=self._for_cell(sample.id)
        )
        cell.add_done_callback(_read_end)
        self.running[sample.id] = cell
        return sample, cell

    def _for_cell(self, sid: int) -> contextvars.Context:
        """A copy of the walk's context, its sends billed to cell *sid*."""
        return self.context.run(scope_context, call_id=self.ctx.call_id(sid))

    def release(self) -> None:
        held, self.held = self.held or [], None
        for event in held:
            self._started(event)

    def _started(self, event: LaunchEvent) -> None:
        if (recorded := self.ctx.recorded) is not None:
            sample, armed = event
            append_record(
                SampleStartedRecord(
                    round=bound_round(),
                    individual_id=recorded.arm.key,
                    role=recorded.role,
                    walk=self.ctx.walk,
                    draw=self.ctx.draw,
                    sample_total=self.budget,
                    position=sample.id,
                    query_preview=sample.query,
                    sample_lookahead=armed.cells,
                    sample_abreast=armed.abreast,
                    lookahead_expires=armed.expires,
                )
            )

    def collect(self) -> None:
        """A landed cell is back; a handed-back one leaves its row unsent."""
        for sid in [sid for sid, cell in self.running.items() if cell.done()]:
            if not held_out(cell := self.running.pop(sid)):
                self.finished[sid] = cell

    @property
    def sends(self) -> bool:
        """Whether a part of its map sends: only then is a row asked about before it is taken."""
        return bool(self.ctx.evaluator.sending)

    def head(self) -> asyncio.Task[Acquired] | None:
        """Its next row's cell once back and, where a part sends, its asks done."""
        if self.settling is not None or len(self.results) >= len(self.order):
            return None
        sid = self.order[len(self.results)].id
        if (cell := self.finished.get(sid)) is None or (self.sends and not self.asked(sid)):
            return None
        return cell

    def head_cut(self) -> bool:
        """Whether its next row's asks were cancelled: a row with a cancelled ask is cut, never taken."""
        asking = self.asking.get(self.order[len(self.results)].id)
        return asking is not None and asking.cancelled()

    def asked(self, sid: int) -> bool:
        return (asking := self.asking.get(sid)) is not None and asking.done()

    def ask(self, sid: int, entry: asyncio.Lock) -> Asking | None:
        """Row *sid*'s asks entered, its cell back, in its walk's own context: none where nothing of it sends."""
        row = _returned_row(self.finished[sid])

        def owed(failed: Mapping[str, FailedAsk] | None) -> Sequence[GraderAsk]:
            # A walk ended since it first asked reads no reply of the row: it asks nothing more.
            ended = failed is not None and sid not in self.asking
            return () if row is None or ended else self.ctx.evaluator.asks(row, _words(failed))

        asking = self.asking[sid] = asyncio.create_task(
            ask(owed, entry), name=f"asking:{sid}", context=self._for_cell(sid)
        )
        asking.add_done_callback(_read_end)
        return asking

    def asks_out(self) -> list[Asking]:
        return [asking for asking in self.asking.values() if not asking.done()]

    def take(self, cell: asyncio.Task[Acquired], figures: NodeFigures | None) -> WalkOutcome | None:
        """The only writer of the rows; raises the cell's own error in its turn, never in its race. *figures*: its
        point's per-node figures, which an unread replay is metered at."""
        acq = cell.result()
        idx = len(self.results)
        del self.finished[acq.sample.id]
        asking = self.asking.pop(acq.sample.id, None)
        ctx, n = self.ctx, self.budget
        if acq.fresh:
            ctx.claim_price(acq.sample)
        else:
            assert ctx.feed is not None, "a replay is fed"
            replayed = (acq.cell.pipeline, figures, ctx.feed.cell_key(acq.sample.key))
            self._for_cell(acq.sample.id).run(emit_replayed_step_tokens, *replayed)

        # Before the snapshot below, which names the cell by its answer's address.
        facts = ctx.file(acq.cell)
        # A refused ask raises here, in its row's turn, its answer filed and ungraded; a failed one is unscored.
        failed = {} if asking is None else asking.result()
        taken = ctx.evaluator.grade(facts, _words(failed))
        # Asked of every row, replays included: a replay carries the stop its measurement named, and a row whose
        # fitness awaits a failed ask the one that ask names.
        lost = failed.get(taken.grade.awaits.get(self._fitness, ""))
        category, detail = (facts.error_category, facts.error or "") if lost is None else (lost.category, lost.words)
        stop = ERROR_CATEGORY_INFO[category].refuses if category is not None else None
        if stop is not None and is_budget_stop(stop):
            # A refusal is never a row: the ceiling refused the cell, it measured nothing.
            raise StopLoop(stop, unmeasured=n - idx, detail=detail)
        self.results.append(taken)
        # Filed as it is taken, the cell a stop ends the walk on included: a close holds no unlined cell.
        ctx.sample_scored(taken, acq.sample, idx, n)
        if stop is not None:
            raise StopLoop(stop, unmeasured=n - idx, detail=detail)

        # Bought or replayed alike: a replayed charged error ends the walk where its purchase did.
        if (reason := self._abort_reason(facts.error_category)) is not None:
            # The untouched tail is counted, never written as rows, which would keep the denominator full.
            return WalkOutcome(ended_on=reason)
        return None

    def _abort_reason(self, category: ErrorCategory | None) -> WalkEnd | None:
        """What the rows in a row its last row, errored of *category* or none, ends make of the walk: charged errors
        break the arm, holes end the walk alone, each kind counted apart. A grader's failed ask is charged to none."""
        if category is not None and (at_once := _ABORTS_AT_ONCE.get(category)) is not None:
            return at_once
        run = list(takewhile(lambda c: c.facts.errored or c.hole(self._fitness), reversed(self.results)))
        if sum(cell.facts.charged for cell in run) >= MAX_CONSECUTIVE_ERRORS:
            return WalkEnd.CONSECUTIVE_ERRORS
        return WalkEnd.UNMEASURED if sum(c.hole(self._fitness) for c in run) >= MAX_CONSECUTIVE_ERRORS else None

    def judge(self) -> WalkOutcome | None:
        """Cached rows are judged too, or a candidate its priors already dominate runs one extra real query."""
        for check in self.checks:
            if (signal := check.check(self.results)) is not None:
                return WalkOutcome(ended_on=WalkEnd.STOP_RULE, stop_signal=signal)
        return None

    def horizon(self, last: int) -> int | None:
        """The fewest rows at which a stop rule may cut, read off the rows up to index *last*."""
        head = len(self.results)
        if last < head:
            return None
        upcoming = [
            (sample, _returned_row(cell) if (cell := self.finished.get(sample.id)) else None)
            for sample in self.order[head : last + 1]
        ]
        stops = [check.earliest_stop(self.results, upcoming) for check in self.checks]
        return min((m for m in stops if m is not None), default=None)

    def rereads_ahead(self, start: int) -> int:
        end = start
        while end < self.budget and self.ctx.rereads(self.order[end]):
            end += 1
        return end - start

    def sendable(self, cells: int, decided: int, trigger: Trigger) -> list[int]:
        """The rows it may send now at a press of *cells*, past its cells ahead of its head (out, or back and not yet
        taken: a cut discards both): unsent, and index ``i`` only while no rule can cut before ``i`` rows, so a cut
        wastes the press at most. ``fill`` sends from it and ``flight`` serves it: one bound for both."""
        room = max(cells - len(self.running) - len(self.finished), 0)
        if not (sending := self.unsent(cells, decided, trigger)[:room]):
            return []
        horizon = self.horizon(sending[-1] - 2)
        return [i for i in sending if horizon is None or i <= horizon]

    def flight(self, cells: int, decided: int, trigger: Trigger) -> Flight:
        out, settled = len(self.running), len(self.results) + len(self.finished)
        sendable = self.sendable(cells, decided, trigger)
        return Flight(out, out + len(sendable), self.budget - settled)

    def bank(self, sure: int) -> list[Sample]:
        """Only cells this walk was SURE to take: below its horizon, the *sure* rows its race's
        decisions leave it and the first error."""
        self.collect()
        head = len(self.results)
        sure = min(m for m in (self.budget, self.horizon(self.budget - 1), sure) if m is not None)
        paid: list[Sample] = []
        samples: list[Sample] = []
        for sample in self.order[head:sure]:
            if (cell := self.finished.get(sample.id)) is None:
                continue
            if cell.cancelled() or cell.exception() is not None:
                continue
            acq = cell.result()
            if acq.cell.errored:
                break
            if acq.fresh:
                paid.append(acq.sample)
            samples.append(acq.sample)
        for sample in paid:
            self.ctx.claim_price(sample)
        return samples

    def end(self, outcome: WalkOutcome | None, *, cancel: bool) -> list[asyncio.Future[Any]]:
        """A cell in flight or returned-not-taken is DISCARDED: written, the rows depend on in-flight depth.
        A walk ended ahead of its turn files the launch lines it holds: its sends are this launch's."""
        self.release()
        self.outcome = outcome
        self.drop_claim_waits()
        if cancel:
            for call in self.running.values():
                call.cancel()
        # Its asks out drain, so each paid reply is kept; a cancel of its phase cancels them.
        draining: list[asyncio.Future[Any]] = [*self.running.values(), *self.asks_out()]
        self.dropped += [*self.finished.values(), *self.running.values()]
        self.running, self.finished, self.asking = {}, {}, {}
        return draining

    def untaken_bought(self) -> list[str]:
        """The answers its dropped cells filed fresh, consumed: a replay or a cancel bought none."""
        dropped, self.dropped = self.dropped, []
        return [
            answer
            for cell in dropped
            if (row := _returned_row(cell)) is not None and cell.result().fresh and (answer := row.answer) is not None
        ]

    def drop_claim_waits(self) -> None:
        for sid, cell in self.running.items():
            if sid in self.claiming:
                cell.cancel()


def file_untaken_bought(walks: Iterable[Walk | None]) -> None:
    """What *walks* bought and none took, the campaign's to name."""
    if bought := sorted(a for walk in walks if walk is not None for a in walk.untaken_bought()):
        append_record(UntakenBoughtRecord(round=bound_round(), answers=bought))


def filed_entry(search_point: JobSearchPoint, session: Session) -> ArchiveEntry:
    """The entry *search_point*'s cells are filed under in *session*: its dataset, schema and cell identity."""
    return archive_entry(
        search_point,
        dataset_hash=session.bank.dataset_hash,
        pipeline_schema=session.bound_resolution.chain,
        cell_identity=session.cell_identity,
    )


class WalkOpening(NamedTuple):
    """One walk of a pass: *rows* of *search_point*, every one taken. An arm's
    names its *walk*, the ordinal its opener read off the fold (`StandingRounds.walk`), and how it
    draws; a catch-up files under its prior's walk, never a new one. *role* is why its cells ran where one pass
    walks arms of several; ``None``: its pass's kind."""

    search_point: JobSearchPoint
    rows: list[Sample]
    measured: PassArm | None
    skip_at: int | None = None
    walk: int | None = None
    draw: Draw = "own"
    role: MeasurementRole | None = None


def open_walk(opening: WalkOpening, session: Session, *, kind: MeasurementRole) -> Walk:
    """Writes nothing: an answer is filed as its cell is taken, so a walk never taken leaves no trace.
    Its rows are taken in the order its race chooses."""
    search_point, dataset, measured, skip_at, walk, draw, _ = opening
    store = session.store
    entry = filed_entry(search_point, session)
    row = PASSES[kind]
    node_configs = [] if row.fresh else entry.node_configs
    # No node configs, no cell identity: every such searchpoint would share one claim per sample.
    feed = ReplayFeed(store.archive, node_configs) if node_configs else None
    measuring = None if measured is None else MeasuredPass(arm=measured, role=kind)
    ctx = WalkState(
        search_point=search_point,
        session=session,
        kind=kind,
        feed=feed,
        recorded=measuring,
        walk=walk,
        draw=None if walk is None else draw,
        entry=entry,
        line=LedgerIndex.of(store.campaigns.ledger(session.hop)).live(CycleState),
    )
    return Walk(
        order=dataset,
        ctx=ctx,
        checks=[*session.evaluator_setup.degradation_checks] if row.checks else [],
        context=scope_context(measured=measuring),
        skip_at=skip_at,
    )
