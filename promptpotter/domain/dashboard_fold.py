"""`dashboard.json`'s state: a part of `cycle_state.py::CycleState`, so the dashboard folds nothing
of its own; `CycleState.dashboard` composes it with the rounds, arms and holds the state stands."""

from collections.abc import Mapping, Sequence
from typing import get_args

from pydantic import ConfigDict, Field

from promptpotter.domain.arms import Concluded, arm_name
from promptpotter.domain.backend import BackpressureReading
from promptpotter.domain.bench import BenchColumn, BenchReading
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.dashboard_rows import (
    ArmSends,
    DashboardCandidate,
    DashboardSample,
    LaunchedCell,
    LiveCandidate,
    RoundHealth,
    ServedArm,
    ServedRound,
    VerificationMark,
    precision_verdict,
    sample_movements,
    sample_status,
)
from promptpotter.domain.fitness_fold import FoldBasis, role_level
from promptpotter.domain.l4.proxies import panel_precision
from promptpotter.domain.narration import Narration, row_basis
from promptpotter.domain.origin_panel import line_by_individual
from promptpotter.domain.paired_reading import ArmKey, ArmName
from promptpotter.domain.phase_acts import MeasureOpened, PassOpened, ProposeOpened, RowsRan, StepOpened
from promptpotter.domain.phases import CampaignPhase, RunPhase
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.llm_calls import LLMCallRecord, LLMCallStartRecord
from promptpotter.domain.records.passes import CellBeatRecord, PassGradedRecord, SampleScoredRecord, SampleStartedRecord
from promptpotter.domain.records.provider import BackendWarningRecord, FlightRecord, FlightWaiting
from promptpotter.domain.records.rounds import ArmRecord, RoundClosedRecord, line_standing
from promptpotter.domain.records.run_phase import Ended, ErrorRecord, PhaseRecord, RunPhaseRecord
from promptpotter.domain.records.run_wiring import BackendRevision, BenchOpenFold, DefaultsDrift, RunWiringRecord
from promptpotter.domain.round import Election, Round
from promptpotter.domain.round_audit import NodeBlock
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.ruler import LevelSeries
from promptpotter.domain.run_standing import RunStanding
from promptpotter.domain.scoring import (
    GradedCell,
    GradedParts,
    SampleStatus,
    graded_answer,
    ground_truth_text,
    is_verifier_graded,
)
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.verification import NoiseBand, VerifyReading
from promptpotter.shared.measurement_context import MeasurementRole


def _trim(text: str, n: int) -> str:
    t = str(text or "").replace("\n", " ").strip()
    return t if len(t) <= n else t[: n - 1] + "…"


def sample_row(position: int, cell: GradedCell, parts: GradedParts) -> DashboardSample:
    facts, grade = cell.facts, cell.grade
    cost_s = facts.cost_s
    status: SampleStatus = sample_status(cell, parts)
    fitness = grade.parts.get(parts.fitness)
    # A verifier-graded row's `predicted` is the `NO_RESULT` sentinel: served EMPTY, not as an answer.
    ground_truth = _trim(facts.ground_truth, 20)
    graded_by_verifier = is_verifier_graded(ground_truth)
    account = TokenAccount.from_step_tokens(facts.pipeline.step_tokens)
    return DashboardSample(
        position=position,
        sample_key=facts.sample_key,
        status=status,
        fitness=fitness if isinstance(fitness, float) else None,
        terminal_node=facts.pipeline.terminal_node,
        cached=facts.cached,
        cost_s=None if cost_s is None else round(cost_s, 2),
        predicted="" if graded_by_verifier else _trim(graded_answer(facts, grade) or "", 28),
        ground_truth=ground_truth,
        ground_truth_text=ground_truth_text(ground_truth),
        query=_trim(facts.query, 42),
        input_tokens=account.input if account else None,
        output_tokens=account.output if account else None,
        cache_read_tokens=account.cache_read if account else None,
    )


