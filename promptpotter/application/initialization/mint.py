import asyncio
import functools
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import asynccontextmanager
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from promptpotter.application.config_map import bench_defaults_pin, measured_address
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    RunnableDefinition,
    campaign_framing,
    declare_run,
    default_laid,
    draft_definition,
    effective_config,
)
from promptpotter.application.datasets.draft_build import draft_task_context
from promptpotter.application.datasets.draft_campaign import owned_draft
from promptpotter.application.datasets.origin_readiness import FieldGap, origin_readiness
from promptpotter.application.datasets.startability import upload_source
from promptpotter.application.initialization.wiring import (
    bind_resolution,
    declare_run_wiring,
    init_services,
    laid_session,
)
from promptpotter.application.jobs.launcher.admission import land_admitted
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_contract import MintFacts
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    campaign_admits,
    cycle_config,
    defaults_drift,
    draft_pipeline,
    draft_source,
    drawn_partition,
    resolved,
)
from promptpotter.application.preflight import (
    check_search_split_holds_round,
    refuse_arm_below_round,
    refuse_below_reasoning_floor,
    refuse_off_contract,
    refuse_pass_too_large,
    refuse_unfit_pipeline,
    route_refusal,
)
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price
from promptpotter.application.session import Launch, Session
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import BankPartition, partition_bank
from promptpotter.domain.campaign import (
    ArmSeat,
    BenchSet,
    Campaign,
    CampaignCycle,
    Compare,
    Optimize,
    Purpose,
    RunDeclaration,
    RunSpec,
    bench_set_of,
    graded_apart,
)
from promptpotter.domain.campaign_config import CampaignConfig, CycleConfig, LaidSpan
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.command_events import CampaignRootRecord, CommandLanded, draft_subject
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import ArmRequest, HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop, validate_path_component
from promptpotter.domain.cycle_state import LAUNCH_WIRING, RESOLVED_RUN
from promptpotter.domain.opt_search_point import NodePrompt, OptSearchPoint
from promptpotter.domain.pipeline_params import CellIdentity, PipelineParams, laid_calls, moved_leaves
from promptpotter.domain.pipeline_schema import NodeSearchNarrowing, PipelineSchema
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import BackendRevision, DefaultsDrift
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.store.dataset_access import DefinitionDocuments, own_definition, write_own_definition
from promptpotter.infrastructure.store.draft_store import DraftClaim
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import CellUnscoreableError, ConflictError, OperatorInputError
from promptpotter.shared.hashing import stable_hash

if TYPE_CHECKING:
    from promptpotter.application.jobs.launcher.opening import Opening


def root_cycle_id_of(origin_hash: str, declaration: RunDeclaration) -> str:
    """The root cycle's id: its origin and measured knobs. It names the cycle's directory; nothing is filed under it."""
    return f"cycle_{stable_hash([origin_hash, measured_address(declaration)], length=12)}"


def runnable_partition(res: Resolution, dataset: Sequence[Sample], *, stores: Stores) -> BankPartition:
    """The partition a run walks, every refusal it owes on its connector asked before anything is paid or written."""
    campaign_config, schema, selected = res.cycle.config, res.chain, res.optimizer
    refuse_unfit_pipeline(res)
    refuse_off_contract(res.params, schema)
    partition = partition_bank(dataset, campaign_config.dataset_split, seed=campaign_config.run_seed)
    refusal = check_search_split_holds_round(res, len(partition.search))
    if refusal is not None:
        raise OperatorInputError(refusal, code="search_split_below_round")
    refuse_pass_too_large(res, partition)
    mint = MintFacts(partition.demo, campaign_admits(campaign_config, schema), stores.block_packs)
    if pools := selected.pool_refusals(mint=mint):
        raise OperatorInputError("; ".join(pools), code="optimizer_overlay")
    refuse_below_reasoning_floor(res.root.home, [*res.params.nodes.items(), *selected.declared_node_configs()])
    if (refused := route_refusal(res, stores=stores)) is not None:
        raise refused
    return partition


