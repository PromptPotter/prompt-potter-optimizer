"""Only the cycle holding the campaign's LINE banks or grades; one beside it does neither."""

from collections.abc import Collection, Iterator, Mapping, Sequence
from contextlib import contextmanager
from functools import partial
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from promptpotter.application.intelligence.earned_blocks import CampaignSurvey
from promptpotter.application.jobs.launcher.admission import campaign_refusal
from promptpotter.application.pipeline_resolve import drawn_partition, resolved
from promptpotter.application.run_stop import run_end
from promptpotter.application.scoring.closed_rounds import closed_rounds, walked_rows
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, grade_measurands, mean_lift
from promptpotter.application.scoring.replies import ask_amount
from promptpotter.application.scoring.sample_measurement import node_figures, recorded_amount, sized
from promptpotter.application.scoring.search_point_scorer import DrivenPass, drive_pass, pass_bracket
from promptpotter.application.scoring.walk import WalkOpening
from promptpotter.domain.arms import BankedSearchPointError, Concluded, candidate_label
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import (
    BENCH_HEADLINE,
    BenchCurve,
    BenchReading,
    BenchScore,
    BenchSubject,
    BenchTrigger,
    LiftCost,
    LiveCycleRun,
    OwnLevel,
    PassAdmission,
    PassRefusal,
    PassStop,
    bench_split,
    verify_admission,
)
from promptpotter.domain.campaign import Campaign, CampaignCycle, worked_seconds
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.cycle_index import supersede_walk
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import BENCH_PASSES, LAUNCH_CLOCKS, TIMELINES, CycleState, wall_clock_of
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import cell_channels_of, role_level
from promptpotter.domain.fork import ForkTrigger
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    CellSetName,
    Estimate,
    PairedReading,
    PassArm,
    ReadingState,
    ReadingStateKind,
    ReadPair,
    UnreadPair,
)
from promptpotter.domain.pass_kinds import PASSES, individual_cells
from promptpotter.domain.phase_acts import PassOpened
from promptpotter.domain.phases import STOP_REASON_INFO, StopOutcome, StopReason, stop_reason_outcome
from promptpotter.domain.records.lineage import LaunchClockRecord
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.passes import BenchScoredRecord, OriginBenchPairedRecord, PassGradedRecord
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.records.run_phase import PhaseRecord
from promptpotter.domain.records.run_wiring import BenchOpenFold
from promptpotter.domain.round import Round
from promptpotter.domain.round_ending import Reelection
from promptpotter.domain.run_handles import LaunchClock
from promptpotter.domain.run_standing import LineOutlay, declared_selection
from promptpotter.domain.scoring import CellSheet, WalkedCell
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.spend import NOTHING_METERED, MeterAmount
from promptpotter.domain.verification import (
    BenchPass,
    BenchPasses,
    NoiseBand,
    VerificationPass,
    VerifyReading,
    VerifyStrategy,
)
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.run_scope import held, run_scope
from promptpotter.infrastructure.store.archive_queries import bench_reads
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle
    from promptpotter.application.session import Session


class OnePass(NamedTuple):
    session: Session
    enter: PassOpened
    opening: WalkOpening

    async def drive(self) -> DrivenPass[ArmKey]:
        openings = {self.enter.arm.key: self.opening}
        return await drive_pass(openings, self.session, kind=self.enter.verification)


@contextmanager
def one_pass(
    session: Session,
    kind: MeasurementRole,
    arm: ArmName,
    measured: PassArm,
    point: JobSearchPoint,
    rows: Sequence[Sample],
    *,
    subject: BenchSubject | None = None,
    strategy: VerifyStrategy | None = None,
    times: int = 1,
) -> Iterator[OnePass]:
    """THE procedure of a one-point pass: opened in its bracket on the cycle's ledger, driven
    *times* over *rows* inside it, filed by its kind (`file_graded`) before the bracket exits.
    *measured* is the arm *arm* names, as its author wrote it."""
    assert measured.key == arm.key, (measured.key, arm.key)
    enter = PassOpened(
        verification=kind,
        subject=subject,
        arm=arm,
        sp_hash=session.bound_resolution.chain.sp_hash(point.pipeline_params),
        rows=times * len(rows),
        strategy=strategy,
    )
    # No `round=` on the bracket: it would move the dashboard's round back to the one being graded.
    with pass_bracket(PhaseRecord(phase=PASSES[kind].bracket, step="enter", act=enter)):
        yield OnePass(session, enter, WalkOpening(point, list(rows), measured))


class _GradedPass(NamedTuple):
    """A bench pass under a named evaluator: its `reading` stands exactly where `state` is `read`."""

    bench_pass: BenchPass
    sheet: CellSheet
    state: ReadingState
    reading: BenchReading | None


