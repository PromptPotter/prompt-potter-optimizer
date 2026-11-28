from __future__ import annotations

import asyncio
import functools
from collections import Counter
from collections.abc import AsyncIterator, Collection, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from promptpotter.application.bench.task_context import (
    campaign_framing,
    checkin_provider,
    commit_task_framing,
    committed_task_context,
    draft_ledger,
)
from promptpotter.application.config_map import bench_defaults_pin, measured_address
from promptpotter.application.datasets.authored import declare_run, effective_config
from promptpotter.application.datasets.draft_campaign import mint_draft_id
from promptpotter.application.free_tier import (
    free_fence,
    outside_free_tier,
    outside_free_tier_refusal,
)
from promptpotter.application.initialization.wiring import (
    bind_resolution,
    declare_run_wiring,
    laid_session,
)
from promptpotter.application.jobs.launcher.admission import paid_call
from promptpotter.application.optimizer_manifest import ManifestSelection
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.pipeline_resolve import (
    campaign_admits,
    cycle_config,
    defaults_drift,
    drawn_partition,
    mint_facts,
)
from promptpotter.application.preflight import (
    check_search_split_holds_round,
    optimizer_node_configs,
    refuse_arm_below_round,
    refuse_below_reasoning_floor,
    refuse_off_contract,
    refuse_unfit_pipeline,
    unpriced_refusal,
    unpriced_routes,
)
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price
from promptpotter.application.session import Launch, Session
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bench import BankPartition, partition_bank
from promptpotter.domain.campaign import (
    Arm,
    ArmSeat,
    Campaign,
    CampaignCycle,
    Compare,
    HeadToHeadRecord,
    Optimize,
    Purpose,
    RunDeclaration,
    RunSpec,
    SharedPart,
)
from promptpotter.domain.campaign_config import (
    CampaignConfig,
    CycleConfig,
    LaidSpan,
)
from promptpotter.domain.command_events import CommandLanded, draft_subject
from promptpotter.domain.command_kinds import ArmRequest, HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop, validate_path_component
from promptpotter.domain.opt_search_point import NodePrompt, OptSearchPoint
from promptpotter.domain.pipeline_params import PipelineParams, moved_leaves
from promptpotter.domain.pipeline_schema import CapabilityMenu, NodeSearchNarrowing, PipelineSchema
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart, OriginSource
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import BackendRevision, DefaultsDrift, RunWiringRecord
from promptpotter.domain.sample import Sample
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.campaign_store.ledger_scan import RESOLVED_RUN
from promptpotter.infrastructure.store.dataset_access import (
    read_dataset_framing,
    runnable_definition,
)
from promptpotter.infrastructure.store.io import make_dirs
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError, NextAct, PayloadInvalidError
from promptpotter.shared.hashing import stable_hash

if TYPE_CHECKING:
    from promptpotter.application.datasets.authored import ConfigLayers
    from promptpotter.application.jobs.launcher.opening import Opening


def origin_content_hash(
    origin: OptSearchPoint,
    points: PointContext,
    dataset: list[Sample],
    *,
    answer_terms: Collection[str],
) -> str:
    """What the origin SENDS over its rows: a cell's identity is not in it, and is checked beside it
    off the cycle's drawn record (`CampaignSurvey.drawn`)."""
    return points.job(origin).content_hash(dataset, answer_terms=answer_terms)[:12]


def root_cycle_id_of(origin_hash: str, declaration: RunDeclaration) -> str:
    """Each arm of a head-to-head is its own run; declarations differing only in spend or display are
    one, so two ``new`` calls on one share it and ``measurements/`` pools their origin scores."""
    return f"cycle_{stable_hash([origin_hash, measured_address(declaration)], length=12)}"