def build_candidate_rows(
    narration: Narration,
    announced: list[ArmKey],
    round_num: int,
    election: Election | None,
    open_cells: dict[ArmKey, list[int]],
    sends: ArmSends,
) -> list[LiveCandidate]:
    """The narration's live round: each arm it announced at *round_num*, with the cells it walked."""
    rows: list[LiveCandidate] = []
    for key in announced:
        if not (arm := narration.state(round_num, key)).role.is_proposal:
            continue
        reading = Round.read_arm(
            round_num,
            key,
            arm,
            fold=narration.fold(round_num, key),
            caught=len(narration.caught(round_num, key)),
            election=election,
        ).launches(sends.unreplayed(round_num, key))
        parts, tape = narration.tape(round_num, key)
        rows.append(
            LiveCandidate(
                **dict(ServedArm.of(reading, arm, None)),
                pipeline_overlay=arm.overlay,
                samples=[sample_row(slot, cell, parts) for slot, cell in tape],
                open_cells=open_cells.get(key, []),
            )
        )
    return rows


def _selection(close: RoundClosedRecord) -> list[int]:
    arms = close.cells
    longest = arms[max(arms, key=lambda k: (len(arms[k]), k))] if arms else []
    return list(dict.fromkeys(close.positions[cell.key] for cell in longest))


def served_rounds(
    closes: Sequence[RoundClosedRecord],
    series: LevelSeries | None,
    bench: Mapping[int, BenchReading],
    narration: Narration,
    rows_ran: Mapping[int, RowsRan],
    sends: ArmSends,
    regraded: Mapping[int, Mapping[str, str]],
) -> list[ServedRound]:
    """*closes* as a dashboard serves them, each candidate read on the line's origin panel, the
    *bench* reading of its round where its point is the one benched, its leader's precision
    on the outer cells it and the origin hold (`narration.py::Narration.outer`), how its rows ran, and
    where a fork's own evaluator (*regraded*, the parts it lays by its cut) parts the series."""
    ordered = sorted(closes, key=lambda r: r.round)
    head = ordered[0].election if ordered and ordered[0].round == 0 else None
    origin = () if head is None else narration.outer(0, head.ended_on)
    line = line_by_individual(ordered[-1].origin_panel if ordered else None)
    served: list[ServedRound] = []
    previous: Sequence[int] = ()
    seen: set[int] = set()
    for close in ordered:
        selection = _selection(close)
        movement = sample_movements(selection, previous, seen)
        if selection:
            previous = selection
            seen.update(selection)
        election, benched = close.election, bench.get(close.round)
        ending, leading = election.ending, election.leading
        held = election.adopted if ending.moves_line else None
        precision = (
            None
            if leading is None or ending is RoundEnding.ADOPTED
            else panel_precision(narration.outer(close.round, leading), origin)
        )
        readings = [
            r.on_line(line).launches(sends.unreplayed(close.round, r.arm.key))
            for r in close.arm_readings()
            if r.role.is_proposal
        ]
        served.append(
            ServedRound(
                round=close.round,
                leading=None if leading is None else arm_name(leading, close.arms[leading], close.round),
                ending=ending,
                advance=election.advance,
                crown=election.crown,
                decided_on=None if election.deciding_pair is None else election.deciding_pair.decided_text,
                candidates=[
                    DashboardCandidate(
                        reading=reading
                        if benched is None or reading.arm.key != benched.arm.key
                        else reading.model_copy(update={"bench": benched})
                    )
                    for reading in readings
                ],
                selection=selection,
                health=RoundHealth.of(close),
                origin_panel=close.origin_panel,
                panel_precision=precision,
                optimizer_facts=close.optimizer_facts,
                panel_precision_verdict=None if precision is None else precision_verdict(precision),
                selection_movement=movement,
                measured=sorted(set(selection)),
                hold_up=None if series is None or held is None else series.hold(close.round, held.round),
                hold_withheld=None if series is None or held is None else series.withholding(close.round, held.round),
                remainder=None,
                rows_ran=rows_ran.get(close.round),
                # A fork cut at the origin parts nothing: no round stands before it.
                regraded=_regraded_said(close.round, regraded[close.round])
                if close.round and close.round in regraded
                else None,
            )
        )
    return served