class BenchLine(NamedTuple):
    hop: CycleHop
    inner: bool
    # The campaign's own refusal (`admission.py::campaign_refusal`): its pass is refused with it.
    refused: PassRefusal | None
    # The cycle holding the campaign's line, ``None`` where that is `hop`.
    held_by: str | None
    trigger: BenchTrigger
    # Its bench rows and instrument: the pair refuses two passes whose instruments differ.
    drawn: PartitionRecord
    run: LiveCycleRun
    # Whether the read's reader may file `held-out` (`command_kinds.py::filable`).
    files: bool


def _read_pass(
    stores: Stores,
    bench_pass: BenchPass,
    evaluator: Evaluator,
    *,
    reelection: Reelection | None,
    tolerance: int,
    refused: Collection[str],
) -> _GradedPass:
    """A pass refused, stopped short, or past *tolerance* unscored rows, reads NOTHING, never a
    level over fewer rows. *reelection* is its arm's round's (`Election.reelection`)."""
    sheet = walked_rows(stores, individual_cells([bench_pass.walk()], RoleScope.BENCH), evaluator).standing()
    scored = len(sheet.scoreable)
    if bench_pass.arm.key in refused:
        return _GradedPass(bench_pass, sheet, ReadingState.MEMBER_UNSCOREABLE, None)
    if bench_pass.stop is not None:
        return _GradedPass(bench_pass, sheet, bench_pass.stop.state, None)
    if len(bench_pass.sample_keys) - scored > tolerance:
        return _GradedPass(bench_pass, sheet, ReadingState.PAST_TOLERANCE, None)
    # Rows on several datasets read no level: two datasets' levels never average.
    own = dict(own_level(sheet)) | ({} if len(bench_pass.by_dataset()) < 2 else {"fitness": None, "composite": None})
    reading = BenchReading(arm=bench_pass.arm, reelection=reelection, sp_hash=bench_pass.sp_hash, **own)
    return _GradedPass(bench_pass, sheet, ReadingState.READ, reading)


class LineSpan(NamedTuple):
    """One cycle of a line: every round it stood on, and the round its fork cut at."""

    rounds: list[Round]
    cut_round: int | None
    cut_by: ForkTrigger | None

    def spent(self, rnd: int) -> bool:
        """A round its cycle ran itself (from *cut_round* on, a fork's), never the origin it is differenced against."""
        return rnd > 0 and (self.cut_round is None or rnd >= self.cut_round)

    @property
    def own(self) -> list[Round]:
        return [rr for rr in self.rounds if self.spent(rr.round)]


def line_spans(stores: Stores, evaluator: Evaluator, hop: CycleHop) -> list[LineSpan]:
    """The supersede line ending at *hop*, oldest first: a round a rebase discarded was still spent."""
    listed = {index.cycle_id: index for _, index in stores.campaigns.campaign_cycles(hop.campaign_id)}
    return [
        LineSpan(
            closed_rounds(stores, at, evaluator, moment=None),
            index.cut_round,
            None if index.fork is None else index.fork.trigger,
        )
        for cycle_id in (*supersede_walk(hop.cycle_id, listed.get).behind, hop.cycle_id)
        for at, index in ((CycleHop(campaign_id=hop.campaign_id, cycle_id=cycle_id), listed[cycle_id]),)
    ]


def line_rounds(spans: Sequence[LineSpan]) -> list[Round]:
    """The rounds the line spent itself, oldest first, a rebase's discarded ones included."""
    return [rr for span in spans for rr in span.own]


def dropped_rounds(session: Session) -> list[Round]:
    """The rounds the line spent and a layer's or an operator's cut then left, oldest first: a divergence cuts what no
    longer reads as filed, so its rounds, and any behind it, are none of them."""
    dropped: list[Round] = []
    held: list[Round] = []
    for span in line_spans(session.store, session.evaluator_setup.evaluator, session.hop):
        cut = span.cut_round or 0
        left = [rr for rr in held if rr.round >= cut]
        dropped = [] if span.cut_by is ForkTrigger.SCORING_DIVERGENCE else [*dropped, *left]
        held = [*(rr for rr in held if rr.round < cut), *span.own]
    return dropped


def line_reads(session: Session) -> dict[str, int]:
    """Each search row a line member holds a cell on, by how many rounds the line had walked when one last read it:
    a member is an individual a round ended on, the origin first, a rebase's discarded rounds' included."""
    spans = line_spans(session.store, session.evaluator_setup.evaluator, session.hop)
    line = {rr.election.ended_on for span in spans for rr in span.rounds}
    walked = [*spans[0].rounds, *line_rounds(spans[1:])]
    return {cell.key: at for at, rr in enumerate(walked) for key in line for cell in rr.rows(key)}


def line_round_budget(spans: Sequence[LineSpan], cap: int | None) -> int:
    """The held-out area's width: uncapped, the rounds the line spent."""
    spent = len(line_rounds(spans))
    if cap is None:
        return spent
    # The cycle's cap holds what its line had left: the line's adds every round a rebase left.
    return max(spent, cap + spent - sum(1 for rr in spans[-1].rounds if rr.round > 0))