def refuse_unrunnable(
    campaign_config: CampaignConfig,
    selected: ManifestSelection,
    dataset: Sequence[Sample],
    pipeline_params: PipelineParams,
    schema: PipelineSchema,
    *,
    stores: Stores,
    connector: Connector,
) -> BankPartition:
    """Every refusal a run owes on *connector*, before anything is paid or written; an upload's
    Start asks it of the draft."""
    refuse_unfit_pipeline(selected, schema, connector.name)
    refuse_off_contract(pipeline_params, schema)
    partition = partition_bank(
        dataset, campaign_config.dataset_split, seed=campaign_config.run_seed
    )
    refusal = check_search_split_holds_round(selected, len(partition.search))
    if refusal is not None:
        raise PayloadInvalidError(refusal, code="search_split_below_round")
    mint = mint_facts(campaign_config, partition.demo, schema, stores.block_packs)
    if pools := selected.pool_refusals(mint=mint):
        raise PayloadInvalidError("; ".join(pools), code="optimizer_overlay")
    refuse_below_reasoning_floor(
        [*pipeline_params.nodes.items(), *optimizer_node_configs(selected)]
    )
    refused = route_refusal(
        campaign_config, selected, pipeline_params, schema, stores=stores, connector=connector
    )
    if refused is not None:
        raise refused
    return partition


def route_refusal(
    config: CampaignConfig,
    selected: ManifestSelection,
    pipeline_params: PipelineParams,
    schema: PipelineSchema,
    *,
    stores: Stores,
    connector: Connector,
) -> PayloadInvalidError | None:
    """What a run's routes refuse, a model no rate prices, then a send the free tier does not
    list: the mint raises it, and a check-in's draft serves it (`draft_build.py::draft_wire`)."""
    unpriced = unpriced_refusal(unpriced_routes(config, selected, pipeline_params, schema))
    if unpriced is not None or (fence := free_fence(stores, connector)) is None:
        return unpriced
    return outside_free_tier_refusal(
        outside_free_tier(config, selected, pipeline_params, schema, fence)
    )


@dataclass(frozen=True)
class CyclePlan:
    """What a mint writes and a resume checks, every refusal already asked of what the cycle runs."""

    spec: RunSpec
    # An arm is planned on its seat; the mint numbers its replicate (`_numbered`).
    purpose: Purpose | ArmSeat
    schema: PipelineSchema
    pipeline_params: PipelineParams
    origin: OptSearchPoint
    # What the origin's render splices in, which a mint's check-in may commit after the refusals.
    framing: TaskDecomposition
    # The one selection every refusal was asked of: the mint hashes it into `Campaign.treatment`,
    # declares its wiring under it, and the launch scopes it (`runner/entry.py::run_optimization`).
    optimizer: ManifestSelection
    # What the cycle's chain and scorer admit, which its pools draw and `treatment` hashes.
    admits: frozenset[Presumption]
    partition: BankPartition
    # The draw every later read of the cycle restores, written by the seam that mints it.
    drawn: PartitionRecord
    # What the cycle runs under: a mint writes its start, a minted cycle's ledger holds it.
    cycle: CycleConfig
    # Configured as the declaration runs; a mint binds it to the cycle, a resume plans it bound.
    session: Launch

    @functools.cached_property
    def origin_hash(self) -> str:
        """The origin's content — merged params, framing, the search rows: what two declarations on one origin share."""
        points = PointContext(schema=self.schema, framing=self.framing, demo=self.partition.demo)
        return origin_content_hash(
            self.origin,
            points,
            list(self.partition.search),
            answer_terms=self.session.answer_terms,
        )

    @property
    def declaration(self) -> RunDeclaration:
        assert not isinstance(self.purpose, ArmSeat), "an arm is declared as its mint numbers it"
        return RunDeclaration(spec=self.spec, purpose=self.purpose)

    @property
    def cycle_id(self) -> str:
        return root_cycle_id_of(self.origin_hash, self.declaration)

    @property
    def treatment(self) -> Treatment:
        return self.optimizer.treatment(self.admits, self.session.store.block_packs)


@dataclass(frozen=True)
class OpenedCycle:
    """A cycle a run starts on, minted or resumed: its session bound to it, under the selection
    every refusal was asked of."""

    cycle: CycleConfig
    session: Session
    optimizer: ManifestSelection

    @property
    def hop(self) -> CycleHop:
        return self.session.hop

    @classmethod
    def resumed(cls, plan: CyclePlan) -> OpenedCycle:
        """A resume's plan, configured on the bound cycle it resumes (`resolve_resume`)."""
        assert isinstance(plan.session, Session), "a resume plans on its bound cycle"
        return cls(plan.cycle, plan.session, plan.optimizer)


