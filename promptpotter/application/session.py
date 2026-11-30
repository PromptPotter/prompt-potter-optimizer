"""The run context at its two spans: a ``Launch``, what a door opened (its stores, backend client,
read and bank) and the ``LaunchSpan`` its process moves; a ``Session``, that launch bound to one
cycle, always, and the ``SessionState`` its runner moves. A fork is a new ``Session`` on the same
launch span. Init writes both frozen; the runner writes only their spans."""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from copy import copy
from dataclasses import dataclass, field, fields, replace
from typing import Any

from promptpotter.application.datasets.authored import RunnableDefinition
from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.application.pipeline_resolve import Resolution, drawn_partition
from promptpotter.application.run_phase_control import FlightGauge, ProducerHold, RunControl
from promptpotter.application.scoring.evaluators import SampleEvaluator
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.archive_row import Grading
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import BankPartition
from promptpotter.domain.campaign import Campaign, CampaignCycle, Purpose
from promptpotter.domain.command_kinds import MINT_FRESH
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Subject
from promptpotter.domain.cycle_state import RESOLVED_RUN
from promptpotter.domain.fitness_fold import FoldBasis
from promptpotter.domain.l4.cells import InnerCells
from promptpotter.domain.paired_reading import instrument_of
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.records.lineage import ArmAct
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import BackendRevision, PipelineRead
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.scoring import Scorer
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget, HeldBudget
from promptpotter.domain.validators import StopRule
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.store.read_model import Projecting, Projection
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError
from promptpotter.shared.identity import IdentityContext, default_identity


@dataclass(frozen=True)
class ScorerSetup:
    """Built whole by `scoring_scope.py::scorer_setup`; `{}` judges declares none, never "keep"."""

    scorer: Scorer
    # What `scorer` compiled from, filed with each answer it grades (`FiledAnswer.grading`).
    grading: Grading
    partition: BankPartition
    degradation_checks: tuple[StopRule, ...]
    # One per declared term, built once per run so every judge validation precedes spend.
    judges: tuple[SampleEvaluator, ...]
    # What `scorer`'s walks fold under on the session's chain, filed before their first row.
    basis: FoldBasis


@dataclass(frozen=True)
class LaunchClock:
    """One instant: ISO for the launch's record, monotonic for the wall-clock axis its book meters."""

    started_at: str
    monotonic: float

    @classmethod
    def now(cls) -> LaunchClock:
        return cls(started_at=utcnow_iso(), monotonic=time.monotonic())


@dataclass
class LaunchSpan:
    """What a launch moves across every cycle its line runs: each fork's ``Session`` shares it."""

    # Read once at `run_optimization`'s start; every cycle its line closes reads this one.
    clock: LaunchClock | None = None
    control: RunControl = field(default_factory=RunControl)
    flight: FlightGauge | None = None
    # What admission held for this launch, set at the runner seam BEFORE the book is armed.
    held: HeldBudget | None = None
    # Where the launch's readout says each line, and the readout, one across the line's forks.
    readout_sink: Callable[[str], None] | None = None
    readout: Projection | None = None
    # The cycle the launch holds now and the projections on its ledger: `enter_cycle` moves them
    # onto a fork, the run's `finally` releases the last.
    hold: ProducerHold | None = None
    projecting: Projecting | None = None
    # An L4 inner run's spawner, laid at its open: its book arms nested in the spawner's.
    spawner: Spawner | None = None

    def launch_clock(self) -> LaunchClock:
        if self.clock is None:
            raise RuntimeError("a launch's clock is read only inside the `run_optimization` it set")
        return self.clock

    def run_budget(self) -> Budget:
        """THE budget a running cycle reads, admitted, raised by `lay_budget`; its config's is declared."""
        if self.held is None:
            raise RuntimeError("a run's budget is read only past the admission that held it")
        return self.held.admitted

    def lay_budget(self, budget: Budget) -> None:
        """*budget*'s axes over the run's, so a moved cap reads one way at every reader."""
        laid = self.run_budget().over(budget)
        self.held = self.held and self.held.model_copy(update={"admitted": laid})

    def release(self) -> None:
        """The run boundary, on every exit: its projections close undrained, as only a drain drains,
        and its readout ends, so a head-to-head's next arm opens its own; a fork releases a copy."""
        if self.hold is None or self.projecting is None:
            raise RuntimeError("a launch releases only the cycle `enter_cycle` held")
        self.readout = None
        try:
            self.projecting.close(drain=False)
        finally:
            self.hold.release()