class _Adopted(NamedTuple):
    arm: ArmName
    head: Concluded
    # Its round's, where a layer re-elected it there (`Election.reelection`).
    reelection: Reelection | None


def _adopted(rr: Round) -> _Adopted | None:
    if rr.election.selected is None:
        return None
    head = rr.head
    arm = ArmName(key=ArmKey(head.individual.id), round=rr.round, label=head.label)
    return _Adopted(arm, head, rr.election.reelection)


def _stood_on(spans: Sequence[LineSpan]) -> list[_Adopted | None]:
    """What each round the line spent stood on, oldest first: its adopting round and arm, ``None`` the origin."""
    stood: list[_Adopted | None] = []
    for span in spans:
        held = None
        for rr in span.rounds:
            held = _adopted(rr) or held
            if span.spent(rr.round):
                stood.append(held)
    return stood


def read_curve(
    stores: Stores, passes: BenchPasses | None, evaluator: Evaluator, spans: Sequence[LineSpan], *, budget: int
) -> BenchCurve | None:
    """The last standing selection held forward to *budget*; ``None`` where no origin pass banked."""
    if passes is None:
        return None
    origin = passes.origin.arm.key
    stood = _stood_on(spans)
    spent = [origin if held is None else held.arm.key for held in stood]
    standing = [*spent, *[spent[-1] if spent else origin] * (budget - len(spent))]
    marks = {held.arm.key: held.reelection for held in stood if held is not None}
    read = partial(_read_pass, stores, evaluator=evaluator, tolerance=passes.tolerance, refused=passes.refused)
    reads = {
        key: None if (taken := passes.pass_of(key)) is None else read(taken, reelection=marks.get(key))
        for key in dict.fromkeys([origin, *standing])
    }
    state = next(
        (
            ReadingState.NOT_ASKED if held is None else held.state
            for held in reads.values()
            if held is None or held.reading is None
        ),
        ReadingState.READ,
    )
    columns = {key: {} if held is None else held.sheet.column(BENCH_HEADLINE) for key, held in reads.items()}
    rows = {row: [columns[key].get(row) for key in (origin, *standing)] for row in passes.origin.sample_keys}
    paired = [
        scored
        for values in rows.values()
        if len(scored := [value for value in values if value is not None]) == len(values)
    ]
    if state is ReadingState.READ and not standing:
        state = ReadingState.NO_SELECTION
    elif state is ReadingState.READ and len(paired) < 2:
        state = ReadingState.UNDER_TWO_CELLS
    area = (
        mean_lift(
            next(m for m in grade_measurands(evaluator) if m.key == BENCH_HEADLINE),
            [r[0] for r in paired],
            [fmean(r[1:]) for r in paired],
            pooled=len(standing) > 1,
        )
        if state is ReadingState.READ
        else None
    )

    def level(key: ArmKey) -> Estimate | None:
        return None if (held := reads[key]) is None or held.reading is None else held.reading.level

    return BenchCurve(state=state, origin=level(origin), levels=[level(key) for key in standing], area=area, rows=rows)


def _bench_pairs(hop: CycleHop, on: PartitionRecord, evaluator: Evaluator) -> RoundPairs:
    grades = tuple(grade_measurands(evaluator))
    return RoundPairs(path=(hop,), instrument_id=on.instrument_id, dataset_hash=on.dataset_hash, measurands=grades)


def _bench_member(pairs: RoundPairs, held: _GradedPass | None, bank: str) -> MemberRows | None:
    if held is None or held.reading is None:
        return None
    bench_pass = held.bench_pass
    return pairs.member(
        bench_pass.arm.key,
        held.sheet,
        name=None,
        role=MeasurementRole.BENCH,
        cut=False,
        report=sum(1 for *_, replayed in bench_pass.cells if not replayed),
        cell_set_id=bench_split(bench_pass.sample_keys, bank).id,
    )


def pair_on_bench(pairs: RoundPairs, a: MemberRows, b: MemberRows, *, sample_keys: Sequence[str]) -> PairedReading:
    """*b* over *a* on the bench split, under *pairs*' grades: a member graded under another
    formula is refused."""
    return pairs.read(a, b, cell_set=CellSetName.BENCH_SPLIT, cells=sample_keys, measurands=pairs.measurands)


def own_level(sheet: CellSheet) -> OwnLevel:
    return OwnLevel(
        graded_parts=sheet.evaluator.graded_parts,
        fitness=role_level("fitness", sheet),
        composite=role_level("composite", sheet),
        n=len(sheet.scoreable),
    )


