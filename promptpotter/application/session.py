"""The run context: a ``Launch``, what a door opened (its stores, backend client, read and bank); a
``Session``, that launch bound to one cycle, always, scoring under what its own resolution derives. A
fork is a new ``Session``. Init writes both frozen and nothing writes either after: a run's handles
ride its `run_scope.py::RunScope`, the cycle it entered its `open_cycle.py::EnteredCycle`."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, fields, replace
from typing import Any, Self

from promptpotter.application.datasets.authored import RunnableDefinition
from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.application.pipeline_resolve import Resolution, drawn_partition
from promptpotter.application.run_phase_control import run_control
from promptpotter.application.scoring.classification import build_degradation_checks
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import BankPartition
from promptpotter.domain.campaign import Campaign, CampaignCycle, Purpose, ceiling_meter
from promptpotter.domain.command_kinds import MINT_FRESH
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import RESOLVED_RUN, RUN_LIMITS, STANDING_ROSTER
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.l4.cells import InnerCells, Seat
from promptpotter.domain.paired_reading import instrument_of
from promptpotter.domain.phases import SELF_PAUSE_CAUSE, StopOutcome, StopReason, stop_reason_outcome
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.passes import FoldBasisRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.records.run_wiring import BackendRevision, EvaluatorBoundRecord, PipelineRead
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.scoring import MAX_PASS_ROWS, MAX_SEAT_BENCH_ROWS
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import MONEY_AXES, Budget, HeldBudget, MeterAmount
from promptpotter.domain.spend_rollup import StopSpend
from promptpotter.domain.stop import RunEnd
from promptpotter.domain.strict_model import filed_dump
from promptpotter.domain.validators import StopRule
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.llm.spend_book import spend_counts
from promptpotter.infrastructure.store.read_model import Projection
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, OperatorInputError
from promptpotter.shared.measurement_context import MeasurementRole


@dataclass(frozen=True)
class EvaluatorSetup:
    """What a launch bound to *graded* grades under, built whole once per bind (`Launch.on`)."""

    graded: Resolution
    evaluator: Evaluator
    degradation_checks: tuple[StopRule, ...]
    # What `evaluator`'s walks fold under on the session's chain, filed before their first row.
    basis: FoldBasis


def _setup_of(graded: Resolution) -> EvaluatorSetup:
    """A refused proof raises here."""
    evaluator = graded.proven_evaluator()
    return EvaluatorSetup(
        graded=graded,
        evaluator=evaluator,
        degradation_checks=tuple(build_degradation_checks(graded.cycle.config)),
        basis=FoldBasis(evaluator=evaluator.facts, chain=graded.chain),
    )


def drawn_bank(stores: Stores, drawn: PartitionRecord, *, held: Bank | None = None) -> Bank:
    """THE read of the bank a cycle drew, *held* where it is that one, its answers a fixed set as the draw filed them,
    never as its definition states them since: a bank no longer held refuses."""
    stated = drawn.closed_labels is not None
    if held is not None and drawn.dataset_hash == held.dataset_hash:
        return held.stating(stated)
    bank = stores.tenant_datasets.bank(drawn.dataset_hash)
    if bank is None:
        raise ConflictError(
            f"a cycle drew bank {drawn.dataset_hash}, which is no longer held",
            code="campaign_roster_unreadable",
            next_acts=(MINT_FRESH,),
        )
    return bank.stating(stated)


@dataclass(frozen=True, kw_only=True)
class Launch:
    store: Stores
    backend_client: BackendClient[Connector]
    # Recorded whole by `record_resolved_run`, at the mint and at every `init_cycle`.
    pipeline_read: PipelineRead
    # What init read of the backend's revision; `None` where its connector checks none.
    backend_revision: BackendRevision | None = None
    # The label's bank at init; a bound cycle's is the one it drew, never re-cut.
    bank: Bank = field(default_factory=lambda: Bank.of(()))
    # What the panel's connector declares 0/1 at init; a bound cycle's is what its draw filed.
    two_valued_observations: frozenset[str] = frozenset()
    # Ranked beside the bank's ground truths; empty where a connector owns the panel.
    answer_terms: tuple[str, ...] = ()
    dataset_name: str | None = None
    # Where `dataset_name` resolved at init, read; `None` where a launch measures no definition.
    dataset: RunnableDefinition | None = None
    # The L4 panel seat this launch runs (`inner/spawn.py::_laid_seat`); `None` for every other run.
    seat: Seat | None = None
    # What `on` bound (`wiring.py::bind_resolution`, an origin's bound values): it owns the schema; `None` until then.
    bound_setup: EvaluatorSetup | None = None
    pipeline_params: PipelineParams = field(default_factory=PipelineParams)
    # Per running node, what keys its cells beside what it sends, never sent (`PipelineParams.keyed_by`).
    cell_identity: dict[str, dict[str, Any]] = field(default_factory=dict)

    def bound(self, at: CampaignCycle) -> Session:
        """The bank, its two-valued reading and the partition are what *at*'s chain drew, and the mint's own
        layers of the read what its mint laid: an account leaving the tier moves no minted run. Its resolution
        is *at*'s own, which `wiring.py::bind_resolution` binds, and its evaluator that one's."""
        hop = at.hop
        drawn = drawn_partition(self.store.campaigns, hop)
        bank = drawn_bank(self.store, drawn, held=self.bank)
        minted = self.store.campaigns.read(hop, RESOLVED_RUN)
        launch = {f.name: getattr(self, f.name) for f in fields(Launch) if f.name != "bound_setup"}
        return Session(
            **launch
            | {
                "bank": bank,
                "two_valued_observations": drawn.two_valued_observations,
                "pipeline_read": self.pipeline_read if minted is None else self.pipeline_read.laying(minted.read.laid),
            },
            campaign=at.campaign,
            cycle_id=at.cycle_id,
            drawn=drawn.restored(bank.samples),
        )

    def on(self, res: Resolution) -> Self:
        """THE bind of a launch to *res*: its evaluator is proven here, where the resolution meets its
        connector, so a refused name raises before any spend reads it."""
        return replace(self, bound_setup=_setup_of(res))

    def framed(self, framing: TaskDecomposition) -> Self:
        """What its mint files as its campaign's framing (`MintLaid.framing`)."""
        laid = self.pipeline_read.laid.model_copy(update={"framing": framing})
        return replace(self, pipeline_read=self.pipeline_read.laying(laid))

    @property
    def framing(self) -> TaskDecomposition:
        return self.pipeline_read.laid.framing

    @property
    def evaluator_setup(self) -> EvaluatorSetup:
        if self.bound_setup is None:
            raise RuntimeError("this session is bound to no resolution: `bind_resolution` binds one.")
        return self.bound_setup

    @property
    def bound_resolution(self) -> Resolution:
        return self.evaluator_setup.graded

    @property
    def optimizer(self) -> ManifestSelection:
        """What its resolution selected: a manifest edit lands at the next launch."""
        return self.bound_resolution.optimizer

    @property
    def measured_dataset(self) -> str:
        if not self.dataset_name:
            raise RuntimeError("session.dataset_name is unset — this session measures no dataset.")
        return self.dataset_name

    def max_pass_rows(self, kind: MeasurementRole) -> int:
        return MAX_SEAT_BENCH_ROWS if self.seat is not None and kind is MeasurementRole.BENCH else MAX_PASS_ROWS

    @property
    def instrument_id(self) -> str:
        return instrument_of(self.bank.dataset_hash, self.pipeline_params.keyed_by(self.cell_identity))