def run_spec(
    session: Launch, campaign_config: CampaignConfig, purpose: Purpose | ArmSeat
) -> RunSpec:
    """Every door's ONE spec; a compare run (an arm, seated or numbered) searches prompts alone and
    is benched."""
    if not isinstance(purpose, Optimize):
        campaign_config = campaign_config.model_copy(
            update={
                "optimizer_narrowing": _prompt_axes_only(session, campaign_config),
                "bench_trigger": (
                    "at_end"
                    if campaign_config.bench_trigger == "manual"
                    else campaign_config.bench_trigger
                ),
            }
        )
    assert session.dataset is not None, "a declaration names the dataset the session opened"
    return declare_run(
        campaign_config,
        dataset_hash=session.bank.dataset_hash,
        connector=runnable_definition(session.dataset).connector,
        bench_defaults_pin=bench_defaults_pin(),
    )


def resolve_cycle_plan(
    session: Launch,
    config: CampaignConfig,
    purpose: Purpose | ArmSeat,
    dataset: Sequence[Sample],
    *,
    origin_override: dict[str, NodePrompt] | None = None,
) -> CyclePlan:
    """What a cycle to mint RUNS: *config* declared for *purpose* (`run_spec`), its origin among
    its line's starts."""
    spec = run_spec(session, config, purpose)
    # The one span the mint writes, so the cycle is what it reads back as.
    start = (
        CycleStart(origin_prompts=origin_override, origin_source=OriginSource.CAMPAIGN_ORIGIN)
        if origin_override
        else None
    )
    cycle = CycleConfig.laid(effective_config(spec), [LaidSpan(start=start, scoring_lock=None)])
    return _planned(session, spec, purpose, dataset, cycle)


def _planned(
    session: Launch,
    spec: RunSpec,
    purpose: Purpose | ArmSeat,
    dataset: Sequence[Sample],
    cycle: CycleConfig,
) -> CyclePlan:
    """What *cycle* RUNS, as the configure lays it."""
    configured = bind_resolution(session, cycle)
    res = configured.bound_resolution
    schema = res.declared
    pipeline_params = configured.pipeline_params
    selected = res.optimizer
    partition = refuse_unrunnable(
        cycle.config,
        selected,
        dataset,
        pipeline_params,
        res.chain,
        stores=session.store,
        connector=session.backend_client.connector,
    )
    return CyclePlan(
        spec=spec,
        purpose=purpose,
        schema=schema,
        pipeline_params=pipeline_params,
        origin=resolve_origin_opt_search_point(
            dataset=session.dataset,
            start=cycle.origin,
            pipeline_params=pipeline_params,
            schema=schema,
        ),
        framing=campaign_framing(session.store, cycle.config, session.dataset),
        optimizer=selected,
        admits=campaign_admits(cycle.config, res.chain),
        partition=partition,
        # Slots in the session's bank, whichever rows of it the caller hands in.
        drawn=PartitionRecord.of(
            partition,
            dataset_hash=session.bank.dataset_hash,
            verifier_graded=session.bank.verifier_graded,
            instrument_id=configured.instrument_id,
            cell_identity=configured.cell_identity,
        ),
        cycle=cycle,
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
        capabilities_moved: list[str],
        revision_moved: str | None,
        identity_moved: list[str],
    ) -> None:
        # What moved under an unmoved origin: each alone refuses, as a moved origin does.
        self.moved = bool(capabilities_moved or revision_moved or identity_moved)
        causes: list[str] = []
        if identity_moved:
            causes.append(
                f"the identity its cells were graded under moved at {', '.join(identity_moved)}"
            )
        if drift is not None:
            moved = ", ".join(drift.moved())
            causes.append(f"what its declaration is a delta over moved since the mint ({moved})")
        if capabilities_moved:
            causes.append(
                f"the model capability snapshot moved for {', '.join(capabilities_moved)}, "
                "so a reasoning floor laid into the origin may have moved"
            )
        if revision_moved is not None:
            causes.append(revision_moved)
        cause = "; ".join(causes) or (
            "the dataset, its origin prompts, its answer terms or its framing changed, "
            "not its declaration"
        )
        super().__init__(
            f"campaign {campaign.campaign_id} no longer runs as it was minted (origin stored "
            f"{campaign.root_content_hash}, now {current_hash}): {cause}. Its "
            "measurements may not apply. Revert the edit, or start a fresh campaign on "
            f"{campaign.dataset_name} — this one is preserved.",
            details={
                "campaign_id": campaign.campaign_id,
                "stored_hash": campaign.root_content_hash,
                "current_hash": current_hash,
                "defaults_pin_moved": drift is not None,
                "capabilities_moved": capabilities_moved,
                "backend_revision_moved": revision_moved is not None,
                "identity_moved": identity_moved,
            },
            # A fresh campaign on the same dataset, which every door words.
            next_acts=(
                NextAct(kind="mint-campaign", field="dataset_name", value=campaign.dataset_name),
            ),
        )


