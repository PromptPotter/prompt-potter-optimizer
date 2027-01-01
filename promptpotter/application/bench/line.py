"""Only the cycle holding the campaign's LINE banks or grades; one beside it does neither."""

from collections.abc import Collection, Container, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from functools import partial
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from promptpotter.application.jobs.launcher.admission import admitted_budgets, campaign_refusal, resume_ask
from promptpotter.application.pipeline_resolve import drawn_partition, resolved
from promptpotter.application.run_stop import run_end
from promptpotter.application.scoring.closed_rounds import closed_rounds, walked_rows
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, grade_measurands, mean_lift
from promptpotter.application.scoring.replies import ask_amount, recorded_ask
from promptpotter.application.scoring.sample_measurement import measured_cell_price, node_figures, recorded_amount
from promptpotter.application.scoring.search_point_scorer import DrivenPass, drive_pass, pass_bracket
from promptpotter.application.scoring.walk import WalkOpening
from promptpotter.domain.arms import BankedSearchPointError, Concluded, candidate_label
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import (
    BENCH_HEADLINE,
    HELD_OUT_SHARE,
    PASS_REFUSAL_INFO,
    RAISED_LIMIT_INFO,
    BenchCurve,
    BenchOffer,
    BenchReading,
    BenchScore,
    BenchSubject,
    BenchTrigger,
    LiftCost,
    LiveCycleRun,
    OwnLevel,
    PassRefusal,
    PassStop,
    RaisedLimit,
    bench_split,
)
from promptpotter.domain.campaign import Campaign, CampaignCycle, Compare, worked_seconds
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.cycle_index import supersede_walk
from promptpotter.domain.cycle_paths import ArmKey, CycleHop
from promptpotter.domain.cycle_state import (
    BENCH_PASSES,
    LAUNCH_CLOCKS,
    LINE_SPEND,
    ORIGIN_PAIRINGS,
    TIMELINES,
    CycleState,
    wall_clock_of,
)
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import cell_channels_of, role_level
from promptpotter.domain.fork import ForkTrigger
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import (
    ArmName,
    CellSetName,
    Estimate,
    PairedReading,
    PassArm,
    ReadingState,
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
from promptpotter.domain.spend import NOTHING_METERED, Budget, MeterAmount, usd_sum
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
from promptpotter.infrastructure.store.cycle_log import append
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError, DiagnosticError
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope

if TYPE_CHECKING:
    from promptpotter.application.bench.cycle import Cycle
    from promptpotter.application.session import Launch, Session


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
    inner: bool
    # The campaign's own refusal (`admission.py::campaign_refusal`): its pass is refused with it.
    refused: PassRefusal | None
    # The cycle holding the campaign's line, ``None`` where that is the one read.
    held_by: str | None
    run: LiveCycleRun
    # Whether the read's reader may file `held-out` (`command_kinds.py::filable`).
    files: bool

    def refusal(self, bench_size: int, state: ReadingState) -> PassRefusal | None:
        """Its pass's: its reader's and the moment's, so never read off a record."""
        standing = self.run.standing
        rules = (
            (self.run.pass_open and self.held_by is None, PassRefusal.IN_FLIGHT),
            (not self.files, PassRefusal.READ_ONLY),
            (self.inner, PassRefusal.INNER),
            (self.held_by is not None, PassRefusal.HELD_ELSEWHERE),
            (self.refused is not None, self.refused),
            (not bench_size, PassRefusal.NO_HOLDOUT),
            (self.run.selecting, PassRefusal.SELECTING),
            (standing is None or standing.selection is None, PassRefusal.ORIGIN_UNSCORED),
            (state is ReadingState.READ, PassRefusal.GRADED),
            (state is ReadingState.NO_SELECTION, PassRefusal.NO_SELECTION),
        )
        return next((said for held, said in rules if held), None)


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
            closed_rounds(stores, at, evaluator), index.cut_round, None if index.fork is None else index.fork.trigger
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
    for span in line_spans(session.store, session.evaluator, session.hop):
        cut = span.cut_round or 0
        left = [rr for rr in held if rr.round >= cut]
        dropped = [] if span.cut_by is ForkTrigger.SCORING_DIVERGENCE else [*dropped, *left]
        held = [*(rr for rr in held if rr.round < cut), *span.own]
    return dropped


def line_reads(session: Session) -> dict[str, int]:
    """Each search row a line member holds a cell on, by how many rounds the line had walked when one last read it:
    a member is an individual a round ended on, the origin first, a rebase's discarded rounds' included."""
    spans = line_spans(session.store, session.evaluator, session.hop)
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


def bench_rows(
    stores: Stores, hop: CycleHop, on: PartitionRecord, passes: BenchPasses, key: ArmKey, evaluator: Evaluator
) -> MemberRows | None:
    """The rows of *key*'s pass as a pair reads them; ``None`` where it read nothing."""
    if (taken := passes.pass_of(key)) is None:
        return None
    read = _read_pass(stores, taken, evaluator, reelection=None, tolerance=passes.tolerance, refused=passes.refused)
    return _bench_member(_bench_pairs(hop, on, evaluator), read, on.dataset_hash)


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


def _read_bench(
    stores: Stores, at: CampaignCycle, passes: BenchPasses | None, grader: Evaluator | None, line: BenchLine
) -> BenchScore:
    """THE grading of a line's bench. *passes* is ``None`` for a line that banked none and for a cycle beside it."""
    under, drawn = resolved(stores, at), drawn_partition(stores.campaigns, at.hop)
    evaluator, run, standing = grader or under.evaluator, line.run, line.run.standing
    outcome = None if run.ending is None else stop_reason_outcome(run.ending)
    origin, selected = (None, None) if passes is None else _line_grades(stores, passes, evaluator, run, outcome)
    rows = None if passes is None else passes.origin.sample_keys
    bench_size = len(drawn.bench_ids) if rows is None else len(rows)
    unsent = (
        ReadingState.NOT_ASKED
        if under.cycle.config.bench_trigger == "manual"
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
        nothing_selected = unsent is not ReadingState.RUN_FAILED and not (standing and standing.rounds_closed)
        state = ReadingState.NO_SELECTION if nothing_selected else unsent
    else:
        state, decided = selected.state, selected
        subject = None if state is ReadingState.READ else "selected"
    if state is ReadingState.PENDING:
        # A pass a pause cut is owed by whoever sends the line's next one, as if it was never sent.
        state = unsent
    offer, refusal = None, line.refusal(bench_size, state)
    if state is ReadingState.NOT_ASKED:
        filed = stores.campaigns.state(at.hop, CycleState.facts).bench
        if filed is not None and filed.state is ReadingState.SKIPPED:
            state = ReadingState.SKIPPED
        elif refusal is None and run.ending is not None and outcome is not StopOutcome.PAUSED:
            graded = origin is not None and origin.reading is not None
            offer = _offer(stores, at, evaluator, bench_size, ending=run.ending, graded=graded)

    pairs = _bench_pairs(at.hop, drawn, evaluator)
    reference, member = (_bench_member(pairs, held, drawn.dataset_hash) for held in (origin, selected))
    vs_origin: PairedReading
    if rows is not None and reference is not None and member is not None:
        vs_origin = pair_on_bench(pairs, reference, member, sample_keys=rows)
    else:
        assert state is not ReadingState.READ, "a bench reads only as a pair of passes that both read"
        cell_set = None if rows is None else bench_split(rows, drawn.dataset_hash)
        vs_origin = UnreadPair(state=state, cell_set=cell_set, scope=RoleScope.BENCH, instrument_id=drawn.instrument_id)
    lift = vs_origin.headline.estimate.value if isinstance(vs_origin, ReadPair) else None
    return BenchScore(
        refusal=refusal,
        offer=offer,
        bench_size=bench_size,
        evaluator_id=evaluator.id,
        subject=subject,
        held_by=line.held_by,
        stop=None if decided is None else decided.bench_pass.stop,
        scored=None if decided is None else len(decided.sheet.scoreable),
        expected=None if decided is None else len(decided.bench_pass.sample_keys),
        reads_before=None if selected is None else selected.bench_pass.reads_before,
        vs_origin=vs_origin,
        cost=LiftCost.of(lift, None if standing is None else standing.search_usd),
        state=state,
        origin=None if origin is None else origin.reading,
        selected=None if selected is None else selected.reading,
    )


def _line_grades(
    stores: Stores, passes: BenchPasses, evaluator: Evaluator, run: LiveCycleRun, outcome: StopOutcome | None
) -> tuple[_GradedPass, _GradedPass | None]:
    """The origin's pass and the selection's, ``None`` where the line banked none of it."""
    read = partial(_read_pass, stores, evaluator=evaluator, tolerance=passes.tolerance, refused=passes.refused)
    origin = read(passes.origin, reelection=None)
    if (standing := run.standing) is None or standing.selection is None:
        return origin, None
    # Ended unfailed, a run decided under either purpose: at no round closed it stands on the origin, read as adopted.
    decided = standing.rounds_closed or (outcome is not None and outcome.exit_code == 0)
    if not decided or (taken := passes.pass_of(standing.selection.key)) is None:
        return origin, None
    # One pass read twice is one member: the pair says `same_individual`, never a 0.0 lift.
    return origin, origin if taken == passes.origin else read(taken, reelection=standing.reelection)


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
        evaluator_id=session.evaluator.id,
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
        session.evaluator,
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
        spans = line_spans(session.store, session.evaluator, session.hop)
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
    # Neither pass of a `manual` line was sent, and its set-aside opened at two of the origin's.
    origin = 0.0 if cycle.bench_passes is not None else (cycle.aside.usd or 0.0) / 2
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
    if usd is not None and (whole := origin + usd) > aside.usd:
        tokens = None if aside.tokens is None else round(aside.tokens * whole / aside.usd)
        book.set_aside(whole, tokens, paid_by=cycle.session.cells_paid_by(cycle.session.pipeline_params))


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
    evaluator, tolerance = session.evaluator, session.drawn.split.tolerance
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


def bank_campaign_result(
    session: Session, *, clock: LaunchClock, finished_at: str, optimizer_phases: frozenset[str]
) -> None:
    """Once per launch, on the cycle holding its line as it ends: a rebased parent banks none."""
    if session.store.campaigns.live_cycle(session.hop) == session.hop:
        append_record(launch_clock_record(session.store, session.hop, clock, finished_at, optimizer_phases))


def launch_clock_record(
    stores: Stores, hop: CycleHop, clock: LaunchClock, finished_at: str, phases: frozenset[str]
) -> LaunchClockRecord:
    return LaunchClockRecord(
        started_at=clock.started_at,
        finished_at=finished_at,
        clock=wall_clock_of(
            stores.campaigns.read(hop, TIMELINES),
            started_at=clock.started_at,
            finished_at=finished_at,
            optimizer_phases=phases,
        ),
    )


def line_outlay(session: Session, phases: frozenset[str]) -> LineOutlay:
    """What the search of the closing cycle's line has incurred by now, and the worked seconds of each launch it ended
    and of this one to now."""
    stores, hop, clock = session.store, session.hop, held(run_scope().launch_clock, LaunchClock)
    spent = stores.campaigns.spend(hop, LINE_SPEND).spend.searched
    closing = launch_clock_record(stores, hop, clock, utcnow_iso(), phases)
    return LineOutlay(
        search_usd=None if spent.floor else spent.usd,
        worked_s=worked_seconds([*stores.campaigns.read(hop, LAUNCH_CLOCKS), closing]),
    )


def _pass_price(stores: Stores, evaluator: Evaluator, sheet: CellSheet, rows: int) -> MeterAmount | None:
    """What a pass over *rows* rows is expected to cost at the mean of what *sheet*'s cells and their graders' replies
    recorded, a replayed cell priced as a bought one, never at the most one may cost; ``None`` where none was priced."""
    each: list[MeterAmount] = []
    for facts in (cell.facts for cell in sheet.cells if cell.facts.pipeline.sends):
        parts = [recorded_amount(facts, None), *(recorded_ask(stores, one) for one in evaluator.asks(facts))]
        known = [part for part in parts if part is not None and part.usd is not None]
        if len(known) == len(parts):
            each.append(NOTHING_METERED.plus(*known))
    if not each or (whole := NOTHING_METERED.plus(*each)).usd is None:
        return None
    share = rows / len(each)
    return MeterAmount(usd=whole.usd * share, tokens=None if whole.tokens is None else round(whole.tokens * share))


def held_out_passes(config: CampaignConfig, rounds: int | None) -> int | None:
    """The most passes over its held-out rows a run's limit covers in *rounds*, sent by its trigger or on a press: the
    start prompt's, and one for each pick its end grades; ``None`` where nothing bounds them."""
    # A start no round follows is what it elects, so one pass grades both.
    each = config.bench_trigger == "every_adoption" or rounds == 0
    return 2 if not each else None if rounds is None else 1 + rounds


def held_out_paid(session: Launch, budget: Budget, rows: int) -> int:
    """How many of its *rows* held out `HELD_OUT_SHARE` of *budget* pays for in every pass (`held_out_passes`, the two it
    is sure of where nothing bounds them), at the archive's price of a cell: all of them where it holds none."""
    cell = measured_cell_price(session.store, session.bank.dataset_hash, session.pipeline_params)
    usd = budget.usd
    if not rows or usd is None or cell is None:
        return rows
    paid = HELD_OUT_SHARE * usd / (held_out_passes(session.bound_resolution.cycle.config, budget.rounds) or 2)
    return rows if paid >= rows * cell.usd else max(1, int(paid / cell.usd))


def cut_to_price(session: Session) -> Session:
    """*session* with its held-out rows cut by `held_out_paid`, its start's answers the first price the archive may hold,
    and the cut filed as its draw. A root others stand beside keeps the rows they share, as a seat keeps its panel's."""
    campaigns, held = session.store.campaigns, session.drawn
    joined = campaigns.standing(session.campaign)
    if session.seat or session.hop != session.campaign.root_hop:
        return session
    if joined is not None and len(campaigns.roots(joined.campaign_name).ids) > 1:
        return session
    rows, config = len(held.bench), session.bound_resolution.cycle.config
    drawn = held.asking(held_out_paid(session, session.run_budget(), rows), seed=config.run_seed)
    if len(drawn.bench) == rows:
        return session
    append_record(drawn_partition(campaigns, session.hop).asking(drawn.bench))
    return replace(session, drawn=drawn)


def untested_price(session: Session, origin: CellSheet) -> MeterAmount | None:
    """What the two held-out passes a `manual` line sends only when asked cost at what its *origin*'s cells did; ``None``
    where nothing priced one, it holds no rows out, does not hold its campaign's line, or skipped the test."""
    stores, rows = session.store, len(session.drawn.bench)
    filed = stores.campaigns.state(session.hop, CycleState.facts).bench
    if not rows or (filed is not None and filed.state is ReadingState.SKIPPED):
        return None
    if stores.campaigns.live_cycle(session.campaign.root_hop) != session.hop:
        return None
    price = _pass_price(stores, session.evaluator, origin, rows)
    return None if price is None else price.plus(price)


def _offer(
    stores: Stores, at: CampaignCycle, evaluator: Evaluator, rows: int, *, ending: StopReason, graded: bool
) -> BenchOffer:
    """The test a line ended on *ending* was not sent, at what its own rounds measured a cell of each prompt it asks;
    the origin's pass is left out where it stands *graded*."""
    rounds = closed_rounds(stores, at.hop, evaluator)
    picked = declared_selection(rounds)
    asked = [] if graded else [rounds[0].results]
    if picked.head.individual.id != rounds[0].head.individual.id:
        asked.append(picked.results)
    prices = [_pass_price(stores, evaluator, sheet, rows) for sheet in asked]
    usd = usd_sum(*(None if price is None else price.usd for price in prices))
    named = {act.field for act in STOP_REASON_INFO[ending].next_acts}
    raises: RaisedLimit = next((axis for axis in RAISED_LIMIT_INFO if f"budget.{axis}" in named), "usd")
    return BenchOffer(usd=usd, compared=isinstance(at.campaign.declaration.purpose, Compare), raises=raises)


async def _to_send_again(session: Session, sheet: CellSheet, point: JobSearchPoint) -> MeterAmount:
    """What the end's pass over the drawn bench is expected to cost, off what *sheet*'s rows and their graders' replies
    recorded, never off what this pass paid: a replayed row is priced as a bought one. A content sent twice is billed once."""
    drawn = session.drawn.bench
    figures = await node_figures(session, point.pipeline_params)
    rows = {cell.facts.sample_key: cell.facts for cell in sheet.cells}
    asks = {one.key: one for row in rows.values() for one in session.evaluator.asks(row)}.values()
    each = [recorded_amount(rows.get(key), figures) for key in dict.fromkeys(sample.key for sample in drawn)]
    sent = [one for one in each if one is not None]
    # A row none of whose sends was counted is expected at the dearest that was, unknown where none was.
    dearest = MeterAmount(
        usd=max((one.usd for one in sent if one.usd is not None), default=None),
        tokens=max((one.tokens for one in sent if one.tokens is not None), default=None),
    )
    return NOTHING_METERED.plus(*sent, *[dearest] * (len(each) - len(sent)), *[await ask_amount(one) for one in asks])


async def bench_origin(session: Session, origin_sp: JobSearchPoint, *, origin: OptSearchPoint) -> BenchPasses | None:
    if session.store.campaigns.live_cycle(session.campaign.root_hop) != session.hop:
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
    filed = session.store.campaigns.read(session.hop, ORIGIN_PAIRINGS)
    _pair_origins(session, passes, filed=filed if passes is held else ())
    return passes


def _pair_origins(session: Session, passes: BenchPasses, *, filed: Container[tuple[str, str]]) -> None:
    """As the line's origin bench pass banks, after its own line: its rows over each other campaign's origin pass
    on the same drawn bench rows and instrument, under this line's evaluator, filed once (`OriginBenchPairedRecord`):
    a later launch on the same pass leaves those *filed* as they stand.
    Of two lines, the one banking second reads the first's pass, so a comparison pairs no bench itself. An L4 seat
    files none: its siblings on its rows and instrument ran its own origin."""
    stores, evaluator = session.store, session.evaluator
    if stores.campaigns.inner:
        return
    drawn = drawn_partition(stores.campaigns, session.hop)
    if (own := bench_rows(stores, session.hop, drawn, passes, passes.origin.arm.key, evaluator)) is None:
        return
    pairs, part_id = _bench_pairs(session.hop, drawn, evaluator), evaluator.role("fitness").id
    walk = stores.campaigns.walk_campaigns(lifecycle="all")
    for campaign in walk.foldable:
        if campaign.campaign_id == session.hop.campaign_id or (campaign.campaign_id, part_id) in filed:
            continue
        theirs = walk.read(campaign.campaign_id, partial(drawn_partition, stores.campaigns, campaign.root_hop))
        if theirs is None:
            continue
        if (theirs.instrument_id, theirs.bench_rows) != (drawn.instrument_id, drawn.bench_rows):
            continue
        if (held := walk.read(campaign.campaign_id, partial(line_passes, stores, campaign))) is None:
            continue
        if (other := bench_rows(stores, campaign.root_hop, theirs, held, held.origin.arm.key, evaluator)) is not None:
            reading = pair_on_bench(pairs, other, own, sample_keys=passes.origin.sample_keys)
            append_record(
                OriginBenchPairedRecord(
                    other=campaign.campaign_id, part=evaluator.part("fitness"), part_id=part_id, reading=reading
                )
            )
    for campaign_id, fault in walk.unreadable.items():
        said = f"no origin was paired with {campaign_id}'s, which could not be read"
        append_record(RoundWarningRecord.handled("origin_unpaired", fault, said=said, round=None))


def live_cycle_run(stores: Stores, hop: CycleHop, *, ending: StopReason | None = None) -> LiveCycleRun:
    """*ending* is the closing run's own word, which its ledger says only once it closed."""
    # A pass holds the cycle too: only the loop's hold is a run still selecting. Its job says so, as
    # its phase cannot: a pass with a pause asked reads PAUSING.
    attached = stores.campaigns.run_state(hop).producer.attached
    passing = attached and (held := stores.campaigns.holder(hop)) is not None and held.scoring
    return LiveCycleRun(
        selecting=attached and not passing and ending is None,
        passing=passing,
        # The bracket, not the holder alone: `held-out` reads this under its own pass's job.
        pass_open=attached and LedgerIndex.of(stores.campaigns.ledger(hop)).view(BenchOpenFold),
        ending=ending or stores.campaigns.state(hop, CycleState.facts).stop_reason,
        standing=stores.campaigns.state(hop, CycleState.run_standing),
    )


def line_passes(stores: Stores, campaign: Campaign) -> BenchPasses | None:
    """The line's OWN ledgers: a root cut from another tree graded its prefix in another epoch."""
    return stores.campaigns.read(campaign.root_hop, BENCH_PASSES)


def cycle_bench(
    stores: Stores, at: CampaignCycle, *, ending: StopReason | None = None, grader: Evaluator | None = None
) -> BenchScore:
    """THE answer to what *at*'s line's bench is, at every door, under its reader's *grader* or its own resolution's. An
    ended line's is the one filed as it ended or by a held-out pass since; any other is graded here. Only the line's holder reads its passes."""
    campaign, hop = at.campaign, at.hop
    holder = stores.campaigns.live_cycle(campaign.root_hop)
    line = BenchLine(
        inner=stores.campaigns.inner,
        refused=_refused(stores, campaign),
        held_by=None if holder == hop else holder.cycle_id,
        run=live_cycle_run(stores, hop, ending=ending),
        files=CommandKind.HELD_OUT in filable(stores.identity),
    )
    passes = line_passes(stores, campaign) if line.held_by is None else None
    facts = stores.campaigns.state(hop, CycleState.facts)
    filed = None if line.held_by is not None or facts.final is None else facts.bench
    if filed is not None and (grader is None or grader.id == filed.evaluator_id):
        return filed.model_copy(update={"refusal": line.refusal(filed.bench_size, filed.state)})
    return _read_bench(stores, at, passes, grader, line)


def refuse_verify(stores: Stores, at: CampaignCycle) -> None:
    """What refuses `verify-candidate` on *at* now, its command and its offer alike, its admission's money included: it
    sends as a launch does. Read before the verify's own pass holds the cycle, so any pass's lock is one in flight."""
    refused = PassRefusal.INNER if stores.campaigns.inner else _refused(stores, at.campaign)
    if refused is None:
        run = live_cycle_run(stores, at.hop)
        refused = PassRefusal.IN_FLIGHT if run.passing else PassRefusal.SELECTING if run.selecting else None
    if refused is not None:
        raise DiagnosticError(PASS_REFUSAL_INFO[refused])
    admitted_budgets(stores, [resume_ask(stores, at)])


def _refused(stores: Stores, campaign: Campaign) -> PassRefusal | None:
    refused = campaign_refusal(stores, campaign)
    return None if refused is None else refused.refusal


def declare_line_bench(stores: Stores, at: CampaignCycle, *, ending: StopReason | None = None) -> BenchScore:
    """`cycle_bench`, filed as the cycle ledger's `bench_scored` line."""
    score = cycle_bench(stores, at, ending=ending)
    append_record(BenchScoredRecord(bench=score))
    return score


def skip_line_bench(stores: Stores, at: CampaignCycle) -> BenchScore:
    """The offer of *at*'s final test, declined on its ledger: a resume keeps it so, and sets nothing aside for it."""
    if not (score := cycle_bench(stores, at)).waits:
        raise ConflictError("No final test waits for an answer on this run, so there is none to skip.")
    unread = score.vs_origin.model_copy(update={"state": ReadingState.SKIPPED})
    skipped = score.model_copy(update={"state": ReadingState.SKIPPED, "offer": None, "vs_origin": unread})
    append(stores, at.hop, BenchScoredRecord(bench=skipped))
    return skipped
