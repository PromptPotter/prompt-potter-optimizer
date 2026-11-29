from __future__ import annotations

import asyncio
import functools
from collections import Counter
from collections.abc import AsyncIterator, Collection, Iterator, Mapping, Sequence
from contextlib import AbstractAsyncContextManager, asynccontextmanager, contextmanager
from copy import copy
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any

from pydantic import JsonValue

from promptpotter.application.bench.fork import (
    cut_operator_fork,
    fork_config,
    operator_start,
)
from promptpotter.application.bench.task_context import (
    campaign_framing,
    checkin_provider,
    commit_task_framing,
    committed_task_context,
    draft_ledger,
)
from promptpotter.application.config_map import bench_defaults_pin, measured_address
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    declare_run,
    effective_config,
    runnable_definition,
)
from promptpotter.application.datasets.draft_build import draft_task_context
from promptpotter.application.datasets.draft_campaign import mint_draft_id, owned_draft
from promptpotter.application.datasets.loaders import cut_bank, definition_source
from promptpotter.application.datasets.origin_readiness import FieldGap, origin_readiness
from promptpotter.application.datasets.startability import upload_source
from promptpotter.application.initialization.wiring import (
    bind_cycle_session,
    bind_resolution,
    declare_run_wiring,
    init_services,
    laid_session,
)
from promptpotter.application.jobs.holds import draft_sends, sends_on
from promptpotter.application.jobs.launcher.admission import LaunchAsk, campaign_sends, paid_call
from promptpotter.application.optimizer_manifest import ManifestSelection, select_optimizer
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.pipeline_resolve import (
    DraftPipeline,
    ServedPipeline,
    campaign_admits,
    campaign_connector,
    cycle_config,
    defaults_drift,
    draft_config,
    draft_pipeline,
    drawn_partition,
    laid_config,
    mint_facts,
)
from promptpotter.application.preflight import (
    check_search_split_holds_round,
    optimizer_node_configs,
    refuse_arm_below_round,
    refuse_below_reasoning_floor,
    refuse_off_contract,
    refuse_unfit_pipeline,
    route_refusal,
)
from promptpotter.application.scoring.sample_measurement import cell_bound, measured_cell_price
from promptpotter.application.session import Launch, Session
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank, Sample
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
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.command_events import CommandLanded, draft_subject
from promptpotter.domain.command_kinds import ArmRequest, ForkCyclePayload, HeadToHeadRequest
from promptpotter.domain.cycle_paths import CycleHop, validate_path_component
from promptpotter.domain.cycle_state import RESOLVED_RUN
from promptpotter.domain.dataset_source import Source
from promptpotter.domain.job import CampaignLaunch, EmbeddedRun, InnerRun
from promptpotter.domain.opt_search_point import NodePrompt, OptSearchPoint
from promptpotter.domain.pipeline_params import PipelineParams, moved_leaves
from promptpotter.domain.pipeline_schema import CapabilityMenu, NodeSearchNarrowing, PipelineSchema
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.lineage import CycleMintedRecord, CycleStart, OriginSource
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import BackendRevision, DefaultsDrift, RunWiringRecord
from promptpotter.domain.search_point import TaskDecomposition
from promptpotter.domain.spend import Budget
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.llm.wallet import Send
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.dataset_access import (
    ResolvedDataset,
    claim_own_definition,
    own_definition,
    read_dataset_framing,
    resolve_dataset,
    write_own_definition,
)
from promptpotter.infrastructure.store.draft_store import DraftClaim
from promptpotter.infrastructure.store.io import make_dirs
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import ConflictError, NextAct, PayloadInvalidError
from promptpotter.shared.hashing import stable_hash

if TYPE_CHECKING:
    from promptpotter.application.datasets.authored import ConfigLayers
    from promptpotter.application.jobs.launcher.opening import Opening
    from promptpotter.application.pipeline_resolve import DraftPipeline
    from promptpotter.application.session import Launch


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
    """An arm is a launch of its own: its control, flight, held budget and readout are its span's,
    never a sibling's."""
    armed, config = laid_session(session, layers.over(request.declared_optimization(arm)))
    return replace(armed, span=copy(armed.span)), config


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