def _capabilities_moved(recorded: CapabilityMenu, running: CapabilityMenu) -> list[str]:
    """``provider/model`` whose answered capability moved; an empty *recorded* menu names none."""
    return moved_leaves(recorded, running, joint="/") if recorded else []


def _revision_moved(
    recorded: BackendRevision | None, running: BackendRevision | None
) -> str | None:
    """``None`` where nothing recorded one: an unknown revision names no move."""
    ran = None if recorded is None else recorded.reported
    now = None if running is None else running.reported
    if ran is None or ran == now:
        return None
    return f"the backend reports revision {now or 'none'}, not the {ran} it ran under"


def resolve_resume(session: Session, campaign: Campaign, dataset: Sequence[Sample]) -> CyclePlan:
    """*session* is bound to the cycle the resume runs, past the campaign's own refusals."""
    declared = campaign.declaration

    def resumed(bound: Session) -> CyclePlan:
        """*bound* is bound to one of the campaign's cycles, which the caller loaded once."""
        cycle = cycle_config(bound.store, CampaignCycle(campaign, bound.cycle_id))
        return _planned(bound, declared.spec, declared.purpose, dataset, cycle)

    plan = checked = resumed(session)
    if session.hop != campaign.root_hop:
        # A fork's start is its cycle's declared delta: the root's own content is what is checked.
        checked = resumed(session.bound(campaign.root_cycle))
    campaigns = session.store.campaigns
    recorded = campaigns.read(campaign.root_hop, RESOLVED_RUN)
    wired = campaigns.last(campaign.root_hop, RunWiringRecord)
    drawn = drawn_partition(campaigns, campaign.root_hop)
    drift = ConfigDriftError(
        campaign,
        current_hash=checked.origin_hash,
        drift=defaults_drift(campaign, running=checked.treatment),
        capabilities_moved=_capabilities_moved(
            recorded.model_capabilities, checked.session.bound_resolution.chain.model_capabilities
        ),
        revision_moved=_revision_moved(
            None if wired is None else wired.backend_revision, checked.session.backend_revision
        ),
        identity_moved=moved_leaves(drawn.cell_identity, checked.session.cell_identity),
    )
    if campaign.root_content_hash == checked.origin_hash and not drift.moved:
        return plan
    raise drift


def _differs_line(name: str, declared: object, running: object) -> str:
    """A scalar names both values; a structured part (budget, loop, environment) names itself."""
    if isinstance(declared, str | int | None) and isinstance(running, str | int | None):
        return f"{name} (declared {declared}, this arm {running})"
    return name


def _arm_of(plan: CyclePlan) -> ArmSeat:
    assert isinstance(plan.purpose, ArmSeat), "an arm is planned on its seat"
    return plan.purpose


def standing_arms(stores: Stores, h2h_id: str) -> dict[str, Campaign]:
    """Arm key → campaign, for every campaign minted as an arm of *h2h_id*."""
    return {
        purpose.arm.arm_key: other
        for other in stores.campaigns.list_campaigns(lifecycle="all")
        if isinstance(purpose := other.declaration.purpose, Compare)
        and purpose.arm.head_to_head_id == h2h_id
    }


def _record_of(plan: CyclePlan) -> HeadToHeadRecord:
    return HeadToHeadRecord(
        head_to_head_id=_arm_of(plan).head_to_head_id,
        created_at=utcnow_iso(),
        origin=plan.origin_hash,
        cell_identity=plan.drawn.cell_identity,
        shared=plan.spec.shared_part(),
        # Every arm reads this one version, so no arm's election moves another's scale.
        ruler_version=plan.session.store.ruler.version(),
    )