@dataclass(frozen=True)
class CyclePlan:
    """What a mint writes and a resume checks, every refusal already asked of what the cycle runs."""

    spec: RunSpec
    # An arm is planned on its seat; the mint fences and numbers it (`_drawn`).
    purpose: Purpose | ArmSeat
    schema: PipelineSchema
    pipeline_params: PipelineParams
    origin: OptSearchPoint
    # What the origin's render splices in: its dataset's framing as filed, which a mint reads again.
    framing: TaskDecomposition
    # What the cycle's chain and evaluator admit, which its pools draw and `treatment` hashes.
    admits: frozenset[Presumption]
    partition: BankPartition
    # The draw every later read of the cycle restores, written by the seam that mints it.
    drawn: PartitionRecord
    # Configured as the declaration runs; a mint binds it to the cycle, a resume plans it bound.
    session: Launch

    @property
    def cycle(self) -> CycleConfig:
        return self.session.bound_resolution.cycle

    @functools.cached_property
    def origin_hash(self) -> str:
        """What the origin SENDS over its search rows, which two declarations on one origin share; a cell's identity
        is checked beside it (`CampaignSurvey.drawn`)."""
        points = PointContext(schema=self.schema, framing=self.framing, demo=self.partition.demo)
        job = points.job(self.origin)
        return job.content_hash(list(self.partition.search), answer_terms=self.session.answer_terms)[:12]

    @property
    def declaration(self) -> RunDeclaration:
        assert not isinstance(self.purpose, ArmSeat), "an arm is declared as its mint fences it"
        return RunDeclaration(spec=self.spec, purpose=self.purpose)

    @property
    def cycle_id(self) -> str:
        return root_cycle_id_of(self.origin_hash, self.declaration)

    @property
    def treatment(self) -> Treatment:
        """The selection every refusal was asked of, hashed into `Campaign.treatment`."""
        session = self.session
        return session.optimizer.treatment(
            self.admits, session.store.block_packs, session.bound_resolution.cycle.config
        )


def resumed_session(plan: CyclePlan) -> Session:
    """A resume's plan, configured on the bound cycle it resumes (`resolve_resume`)."""
    assert isinstance(plan.session, Session), "a resume plans on its bound cycle"
    return plan.session


def run_spec(session: Launch, campaign_config: CampaignConfig, purpose: Purpose | ArmSeat) -> RunSpec:
    """Every door's ONE spec; a compare run searches prompts alone and is benched."""
    if not isinstance(purpose, Optimize):
        campaign_config = campaign_config.model_copy(
            update={
                "optimizer_narrowing": _prompt_axes_only(session, campaign_config),
                "bench_trigger": (
                    "at_end" if campaign_config.bench_trigger == "manual" else campaign_config.bench_trigger
                ),
            }
        )
    assert session.dataset is not None, "a declaration names the dataset the session opened"
    return declare_run(
        campaign_config,
        root=session.store.root,
        dataset_hash=session.bank.dataset_hash,
        connector=session.dataset.connector,
        bench_defaults_pin=bench_defaults_pin(session.store.root),
    )


def resolve_cycle_plan(
    session: Launch,
    config: CampaignConfig,
    purpose: Purpose | ArmSeat,
    dataset: Sequence[Sample],
    *,
    origin_override: dict[str, NodePrompt] | None = None,
) -> CyclePlan:
    spec = run_spec(session, config, purpose)
    # The one span the mint writes, so the cycle is what it reads back as.
    start = CycleStart(origin_prompts=origin_override) if origin_override else None
    cycle = CycleConfig.laid(effective_config(spec, session.store.root), [LaidSpan(start=start)])
    return _planned(session, spec, purpose, dataset, cycle)