def read_bench(
    stores: Stores, passes: BenchPasses | None, evaluator: Evaluator, *, line: BenchLine
) -> tuple[BenchScore, MemberRows | None]:
    """THE constructor of a line's bench, beside its selection's rows where that pass read. *passes* is ``None`` for a
    line that banked none and for a cycle beside the line."""
    run, drawn = line.run, line.drawn
    outcome = None if run.ending is None else stop_reason_outcome(run.ending)
    origin, selected = (None, None) if passes is None else _line_grades(stores, passes, evaluator, run, outcome)
    rows = None if passes is None else passes.origin.sample_keys
    bench_size = len(drawn.bench_ids) if rows is None else len(rows)
    unsent = (
        ReadingState.NOT_ASKED
        if line.trigger == "manual"
        else ReadingState.PENDING
        if outcome is None or outcome is StopOutcome.PAUSED
        else ReadingState.RUN_FAILED
        if outcome is StopOutcome.FAILED
        else ReadingState.NOT_ASKED
    )
    subject: BenchSubject | None = None
    decided: _GradedPass | None = None
    if line.held_by is not None:
        state = ReadingState.HELD_ELSEWHERE
    elif not bench_size:
        state = ReadingState.NO_HOLDOUT
    elif origin is None:
        state = unsent
    elif origin.reading is None:
        state, subject, decided = origin.state, "origin", origin
    elif selected is None:
        # No round past the origin selected anyone, so no selection's pass is owed: only a failed run says more.
        nothing_selected = unsent is not ReadingState.RUN_FAILED and not run.rounds_closed
        state = ReadingState.NO_SELECTION if nothing_selected else unsent
    else:
        state, decided = selected.state, selected
        subject = None if state is ReadingState.READ else "selected"
    if state is ReadingState.PENDING:
        # A pass a pause cut is owed by whoever sends the line's next one, as if it was never sent.
        state = unsent

    pairs = _bench_pairs(line.hop, drawn, evaluator)
    reference, member = (_bench_member(pairs, held, drawn.dataset_hash) for held in (origin, selected))
    vs_origin: PairedReading
    if rows is not None and reference is not None and member is not None:
        vs_origin = pair_on_bench(pairs, reference, member, sample_keys=rows)
    else:
        assert state is not ReadingState.READ, "a bench reads only as a pair of passes that both read"
        cell_set = None if rows is None else bench_split(rows, drawn.dataset_hash)
        vs_origin = UnreadPair(state=state, cell_set=cell_set, scope=RoleScope.BENCH, instrument_id=drawn.instrument_id)
    lift = vs_origin.headline.estimate.value if isinstance(vs_origin, ReadPair) else None
    refusal = _bench_refusal(line, bench_size, state)
    score = BenchScore(
        can_run=refusal is None,
        refusal=refusal,
        bench_size=bench_size,
        evaluator_id=evaluator.id,
        offered=refusal is None or (not line.inner and line.files and state.kind is ReadingStateKind.WAITING),
        subject=subject,
        held_by=line.held_by,
        stop=None if decided is None else decided.bench_pass.stop,
        scored=None if decided is None else len(decided.sheet.scoreable),
        expected=None if decided is None else len(decided.bench_pass.sample_keys),
        reads_before=None if selected is None else selected.bench_pass.reads_before,
        vs_origin=vs_origin,
        cost=LiftCost.of(lift, run.search_usd),
        state=state,
        origin=None if origin is None else origin.reading,
        selected=None if selected is None else selected.reading,
    )
    return score, member


def _line_grades(
    stores: Stores, passes: BenchPasses, evaluator: Evaluator, run: LiveCycleRun, outcome: StopOutcome | None
) -> tuple[_GradedPass, _GradedPass | None]:
    """The origin's pass and the selection's, ``None`` where the line banked none of it."""
    read = partial(_read_pass, stores, evaluator=evaluator, tolerance=passes.tolerance, refused=passes.refused)
    origin = read(passes.origin, reelection=None)
    # Ended unfailed, a run decided under either purpose: at no round closed it stands on the origin, read as adopted.
    decided = run.rounds_closed or (outcome is not None and outcome.exit_code == 0)
    if not decided or run.selection is None or (taken := passes.pass_of(run.selection.key)) is None:
        return origin, None
    # One pass read twice is one member: the pair says `same_individual`, never a 0.0 lift.
    return origin, origin if taken == passes.origin else read(taken, reelection=run.reelection)


def _bench_refusal(line: BenchLine, bench_size: int, state: ReadingState) -> PassRefusal | None:
    run = line.run
    if run.pass_open and line.held_by is None:
        return PassRefusal.IN_FLIGHT
    if not line.files:
        return PassRefusal.READ_ONLY
    if line.inner:
        return PassRefusal.INNER
    if line.held_by is not None:
        return PassRefusal.HELD_ELSEWHERE
    if line.refused is not None:
        return line.refused
    if not bench_size:
        return PassRefusal.NO_HOLDOUT
    if run.selecting:
        return PassRefusal.SELECTING
    if run.selection is None:
        return PassRefusal.ORIGIN_UNSCORED
    if state is ReadingState.READ:
        return PassRefusal.GRADED
    return PassRefusal.NO_SELECTION if state is ReadingState.NO_SELECTION else None