@dataclass
class SessionState:
    """What the runner moves on its bound cycle: a fork's starts as a copy of its parent's."""

    resumed_from_round: int = 1
    # Seated once, before any cell is read: by run init (`initialization/open_cycle.py`) or a pass's opener.
    scoring: ScorerSetup = field(init=False)
    # The ledger the seated scorer's basis was last filed on, and that basis: a re-seat or a fork
    # files it again.
    filed_basis: tuple[object, FoldBasis] | None = None
    # Seeded off the cycle's index at init; afterwards written only by `act`.
    human_intervened: bool = False


def drawn_bank(stores: Stores, drawn: PartitionRecord, *, held: Bank | None = None) -> Bank:
    """THE read of the bank a cycle drew, *held* where it is that one: a bank no longer held refuses."""
    if held is not None and drawn.dataset_hash == held.dataset_hash:
        return held
    bank = stores.tenant_datasets.bank(drawn.dataset_hash)
    if bank is None:
        raise ConflictError(
            f"a cycle drew bank {drawn.dataset_hash}, which is no longer held",
            code="campaign_roster_unreadable",
            next_acts=(MINT_FRESH,),
        )
    return bank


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
    # Ranked beside the bank's ground truths; empty where a connector owns the panel.
    answer_terms: tuple[str, ...] = ()
    identity: IdentityContext = field(default_factory=default_identity)
    dataset_name: str | None = None
    # Where `dataset_name` resolved at init, read; `None` where a launch measures no definition.
    dataset: RunnableDefinition | None = None
    # What `wiring.py::bind_resolution` bound: it owns the schema; `None` until then.
    resolution: Resolution | None = None
    pipeline_params: PipelineParams = field(default_factory=PipelineParams)
    # Per running node, what keys its cells beside what it sends, never sent (`PipelineParams.keyed_by`).
    cell_identity: dict[str, dict[str, Any]] = field(default_factory=dict)
    span: LaunchSpan = field(default_factory=LaunchSpan)

    def bound(self, at: CampaignCycle) -> Session:
        """The bank and partition are what *at*'s chain drew, and the mint's own layers of the read
        what its mint laid: an account leaving the tier moves no minted run. Its resolution is
        *at*'s own, which `wiring.py::bind_resolution` binds. A bound session's fork starts on a
        copy of its state; a launch's first cycle on a fresh one."""
        hop = at.hop
        drawn = drawn_partition(self.store.campaigns, hop)
        bank = drawn_bank(self.store, drawn, held=self.bank)
        minted = self.store.campaigns.read(hop, RESOLVED_RUN)
        launch = {f.name: getattr(self, f.name) for f in fields(Launch) if f.name != "resolution"}
        return Session(
            **launch
            | {
                "bank": bank,
                "pipeline_read": self.pipeline_read
                if minted is None
                else self.pipeline_read.model_copy(update={"laid": minted.read.laid}),
            },
            campaign=at.campaign,
            cycle_id=at.cycle_id,
            drawn=drawn.restored(bank.samples),
            state=copy(self.state) if isinstance(self, Session) else SessionState(),
        )

    @property
    def bound_resolution(self) -> Resolution:
        if self.resolution is None:
            raise RuntimeError(
                "this session is bound to no resolution: `bind_resolution` binds one."
            )
        return self.resolution

    @property
    def optimizer(self) -> ManifestSelection:
        """What its resolution selected: a manifest edit lands at the next launch."""
        return self.bound_resolution.optimizer

    @property
    def measured_dataset(self) -> str:
        if not self.dataset_name:
            raise RuntimeError("session.dataset_name is unset — this session measures no dataset.")
        return self.dataset_name

    @property
    def instrument_id(self) -> str:
        return instrument_of(
            self.bank.dataset_hash, self.pipeline_params.keyed_by(self.cell_identity)
        )