def _planned(
    session: Launch, spec: RunSpec, purpose: Purpose | ArmSeat, dataset: Sequence[Sample], cycle: CycleConfig
) -> CyclePlan:
    configured = bind_resolution(session, cycle)
    res = configured.bound_resolution
    schema, pipeline_params = res.declared, configured.pipeline_params
    partition = runnable_partition(res, dataset, stores=session.store)
    return CyclePlan(
        spec=spec,
        purpose=purpose,
        schema=schema,
        pipeline_params=pipeline_params,
        origin=resolve_origin_opt_search_point(
            session.store.root.home,
            dataset=session.dataset,
            start=cycle.origin,
            pipeline_params=pipeline_params,
            schema=schema,
        ),
        framing=campaign_framing(session.store, cycle.config, session.dataset),
        admits=campaign_admits(cycle.config, res.chain),
        partition=partition,
        # Slots in the session's bank, whichever rows of it the caller hands in.
        drawn=PartitionRecord.of(
            partition,
            dataset_hash=session.bank.dataset_hash,
            verifier_graded=session.bank.verifier_graded,
            two_valued_observations=res.two_valued_observations,
            instrument_id=configured.instrument_id,
            cell_identity=configured.cell_identity,
        ),
        session=configured,
    )


class ConfigDriftError(ConflictError):
    code = "config_drift"

    def __init__(
        self,
        campaign: Campaign,
        *,
        current_hash: str,
        drift: DefaultsDrift | None,
        floors_moved: list[str],
        revision_moved: str | None,
        identity_moved: list[str],
        rows_moved: list[str],
    ) -> None:
        # What moved under an unmoved origin: each alone refuses, as a moved origin does.
        self.moved = bool(floors_moved or revision_moved or identity_moved or rows_moved)
        stored = campaign.root_content_hash
        named = ", ".join(truncate(" ".join(row.split()), 80) for row in rows_moved[:5])
        named += f" and {more} more" if (more := len(rows_moved) - 5) > 0 else ""
        super().__init__(
            f"campaign {campaign.campaign_id} no longer runs as minted"
            f"{'' if stored == current_hash else f' (origin {stored}, now {current_hash})'}"
            f"{f' (its panel no longer holds {named} as drawn)' if rows_moved else ''}: revert the edit, "
            f"or start a fresh campaign on {campaign.dataset_name}; this launch changed nothing of it",
            details={
                "campaign_id": campaign.campaign_id,
                "stored_hash": stored,
                "current_hash": current_hash,
                "defaults_moved": None if drift is None else drift.moved(),
                "floors_moved": floors_moved,
                "backend_revision_moved": revision_moved,
                "identity_moved": identity_moved,
                "rows_moved": rows_moved,
            },
            # A fresh campaign on the same dataset, which every door words.
            next_acts=(NextAct(kind=CommandKind.MINT_CAMPAIGN, field="dataset_name", value=campaign.dataset_name),),
        )


def _revision_moved(recorded: BackendRevision | None, running: BackendRevision | None) -> str | None:
    """``None`` where nothing recorded one: an unknown revision names no move."""
    ran = None if recorded is None else recorded.reported
    now = None if running is None else running.reported
    return None if ran is None or ran == now else f"{ran} -> {now}"


def _rows_moved(session: Session) -> list[str]:
    """Each row its cycle drew that the panel this launch opened with cannot measure, by its query."""
    client, moved = session.backend_client, list[str]()
    if (entry := client.connector.panel_entry) is not None:
        for row in session.drawn.bank:
            try:
                entry(client.workload, row)
            except CellUnscoreableError:
                moved.append(row.query)
    return moved