def _refuse_off_record(
    record: HeadToHeadRecord, plan: CyclePlan, arms: Mapping[str, str], *, stood_by: str
) -> None:
    """*stood_by* names what *record* is: the stored declaration, or this act's first arm."""
    arm = _arm_of(plan)
    shared = plan.spec.shared_part()
    differs = [
        name
        for name in SharedPart.model_fields
        if getattr(record.shared, name) != getattr(shared, name)
    ]
    if record.origin != plan.origin_hash:
        differs.append("origin")
    identity = moved_leaves(record.cell_identity, plan.drawn.cell_identity)
    if differs or identity:
        running = {**shared.model_dump(mode="json"), "origin": plan.origin_hash}
        stood = {**record.shared.model_dump(mode="json"), "origin": record.origin}
        lines = [_differs_line(n, stood[n], running[n]) for n in differs]
        lines += [f"cell identity {leaf}" for leaf in identity]
        differs += identity
        raise ConflictError(
            f"arm {arm.arm_key} of head-to-head {arm.head_to_head_id} differs from {stood_by} on "
            f"{'; '.join(lines)}, so it would "
            "not be graded on that bench set. Nothing was minted: declare the arms alike, or name "
            "a new head-to-head id.",
            code="arm_off_bench_set",
            details={"differs_on": differs, "declared_origin": record.origin, "arms": dict(arms)},
            next_acts=(
                NextAct(field="head_to_head.head_to_head_id", value="one no head-to-head holds"),
            ),
        )
    if (taken := arms.get(arm.arm_key)) is not None:
        raise ConflictError(
            f"arm {arm.arm_key} of {arm.head_to_head_id} is campaign {taken} already; nothing was "
            "minted",
            code="arm_taken",
        )


def _declared_by(record: HeadToHeadRecord, arms: Mapping[str, str]) -> str:
    held = ", ".join(f"{key}={cid}" for key, cid in sorted(arms.items())) or "no campaign left"
    return f"its record, declared {record.created_at} on origin {record.origin} (arms: {held})"


def _held_to_record(
    plans: Sequence[CyclePlan],
    stored: HeadToHeadRecord | None,
    standing: Mapping[str, Campaign],
) -> HeadToHeadRecord:
    """Every arm held to *stored*, else to this act's first arm, and to the arms *standing*."""
    first = _arm_of(plans[0])
    arms = {key: campaign.campaign_id for key, campaign in standing.items()}
    record = _record_of(plans[0]) if stored is None else stored
    stood_by = f"arm {first.arm_key}" if stored is None else _declared_by(stored, arms)
    for plan in plans:
        _refuse_off_record(record, plan, arms, stood_by=stood_by)
    return record


def _numbered(plans: Sequence[CyclePlan], standing: Mapping[str, Campaign]) -> list[CyclePlan]:
    """Each arm's replicate: 1 + the arms on its treatment before it; a replicate's arms share a seed."""
    taken = Counter(campaign.treatment.digest for campaign in standing.values())
    numbered: list[CyclePlan] = []
    for plan in plans:
        taken[plan.treatment.digest] += 1
        arm = Arm(**dict(_arm_of(plan)), replicate=taken[plan.treatment.digest])
        numbered.append(replace(plan, purpose=Compare(arm=arm)))
    return numbered


def arm_config(
    session: Launch, layers: ConfigLayers, request: HeadToHeadRequest, arm: ArmRequest
) -> tuple[Launch, CampaignConfig]:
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
                "an arm stops on its budget, never on a fitness: drop the halt fitness",
                code="arm_halt_refused",
            )
        seat = request.seat(arm)
        plans.append(
            resolve_cycle_plan(armed, config, seat, dataset, origin_override=origin_override)
        )
    _held_to_record(
        plans,
        session.store.campaigns.load_head_to_head(request.head_to_head_id),
        standing_arms(session.store, request.head_to_head_id),
    )
    for plan in plans:
        bound = await cell_bound(plan.session, plan.pipeline_params)
        measured = measured_cell_price(
            plan.session.store, plan.session.bank.dataset_hash, plan.pipeline_params
        )
        refuse_arm_below_round(
            _arm_of(plan),
            plan.cycle.config,
            plan.optimizer,
            search=len(plan.partition.search),
            cell_usd=None if bound is None else bound.usd,
            unpriced=() if bound is None else bound.unpriced,
            measured_cell_usd=None if measured is None else measured.usd,
        )
        if not plan.partition.bench:
            raise PayloadInvalidError(
                f"arm {_arm_of(plan).arm_key} holds no rows out: a head-to-head is judged on its bench, "
                "so declare a dataset_split with bench rows",
                code="arm_bench_unsplit",
            )
    return plans