@dataclass(frozen=True, kw_only=True)
class Session(Launch):
    """A launch bound to one cycle (`Launch.bound`): it always has its campaign, cycle and draw."""

    campaign: Campaign
    cycle_id: str
    # What the bound cycle's chain drew.
    drawn: BankPartition

    def file_bound_origin(self) -> None:
        """Each ``rows=origin`` value the resolution holds and its ledger does not, filed once (`over_origin`)."""
        own = self.bound_resolution.cycle.spans[-1].bound
        if own is not None and own != self.store.campaigns.read(self.hop, last(EvaluatorBoundRecord, CYCLE)):
            self.store.campaigns.append(self.hop, own)
            # Seated here, so the round that closes the selection closes on it.
            self.store.campaigns.append(self.hop, FoldBasisRecord(basis=self.evaluator_setup.basis))

    def record_resolved_run(self) -> None:
        """The launch's roster, filed whole, and whether it moved off the standing one: equal documents
        did not; an L4 panel's is read as its seats resolve, the standing one read back through its model
        (a ledger its model refuses raises); one that no longer resolves files its refusal beside the move."""
        client = self.backend_client
        panel = client.workload.experiment
        doc = None if panel is None else filed_dump(panel)
        standing = self.store.campaigns.read(self.hop, STANDING_ROSTER)
        moved = standing is not None and doc not in (None, standing.experiment)
        refused = None
        if moved and standing is not None and client.connector.self_optimization:
            held: Any = client.connector.pinned(standing.experiment)
            try:
                was = held.measured_values(self.store)
            except OperatorInputError as err:
                refused = Refusal.of(err)
            else:
                moved = was != panel.measured_values(self.store)
        self.store.campaigns.write_resolved_run(
            self.hop,
            self.pipeline_read,
            experiment=doc,
            panel_moved=moved,
            standing_refusal=refused,
            model_floors=self.bound_resolution.model_floors,
        )

    def act(self, act: ArmAct) -> None:
        """decisions.md § 0005: the act is banked on the cycle, and every run it scores after is capped at B."""
        self.store.campaigns.act(self.hop, act)

    @property
    def campaign_id(self) -> str:
        return self.campaign.campaign_id

    @property
    def at(self) -> CampaignCycle:
        return CampaignCycle(self.campaign, self.cycle_id)

    @property
    def purpose(self) -> Purpose:
        return self.campaign.declaration.purpose

    @property
    def hop(self) -> CycleHop:
        """Derived, never stored: a ``cycle_id`` repeats across inner trees."""
        return CycleHop(campaign_id=self.campaign_id, cycle_id=self.cycle_id)

    @property
    def points(self) -> PointContext:
        return PointContext(schema=self.bound_resolution.chain, framing=self.framing, demo=self.drawn.demo)

    def run_budget(self) -> Budget:
        """THE budget a running cycle reads: its last declared wiring's (`RUN_LIMITS`), its standing
        axes over it, so a moved cap reads one way at every reader."""
        wired = self.store.campaigns.read(self.hop, RUN_LIMITS)
        if wired is None:
            raise RuntimeError(f"a run's budget is read only past the wiring {self.hop} declares")
        return wired.budget.over(self.store.campaigns.read_standing_budget(self.hop).budget)

    def run_grant(self) -> HeldBudget:
        """What admission granted the run's job (`Job.granted`), its cycle's holder from its START
        to its release."""
        held = self.store.campaigns.holder(self.hop)
        if held is None or held.job.granted is None:
            raise RuntimeError(f"a run reads its grant only while a granted job holds {self.hop}")
        return held.job.granted