def resolve_resume(session: Session, campaign: Campaign, dataset: Sequence[Sample]) -> CyclePlan:
    declared = campaign.declaration

    def resumed(bound: Session) -> CyclePlan:
        cycle = cycle_config(bound.store, CampaignCycle(campaign, bound.cycle_id))
        return _planned(bound, declared.spec, declared.purpose, dataset, cycle)

    plan = checked = resumed(session)
    if session.hop != campaign.root_hop:
        # A fork's start is its cycle's declared delta: the root's own content is what is checked.
        checked = resumed(session.bound(campaign.root_cycle))
    # What a launch resolved is the run's it resumes, against that run's cycle as now planned; the origin and the cells
    # it shares are the campaign's.
    campaigns = session.store.campaigns
    recorded = campaigns.read(session.hop, RESOLVED_RUN)
    launch = campaigns.read(session.hop, LAUNCH_WIRING)
    wired = None if launch is None else launch.wiring
    ran = plan
    if launch is not None and launch.cycle_id != session.cycle_id:
        ran = resumed(session.bound(CampaignCycle(campaign, launch.cycle_id)))
    drawn = drawn_partition(campaigns, campaign.root_hop)
    drift = ConfigDriftError(
        campaign,
        current_hash=checked.origin_hash,
        drift=defaults_drift(
            wired,
            ran.treatment,
            default_laid(declared.spec, session.store.root),
            ran.session.bound_resolution.optimizer.manifest_laid(),
        ),
        floors_moved=[]
        if recorded is None
        else moved_leaves(laid_calls(recorded.model_floors), laid_calls(ran.session.bound_resolution.model_floors)),
        revision_moved=_revision_moved(None if wired is None else wired.backend_revision, ran.session.backend_revision),
        identity_moved=moved_leaves(drawn.cell_identity, checked.session.cell_identity),
        rows_moved=_rows_moved(session),
    )
    if campaign.root_content_hash == checked.origin_hash and not drift.moved:
        return plan
    raise drift


def _arm_of(plan: CyclePlan) -> ArmSeat:
    assert isinstance(plan.purpose, ArmSeat), "an arm is planned on its seat"
    return plan.purpose


def _graded_on(res: Resolution, spec: RunSpec, drawn: PartitionRecord, origin: str) -> tuple[BenchSet, CellIdentity]:
    """What grades a root's headline, off its declaration and its draw: a value its origin's rows bind compiles
    unbound, so a root that ran and one not yet minted answer alike."""
    declared = replace(res, cycle=CycleConfig.laid(effective_config(spec, res.root), [LaidSpan(start=None)]))
    bench = bench_set_of(
        dataset_hash=drawn.dataset_hash,
        split=drawn.split,
        bench_rows=drawn.bench_rows,
        evaluator_id=declared.evaluator.id,
        instrument_id=drawn.instrument_id,
        origin_params=res.params,
        origin=origin,
    )
    return bench, drawn.cell_identity


def _refuse_unalike(plans: Sequence[CyclePlan]) -> None:
    """Each plan's headline one quantity with its campaign's oldest standing root's, or the first plan's where none
    stands (`campaign.py::graded_apart`), under a name no standing root holds. What only searched apart mints: the
    read serves it as not controlled (`head_to_head.py::pair_guard`)."""
    first, stores = plans[0], plans[0].session.store
    name = _arm_of(first).head_to_head_id
    standing = stores.campaigns.roots(name)
    graded = [_graded_on(plan.session.bound_resolution, plan.spec, plan.drawn, plan.origin_hash) for plan in plans]
    if standing:
        called, oldest = next(iter(standing.items()))
        drawn = drawn_partition(stores.campaigns, oldest.root_hop)
        root = _graded_on(resolved(stores, oldest.root_cycle), oldest.declaration.spec, drawn, oldest.root_content_hash)
        stood_by = f"its root {called} of {oldest.created_at}"
    else:
        root, stood_by = graded[0], f"arm {_arm_of(first).arm_key}"
    taken = {key: held.campaign_id for key, held in standing.items()}
    for plan, own in zip(plans, graded, strict=True):
        arm = _arm_of(plan).arm_key
        if differs := graded_apart([root, own]):
            raise ConflictError(
                f"arm {arm} of {name} is graded apart from {stood_by} on {', '.join(differs)}; "
                "nothing was minted: declare the arms alike, or name a new head-to-head id",
                code="arm_off_bench_set",
                details={"differs_on": differs, "arms": taken},
                next_acts=(NextAct(field="head_to_head.head_to_head_id", value="one no head-to-head holds"),),
            )
        if arm in taken:
            raise ConflictError(
                f"arm {arm} of {name} is campaign {taken[arm]} already; nothing was minted", code="arm_taken"
            )