def _minted(
    plan: CyclePlan, *, campaign_id: str, adopting: str | None, opening: Opening | None
) -> OpenedCycle:
    """One plan's campaign written: *adopting* is a draft whose ledger paid toward this cycle
    before it existed; *opening*'s raise stamps the cycle from before anything of it is written,
    and its job lands on it once its ledger exists (a job-less mint is a test's)."""
    # Never sweep the inner sandbox here: its key carries the campaign id, so only ANOTHER's dies.
    hop = CycleHop(campaign_id=campaign_id, cycle_id=plan.cycle_id)
    if opening is not None:
        opening.owns(hop)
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
    return OpenedCycle(cycle=plan.cycle, session=session, optimizer=plan.optimizer)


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
    campaign_id: str | None,
    stored: HeadToHeadRecord | None,
    openings: Sequence[Opening],
) -> Iterator[OpenedCycle]:
    """Arms join their head-to-head on the framed plans they mint, each answered as it lands, so a
    raise at a later arm leaves the earlier ones owned; each campaign id is drawn here, past every
    refusal, unless its caller names it."""
    first = plans[0]
    if isinstance(first.purpose, ArmSeat):
        stores = first.session.store
        standing = standing_arms(stores, _arm_of(first).head_to_head_id)
        record = _held_to_record(plans, stored, standing)
        if stored is None:
            stores.campaigns.declare_head_to_head(record)
        plans = _numbered(plans, standing)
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
    task_text: str | None = None,
    adopting: str | None = None,
    campaign_id: str | None = None,
) -> AsyncIterator[OpenedCycle]:
    """THE mint of a launch's campaigns, at every door: *plans* from `resolve_cycle_plan` or
    `arm_plans`, one per *openings*' job, each minted off the loop and answered as it lands. A
    framing the dataset still owes is paid once and frames every arm; the cycle id hashes it, so
    its call bills a draft ledger the first mint adopts or a refusal discards. A check-in's Start
    *adopting* its draft, and an L4 inner seat landing back on the *campaign_id* it ran, frame
    nothing, so cells never race to decompose."""
    assert campaign_id is None or len(plans) == 1, "a caller's campaign id names one cycle"
    first = plans[0]
    description = (
        _description_to_decompose(first.session, first.cycle.config, task_text)
        if adopting is None and campaign_id is None
        else None
    )
    drafts = first.session.store.drafts
    with _record_held(plans) as stored:
        draft_id = None if description is None else mint_draft_id()
        try:
            if description is not None and draft_id is not None:
                make_dirs(drafts.draft_dir(draft_id))
                plans, adopting = await _framed(plans, description, draft_id), draft_id
            minting = _mint_all(
                plans, adopting=adopting, campaign_id=campaign_id, stored=stored, openings=openings
            )
            # Each off the loop: one naming its job waits on the admission gate.
            while (cycle := await asyncio.to_thread(next, minting, None)) is not None:
                yield cycle
        except BaseException:
            if draft_id is not None:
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


async def _framed(plans: Sequence[CyclePlan], description: str, draft_id: str) -> list[CyclePlan]:
    session = plans[0].session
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


class OriginIncompleteError(PayloadInvalidError):
    code = "origin_incomplete"

    def __init__(self, gaps: tuple[FieldGap, ...]) -> None:
        self.gaps = gaps
        fields = ", ".join(gap.field for gap in gaps) or "<none>"
        super().__init__(
            f"origin incomplete, nothing minted — unresolved fields: {fields}",
            details={"gaps": [gap.model_dump() for gap in gaps]},
        )


def assert_origin_ready(draft: DraftFile, pipeline: DraftPipeline) -> None:
    readiness = origin_readiness(draft, pipeline)
    if not readiness.complete:
        raise OriginIncompleteError(readiness.gaps)


@dataclass(frozen=True, slots=True)
class Hosted:
    """A host program's own run (`embedded_run.py`), held by the process that filed it: no slot,
    as the host schedules itself; a mint's session on its *program*, its bank *rows*."""

    program: object | None = None
    rows: Sequence[Sample] | None = None