def _regraded_said(cut: int, laid: Mapping[str, str]) -> str:
    parts = ", ".join(f"`{name}` = `{text}`" for name, text in laid.items())
    return (
        f"From round {cut} this line is graded under {parts}. The rounds before it keep the grades they closed on, "
        "so a number before it compares with none after."
    )


class WaitingOn(StrictModel):
    """The cell the producer's open call holds, worded once by `served_dashboard.py::held_call`."""

    label: str | None = Field(description="The owning arm's label; null for a pass no arm owns.")
    position: int


class ActiveNode(StrictModel):
    """The optimizer's node running now: a target's calls land on its own ledger, never this one."""

    node: str


class CurrentRound(StrictModel):
    """The round in flight, rebuilt whole on every persist."""

    round: int = 0
    measurement_node: str = Field(description="The optimizer node every scoring pass of the run runs as.")
    inner: CycleHop | None = Field(default=None, description="The inner cycle an open L4 cell runs, or null.")
    candidates: list[LiveCandidate] = Field(default_factory=list)
    nodes: dict[str, list[NodeBlock]] = Field(default_factory=dict)

    def served(self, spent: SpendRollup | None) -> CurrentRound:
        """Each candidate with its own bill so far off the round's calls (`ServedRound.served`)."""
        candidates = [c.model_copy(update={"reading": c.reading.served(None, spent)}) for c in self.candidates]
        return self.model_copy(update={"candidates": candidates})

    def spend_lines(self) -> list[str]:
        """Each candidate's own bill so far: the terminal's rendering."""
        return [f"round {self.round} in flight", *(c.spend_line("no bill read") for c in self.candidates)]


class DashboardFacts(StrictModel):
    model_config = ConfigDict(validate_assignment=False)

    # ``-1`` until the first record lands; the SSE snapshot parks its tail one past it.
    at_offset: int = -1

    # Where the loop is: the phase it last entered; a stop is the served `stop`.
    phase: CampaignPhase = CampaignPhase.INIT

    round: int = 0

    # Its verify readings and bills are the serving seam's (`ServedRound.served`), as the live round's are.
    rounds: list[ServedRound] = Field(default_factory=list)

    composite_formula: str | None = None
    # The readers' choice of parts (`CampaignConfig.graded_parts`), off the basis the ledger last filed.
    graded_parts: GradedParts | None = None
    display_metric: BenchColumn

    recent_backend_warnings: list[BackendWarningRecord] = Field(default_factory=list)

    current_query_payload: str | None = None

    backpressure: BackpressureReading | None = None
    measured_unit: MeasuredUnit

    defaults_drift: DefaultsDrift | None = Field(
        default=None,
        description="Set where a leaf the optimizer's manifest laid, or another part of the "
        "treatment the campaign's declaration is a delta over, moved since the launch before, under an unchanged "
        "origin: this launch runs today's values. Filed at the launch it moved alone. `bench` or `manifest` null: "
        "the launch before filed no values, so what moved is unknown.",
    )
    backend_revision: BackendRevision | None = Field(
        default=None,
        description="What this launch read of the backend's revision beside the one its connector "
        "expects; `None` where the connector checks none. A drift is served, never refused.",
    )

    current_round: CurrentRound