def _drawn(plan: CyclePlan, campaign: str) -> tuple[CyclePlan, int]:
    """*plan* as a root of *campaign*, read under its hold: fenced at the ruler version its oldest standing fenced
    root holds, whose rounds have moved the tenant's since, and the draw after the last one filed there."""
    stores = plan.session.store
    fences = (root.declaration.purpose for root in stores.campaigns.roots(campaign).values())
    held = next((fence for fence in fences if isinstance(fence, Compare)), None)
    fence = Compare(ruler_version=stores.ruler.version()) if held is None else held
    last = stores.commands.book().last_draw(campaign, plan.origin_hash, plan.treatment.digest)
    return replace(plan, purpose=fence), last + 1


def arm_config(
    session: Launch, layers: ConfigLayers, request: HeadToHeadRequest, arm: ArmRequest
) -> tuple[Launch, CampaignConfig]:
    """An arm is a launch of its own, laid under its own declared optimization."""
    return laid_session(session, layers.over(request.declared_optimization(arm)))


async def arm_plans(
    session: Launch,
    layers: ConfigLayers,
    request: HeadToHeadRequest,
    dataset: Sequence[Sample],
    *,
    origin_override: dict[str, NodePrompt] | None = None,
) -> list[CyclePlan]:
    """THE one place an arm is planned: every refusal it owes, before any arm's key is taken or anything paid."""
    plans: list[CyclePlan] = []
    for arm in request.arms:
        armed, config = arm_config(session, layers, request, arm)
        if config.optimization.halt_at_fitness is not None:
            raise ConflictError(
                "an arm stops on its budget, never on a fitness: drop the halt fitness", code="arm_halt_refused"
            )
        plans.append(resolve_cycle_plan(armed, config, request.seat(arm), dataset, origin_override=origin_override))
    _refuse_unalike(plans)
    for plan in plans:
        bound = await cell_bound(plan.session, plan.pipeline_params)
        measured = measured_cell_price(plan.session.store, plan.session.bank.dataset_hash, plan.pipeline_params)
        refuse_arm_below_round(
            _arm_of(plan),
            plan.session.bound_resolution,
            search=len(plan.partition.search),
            cell_usd=None if bound is None else bound.usd,
            unpriced=() if bound is None else bound.unpriced,
            measured_cell_usd=None if measured is None else measured.usd,
        )
        if not plan.partition.bench:
            raise OperatorInputError(
                f"arm {_arm_of(plan).arm_key} holds no bench rows: declare a dataset_split with bench rows",
                code="arm_bench_unsplit",
            )
    return plans


def _prompt_axes_only(session: Launch, campaign_config: CampaignConfig) -> dict[str, NodeSearchNarrowing]:
    return {
        node.name: campaign_config.optimizer_narrowing.get(node.name, NodeSearchNarrowing()).model_copy(
            update={"param_keys": []}
        )
        for node in session.pipeline_read.declared_schema().declared_nodes
    }


def fresh_campaign_id(session: Launch) -> str:
    return session.store.campaigns.claim_campaign_id(session.measured_dataset)


