"""The run context: a ``Launch``, what a door opened (its stores, backend client, read and bank); a
``Session``, that launch bound to one cycle, always, scoring under what its own resolution derives. A
fork is a new ``Session``. Init writes both frozen and nothing writes either after: a run's handles
ride its `run_scope.py::RunScope`, the cycle it entered its `open_cycle.py::enter_cycle`'s hold."""

import functools
from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from typing import Any, Self

from promptpotter.application.datasets.authored import RunnableDefinition
from promptpotter.application.datasets.loaders import numbered_rows, versioned
from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.application.pipeline_resolve import Resolution, drawn_partition, permitted_models
from promptpotter.application.run_phase_control import run_control
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank, BankFacts, Sample
from promptpotter.domain.bench import BankPartition
from promptpotter.domain.campaign import Campaign, CampaignCycle, Purpose, ceiling_meter
from promptpotter.domain.command_kinds import MINT_FRESH
from promptpotter.domain.cycle_line import CYCLE, last
from promptpotter.domain.cycle_paths import ArmKey, CycleHop, Subject
from promptpotter.domain.cycle_state import LINE_ASKED, RESOLVED_RUN, STANDING_ROSTER, CycleState
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.l4.cells import InnerCells, Seat
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import SELF_PAUSE_CAUSE, StopOutcome, stop_reason_outcome
from promptpotter.domain.pipeline_overlay import steers_disallowed_model
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.passes import FoldBasisRecord
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.records.run_wiring import BackendRevision, EvaluatorBoundRecord, PipelineRead
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.scoring import MAX_PASS_ROWS, MAX_SEAT_BENCH_ROWS
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import NOTHING_METERED, Budget, HeldBudget, KeySource, MeterAmount
from promptpotter.domain.spend_rows import MONEY_STOPS, StopSpend
from promptpotter.domain.stop import RunEnd
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.llm.spend_book import spend_counts
from promptpotter.infrastructure.llm.wallet import cells_paid_by
from promptpotter.infrastructure.run_scope import run_scope
from promptpotter.infrastructure.store.cycle_log import append, write_resolved_run
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, OperatorInputError
from promptpotter.shared.measurement_context import MeasurementRole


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


def root_source(stores: Stores, address: str) -> tuple[CampaignCycle, RoundArm | None]:
    """What a root's `from_` names: a campaign's own root, or a candidate of its line."""
    subject = Subject.parse_address(address)
    if subject.inside:
        raise OperatorInputError(f"{address} is an inner run's: it belongs to the run that spawned it")
    campaign = stores.campaigns.campaign(subject.campaign_id)
    if subject.candidate_id:
        named = RoundArm(round=subject.round or 0, arm=ArmKey(subject.candidate_id))
        return CampaignCycle(campaign, subject.cycle_id), named
    if subject.cycle_id not in ("", campaign.root_cycle_id):
        raise OperatorInputError(f"{address} is a fork, never a root: name its campaign, or a candidate of its line")
    return campaign.root_cycle, None


def read_before(stores: Stores, came_from: str | None) -> frozenset[str]:
    """The questions the run at *came_from* showed its writer or asked in a race, by `Sample.question_key`: its prompt
    was written from their answers."""
    if came_from is None:
        return frozenset()
    hop = root_source(stores, came_from)[0].hop
    drawn, asked = drawn_partition(stores.campaigns, hop), stores.campaigns.read(hop, LINE_ASKED)
    shown = {*drawn.shown_ids}
    return frozenset(s.question_key for s in drawn_bank(stores, drawn).samples if s.id in shown or s.key in asked)