def _reads_before(session: Session) -> int:
    return bench_reads(session.store, bank=session.bank, sample_keys=frozenset(s.key for s in session.drawn.bench))


def pass_stop(driven: DrivenPass[ArmKey]) -> PassStop | None:
    """Why a held-out pass holds fewer rows than it was sent on: the run stop that cut it, else its walk's own end
    (its backend's dominant warning where errors ended it); ``None`` once it sent every row."""
    walk, halt = driven.only, driven.stop
    if halt is not None:
        return PassStop(cause=run_end(halt).reason, warning=None)
    return None if walk.stopped is None else PassStop(cause=walk.stopped, warning=walk.failed_on)


async def _send_on_bench(
    session: Session,
    search_point: JobSearchPoint,
    *,
    arm: ArmName,
    measured: PassArm,
    subject: BenchSubject,
    reelection: Reelection | None,
) -> tuple[BenchPass, CellSheet, BaseException | None]:
    """The pass, its rows and the run stop that cut it: a stopped pass is graded here, a whole one by its caller."""
    bench = session.drawn.bench
    with one_pass(session, MeasurementRole.BENCH, arm, measured, search_point, bench, subject=subject) as one:
        # Counted before the send, so the pass is never one of its own readers.
        reads_before = _reads_before(session)
        driven = await one.drive()
        walk, halt = driven.only, driven.stop
        # Every run stop banks the pass as stopped, on the cells its walk took before it (bl3.B4).
        taken = _bench_pass(session, one.enter.sp_hash, arm, walk.sheet.addresses(), pass_stop(driven), reads_before)
        if halt is not None:
            graded(session, taken, subject=subject, reelection=reelection)
        return taken, walk.sheet, halt


def _bench_pass(
    session: Session, sp_hash: str, arm: ArmName, cells: list[WalkedCell], stop: PassStop | None, reads_before: int
) -> BenchPass:
    bench = session.drawn.bench
    return BenchPass(
        arm=arm,
        sp_hash=sp_hash,
        cells=cells,
        sample_keys=[s.key for s in bench],
        stop=stop,
        evaluator_id=session.evaluator_setup.evaluator.id,
        reads_before=reads_before,
        measured_datasets={s.key: s.measured_dataset for s in bench if s.measured_dataset},
    )


def graded(
    session: Session,
    bench_pass: BenchPass,
    *,
    subject: BenchSubject,
    reelection: Reelection | None,
    reserve: MeterAmount | None = None,
    refusal: str | None = None,
) -> None:
    """The one write a line's passes are folded from: a pass no call here follows is lost with the
    process. A *refusal* banks a pass that sent nothing, which the fold reads refused."""
    tolerance = session.drawn.split.tolerance
    read = _read_pass(
        session.store,
        bench_pass,
        session.evaluator_setup.evaluator,
        reelection=reelection,
        tolerance=tolerance,
        refused=() if refusal is None else (bench_pass.arm.key,),
    )
    file_graded(bench_pass, read.reading, read.state, refusal=refusal, bench=(subject, tolerance, reserve))


def file_graded(
    verification: VerificationPass,
    reading: VerifyReading | BenchReading | NoiseBand | None,
    state: ReadingState,
    *,
    refusal: str | None = None,
    bench: tuple[BenchSubject, int, MeterAmount | None] | None = None,
) -> PassGradedRecord:
    """The one filer of a graded pass: a bench pass's *bench* is its place on the line, its
    tolerance and the reserve set aside for it; a verify or a noise floor has none."""
    subject, tolerance, reserve = (None, None, None) if bench is None else bench
    record = PassGradedRecord(
        verification=verification,
        subject=subject,
        tolerance=tolerance,
        reserve_usd=None if reserve is None else reserve.usd,
        reserve_tokens=None if reserve is None else reserve.tokens,
        reading=reading,
        state=state,
        refusal=refusal,
    )
    append_record(record)
    return record


def _adoptions(session: Session, rounds: Sequence[Round], *, origin: str, trigger: BenchTrigger) -> dict[str, _Adopted]:
    """The final selection first, then under `every_adoption` each other one its line stood on, latest first; never the origin."""
    adopting = [_adopted(declared_selection(rounds))]
    if trigger == "every_adoption":
        spans = line_spans(session.store, session.evaluator_setup.evaluator, session.hop)
        adopting += reversed(_stood_on(spans))
    roster: dict[str, _Adopted] = {}
    for adopted in filter(None, adopting):
        roster.setdefault(adopted.arm.key, adopted)
    roster.pop(origin, None)
    return roster


def selection_set_aside(passes: int, bench_rows: int, costs: Sequence[float]) -> float | None:
    """`None` where no cell read a cost. One cell on top of the mean: the last row is admitted at
    the dearest bill, never the average."""
    return passes * (bench_rows * fmean(costs) + max(costs)) if costs else None