class LiveDashboard(DashboardFacts):
    # Says "running" forever after a kill: the answer is ``ServedDashboard.run_phase``.
    declared_phase: RunPhase = RunPhase.RUNNING
    optimizer_step: str | None = None  # served only as `ServedDashboard.pausing_note`
    # A FAILED stop's failure, else absent: served only as the run's pinned `said` row.
    error: ErrorRecord | None = None
    # The cycle entry serves both (`CycleEntryFacts.standing` / `elects_on`); the file keeps them.
    run_standing: RunStanding | None = None
    elects_on: str
    # Served only as `ServedDashboard.active`, where the cycle is appending.
    active: ActiveNode | None = None
    # The cell the open call holds; served only as `ServedDashboard.held_call`.
    waiting_on: WaitingOn | None = None
    waiting_since: float | None = None

    # The look-ahead gauge, served only as `ServedDashboard.lookahead`.
    sample_lookahead_discards: int = 0
    in_flight: int = 0
    lookahead_allowed: int = 0
    # Between phases it is the NEXT round's.
    lookahead_most: int = 0
    # ``None``: no book binds.
    lookahead_affordable: int | None = None
    cell_reserve_usd: float | None = None
    # `1` says the look-ahead control does not apply.
    max_cells_in_flight: int
    # The look-ahead's ceiling between phases; served only as `lookahead_most`.
    round_walk_cells_ceiling: int
    # Each arm's latest verify and bench pass, in flight or ended; served on its `LineArm`.
    verification: list[VerificationMark] = Field(default_factory=list)
    # How many lines moved what `rounds` serves (a close, a graded pass, a line moving a closed arm's sends): the
    # closed series' stamp, in no checkout.
    series_moves: int = Field(default=0, exclude=True)

    def orphaned(self, spare: MeasurementRole | None = None) -> list[VerificationMark]:
        """The passes, each still running and not of kind *spare* ended stopped: its process is gone ungraded."""
        return [
            mark.orphaned() if mark.state == "running" and mark.kind != spare else mark for mark in self.verification
        ]

    def unfiled(self) -> int | None:
        """`current_round` while no round file holds it: the one answer every served read asks."""
        current = self.current_round.round
        return None if any(r.round == current for r in self.rounds) else current

    def round_closed(self) -> bool:
        """`current_round` lingers after its close: closed once `rounds` holds it with rows."""
        return any(r.round == self.current_round.round and r.candidates for r in self.rounds)

    @classmethod
    def declared(cls, wiring: RunWiringRecord) -> LiveDashboard:
        return cls(
            current_round=CurrentRound(measurement_node=wiring.measurement_node),
            round_walk_cells_ceiling=wiring.round_walk_cells_ceiling,
            display_metric=wiring.display_metric,
            elects_on=wiring.elects_on,
            max_cells_in_flight=wiring.max_cells_in_flight,
            measured_unit=wiring.measured_unit,
            defaults_drift=wiring.defaults_drift,
            backend_revision=wiring.backend_revision,
        )


_MEASURING_PHASES = frozenset({CampaignPhase.ORIGIN, CampaignPhase.MEASURE, CampaignPhase.BENCH, CampaignPhase.VERIFY})

# The kinds the dashboard's state reads beside the rest of the cycle's.
_Dashboarded = (
    RunWiringRecord
    | RunPhaseRecord
    | BackendWarningRecord
    | PhaseRecord
    | PassGradedRecord
    | RoundClosedRecord
    | ArmRecord
    | SampleStartedRecord
    | SampleScoredRecord
    | FlightRecord
    | LLMCallStartRecord
    | CellBeatRecord
    | LLMCallRecord
)
_DASHBOARDED = get_args(_Dashboarded)


def _launched(record: SampleStartedRecord | SampleScoredRecord) -> LaunchedCell:
    return record.round, record.individual_id, record.role, record.position


def _opened(kind: MeasurementRole, arm: ArmName, rows: int) -> VerificationMark:
    return VerificationMark(kind=kind, arm=arm, state="running", rows=rows, scored=0, level=None, failed_as=None)