def questions_read(stores: Stores, dataset: RunnableDefinition) -> frozenset[str]:
    """THE reading of what a search has read: what any act here filed as read, its campaign deleted since or not
    (`TenantDatasetStore.file_questions`), what *dataset*'s starting prompt quotes, and every row a search scored."""
    read = {row.question_key for row in numbered_rows(stores, dataset.source, "leaves_out")}
    for entry in stores.archive.list_all():
        bank = stores.tenant_datasets.bank(entry.dataset_hash)
        held = {row.key: row for row in bank.samples} if bank else {}
        for cell in (a.cell for a in stores.archive.population(entry) if a.role != MeasurementRole.BENCH):
            read.add(held.get(cell.sample_key, Sample(id=0, query=cell.query, ground_truth=None)).question_key)
    return stores.tenant_datasets.questions_filed() | read


@dataclass(frozen=True, kw_only=True)
class Launch:
    store: Stores
    backend_client: BackendClient[Connector]
    # Recorded whole by `record_resolved_run`, at the mint and at every opening (`open_cycle.py`).
    pipeline_read: PipelineRead
    # What init read of the backend's revision; `None` where its connector checks none.
    backend_revision: BackendRevision | None = None
    # The label's bank at init; a bound cycle's is the one it drew, never re-cut.
    bank: Bank
    # What *bank* tells its grader; a bound cycle's two-valued reading is what its draw filed.
    bank_facts: BankFacts
    # Ranked beside the bank's ground truths; empty where a connector owns the panel.
    answer_terms: tuple[str, ...] = ()
    dataset: RunnableDefinition
    # The L4 panel seat this launch runs (`inner/spawn.py::_laid_seat`); `None` for every other run.
    seat: Seat | None = None
    # What `on` bound (`wiring.py::bind_resolution`, an origin's bound values): it owns the schema; `None` until then.
    resolution: Resolution | None = None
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
        launch = {f.name: getattr(self, f.name) for f in fields(Launch)}
        return Session(
            **launch
            | {
                "bank": bank,
                "bank_facts": bank.facts(drawn.two_valued_observations),
                "resolution": None,
                "pipeline_read": self.pipeline_read if minted is None else self.pipeline_read.laying(minted.read.laid),
            },
            campaign=at.campaign,
            cycle_id=at.cycle_id,
            drawn=drawn.restored(bank.samples),
        )

    def on(self, res: Resolution) -> Self:
        """THE bind of a launch to *res*: its evaluator is proven here, where the resolution meets its
        connector, so a refused name raises before any spend reads it."""
        res.proven_evaluator()
        return replace(self, resolution=res)

    def framed(self, framing: TaskDecomposition) -> Self:
        """What its mint files as its campaign's framing (`MintLaid.framing`)."""
        laid = self.pipeline_read.laid.model_copy(update={"framing": framing})
        return replace(self, pipeline_read=self.pipeline_read.laying(laid))

    @property
    def framing(self) -> TaskDecomposition:
        return self.pipeline_read.laid.framing

    @property
    def bound_resolution(self) -> Resolution:
        if self.resolution is None:
            raise RuntimeError("this session is bound to no resolution: `bind_resolution` binds one.")
        return self.resolution

    @property
    def evaluator(self) -> Evaluator:
        return self.bound_resolution.evaluator

    @functools.cached_property
    def basis(self) -> FoldBasis:
        """What `evaluator`'s walks fold under on its chain, filed before their first row."""
        return FoldBasis(evaluator=self.evaluator.facts, chain=self.bound_resolution.chain)

    @property
    def optimizer(self) -> ManifestSelection:
        """What its resolution selected: a manifest edit lands at the next launch."""
        return self.bound_resolution.optimizer

    def cells_paid_by(self, *params: PipelineParams) -> KeySource:
        """Who pays the cells *params* send, on the keys the launch pays on (`RunScope.keys`)."""
        return cells_paid_by(self.store, run_scope().keys, self.bound_resolution.cell_places(*params))

    @property
    def measured_dataset(self) -> str:
        return self.dataset.name

    @property
    def dataset_said(self) -> str:
        return versioned(self.store, self.dataset.name, self.bank.dataset_hash)

    def max_pass_rows(self, kind: MeasurementRole) -> int:
        return MAX_SEAT_BENCH_ROWS if self.seat is not None and kind is MeasurementRole.BENCH else MAX_PASS_ROWS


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
            # The basis seated here too, so the round that closes the selection closes on it.
            append(self.store, self.hop, own, FoldBasisRecord(basis=self.basis))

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
        write_resolved_run(
            self.store,
            self.hop,
            self.pipeline_read,
            experiment=doc,
            panel_moved=moved,
            standing_refusal=refused,
            model_floors=self.bound_resolution.model_floors,
        )

    @functools.cached_property
    def locked_out(self) -> bool:
        """A fork of its line steers outside what its campaign permits (decisions.md § 0005)."""
        edits = [span.edit for span in self.bound_resolution.cycle.spans[1:] if span.edit]
        permitted = permitted_models(self.store, self.campaign) if edits else {}
        return any(steers_disallowed_model(permitted, edit) for edit in edits)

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
        """THE budget a running cycle reads: its last declared wiring's (`CycleState.limits`), its standing
        axes over it, so a moved cap reads one way at every reader."""
        wired = self.store.campaigns.state(self.hop, CycleState.limits)
        if wired is None:
            raise RuntimeError(f"a run's budget is read only past the wiring {self.hop} declares")
        return wired.over(self.store.campaigns.read_standing_budget(self.hop).budget)

    def run_grant(self) -> HeldBudget:
        """What admission granted the run's job (`Job.granted`), its cycle's holder from its START
        to its release."""
        held = self.store.campaigns.holder(self.hop)
        if held is None or held.job.granted is None:
            raise RuntimeError(f"a run reads its grant only while a granted job holds {self.hop}")
        return held.job.granted