def reserve_selection_pass(cycle: Cycle) -> None:
    """The set-aside opens at the ORIGIN's price; a selection that writes more would end its pass short."""
    book = require_spend_book("the selection's set-aside")
    aside = book.count().set_aside
    if not aside.usd:
        return
    costs = [
        cost
        for cell in cycle.selection.results
        if (cost := cell_channels_of(cell.facts, cell.grade).get("cost")) is not None
    ]
    trigger = cycle.config.bench_trigger
    passes = (
        len(_adoptions(cycle.session, cycle.rounds, origin=cycle.origin.id, trigger=trigger))
        if trigger == "every_adoption"
        else 1
    )
    usd = selection_set_aside(passes, len(cycle.session.drawn.bench), costs)
    if usd is not None and usd > aside.usd:
        tokens = None if aside.tokens is None else round(aside.tokens * usd / aside.usd)
        paid_by = cycle.session.backend_client.cells_paid_by(cycle.session.pipeline_params)
        book.set_aside(usd, tokens, paid_by=paid_by)


def selection_sends[M](
    adopted: Mapping[str, M], rebuilt: Mapping[str, JobSearchPoint | str], answered: Collection[str]
) -> tuple[list[tuple[M, JobSearchPoint]], dict[str, str]]:
    """The sends in roster order, and each member a moved searchpoint refuses (*rebuilt*'s text,
    banked unspent): the rest are graded, but each whose held pass already *answered*."""
    sends = [
        (member, sp)
        for key, member in adopted.items()
        if not isinstance(sp := rebuilt[key], str) and key not in answered
    ]
    return sends, {key: why for key, why in rebuilt.items() if isinstance(why, str)}


def _answered(session: Session, held: BenchPass, sp: JobSearchPoint, sample_keys: list[str]) -> bool:
    """Whether re-sending *held* buys nothing: it reads, or no gap it leaves is one a re-walk fills."""
    evaluator, tolerance = session.evaluator_setup.evaluator, session.drawn.split.tolerance
    if not held.answers(session.bound_resolution.chain.sp_hash(sp.pipeline_params), sample_keys, evaluator.id):
        return False
    taken = _read_pass(session.store, held, evaluator, reelection=None, tolerance=tolerance, refused=())
    return taken.reading is not None or not any(map(taken.sheet.fillable, taken.sheet))


async def bench_selection(
    session: Session, rounds: Sequence[Round], *, banked: BenchPasses, trigger: BenchTrigger
) -> BenchPasses:
    """Only a pause escapes a pass: any other stop ends it short, banked as a stopped pass, and sends no other."""
    origin, points = banked.origin, session.points
    adopted = _adoptions(session, rounds, origin=origin.arm.key, trigger=trigger)
    # Every member rebuilds before any sends.
    rebuilt: dict[str, JobSearchPoint | str] = {}
    for key, (_, head, _) in adopted.items():
        try:
            rebuilt[key] = points.measured(head)
        except BankedSearchPointError as exc:
            rebuilt[key] = str(exc)
    answered = {
        key
        for key, sp in rebuilt.items()
        if not isinstance(sp, str)
        and (held := banked.pass_of(key)) is not None
        and _answered(session, held, sp, origin.sample_keys)
    }
    sends, refused = selection_sends(adopted, rebuilt, answered)
    for key, why in refused.items():
        arm, head, reelection = adopted[key]
        unsent = _bench_pass(session, head.sp_hash, arm, [], None, _reads_before(session))
        graded(session, unsent, subject="selected", reelection=reelection, refusal=why)
        banked = banked.with_selection(unsent, why)
    for (arm, head, reelection), sp in sends:
        taken, _, stop = await _send_on_bench(
            session, sp, arm=arm, measured=head.individual.pass_arm, subject="selected", reelection=reelection
        )
        if stop is None:
            graded(session, taken, subject="selected", reelection=reelection)
        elif STOP_REASON_INFO[run_end(stop).reason].outcome is StopOutcome.PAUSED:
            raise stop
        banked = banked.with_selection(taken, None)
        if stop is not None:
            return banked
    return banked


def _line(session: Session) -> list[CycleHop] | None:
    line = session.store.campaigns.line(session.campaign.root_hop)
    return line if line[-1] == session.hop else None


def bank_campaign_result(
    session: Session, *, clock: LaunchClock, finished_at: str, optimizer_phases: frozenset[str]
) -> None:
    """Once per launch, on the cycle holding the line as it ends: a rebased parent banks none."""
    line = _line(session)
    if line is None:
        return
    append_record(launch_clock_record(session.store, line, clock, finished_at, optimizer_phases))