class DashboardFold:
    """What `dashboard.json` reads beside the rounds, arms and holds its `CycleState` stands: no
    state stands before the first `RunWiringRecord`, so what lands earlier waits."""

    def __init__(self) -> None:
        # Each with the live round it arrived under.
        self._unwired: list[tuple[_Dashboarded, int]] | None = []
        self._bench = BenchOpenFold()
        # The loop's own place, and the place inside the open bench bracket: the phase shown is the one
        # the bracket's fold picks (`_show`), so a bracket's exit, or the wiring closing a dead one, restores nothing.
        self._loop: tuple[CampaignPhase, str | None]
        self._in_bench: tuple[CampaignPhase, str | None] = (CampaignPhase.BENCH, None)
        # How each round's rows ran, its last measure's: every launch keeps it, an entry (a rewind, a fork's
        # cut) displaces the round it enters and every later one (`enter`).
        self._rows_ran: dict[int, RowsRan] = {}
        # Each arm's launch lines not answered replayed: no launch resets it, no entry displaces it.
        self._sends = ArmSends()
        self.state: LiveDashboard
        self._launch()

    def _launch(self) -> None:
        # By (individual, position): each open cell's query, arm, and whether it went out armed.
        self._open_samples: dict[tuple[str, int], tuple[str, ArmKey | None, bool]] = {}
        # The launch declared its end: no phase it enters past that moves the loop.
        self._ended = False
        # The open bench or verify bracket's rows so far.
        self._pass_rows: list[GradedCell] = []
        self._flight: tuple[int, int, int] = (0, 0, 0)
        self._affordable: int | None = None
        self._cell_reserve_usd: float | None = None
        self._waiting: FlightWaiting | None = None
        # Each open call's node by call id, and each open phase's node by phase, oldest first.
        self._open_calls: dict[str, str] = {}
        self._open_phases: dict[str, str] = {}
        self._inner: CycleHop | None = None

    def feed(self, record: CycleRecord, live: int, basis: FoldBasis | None) -> None:
        """*record*, after its `CycleState`'s other parts took it, under its *live* round."""
        if not isinstance(record, _DASHBOARDED):
            return
        if self._unwired is not None:
            if not isinstance(record, RunWiringRecord):
                self._unwired.append((record, live))
                return
            self.state = LiveDashboard.declared(record)
            # Folded under the state it opens: a check-in bills its cycle before Start.
            unwired, self._unwired = self._unwired, None
            for held, then in unwired:
                self._take(held, then, basis)
        self._take(record, live, basis)

    def _take(self, record: _Dashboarded, live: int, basis: FoldBasis | None) -> None:
        was_open = self._bench.value()
        if isinstance(record, PhaseRecord | RunWiringRecord):
            self._bench.feed(record)
        match record:
            case RunWiringRecord():
                self._wiring(record)
            case RunPhaseRecord():
                self._run_phase(record)
            case BackendWarningRecord():
                warned = [*self.state.recent_backend_warnings, record][-10:]
                self.state.recent_backend_warnings = warned
            case PhaseRecord():
                self._phase(record, was_open, live)
            case PassGradedRecord():
                self._pass_graded(record)
            case RoundClosedRecord():
                self.state.series_moves += 1
            case ArmRecord():
                self._arm(record, live)
            case SampleStartedRecord():
                self._sends_moved(self._sends.started(_launched(record)), record, live)
                self._open_samples[record.individual_id, record.position] = (
                    record.query_preview,
                    record.arm,
                    record.sample_lookahead > 1 or record.sample_abreast != 1,
                )
            case SampleScoredRecord():
                self._sample_scored(record, live, basis)
            case FlightRecord():
                self._flight = (record.out, record.allowed, record.most)
                self._affordable = record.affordable
                self._cell_reserve_usd = record.cell_usd
                self._waiting = record.waiting
            case LLMCallStartRecord():
                self._open_calls[record.call_id] = record.node
            case CellBeatRecord():
                if record.inner is not None:
                    self._inner = record.inner
            case LLMCallRecord():
                self._open_calls.pop(record.call_id, None)

    def _show(self) -> None:
        self.state.phase, self.state.optimizer_step = self._in_bench if self._bench.value() else self._loop

    def _wiring(self, record: RunWiringRecord) -> None:
        # What each launch declares, and clears of what the last left.
        declared = LiveDashboard.declared(record)
        for name in (*declared.model_fields_set, "phase", "optimizer_step"):
            setattr(self.state, name, getattr(declared, name))
        self.state.verification = self.state.orphaned()
        self._loop = (self.state.phase, self.state.optimizer_step)
        self._sends.wired()
        self._launch()

    def _run_phase(self, record: RunPhaseRecord) -> None:
        if self.state.declared_phase == record.state.run_phase:
            return
        self.state.declared_phase = record.state.run_phase
        self._ended = isinstance(record.state, Ended) or self._ended

    def enter(self, rnd: int) -> None:
        """The fold entered *rnd* (a fork's mint enters its cut): it and every later round have run no
        rows until a measure opens in them again."""
        self._rows_ran = {n: rows for n, rows in self._rows_ran.items() if n < rnd}

    def _phase(self, record: PhaseRecord, was_open: bool, live: int) -> None:
        s = self.state
        act = record.act
        if self._bench.value() and not was_open:
            # Stopped included: `held-out` opens a pass outside any run, and the loop's place stands under it.
            self._in_bench = (CampaignPhase.BENCH, None)
        elif record.step == "enter" and not self._ended:
            # An optimizer's own phase (its llm node's) leaves the loop where it is, naming its step.
            phase = CampaignPhase(record.phase) if record.phase in CampaignPhase else s.phase
            place = (phase, act.activity if isinstance(act, StepOpened) else None)
            if self._bench.value():
                self._in_bench = place
            else:
                self._loop = place
        self._show()
        if isinstance(act, PassOpened):
            self._pass_rows = []
            self._mark(_opened(act.verification, act.arm, act.rows))
        if isinstance(act, MeasureOpened):
            self._rows_ran[live] = act.rows
        self._open_phases.pop(record.phase, None)
        if record.step == "enter" and (node := self._phase_node(record)) is not None:
            self._open_phases[record.phase] = node
        if record.phase == CampaignPhase.VERIFY and record.step == "exit":
            # A verify or a noise floor is graded inside its bracket; a bench pass after it.
            s.verification = s.orphaned(spare=MeasurementRole.BENCH)

    def _pass_graded(self, record: PassGradedRecord) -> None:
        self.state.series_moves += 1
        taken = record.verification
        opened = _opened(taken.kind, taken.arm, len(taken.sample_keys))
        match read := record.reading:
            case None:
                ended = opened.ended(scored=len(taken.cells), level=None, failed_as=record.state)
            case BenchReading():
                ended = opened.ended(scored=read.n, level=read.level, failed_as=None)
            case VerifyReading(fresh=fresh):
                ended = opened.ended(scored=fresh.n, level=fresh.fitness, failed_as=None)
            case NoiseBand(fresh_fitness=fitness):
                # Its rows are every rescore's, as its bracket opened them.
                ended = _opened(taken.kind, taken.arm, len(taken.cells)).ended(
                    scored=len(taken.cells), level=fitness, failed_as=None
                )
        self._mark(ended)

    def _arm(self, record: ArmRecord, live: int) -> None:
        if record.round != live:
            return
        # A walk ending: its sample launched INTO an armed window is a discard; one left open
        # unarmed failed on its own. Another walk's open cells are still its own to take.
        if isinstance(record.state, Concluded):
            ended = [k for k, (_, arm, _) in self._open_samples.items() if arm == record.arm]
            self.state.sample_lookahead_discards += sum(1 for k in ended if self._open_samples.pop(k)[2])

    def _mark(self, mark: VerificationMark) -> None:
        held = [m for m in self.state.verification if (m.kind, m.arm.key) != (mark.kind, mark.arm.key)]
        self.state.verification = [*held, mark]

    def _sends_moved(self, moved: bool, record: SampleStartedRecord | SampleScoredRecord, live: int) -> None:
        # A line moving a closed arm's sends (a pass's, or one off the live round) moves the closed series.
        if moved and (record.arm is None or record.round != live):
            self.state.series_moves += 1

    def _sample_scored(self, record: SampleScoredRecord, live: int, basis: FoldBasis | None) -> None:
        self._sends_moved(self._sends.scored(_launched(record), cached=record.result.facts.cached), record, live)
        self._open_samples.pop((record.individual_id, record.position), None)
        # A beat names no cell: an inner run still open names itself again on its next beat.
        self._inner = None
        # A pass no arm walks (a bench pass, a verify) moves the run's scalars; an arm's row is the narration's.
        if record.arm is not None:
            return
        for held in self.state.verification:
            if held.state == "running" and held.kind == record.role.value and held.arm.key == record.individual_id:
                self._pass_rows.append(record.result)
                sheet = row_basis(basis, record).sheet(self._pass_rows)
                self._mark(held.scored_one(role_level("fitness", sheet)))
                return

    def _label(self, key: ArmKey, narration: Narration, live: int) -> str:
        if key not in narration.announced(live):
            return ""
        return arm_name(key, narration.state(live, key), live).label

    def _phase_node(self, record: PhaseRecord) -> str | None:
        """The node a phase runs as it opens: its act's, or the measurement node for a scoring pass."""
        match record.act:
            case ProposeOpened(node=node) | StepOpened(node=node):
                return node
        measuring = record.phase in _MEASURING_PHASES
        return self.state.current_round.measurement_node if measuring else None

    def composed(
        self,
        narration: Narration,
        at_offset: int,
        rounds: dict[int, RoundClosedRecord],
        series: LevelSeries | None,
        live: int,
        *,
        formula: str | None,
        graded_parts: GradedParts | None,
        error: ErrorRecord | None,
        nodes: dict[str, list[NodeBlock]],
        bench: Mapping[int, BenchReading],
        regraded: Mapping[int, Mapping[str, str]],
    ) -> LiveDashboard | None:
        """A snapshot, ``None`` before the first wiring (a check-in still authoring its origin): the
        fold replaces a field, never changes one in place, so what it shares stands. The keywords
        are what its `CycleState` folds: the live round's node calls, each round's bench and where an
        evaluator parts the series."""
        if self._unwired is not None:
            return None
        s = self.state
        idle = (0, 0, s.round_walk_cells_ceiling)
        in_flight, allowed, most = self._flight if any(self._flight) else idle
        waiting_on: WaitingOn | None = None
        waiting_since: float | None = None
        w = self._waiting
        opened = None if w is None else self._open_samples.get((w.individual_id, w.position))
        if w is not None and opened is not None:
            label = None if (arm := opened[1]) is None else self._label(arm, narration, live)
            waiting_on = WaitingOn(label=label, position=w.position)
            waiting_since = w.since
        oldest = next(iter(self._open_samples.values()), None)
        # Every node on this ledger is the optimizer's: a target's calls land on its own ledger.
        active = [*self._open_calls.values()] or [*self._open_phases.values()]
        open_cells: dict[ArmKey, list[int]] = {}
        for (_, position), (_, arm, _) in self._open_samples.items():
            if arm is not None:
                open_cells.setdefault(arm, []).append(position)
        current = CurrentRound(
            round=live,
            measurement_node=s.current_round.measurement_node,
            inner=self._inner,
            candidates=build_candidate_rows(
                narration,
                narration.announced(live),
                live,
                None if (close := rounds.get(live)) is None else close.election,
                open_cells,
                self._sends,
            ),
            nodes=nodes,
        )
        return s.model_copy(
            update={
                "round": live,
                "composite_formula": formula,
                "graded_parts": graded_parts,
                "error": error,
                "rounds": served_rounds(
                    list(rounds.values()), series, bench, narration, self._rows_ran, self._sends, regraded
                ),
                "run_standing": line_standing(rounds),
                "at_offset": at_offset,
                "current_round": current,
                "active": ActiveNode(node=active[-1]) if active else None,
                "current_query_payload": oldest[0] if oldest else None,
                "in_flight": in_flight,
                "lookahead_allowed": allowed,
                "lookahead_most": most,
                "lookahead_affordable": self._affordable,
                "cell_reserve_usd": self._cell_reserve_usd,
                "waiting_on": waiting_on,
                "waiting_since": waiting_since,
                # The field holds one sender: the episode that has held longest.
                "backpressure": narration.longest_hold,
            }
        )