def _prompt_axes_only(
    session: Launch, campaign_config: CampaignConfig
) -> dict[str, NodeSearchNarrowing]:
    return {
        node.name: campaign_config.optimizer_narrowing.get(
            node.name, NodeSearchNarrowing()
        ).model_copy(update={"param_keys": []})
        for node in session.pipeline_read.declared_schema().declared_nodes
    }


def fresh_campaign_id(session: Launch) -> str:
    return session.store.campaigns.claim_campaign_id(
        session.measured_dataset, session.store.charges
    )


def _mint_campaign(
    plan: CyclePlan, *, hop: CycleHop, adopting: str | None, opening: Opening | None
) -> Session:
    """``hop.campaign_id`` is the CALLER's, so an L4 inner spawn lands back on a campaign it ran."""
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
            log.append(
                CommandLanded(subject=drafted, onto=session.store.campaigns.subject(hop).key)
            )
    # The mint first, its start on it; then the draw, so it is on disk before any launch, fork or
    # read of the cycle, and what the origin hash was taken under, before the campaign is visible.
    campaigns.mint_cycle(hop, CycleMintedRecord(start=plan.cycle.own_start))
    campaigns.append(hop, plan.drawn)
    # Its job lands with its share on a ledger that exists, before any sibling can list the campaign.
    if opening is not None:
        opening.land(hop)
    campaign = Campaign(
        campaign_id=hop.campaign_id,
        dataset_name=session.measured_dataset,
        created_at=now,
        root_cycle_id=hop.cycle_id,
        root_content_hash=plan.origin_hash,
        treatment=plan.treatment,
        declaration=declaration,
        lifecycle_status="active",
    )
    session = session.bound(CampaignCycle(campaign, hop.cycle_id))
    session.record_resolved_run()
    declare_run_wiring(session, plan.cycle.config, selected=plan.optimizer)
    # The mint's commit, last: a mint that dies before it leaves no campaign to list.
    campaigns.create_campaign(campaign)
    # The name labels the bank its newest campaign declares; a sandbox's datasets are the account's.
    if not session.store.campaigns.inner:
        session.store.tenant_datasets.relabel(
            session.measured_dataset, declaration.spec.dataset_hash
        )
    return session


def mint(
    plan: CyclePlan, *, campaign_id: str, adopting: str | None, opening: Opening | None = None
) -> OpenedCycle:
    """*adopting* is a draft whose ledger paid toward this cycle before it existed; *opening*'s
    raise stamps the cycle from before anything of it is written, and its job lands on it once
    its ledger exists (a job-less mint is a test's)."""
    # Never sweep the inner sandbox here: its key carries the campaign id, so only ANOTHER's dies.
    hop = CycleHop(campaign_id=campaign_id, cycle_id=plan.cycle_id)
    if opening is not None:
        opening.owns(hop)
    return OpenedCycle(
        cycle=plan.cycle,
        session=_mint_campaign(plan, hop=hop, adopting=adopting, opening=opening),
        optimizer=plan.optimizer,
    )


@contextmanager
def _record_held(plans: Sequence[CyclePlan]) -> Iterator[HeadToHeadRecord | None]:
    """An act's arms hold their head-to-head's record from before anything it pays through their mint."""
    first = plans[0]
    if not isinstance(first.purpose, ArmSeat):
        yield None
        return
    with first.session.store.campaigns.head_to_head_held(_arm_of(first).head_to_head_id) as stored:
        yield stored