def launch_clock_record(
    stores: Stores, line: list[CycleHop], clock: LaunchClock, finished_at: str, phases: frozenset[str]
) -> LaunchClockRecord:
    return LaunchClockRecord(
        started_at=clock.started_at,
        finished_at=finished_at,
        clock=wall_clock_of(
            stores.campaigns.read(line[0], TIMELINES),
            started_at=clock.started_at,
            finished_at=finished_at,
            optimizer_phases=phases,
        ),
    )


def line_launches(stores: Stores, campaign: Campaign) -> list[LaunchClockRecord]:
    """Each cycle's OWN appends: a launch banks on the cycle holding the line as it ends."""
    return stores.campaigns.read(campaign.root_hop, LAUNCH_CLOCKS)


def line_outlay(session: Session, phases: frozenset[str]) -> LineOutlay:
    """What the line has paid by now, and the worked seconds of each ended launch and of this one to now."""
    stores, clock = session.store, held(run_scope().launch_clock, LaunchClock)
    campaign = session.campaign
    line = stores.campaigns.line(campaign.root_hop)
    closing = launch_clock_record(stores, line, clock, utcnow_iso(), phases)
    return LineOutlay(
        search_usd=stores.campaigns.search_incurred_usd(campaign.root_hop),
        worked_s=worked_seconds([*line_launches(stores, campaign), closing]),
    )


async def _to_send_again(session: Session, sheet: CellSheet, point: JobSearchPoint) -> MeterAmount:
    """What the end's pass over the drawn bench is expected to cost, off what *sheet*'s rows and their graders' replies
    recorded, never off what this pass paid: a replayed row is priced as a bought one. A content sent twice is billed once."""
    drawn = session.drawn.bench
    figures = await node_figures(session, sized(session, point.pipeline_params, drawn))
    rows = {cell.facts.sample_key: cell.facts for cell in sheet.cells}
    asks = {one.key: one for row in rows.values() for one in session.evaluator_setup.evaluator.asks(row)}.values()
    each = [recorded_amount(rows.get(key), figures) for key in dict.fromkeys(sample.key for sample in drawn)]
    sent = [one for one in each if one is not None]
    # A row none of whose sends was counted is expected at the dearest that was, unknown where none was.
    dearest = MeterAmount(
        usd=max((one.usd for one in sent if one.usd is not None), default=None),
        tokens=max((one.tokens for one in sent if one.tokens is not None), default=None),
    )
    return NOTHING_METERED.plus(*sent, *[dearest] * (len(each) - len(sent)), *[await ask_amount(one) for one in asks])


async def bench_origin(session: Session, origin_sp: JobSearchPoint, *, origin: OptSearchPoint) -> BenchPasses | None:
    if _line(session) is None:
        return None
    held = line_passes(session.store, session.campaign)
    if held is not None and _answered(session, held.origin, origin_sp, [s.key for s in session.drawn.bench]):
        passes = held
    else:
        # A run stop escapes once the pass it cut is graded on the cells it held.
        origin_pass, sheet, stop = await _send_on_bench(
            session,
            origin_sp,
            arm=ArmName(key=origin.pass_arm.key, round=0, label=candidate_label(0, 0)),
            measured=origin.pass_arm,
            subject="origin",
            reelection=None,
        )
        if stop is not None:
            raise stop
        reserve = await _to_send_again(session, sheet, origin_sp)
        passes = BenchPasses(
            tolerance=session.drawn.split.tolerance,
            origin=origin_pass,
            reserve_usd=reserve.usd,
            reserve_tokens=reserve.tokens,
            # A pass sent beside another reference pairs with nothing on this one.
            selections={},
            refused={},
        )
    graded(
        session,
        passes.origin,
        subject="origin",
        reelection=None,
        reserve=MeterAmount(usd=passes.reserve_usd, tokens=passes.reserve_tokens),
    )
    _pair_origins(session, passes)
    return passes


def _pair_origins(session: Session, passes: BenchPasses) -> None:
    """As the line's origin bench pass banks, after its own line: its rows over each other campaign's origin pass
    on the same drawn bench rows and instrument, under this line's evaluator, filed once (`OriginBenchPairedRecord`).
    Of two lines, the one banking second reads the first's pass, so a comparison pairs no bench itself. An L4 seat
    files none: its siblings on its rows and instrument ran its own origin."""
    stores, evaluator = session.store, session.evaluator_setup.evaluator
    drawn = drawn_partition(stores.campaigns, session.hop)

    def member(hop: CycleHop, on: PartitionRecord, held: BenchPasses) -> MemberRows | None:
        read = _read_pass(
            stores, held.origin, evaluator, reelection=None, tolerance=held.tolerance, refused=held.refused
        )
        return _bench_member(_bench_pairs(hop, on, evaluator), read, on.dataset_hash)

    if (own := member(session.hop, drawn, passes)) is None:
        return
    pairs = _bench_pairs(session.hop, drawn, evaluator)
    survey = CampaignSurvey(stores.campaigns)
    for campaign in survey.campaigns:
        if campaign.campaign_id == session.hop.campaign_id or (theirs := survey.drawn(campaign.root_hop)) is None:
            continue
        if (theirs.instrument_id, theirs.bench_rows) != (drawn.instrument_id, drawn.bench_rows):
            continue
        if (held := survey.walk.read(campaign.campaign_id, partial(line_passes, stores, campaign))) is None:
            continue
        if (other := member(campaign.root_hop, theirs, held)) is not None:
            reading = pair_on_bench(pairs, other, own, sample_keys=passes.origin.sample_keys)
            append_record(
                OriginBenchPairedRecord(
                    other=campaign.campaign_id,
                    part=evaluator.part("fitness"),
                    part_id=evaluator.role("fitness").id,
                    reading=reading,
                )
            )
    for campaign_id, fault in survey.walk.unreadable.items():
        said = f"no origin was paired with {campaign_id}'s, which could not be read"
        append_record(RoundWarningRecord.handled("origin_unpaired", fault, said=said, round=None))