def run_stop_record(
    session: Session,
    end: RunEnd,
    *,
    job_id: str | None,
    kept: MeterAmount = NOTHING_METERED,
    resume_holds: MeterAmount | None = None,
) -> RunPhaseRecord:
    """A run's stop as *end* words it on *session*'s books: a pause a ledger asked names its own
    cause and words; else a self-pause's row (`SELF_PAUSE_CAUSE`), else the end's, a ceiling's beside the cap that
    runs another cell and what the bench *kept* from the search. *job_id* is the run's job, named by its caller: a cut
    files its parent's stop once the job moved onto the fork."""
    budget, meter = session.store.campaigns.run_limits(session.at), ceiling_meter(session.purpose)
    assert budget is not None, "a run stops on the wiring it declared"
    # Its job's claim of the cycle at its purse, which its book reads live; none lands before admission's.
    held = None if job_id is None else session.store.campaigns.claim(session.hop, job_id)
    store = session.store
    cycle, campaign = spend_counts(store.campaigns, store.charges, session.hop, meter)
    spend = StopSpend(
        meter=meter,
        cycle=cycle,
        campaign=campaign,
        cap=Budget(usd=budget.usd, tokens=budget.tokens),
        purse=Budget() if held is None else held.bound.capping,
        resume_holds=resume_holds,
    )
    cause, detail = end.cause, end.detail
    if (axis := MONEY_STOPS.get(end.reason)) is not None:
        detail = f"{detail or spend.counted_words(axis, kept)}; {spend.raise_words()}"
    if stop_reason_outcome(end.reason) is StopOutcome.PAUSED:
        asked = run_control().take_pause()
        if asked is None:
            cause = SELF_PAUSE_CAUSE.get(end.reason, cause)
        else:
            cause, detail = asked
    return RunPhaseRecord.stop(end.reason, cause=cause, detail=detail, next_step=end.next_step, spend=spend)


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
    # By seat id, its bank as cut, past which an arm may ask no row (`spawn.py::_seat_campaign`).
    cuts: Mapping[str, BankPartition] = field(default_factory=dict)


def inner_spawn_of(session: Session) -> InnerSpawnContext:
    client = session.backend_client
    panel = client.workload.experiment if client.connector.self_optimization else None
    if panel is None:
        return InnerSpawnContext(stores=session.store)
    cells, definitions = panel.resolved(session.store)
    return InnerSpawnContext(session.store, cells, definitions, panel.cuts)