def _minted(plan: CyclePlan, *, campaign_id: str, adopting: str | None, opening: Opening | None) -> Session:
    """*adopting* is a draft whose ledger paid toward this cycle before it existed; *opening*'s job
    lands on it once its ledger exists."""
    seat, draw = plan.purpose if isinstance(plan.purpose, ArmSeat) else None, None
    if seat is not None:
        plan, draw = _drawn(plan, seat.head_to_head_id)
    # Never sweep the inner tree here: its name carries the campaign id, so only ANOTHER's dies.
    hop = CycleHop(campaign_id=campaign_id, cycle_id=plan.cycle_id)
    validate_path_component(hop.cycle_id)
    validate_path_component(hop.campaign_id)
    declaration = plan.declaration
    now = utcnow_iso()
    session = plan.session
    campaigns = session.store.campaigns
    if adopting is not None:
        session.store.drafts.become(adopting, campaigns.cycle_dir(hop))
        # What was filed on the draft reads as this cycle's, ahead of its own.
        drafted = draft_subject(adopting)
        log = session.store.commands
        if log.book().subject_events(drafted):
            log.append(CommandLanded(subject=drafted, onto=session.store.campaigns.subject(hop).key))
    # The mint first, its start on it; then the draw, so it is on disk before any launch, fork or
    # read of the cycle, and what the origin hash was taken under, before the campaign is visible.
    campaigns.mint_cycle(hop, CycleMintedRecord(start=plan.cycle.own_start))
    campaigns.append(hop, plan.drawn)
    campaign = Campaign(
        campaign_id=hop.campaign_id,
        dataset_name=session.measured_dataset,
        created_at=now,
        root_cycle_id=hop.cycle_id,
        root_content_hash=plan.origin_hash,
        treatment=plan.treatment,
        declaration=declaration,
        draw=draw,
        lifecycle_status="active",
    )
    at = CampaignCycle(campaign, hop.cycle_id)
    # Its job lands with its admission on a ledger that exists, before any sibling can list the campaign.
    if opening is not None:
        with opening.job_registry.admission_gate():
            land_admitted(opening, at)
    session = bind_resolution(session.bound(at), plan.cycle)
    session.record_resolved_run()
    declare_run_wiring(session, plan.cycle.config.optimization.budget)
    # Before its manifest, so a draw taken is counted whatever cuts the mint short.
    if seat is not None:
        assert opening is not None, "a root joins a campaign on its job"
        command = opening.job_registry.known(opening.job_id).command
        joined = CampaignRootRecord(
            subject=campaigns.root_subject(campaign.campaign_id).key,
            campaign=seat.head_to_head_id,
            name=seat.arm_key,
            state="joined",
            origin=campaign.root_content_hash,
            treatment=campaign.treatment.digest,
            draw=draw,
            command_id=None if command is None else command.command_id,
        )
        session.store.commands.append(joined)
    # The mint's commit, last: a mint that dies before it leaves no campaign to list.
    campaigns.create_campaign(campaign)
    # The name labels the bank its newest campaign declares; an inner tree's datasets are the account's.
    if not session.store.campaigns.inner:
        session.store.tenant_datasets.relabel(session.measured_dataset, declaration.spec.dataset_hash)
    return session


@asynccontextmanager
async def _campaign_held(plans: Sequence[CyclePlan], openings: Sequence[Opening]) -> AsyncIterator[None]:
    """The name of the campaign its roots join, held for the act by its first job on the account's book
    (`CampaignStore.hold_campaign`) and let go at its end, or with that job."""
    first = plans[0]
    if not isinstance(first.purpose, ArmSeat):
        yield
        return
    stores, name = first.session.store, first.purpose.head_to_head_id

    def held() -> str:
        with JobRegistry.attach(stores.jobs_dir).admission_gate():
            return stores.campaigns.hold_campaign(name, openings[0].job_id)

    hold_id = await asyncio.to_thread(held)
    try:
        yield
    finally:
        await asyncio.to_thread(stores.charges.release, hold_id)


def _mint_all(
    plans: Sequence[CyclePlan], *, adopting: str | None, campaign_id: str | None, openings: Sequence[Opening]
) -> Iterator[Session]:
    """Each answered as it lands, so a raise at a later arm leaves the earlier ones owned."""
    if isinstance(plans[0].purpose, ArmSeat):
        _refuse_unalike(plans)
    for i, plan in enumerate(plans):
        yield _minted(
            plan,
            campaign_id=campaign_id or fresh_campaign_id(plan.session),
            adopting=adopting if i == 0 else None,
            opening=openings[i] if openings else None,
        )


async def mint(
    plans: Sequence[CyclePlan],
    *,
    openings: Sequence[Opening] = (),
    adopting: str | None = None,
    campaign_id: str | None = None,
) -> AsyncIterator[Session]:
    """THE mint of a launch's campaigns, at every door, one per *openings*' job, each on its dataset's framing as
    filed now: a launch pays the one its dataset owes once its plans passed their refusals
    (`commands/launching.py::framing_paid`), on the draft the first mint is *adopting*."""
    assert campaign_id is None or len(plans) == 1, "a caller's campaign id names one cycle"
    plans = [
        replace(plan, framing=campaign_framing(plan.session.store, plan.cycle.config, plan.session.dataset))
        for plan in plans
    ]
    async with _campaign_held(plans, openings):
        minting = _mint_all(plans, adopting=adopting, campaign_id=campaign_id, openings=openings)
        # Each off the loop: one naming its job waits on the admission gate.
        while (cycle := await asyncio.to_thread(next, minting, None)) is not None:
            yield cycle