class LaunchWord(NamedTuple):
    """A launch's word on its run, which its index says only once it closes: selecting until ended."""

    ending: StopReason | None


def live_cycle_run(stores: Stores, hop: CycleHop, *, launch: LaunchWord | None = None) -> LiveCycleRun:
    # A launch stopped before run init names no cycle.
    named = bool(hop.cycle_id)
    index = stores.campaigns.load(hop, moment=None) if named else None
    standing = None if index is None else index.standing
    # A pass holds the cycle too: only the loop's hold is a run still selecting. Its job says so, as
    # its phase cannot: a pass with a pause asked reads PAUSING.
    run = stores.campaigns.run_state(hop) if named else None
    attached = run is not None and run.producer.attached
    passing = attached and (held := stores.campaigns.holder(hop)) is not None and held.scoring
    if launch is None:
        facts = stores.campaigns.state(hop, CycleState.facts) if named else None
        ending, selecting = None if facts is None else facts.stop_reason, attached and not passing
    else:
        ending, selecting = launch.ending, launch.ending is None
    return LiveCycleRun(
        selecting=selecting,
        passing=passing,
        # The bracket, not the holder alone: `held-out` reads this under its own pass's job.
        pass_open=attached and LedgerIndex.of(stores.campaigns.ledger(hop)).view(BenchOpenFold),
        ending=ending,
        selection=None if standing is None else standing.selection,
        reelection=None if standing is None else standing.reelection,
        rounds_closed=0 if standing is None else standing.rounds_closed,
        search_usd=None if standing is None else standing.search_usd,
    )


def line_passes(stores: Stores, campaign: Campaign) -> BenchPasses | None:
    """The line's OWN ledgers: a root cut from another tree graded its prefix in another epoch."""
    return stores.campaigns.read(campaign.root_hop, BENCH_PASSES)


def cycle_bench(stores: Stores, at: CampaignCycle, *, launch: LaunchWord | None = None) -> BenchScore:
    """THE read of *at*'s line bench, under the resolution its records name: only the line's holder reads its passes."""
    under = resolved(stores, at)
    line = bench_line(stores, at, under.cycle.config, run=live_cycle_run(stores, at.hop, launch=launch))
    passes = line_passes(stores, at.campaign) if line.held_by is None else None
    return read_bench(stores, passes, under.evaluator, line=line)[0]


def bench_line(stores: Stores, at: CampaignCycle, config: CampaignConfig, *, run: LiveCycleRun) -> BenchLine:
    campaign, hop = at.campaign, at.hop
    holder = stores.campaigns.live_cycle(campaign.root_hop)
    return BenchLine(
        hop=hop,
        inner=stores.campaigns.inner,
        refused=_refused(stores, campaign),
        held_by=None if holder == hop else holder.cycle_id,
        trigger=config.bench_trigger,
        drawn=drawn_partition(stores.campaigns, hop),
        run=run,
        files=CommandKind.HELD_OUT in filable(stores.identity),
    )


def cycle_verify(stores: Stores, at: CampaignCycle) -> PassAdmission:
    """What `verify-candidate` on *at* is admitted under, as every door serves it to its reader."""
    return verify_admission(
        inner=stores.campaigns.inner,
        refused=_refused(stores, at.campaign),
        run=live_cycle_run(stores, at.hop),
        files=CommandKind.VERIFY_CANDIDATE in filable(stores.identity),
    )


def _refused(stores: Stores, campaign: Campaign) -> PassRefusal | None:
    refused = campaign_refusal(stores, campaign)
    return None if refused is None else refused.refusal


def declare_line_bench(stores: Stores, at: CampaignCycle, *, launch: LaunchWord | None) -> BenchScore:
    """`cycle_bench`, filed as the cycle ledger's `bench_scored` line."""
    score = cycle_bench(stores, at, launch=launch)
    append_record(BenchScoredRecord(bench=score))
    return score