def run_stop_record(
    session: Session, end: RunEnd, *, job_id: str | None, resume_holds: MeterAmount | None = None
) -> RunPhaseRecord:
    """A run's stop as *end* words it on *session*'s books: a pause a ledger asked names its own
    cause and words; else a self-pause's row (`SELF_PAUSE_CAUSE`), else the end's, a ceiling's beside the cap that
    runs another cell. *job_id* is the run's job, named by its caller: a cut files its parent's stop once the job
    moved onto the fork."""
    limits = session.store.campaigns.run_limits(session.at)
    assert limits is not None, "a run stops on the wiring it declared"
    meter, budget = ceiling_meter(session.purpose), limits.budget
    # Its job's claim of the cycle at its share, which its book reads live; none lands before admission's.
    held = None if job_id is None else session.store.campaigns.claim(session.hop, job_id)
    store = session.store
    cycle, campaign = spend_counts(store.campaigns, store.charges, session.hop, meter)
    spend = StopSpend(
        meter=meter,
        cycle=cycle,
        campaign=campaign,
        cap=Budget(usd=budget.usd, tokens=budget.tokens),
        share=Budget() if held is None else held.bound.only(MONEY_AXES),
        resume_holds=resume_holds,
    )
    cause, detail = end.cause, end.detail
    if end.reason in (StopReason.SPEND_BUDGET, StopReason.TOKEN_BUDGET):
        detail = f"{detail or spend.counted_words()}; {spend.raise_words()}"
    if stop_reason_outcome(end.reason) is StopOutcome.PAUSED:
        asked = run_control().take_pause()
        if asked is None:
            cause = SELF_PAUSE_CAUSE.get(end.reason, cause)
        else:
            cause, detail = asked
    return RunPhaseRecord.stop(end.reason, cause=cause, detail=detail, spend=spend)


@dataclass(frozen=True)
class InnerSpawnContext:
    """An L4 outer's spawn, the session's and constant over its line: the session's scope lays it on its client's
    workload (`scoring_scope.py::session_scope`), which hands it each cell the connector runs. Which cycle asks is
    the scope's control's, read at the cell (`RunControl.around_spawn`), so a fork moves it by re-arming."""

    # The spawner's, so a cell resolves its dataset where the spawner does and its inner tree is built
    # by the one builder (`stores.py::inner_tree`), on the REAL shared root.
    stores: Stores
    # Resolved ONCE at publish: a per-cell read lets an edit split one run's cells.
    cells: InnerCells | None = None
    # Each seat dataset's definition, read with the cells: a seat's session opens on it.
    definitions: Mapping[str, RunnableDefinition] = field(default_factory=dict)
    # By seat id, its search split's rows, which an arm may not draw past (`spawn.py::_seat_campaign`).
    search_rows: Mapping[str, int] = field(default_factory=dict)


def inner_spawn_of(session: Session) -> InnerSpawnContext | None:
    """``None`` is a run measuring no definition."""
    if session.dataset is None:
        return None
    client = session.backend_client
    panel = client.workload.experiment if client.connector.self_optimization else None
    if panel is None:
        return InnerSpawnContext(stores=session.store)
    cells, definitions = panel.resolved(session.store)
    return InnerSpawnContext(session.store, cells, definitions, panel.search_rows)


# What every cycle a run enters projects past its dashboard's checkout, in the order its line reaches them, the
# line's readout first (on the session, its sink and the parent readout a fork's continues): completed by
# registration (`maintenance/landing.py::complete_registries`), so run init imports none of the layers that own them.
type LineReadout = Callable[[Session, Callable[[str], None] | None, Projection | None], Projection]
_CYCLE_PROJECTIONS: list[tuple[LineReadout, tuple[Callable[[Session], Projection], ...]]] = []


def project_every_cycle(readout: LineReadout, *made: Callable[[Session], Projection]) -> None:
    _CYCLE_PROJECTIONS[:] = [(readout, made)]


def cycle_projections() -> tuple[LineReadout, tuple[Callable[[Session], Projection], ...]]:
    if not _CYCLE_PROJECTIONS:
        raise RuntimeError("a cycle's projections are read before the landing registered them")
    return _CYCLE_PROJECTIONS[0]