@dataclass(frozen=True, kw_only=True)
class Session(Launch):
    """A launch bound to one cycle (`Launch.bound`): it always has its campaign, cycle and draw."""

    campaign: Campaign
    cycle_id: str
    # What the bound cycle's chain drew.
    drawn: BankPartition
    state: SessionState

    def record_resolved_run(self) -> None:
        self.store.campaigns.write_resolved_run(
            self.hop,
            self.pipeline_read,
            experiment=self.backend_client.workload.experiment,
            model_capabilities=self.bound_resolution.chain.model_capabilities,
        )

    def act(self, act: ArmAct) -> None:
        """decisions.md § 0005: the act is banked on the cycle, and every run it scores after grades C."""
        self.store.campaigns.act(self.hop, act)
        self.state.human_intervened |= act.babysits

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
        """Derived, never stored: a ``cycle_id`` repeats across sandboxes."""
        return CycleHop(campaign_id=self.campaign_id, cycle_id=self.cycle_id)

    def points(self, framing: TaskDecomposition) -> PointContext:
        return PointContext(
            schema=self.bound_resolution.chain,
            framing=framing,
            demo=self.state.scoring.partition.demo,
        )


@dataclass(frozen=True)
class InnerSpawnContext:
    """An L4 outer's spawn: the session's scope lays it on its client's workload
    (`scoring_scope.py::session_scope`), which hands it each cell the connector runs."""

    # The spawner's, so a cell resolves its dataset where the spawner does and its sandbox is built
    # by the one builder (`stores.py::sandbox_store`), on the REAL shared root.
    stores: Stores
    # The chain the cell's sandbox sits in, ending at its owner: the spawner's cycle.
    inside: CyclePath
    # Outermost first, ending at the asker's: a pause filed on any of them stops the cell.
    enclosing: tuple[Subject, ...]
    # The commands the spawner's passes act for: a `cancel` of one stops the cell.
    acting: tuple[str, ...]
    # What the spawner is FOR: each cell declares it, so withholds what the spawner would.
    purpose: Purpose
    # The ruler version every cell of the spawner's cycle reads, plus its own lines since: the
    # scale the cycle's round 0 was read on (`_round_zero_ruler`).
    ruler: int
    # Resolved ONCE at publish: a per-cell read lets an edit split one run's cells.
    cells: InnerCells | None = None
    # Each seat dataset's definition, read with the cells: a seat's session opens on it.
    definitions: Mapping[str, RunnableDefinition] = field(default_factory=dict)


def inner_spawn_of(session: Session) -> InnerSpawnContext | None:
    """``None`` is a run measuring no definition."""
    if session.dataset is None:
        return None
    client = session.backend_client
    panel = client.workload.experiment if client.connector.self_optimization else None
    cells, definitions = (None, {}) if panel is None else panel.resolved(session.store)
    return InnerSpawnContext(
        stores=session.store,
        inside=(*session.store.campaigns.inside, session.hop),
        enclosing=(*session.span.control.enclosing, session.store.campaigns.subject(session.hop)),
        acting=session.span.control.acting,
        purpose=session.purpose,
        ruler=_round_zero_ruler(session),
        cells=cells,
        definitions=definitions,
    )


def _round_zero_ruler(session: Session) -> int:
    """The version the cycle's round 0 closed on, off its close, so a resume and a replay pin the
    one the first launch did; until round 0 closes, the clock the origin opens on."""
    held = session.store.campaigns.standing_rounds(session.hop, moment=None).series.get(0)
    return session.store.ruler.version() if held is None else held.stamp.version


def retarget_inner_spawn(session: Session) -> None:
    """A fork's: it moves only the asker; the sandbox owner never follows a fork."""
    client = session.backend_client
    if (ctx := client.workload.spawn) is None:
        return
    asking = session.store.campaigns.subject(session.hop)
    if ctx.enclosing[-1] != asking:
        spawn = replace(ctx, enclosing=(*ctx.enclosing[:-1], asking))
        client.workload = replace(client.workload, spawn=spawn)


# What every cycle a run enters projects past its dashboard's checkout, in the order its line
# reaches them: completed by registration (`maintenance/landing.py::complete_registries`), so run
# init imports none of the layers that own them.
_CYCLE_PROJECTIONS: list[Callable[[Session], Projection]] = []


def project_every_cycle(*made: Callable[[Session], Projection]) -> None:
    _CYCLE_PROJECTIONS[:] = made


def cycle_projections() -> tuple[Callable[[Session], Projection], ...]:
    if not _CYCLE_PROJECTIONS:
        raise RuntimeError("a cycle's projections are read before the landing registered them")
    return tuple(_CYCLE_PROJECTIONS)