def _mint_all(
    plans: Sequence[CyclePlan],
    *,
    adopting: str | None,
    stored: HeadToHeadRecord | None,
    openings: Sequence[Opening],
) -> Iterator[OpenedCycle]:
    """Arms join their head-to-head on the framed plans they mint, each answered as it lands, so a
    raise at a later arm leaves the earlier ones owned; each campaign id is drawn here, past every
    refusal."""
    first = plans[0]
    if isinstance(first.purpose, ArmSeat):
        stores = first.session.store
        standing = standing_arms(stores, _arm_of(first).head_to_head_id)
        record = _held_to_record(plans, stored, standing)
        if stored is None:
            stores.campaigns.declare_head_to_head(record)
        plans = _numbered(plans, standing)
    for i, plan in enumerate(plans):
        yield mint(
            plan,
            campaign_id=fresh_campaign_id(plan.session),
            adopting=adopting if i == 0 else None,
            opening=openings[i] if openings else None,
        )


def mint_arms(
    plans: Sequence[CyclePlan], *, adopting: str | None, openings: Sequence[Opening] = ()
) -> Iterator[OpenedCycle]:
    """*plans* from ``arm_plans``, framed already: a check-in's arms frame nothing. One per
    *openings*' job, each naming its cycle off the loop (`minted_off_loop`)."""
    with _record_held(plans) as stored:
        yield from _mint_all(plans, adopting=adopting, stored=stored, openings=openings)


async def minted_off_loop(minting: Iterator[OpenedCycle]) -> AsyncIterator[OpenedCycle]:
    """Each mint off the loop: one naming its job waits on the admission gate."""
    while (cycle := await asyncio.to_thread(next, minting, None)) is not None:
        yield cycle


async def mint_framed_arms(
    session: Launch,
    plans: Sequence[CyclePlan],
    *,
    task_text: str | None = None,
    openings: Sequence[Opening] = (),
) -> AsyncIterator[OpenedCycle]:
    """*plans* from ``arm_plans``: a framing the dataset still owes is paid once and frames every
    arm. The cycle id hashes the framing, so its call bills a draft ledger the first mint adopts or
    a refusal discards."""
    description = _description_to_decompose(session, plans[0].cycle.config, task_text)
    if description is None:
        async for cycle in minted_off_loop(mint_arms(plans, adopting=None, openings=openings)):
            yield cycle
        return
    with _record_held(plans) as stored:
        drafts = session.store.drafts
        draft_id = mint_draft_id()
        make_dirs(drafts.draft_dir(draft_id))
        try:
            framed = await _framed(session, plans, description, draft_id)
            minting = _mint_all(framed, adopting=draft_id, stored=stored, openings=openings)
            async for cycle in minted_off_loop(minting):
                yield cycle
        except BaseException:
            drafts.discard(drafts.hold(draft_id))
            raise


def _description_to_decompose(
    session: Launch, campaign_config: CampaignConfig, task_text: str | None
) -> str | None:
    if campaign_config.task_framing == "off":
        return None
    if task_text:
        return task_text
    if session.dataset is None or committed_task_context(session.store, session.dataset):
        return None
    return read_dataset_framing(session.dataset).description or None


async def mint_framed_cycle(
    session: Launch,
    config: CampaignConfig,
    dataset: Sequence[Sample],
    *,
    task_text: str | None,
    origin_override: dict[str, NodePrompt] | None = None,
    opening: Opening | None = None,
) -> OpenedCycle:
    """An optimize run; an arm is planned with its head-to-head, and an L4 inner cell mints
    through ``mint``, so cells never race to decompose."""
    # Every refusal the mint owes, before the check-in below bills.
    plan = resolve_cycle_plan(session, config, Optimize(), dataset, origin_override=origin_override)
    openings = () if opening is None else (opening,)
    minting = mint_framed_arms(session, [plan], task_text=task_text, openings=openings)
    (minted,) = [cycle async for cycle in minting]
    return minted


async def _framed(
    session: Launch, plans: Sequence[CyclePlan], description: str, draft_id: str
) -> list[CyclePlan]:
    assert session.dataset_name, "a framing commits to the dataset the session opened"
    with scoped(ledger=draft_ledger(session.store, draft_id)):
        async with paid_call(stores=session.store, bucket="checkin", provider=checkin_provider()):
            await commit_task_framing(
                session.store,
                session.dataset_name,
                description,
                prompt_fields=(
                    f
                    for node in session.pipeline_read.declared_schema().prompt_nodes()
                    for f in node.prompt_fields
                ),
            )
    return [
        replace(plan, framing=campaign_framing(session.store, plan.cycle.config, session.dataset))
        for plan in plans
    ]