class OriginIncompleteError(OperatorInputError):
    code = "origin_incomplete"

    def __init__(self, gaps: tuple[FieldGap, ...]) -> None:
        self.gaps = gaps
        fields = ", ".join(gap.field for gap in gaps) or "<none>"
        super().__init__(
            f"origin incomplete, nothing minted — unresolved fields: {fields}",
            details={"gaps": [gap.model_dump() for gap in gaps]},
        )


def assert_origin_ready(draft: DraftFile, pipeline: Resolution) -> None:
    readiness = origin_readiness(draft, pipeline)
    if not readiness.complete:
        raise OriginIncompleteError(readiness.gaps)


def upload_documents(stores: Stores, draft: DraftFile, pipeline: Resolution) -> DefinitionDocuments | None:
    """What an upload's Start writes as its definition; ``None`` for a reused dataset."""
    if isinstance(basis := draft.basis, DatasetBasis):
        return None
    drafted = draft_source(stores, draft)
    return DefinitionDocuments(
        draft.slug,
        source=upload_source(draft, basis),
        pipeline=drafted.local,
        # The draft's layers laid (`ConfigLayers.block`): the dataset's block from here on, as a
        # shipped dataset's `dataset.yaml::campaign` is.
        campaign=drafted.layers.block(),
        description=draft.confirmed_task(),
        framing=draft_task_context(draft),
        origin=draft.committed_prompts(pipeline.chain),
    )


@dataclass(frozen=True, slots=True)
class OpenedSource:
    """THE opened source of a launch's plans; a check-in's carries its origin override and its landing."""

    session: Launch
    layers: ConfigLayers
    origin_override: dict[str, NodePrompt] | None = None
    draft: DraftFile | None = None
    documents: DefinitionDocuments | None = None

    def land(self) -> None:
        """Once every plan passed its refusals, so a refused Start takes no slug; answer terms land on
        a tenant's dataset only."""
        if (draft := self.draft) is None:
            return
        stores, slug = self.session.store, draft.dataset_name
        if self.documents is not None:
            write_own_definition(stores, self.documents)
        if draft.answer_terms and own_definition(stores, slug) is not None:
            stores.tenant_datasets.write_answer_terms(slug, draft.answer_terms)


@asynccontextmanager
async def open_source(
    stores: Stores,
    dataset: RunnableDefinition | None,
    layers: ConfigLayers | None,
    *,
    claim: DraftClaim | None = None,
    served: ServedPipeline | None = None,
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
) -> AsyncIterator[OpenedSource]:
    """A definition's, on a host's own *program* and *rows* where its run is one (`embedded_run.py`), or a check-in's
    draft under its *claim*."""
    if claim is None:
        assert dataset is not None and layers is not None, "a source opens a definition or a draft"
        async with init_services(dataset, stores=stores, program=program) as session:
            if rows is not None:
                bank = Bank.of(rows)
                stores.tenant_datasets.put_bank(bank)
                session = replace(session, bank=bank)
            yield OpenedSource(session, layers)
        return
    assert served is not None, "a check-in opens on the Start's one backend read"
    draft = owned_draft(stores, claim.draft_id)
    pipeline = draft_pipeline(stores, draft, served)
    documents = upload_documents(stores, draft, pipeline)
    # Off the loop: the slug's claim reads every tier.
    definition = await asyncio.to_thread(draft_definition, stores, draft, documents)
    # An origin authored over an existing slug writes no dataset: only the start its draft lays carries it.
    override = None if (start := pipeline.cycle.own_start) is None else start.origin_prompts
    async with init_services(definition, stores=stores, served=served) as session:
        layers = draft_source(stores, draft).layers
        yield OpenedSource(session, layers, override, draft, documents)