class LaunchRequest:
    """What every launch kind states, and all `open_cycle.py::hold` reads, its admission's half as
    data (`ask`): a kind states only its data,
    and the members it shares with the others are spelled here once. One with no ``at`` mints its
    cycle at its `open`; the rest open the cycle ``at`` names, a fork the one its `stand` cut."""

    __slots__ = ()
    budget: Budget

    @property
    def at(self) -> CampaignCycle | None:
        return None

    @property
    def step_rounds(self) -> int | None:
        return None

    @property
    def campaign(self) -> Campaign | None:
        """What it spends on: its cycle's campaign, none where its open mints one."""
        return None if self.at is None else self.at.campaign

    def armed_budget(self, stores: Stores) -> Budget:
        """The axes an operator named: its campaign's money and its cycle's own."""
        return Budget() if self.at is None else stores.campaigns.armed_budget(self.at)

    @property
    def hosted(self) -> Hosted | None:
        return None

    @property
    def dataset_name(self) -> str:
        raise NotImplementedError

    @property
    def holder(self) -> CampaignLaunch | EmbeddedRun | InnerRun:
        """Slotted unless a host or an enclosing run schedules it."""
        if self.hosted is not None:
            return EmbeddedRun(self.dataset_name)
        return CampaignLaunch(self.dataset_name)

    def connector(self, stores: Stores) -> Connector:
        """Its campaign's, as minted; else its definition's."""
        if self.campaign is not None:
            return campaign_connector(self.campaign)
        return runnable_definition(resolve_dataset(stores, self.dataset_name)).owner

    def endpoint(self, stores: Stores) -> str | None:
        """The definition's, as the run's session reads it."""
        return runnable_definition(resolve_dataset(stores, self.dataset_name)).endpoint

    def declares(self, stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        """The budget its config declares and what that config sends, read once."""
        raise NotImplementedError

    def ask(self, stores: Stores) -> LaunchAsk:
        """What its admission reads, as data, in the process its run holds in."""
        declared, sends = self.declares(stores)
        return LaunchAsk(
            holder=self.holder,
            at=self.at,
            campaign=self.campaign,
            declared=declared,
            armed=self.armed_budget(stores),
            requested=self.budget,
            step_rounds=self.step_rounds,
            sends=sends,
        )

    def open(self, opening: Opening) -> AbstractAsyncContextManager[OpenedCycle]:
        """A mint lands its job on the cycle once its ledger exists (`Opening.land`)."""
        raise NotImplementedError

    def stand(self, _opening: Opening) -> LaunchRequest:
        """What it opens once admitted, under its admission's gate: itself, unless a kind cuts."""
        return self


@dataclass(frozen=True, slots=True)
class FreshMint(LaunchRequest):
    # Resolved once, where the request is built (`commands/launching.py::mint_campaign`).
    dataset: ResolvedDataset
    budget: Budget
    layers: ConfigLayers
    task_text: str | None
    step_rounds: int | None = None
    hosted: Hosted | None = field(default=None)  # a field: the shape's inherited one is no default

    @property
    def dataset_name(self) -> str:
        return self.dataset.name

    def connector(self, _stores: Stores) -> Connector:
        return runnable_definition(self.dataset).owner

    def endpoint(self, _stores: Stores) -> str | None:
        return runnable_definition(self.dataset).endpoint

    def campaign_config(self, stores: Stores) -> CampaignConfig:
        """Bound to no node: what the mint admits and sends reads no pipeline."""
        return laid_config(
            stores, self.layers, connector=self.connector(stores), schema=None
        ).config

    def declares(self, stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        config = self.campaign_config(stores)
        return config.optimization.budget, sends_on(stores, config, self.connector(stores))

    @asynccontextmanager
    async def open(self, opening: Opening) -> AsyncIterator[OpenedCycle]:
        """The session, past the probe, then the mint: a refused one writes nothing. A host's
        *rows* replace the definition's bank, which the mint labels."""
        stores, hosted = opening.stores, self.hosted or Hosted()
        async with init_services(
            dataset_name=self.dataset_name,
            identity=stores.identity,
            stores=stores,
            program=hosted.program,
        ) as session:
            if hosted.rows is not None:
                bank = Bank.of(hosted.rows)
                stores.tenant_datasets.put_bank(bank)
                session = replace(session, bank=bank)
            session, config = laid_session(session, self.layers)
            # Every refusal the mint owes, before its framing bills.
            plan = resolve_cycle_plan(session, config, Optimize(), session.bank.samples)
            (minted,) = [
                c async for c in mint([plan], openings=(opening,), task_text=self.task_text)
            ]
            yield minted


@dataclass(frozen=True, slots=True)
class ExistingCycle(LaunchRequest):
    at: CampaignCycle = field()  # a field: the shape's inherited `at` is no default
    budget: Budget
    step_rounds: int | None = None
    hosted: Hosted | None = field(default=None)

    @property
    def dataset_name(self) -> str:
        return self.at.campaign.dataset_name

    def declares(self, stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        budget = cycle_config(stores, self.at).config.optimization.budget
        return budget, campaign_sends(stores, self.at)

    @asynccontextmanager
    async def open(self, opening: Opening) -> AsyncIterator[OpenedCycle]:
        """The cycle on disk, bound and drift-checked, in the process its run runs in."""
        async with bind_cycle_session(opening.stores, self.at) as session:
            yield OpenedCycle.resumed(
                resolve_resume(session, self.at.campaign, session.bank.samples)
            )


@dataclass(frozen=True, slots=True)
class ForkLaunch(LaunchRequest):
    """An operator's fork of *parent*, admitted on its parent's campaign before any cut: its
    `stand` cuts the child, so a refused fork writes nothing."""

    parent: CampaignCycle
    payload: ForkCyclePayload
    start: CycleStart  # as `parse_cycle_start` froze it; `operator_start` lays it for the cut
    budget: Budget

    @property
    def dataset_name(self) -> str:
        return self.parent.campaign.dataset_name

    @property
    def holder(self) -> CampaignLaunch:
        return CampaignLaunch(self.dataset_name, campaign_id=self.parent.campaign.campaign_id)

    @property
    def campaign(self) -> Campaign:
        return self.parent.campaign

    def armed_budget(self, stores: Stores) -> Budget:
        # A fork inherits no standing budget of its parent's cycle.
        return stores.campaigns.read_campaign_ceiling(self.parent.campaign).budget

    def declares(self, stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        start = operator_start(stores, self.payload, self.start)
        config = fork_config(stores, self.parent, start).config
        return config.optimization.budget, sends_on(stores, config, self.connector(stores))

    def stand(self, opening: Opening) -> ExistingCycle:
        """Cut under its admission's gate, its share landed on the child: no sibling admitted after
        it reads the campaign without that share, and a refusal before here cut nothing."""
        # Its exit withdraws the cut until the fork takes it.
        cut = opening.cut = cut_operator_fork(opening.stores, self.payload, self.start)
        opening.land(cut.child)
        return ExistingCycle(self.parent._replace(cycle_id=cut.child.cycle_id), self.budget)


@dataclass(frozen=True, slots=True)
class InnerSeat(LaunchRequest):
    """A seat's inner campaign, planned before its admission: minted at its open where *at* names
    none, else resumed. A share of the enclosing run's book, never a slot."""

    plan: CyclePlan
    campaign_id: str
    dataset_name: str = field()  # a field: the shape's inherited `dataset_name` is no default
    at: CampaignCycle | None = field()
    budget: Budget = field(default_factory=Budget)

    @property
    def holder(self) -> InnerRun:
        return InnerRun(self.dataset_name)

    def declares(self, _stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        # Each send is admitted by its own book AND the ROOT's; its share bounds every checkpoint.
        return self.plan.cycle.config.optimization.budget, ()

    @asynccontextmanager
    async def open(self, opening: Opening) -> AsyncIterator[OpenedCycle]:
        if self.at is not None:
            yield OpenedCycle.resumed(self.plan)
            return
        minting = mint([self.plan], openings=(opening,), campaign_id=self.campaign_id)
        (minted,) = [c async for c in minting]
        yield minted


def commit_upload_definition(
    stores: Stores,
    draft: DraftFile,
    *,
    source: dict[str, Any],
    pipeline: DraftPipeline,
) -> None:
    """Called once the cut *source* names passed every mint refusal: a refused Start takes no slug.
    Writes the definition, its ``campaign`` the draft's layers laid (`ConfigLayers.block`): the
    dataset's block from here on, as a shipped dataset's `dataset.yaml::campaign` is."""
    write_own_definition(
        stores,
        draft.slug,
        source=source,
        pipeline=pipeline.local,
        campaign=pipeline.config_layers.block(),
        description=draft.confirmed_task(),
        framing=draft_task_context(draft),
        origin=draft.committed_prompts(pipeline.chain),
    )
    persist_origin_answer_terms(stores, draft.slug, draft)


def persist_origin_answer_terms(stores: Stores, slug: str, draft: DraftFile) -> None:
    """Tenant datasets only: a reopened repo benchmark is not ours to mutate."""
    if draft.answer_terms and own_definition(stores, slug) is not None:
        stores.tenant_datasets.write_answer_terms(slug, draft.answer_terms)


@dataclass(frozen=True, slots=True)
class CheckinStart(LaunchRequest):
    """Carries the claim, never the draft: the claim refuses every edit until the mint closes."""

    claim: DraftClaim
    # The queue's label alone (`DraftFile.dataset_name`); every decision reads the draft.
    dataset_name: str = field()  # a field: the shape's inherited name is no default
    budget: Budget
    # The Start's one backend read, taken where its origin's readiness was checked.
    served: ServedPipeline

    @property
    def holder(self) -> CampaignLaunch:
        return CampaignLaunch(self.dataset_name, draft_id=self.claim.draft_id)

    def connector(self, _stores: Stores) -> Connector:
        return self.served.connector

    def endpoint(self, _stores: Stores) -> str | None:
        return self.served.endpoint

    def declares(self, stores: Stores) -> tuple[Budget, tuple[Send, ...]]:
        draft = owned_draft(stores, self.claim.draft_id)
        return draft_config(stores, draft).optimization.budget, draft_sends(stores, draft)

    @asynccontextmanager
    async def open(self, opening: Opening) -> AsyncIterator[OpenedCycle]:
        """Nothing before the slot is HELD touches the draft: it lands, mints and closes here."""
        stores, draft_id = opening.stores, self.claim.draft_id
        async with open_checkin(stores, draft_id, self.served, overlays=[{}]) as opened:
            session, config = laid_session(opened.session, opened.layers)
            plan = resolve_cycle_plan(
                session,
                config,
                Optimize(),
                session.bank.samples,
                origin_override=opened.origin_override,
            )
            (minted,) = [c async for c in mint([plan], openings=(opening,), adopting=draft_id)]
            yield minted


def _land_draft(
    stores: Stores,
    draft: DraftFile,
    pipeline: DraftPipeline,
    overlays: Sequence[Mapping[str, JsonValue]],
) -> dict[str, NodePrompt] | None:
    """An upload's definition lands once its cut passed every mint refusal of each config the
    Start runs (the draft's, under each overlay), so a refused Start takes no slug. One its own
    upload landed is a Start refused after landing: the retry lands the draft again. Answers the
    origin an authored check-in over an existing dataset overrides."""
    params, chain = pipeline.params, pipeline.chain
    basis = draft.basis
    if isinstance(basis, DatasetBasis):
        persist_origin_answer_terms(stores, basis.dataset, draft)
        # An origin authored over an existing slug writes no dataset: only the override carries it.
        # `committed_prompts` rather than the raw map, or the label enumeration is lost.
        return (
            {step: NodePrompt(fields=f) for step, f in draft.committed_prompts(chain).items()}
            if draft.authored_prompts()
            else None
        )
    source = upload_source(draft, basis)
    # The writer's own claim, asked before the mint's refusals: a held name is refused as itself,
    # and one the account holds is new to this upload unless its own earlier landing wrote it.
    own = own_definition(stores, draft.slug)
    claim_own_definition(
        stores,
        draft.slug,
        new=own is not None and definition_source(own) != Source.of(source),
    )
    rows = cut_bank(stores, source)
    for overlay in overlays:
        config = laid_config(
            stores,
            pipeline.config_layers.over(overlay),
            connector=pipeline.connector,
            schema=pipeline.declared,
        ).config
        refuse_unrunnable(
            config,
            select_optimizer(config.optimization),
            rows,
            params,
            chain,
            stores=stores,
            connector=pipeline.connector,
        )
    commit_upload_definition(stores, draft, source=source, pipeline=pipeline)
    return None


@dataclass(frozen=True, slots=True)
class OpenedCheckin:
    """A Start's draft past its landing, with the session and layers every arm of it declares on."""

    draft: DraftFile
    session: Launch
    layers: ConfigLayers
    origin_override: dict[str, NodePrompt] | None


@asynccontextmanager
async def open_checkin(
    stores: Stores,
    draft_id: str,
    served: ServedPipeline,
    *,
    overlays: Sequence[Mapping[str, JsonValue]],
) -> AsyncIterator[OpenedCheckin]:
    """*overlays* are what each campaign the Start mints lays over the draft's `optimization`;
    *served* is the Start's one backend read, its readiness checked at the admission."""
    draft = owned_draft(stores, draft_id)
    pipeline = draft_pipeline(stores, draft, served)
    # Off the loop: the landing re-reads the kept upload and writes the draft's definition.
    origin_override = await asyncio.to_thread(_land_draft, stores, draft, pipeline, overlays)
    async with init_services(
        dataset_name=draft.dataset_name, identity=stores.identity, stores=stores, served=served
    ) as session:
        yield OpenedCheckin(draft, session, pipeline.config_layers, origin_override)
