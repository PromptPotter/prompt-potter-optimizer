import asyncio
import functools
from collections.abc import AsyncIterator, Iterable, Iterator, Mapping, Sequence
from contextlib import asynccontextmanager, nullcontext
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, Literal

from promptpotter.application.bench.fork import fork_config, fork_edge
from promptpotter.application.config_map import measured_address
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    DatasetDefinition,
    RunnableDefinition,
    committed_task_context,
    declare_run,
    defaults_config,
    draft_definition,
    effective_config,
)
from promptpotter.application.datasets.draft_build import draft_task_context, origin_readiness
from promptpotter.application.datasets.origin_readiness import FieldGap
from promptpotter.application.datasets.startability import upload_source
from promptpotter.application.initialization.roots import bare_name, elected, root_name, stands_in, start_of
from promptpotter.application.initialization.wiring import (
    bind_resolution,
    declare_run_wiring,
    init_services,
    laid_session,
)
from promptpotter.application.jobs.launcher.admission import land_admitted
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.optimizer_contract import MintFacts
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.origin import resolve_origin_opt_search_point
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    campaign_admits,
    cycle_config,
    defaults_drift,
    draft_source,
    drawn_partition,
    resolved,
)
from promptpotter.application.preflight import (
    refuse_below_reasoning_floor,
    refuse_off_contract,
    refuse_pass_too_large,
    refuse_root_below_round,
    refuse_search_split_below_round,
    refuse_unfit_pipeline,
    route_refusal,
)
from promptpotter.application.scoring.sample_measurement import measured_cell_price, point_bound, refuse_unsendable
from promptpotter.application.session import Launch, Session
from promptpotter.domain.arms import PointContext
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.bench import BankPartition, BenchTrigger, partition_bank
from promptpotter.domain.campaign import (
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
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig, CycleConfig, LaidSpan
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.command_events import CampaignRootRecord, CommandLanded, draft_subject
from promptpotter.domain.command_kinds import CommandKind, NextAct
from promptpotter.domain.command_payloads import RootStart, sent
from promptpotter.domain.cycle_paths import CycleHop, Subject, validate_path_component
from promptpotter.domain.cycle_state import LAUNCH_WIRING, RESOLVED_RUN
from promptpotter.domain.layer_fold import Layer, fold_layers, patch_between
from promptpotter.domain.opt_search_point import NodePrompt, OptSearchPoint, SnippetVersion
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.pipeline_params import CellIdentity, PipelineParams, laid_calls, moved_leaves
from promptpotter.domain.pipeline_schema import NodeSearchNarrowing, PipelineSchema
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.lineage import CutRead, CycleMintedRecord, CycleStart
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import BackendRevision, DefaultsDrift
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.spend import Budget
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.store.dataset_access import (
    DatasetFraming,
    DefinitionDocuments,
    own_definition,
    write_own_definition,
)
from promptpotter.infrastructure.store.root import Root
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


def runnable_partition(session: Launch, dataset: Sequence[Sample]) -> BankPartition:
    """The partition a run walks, every refusal it owes on its connector asked before anything is paid or written."""
    res, stores = session.bound_resolution, session.store
    campaign_config, schema, selected = res.cycle.config, res.chain, res.optimizer
    refuse_unfit_pipeline(res)
    refuse_off_contract(res.params, schema)
    partition = partition_bank(dataset, campaign_config.dataset_split, seed=campaign_config.run_seed)
    refuse_search_split_below_round(res, len(partition.search))
    refuse_pass_too_large(session, partition)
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
    # A comparison's names no ruler version until its mint fences it (`_drawn`).
    purpose: Purpose
    schema: PipelineSchema
    pipeline_params: PipelineParams
    origin: OptSearchPoint
    # What the cycle's chain and evaluator admit, which its pools draw and `treatment` hashes.
    admits: frozenset[Presumption]
    partition: BankPartition
    # The draw every later read of the cycle restores, written by the seam that mints it.
    drawn: PartitionRecord
    # Configured as the declaration runs; a mint binds it to the cycle, a resume plans it bound.
    session: Launch
    # The campaign it joins and its name there; no name is its own `campaign_id`, which its mint claims.
    campaign_name: str | None = None
    label: str | None = None
    # The root it copies.
    copied: Campaign | None = None
    # Each root of its campaign whose place its act's roots take, by campaign id.
    places: frozenset[str] = frozenset()

    @property
    def cycle(self) -> CycleConfig:
        return self.session.bound_resolution.cycle

    @functools.cached_property
    def origin_point(self) -> JobSearchPoint:
        """The origin as it is SENT, its reply form and labels rendered: what a price or a cap reads."""
        points = PointContext(schema=self.schema, framing=self.session.framing, demo=self.partition.demo)
        return points.job(self.origin)

    @functools.cached_property
    def origin_hash(self) -> str:
        """What the origin SENDS over its search rows, which two declarations on one origin share; a cell's identity
        is checked beside it (`CampaignSurvey.drawn`)."""
        return self.origin_point.content_hash(list(self.partition.search), answer_terms=self.session.answer_terms)[:12]

    @property
    def declaration(self) -> RunDeclaration:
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


def run_spec(session: Launch, campaign_config: CampaignConfig, purpose: Purpose) -> RunSpec:
    """Every door's ONE spec; a compare run searches prompts alone and is benched."""
    if not isinstance(purpose, Optimize):
        campaign_config = campaign_config.model_copy(
            update={
                "optimizer_narrowing": _prompt_axes_only(session, campaign_config),
                "bench_trigger": _compared_trigger(campaign_config),
            }
        )
    assert session.dataset is not None, "a declaration names the dataset the session opened"
    return declare_run(
        campaign_config,
        root=session.store.root,
        dataset_hash=session.bank.dataset_hash,
        connector=session.dataset.connector,
    )


def resolve_cycle_plan(
    session: Launch,
    config: CampaignConfig,
    purpose: Purpose,
    dataset: Sequence[Sample],
    *,
    start: CycleStart | None = None,
) -> CyclePlan:
    spec = run_spec(session, config, purpose)
    # The one span the mint writes, so the cycle is what it reads back as.
    cycle = CycleConfig.laid(effective_config(spec, session.store.root), [LaidSpan(start=start)])
    return _planned(session, spec, purpose, dataset, cycle)


def _planned(
    session: Launch, spec: RunSpec, purpose: Purpose, dataset: Sequence[Sample], cycle: CycleConfig
) -> CyclePlan:
    configured = bind_resolution(session, cycle)
    res = configured.bound_resolution
    schema, pipeline_params = res.declared, configured.pipeline_params
    partition = runnable_partition(configured, dataset)
    origin = resolve_origin_opt_search_point(
        session.store.root.home,
        dataset=session.dataset,
        start=cycle.origin,
        pipeline_params=pipeline_params,
        schema=schema,
    )
    # A smaller demo pool, or one another seed ranked, leaves a shot out of it.
    shots = {key for prompt in origin.prompts.values() for key in prompt.shots}
    if strays := shots - {row.key for row in partition.demo}:
        raise OperatorInputError(
            f"the prompt this starts from quotes {len(strays)} example row(s) this split keeps outside its demo pool, "
            "where they may be graded: start it on the split it was found on",
            code="pipeline_config_invalid",
        )
    plan = CyclePlan(
        spec=spec,
        purpose=purpose,
        schema=schema,
        pipeline_params=pipeline_params,
        origin=origin,
        admits=campaign_admits(cycle.config, res.chain),
        partition=partition,
        # Slots in the session's bank, whichever rows of it the caller hands in.
        drawn=PartitionRecord.of(
            partition,
            dataset_hash=session.bank.dataset_hash,
            verifier_graded=session.bank.verifier_graded,
            closed_labels=session.bank.closed_labels,
            two_valued_observations=res.two_valued_observations,
            instrument_id=configured.instrument_id,
            cell_identity=configured.cell_identity,
        ),
        session=configured,
    )
    refuse_unsendable(configured, plan.origin_point, partition.search)
    return plan


def refuse_untasked(
    res: Resolution, dataset: DatasetDefinition | None, *, raised: Budget | None = None, owed: str | None = None
) -> None:
    """Refused where a member the rounds walk states the task in its call (`NodeMember.asks_task`) and *res*, on
    *dataset*, holds no word of it: no framing, none *owed* that its launch pays for, no reply form its origin asks. A
    cycle declared at no round walks once its budget is *raised*."""
    asking = [m.name for m in res.optimizer.plan.first_walk if m.asks_task]
    budget = res.cycle.config.optimization.budget.over(raised or Budget())
    if owed or not asking or budget.rounds == 0 or res.read.laid.framing:
        return
    start, home = res.cycle.origin, res.root.home
    origin = resolve_origin_opt_search_point(
        home, dataset, start=start, pipeline_params=res.params, schema=res.declared
    )
    if any(origin.reply_asked(node) for node in res.chain.prompt_nodes()):
        return
    off = res.cycle.config.task_framing == "off"
    said = "drop `task_framing: off`, which sends no description" if off else "state it as the task description"
    raise OperatorInputError(
        f"optimizer {res.optimizer.name!r} tells its model what the task is ({', '.join(asking)}), and this start says "
        f"it nowhere: what does a prompt of this task have to do? Answer it: {said}",
        code="optimizer_unfit_pipeline",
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
    plan, drift = _resumed(session, campaign, dataset)
    if drift.details["stored_hash"] == drift.details["current_hash"] and not drift.moved:
        campaigns = session.store.campaigns
        # What its run stands on the cycle at its start, read off its job's grant: the cycle holds an earlier run's.
        granted = None if (held := campaigns.holder(session.hop)) is None else held.job.granted
        raised = campaigns.read_standing_budget(session.hop).budget if granted is None else granted.standing
        refuse_untasked(plan.session.bound_resolution, session.dataset, raised=raised)
        return plan
    raise drift


def _resumed(session: Session, campaign: Campaign, dataset: Sequence[Sample]) -> tuple[CyclePlan, ConfigDriftError]:
    """*session*'s cycle planned as it runs now, beside what moved under it: each asker refuses on its own share."""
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
        drift=defaults_drift(wired, ran.treatment, ran.session.bound_resolution.optimizer.manifest_laid()),
        floors_moved=[]
        if recorded is None
        else moved_leaves(laid_calls(recorded.model_floors), laid_calls(ran.session.bound_resolution.model_floors)),
        revision_moved=_revision_moved(None if wired is None else wired.backend_revision, ran.session.backend_revision),
        identity_moved=moved_leaves(drawn.cell_identity, checked.session.cell_identity),
        rows_moved=_rows_moved(session),
    )
    return plan, drift


def root_source(stores: Stores, address: str) -> tuple[Subject, Campaign]:
    """What a root's `from_` names and the campaign it is of: that campaign's own root, spelled by its id alone, or a
    candidate of its line."""
    subject = Subject.parse_address(address)
    if subject.inside:
        raise OperatorInputError(f"{address} is an inner run's: it belongs to the run that spawned it")
    campaign = stores.campaigns.campaign(subject.campaign_id)
    if subject.candidate_id:
        return subject, campaign
    if subject.cycle_id not in ("", campaign.root_cycle_id):
        raise OperatorInputError(f"{address} is a fork, never a root: name its campaign, or a candidate of its line")
    return subject._replace(cycle_id=""), campaign


def _candidate_laid(stores: Stores, at: CampaignCycle, named: RoundArm) -> tuple[CycleConfig, CycleStart]:
    """A candidate of *at* as an origin, laid as a fork that names it and edits nothing (`bench/fork.py::fork_config`),
    and the start that states it whole, so the new root reads nothing of its source's."""
    arm = fork_edge(stores.campaigns.standing_rounds(at.hop, moment=None), named.round, named)
    laid = fork_config(stores, at, CycleStart(), CutRead(candidate=arm, rows={}, rounds=None))
    prompts = {} if laid.origin is None else laid.origin.origin_prompts
    filed = [version for span in laid.spans if span.start for version in span.start.snippet_versions or ()]
    return laid, CycleStart(origin_prompts=prompts, snippet_versions=_held_versions(filed, prompts))


def _held_versions(
    versions: Iterable[SnippetVersion], prompts: Mapping[str, NodePrompt]
) -> list[SnippetVersion] | None:
    """Those of *versions* a prompt of *prompts* holds."""
    texts = [text for prompt in prompts.values() for text in prompt.fields.values()]
    return [version for version in versions if any(version.text in text for text in texts)] or None


def laid_over(layers: ConfigLayers, edit: Mapping[str, Any]) -> ConfigLayers:
    """*edit*, by a campaign block's own keys, laid into the act's edit, last."""
    held = [Layer("campaign", layers.campaign), Layer("campaign", dict(edit))]
    return layers._replace(campaign=fold_layers(CAMPAIGN_RULE, held, as_patch=True).document)


# What a root started beside others brings of its source, by a campaign block's own keys; all else is its act's.
_ORIGIN_KEYS = ("pipeline_overlay", "exclude_nodes")
_TREATMENT_KEYS = {"optimizer", "nodes", "arm_gate"}
_SENT_APART: dict[str, Any] = {
    **dict.fromkeys((*_ORIGIN_KEYS, "run_seed"), True),
    "dataset_split": {"bench", "demo"},
    "optimization": {*_TREATMENT_KEYS, "budget", "halt_at_fitness"},
    "optimizer_narrowing": {"__all__": {"param_keys"}},
}


def act_declares(config: CampaignConfig, root: Root) -> dict[str, Any]:
    """What *config* declares that the act of a comparison states for its roots, as a patch over `defaults.yaml`: less
    what each root brings (`root_lay`), what the act sends beside it (the seed, the split's two pools, the budget) and
    what a comparison lays on every root (`run_spec`) or refuses it."""

    def stated(held: CampaignConfig) -> dict[str, Any]:
        document = held.model_dump(mode="json", exclude=_SENT_APART)
        kept = {n: {k: v for k, v in one.items() if v} for n, one in document["optimizer_narrowing"].items()}
        narrowing = {node: one for node, one in kept.items() if one}
        return document | {"optimizer_narrowing": narrowing, "bench_trigger": _compared_trigger(held)}

    under = stated(defaults_config(root))
    # A part the defaults gained since is none of an older map's, and no layer can state its absence.
    under["evaluator"] = {part: text for part, text in under["evaluator"].items() if part in config.evaluator}
    return patch_between(CAMPAIGN_RULE, under, stated(config))


def _edit(root: RootStart) -> dict[str, Any]:
    return {"optimization": sent(root.patch.config_overrides)}


def typed_shares(
    stores: Stores, layers: ConfigLayers, roots: Sequence[RootStart], *, alone: bool
) -> tuple[ConfigLayers, list[RootStart]]:
    """THE answer to whose a node typed for an act is: the act's *layers* without them, and each of its *roots* with its
    share under its own patch. They are the optimizer's the act names (a draft's are filed naming it,
    `ConfigLayers.addressed`), so a root running another takes none; where it names none, the one its layers run where
    a root runs it, else each root's whose manifest declares them. One no such manifest declares is refused."""

    def runs(held: ConfigLayers) -> str:
        return str(held.folded().document["optimization"]["optimizer"])

    loop = dict(layers.campaign.get("optimization") or {})
    if not (typed := loop.pop("nodes", None)):
        return layers, list(roots)
    bare, act = layers._replace(campaign={**layers.campaign, "optimization": loop}), runs(layers)
    names = {root.label: runs(root_lay(stores, bare, root, alone=alone)[0]) for root in roots}
    owners = {act} if loop.get("optimizer") or act in names.values() else {*names.values()}
    rosters = {n: select_optimizer(bench_choice(stores.root, n), stores.root).manifest.nodes for n in owners}
    if stray := sorted(typed.keys() - set().union(*rosters.values())):
        said = f"optimization.nodes names {stray}, which no optimizer it is typed for declares ("
        said += f"{', '.join(sorted(rosters))}): type another optimizer's node on its own root"
        raise OperatorInputError(said, code="optimizer_overlay", details={"refused": said})
    shared = []
    for root in roots:
        nodes = {node: held for node, held in typed.items() if node in rosters.get(names[root.label], ())}
        share = {"optimizer": names[root.label]} | ({"nodes": nodes} if nodes else {})
        held = [Layer("act", {"optimization": share}), Layer("root", _edit(root))]
        edit = fold_layers(CAMPAIGN_RULE, held, as_patch=True).document["optimization"]
        shared.append(RootStart.model_validate(sent(root) | {"patch": sent(root.patch) | {"config_overrides": edit}}))
    return bare, shared


def root_lay(
    stores: Stores, layers: ConfigLayers, root: RootStart, *, alone: bool, start: CycleStart | None = None
) -> tuple[ConfigLayers, CycleStart | None]:
    """*root* over its act's *layers* and the origin its act starts from (*start*): what it is started from, then its
    patch. Alone, its source's whole declaration stands under the act's edit; beside others its source brings its
    origin and its treatment, and everything else is the act's."""
    came_from = None
    if root.from_ is not None:
        subject, source = root_source(stores, root.from_)
        spec = source.declaration.spec
        env, config = spec.environment.target, effective_config(spec, stores.root)
        origin: Mapping[str, Any]
        origin = {key: env[key] for key in _ORIGIN_KEYS if key in env}
        if subject.candidate_id:
            at = CampaignCycle(source, subject.cycle_id)
            own: CycleStart | None
            laid, own = _candidate_laid(
                stores, at, RoundArm(round=subject.round or 0, arm=ArmKey(subject.candidate_id))
            )
            narrowing = laid.config.model_dump(mode="json", exclude_unset=True, include={"optimizer_narrowing"})
            origin = laid_over(ConfigLayers((), origin), {"pipeline_overlay": laid.start_overlay, **narrowing}).campaign
        else:
            own = start_of(stores, source)
        start, came_from = own, subject.address
        if alone:
            seed = {} if spec.run_seed is None else {"run_seed": spec.run_seed}
            declared = laid_over(
                ConfigLayers((), {**spec.loop, **env, **seed}),
                {**origin, "optimization": {"budget": spec.budget.model_dump(mode="json")}},
            )
            basis = ConfigLayers.over_defaults(stores.root, {}).basis
            layers = ConfigLayers((*basis, Layer("campaign", declared.campaign)), layers.campaign)
        else:
            treatment = config.optimization.model_dump(mode="json", exclude_unset=True, include=_TREATMENT_KEYS)
            layers = laid_over(layers, {**origin, "optimization": treatment})
    layers = laid_over(layers, _edit(root))
    if came_from is not None or root.patch.origin_prompts:
        start = _started(start or CycleStart(), came_from, root.patch.origin_prompts)
    return layers, start


def _started(start: CycleStart, came_from: str | None, edited: Mapping[str, NodePrompt]) -> CycleStart:
    """*start* as a root's own: what it came from, and each prompt node *edited* names laid whole, less the snippet
    versions no prompt holds any more."""
    prompts, versions = {**start.origin_prompts, **edited}, start.snippet_versions
    if edited:
        versions = _held_versions(versions or (), prompts)
    return start.model_copy(update={"origin_prompts": prompts, "snippet_versions": versions, "came_from": came_from})


def root_purpose(stores: Stores, campaign_name: str, held: Purpose, *, compared: bool) -> Purpose:
    """The fence of a root that *held* its source's purpose: *compared* (its act's roots are one comparison, or the
    campaign it is started into holds a fenced one), a comparison whose version its mint names."""
    fenced = any(
        isinstance(r.declaration.purpose, Compare) for r in stores.campaigns.roots(campaign_name).held.values()
    )
    return Compare(ruler_version=None) if compared or fenced or isinstance(held, Compare) else held


def _graded_on(res: Resolution, drawn: PartitionRecord, origin: str) -> tuple[BenchSet, CellIdentity]:
    """What grades a root's headline, off its declaration and its draw."""
    bench = bench_set_of(
        dataset_hash=drawn.dataset_hash,
        split=drawn.split,
        bench_rows=drawn.bench_rows,
        evaluator_id=res.grading_id(origin),
        instrument_id=drawn.instrument_id,
        origin_params=res.params,
        origin=origin,
    )
    return bench, drawn.cell_identity


def _refuse_unalike(plans: Sequence[CyclePlan]) -> None:
    """Each plan's headline one quantity with its campaign's oldest standing root's, or the first plan's where none
    stands (`campaign.py::graded_apart`), under a name no standing root holds. A root whose place another takes is not
    read against, and a copy stands where its source does. What only searched apart mints: the read serves it as not
    controlled (`head_to_head.py::pair_guard`)."""
    first, stores, name = plans[0], plans[0].session.store, plans[0].campaign_name
    assert name is not None, "a root is asked alike of the campaign it joins"
    refuse_root_named(stores, name)
    standing, replaced = stores.campaigns.roots(name), first.places | set(stands_in(stores, name).values())
    graded = [_graded_on(plan.session.bound_resolution, plan.drawn, plan.origin_hash) for plan in plans]
    if read := {label: root for label, root in standing.held.items() if root.campaign_id not in replaced}:
        called, oldest = next(iter(read.items()))
        drawn = drawn_partition(stores.campaigns, oldest.root_hop)
        root = _graded_on(resolved(stores, oldest.root_cycle), drawn, oldest.root_content_hash)
        stood_by = f"{called}, started {oldest.created_at},"
    else:
        root, stood_by = graded[0], f"{first.label}"
    # A campaign a copy opens takes its source first, under the source's own name.
    taken = standing.ids
    if (source := first.copied) is not None and not taken and stores.campaigns.standing(source) is None:
        taken[root_name(stores, source)] = source.campaign_id
    for plan, own in zip(plans, graded, strict=True):
        beside = plan.copied is not None and plan.copied.campaign_id in taken.values()
        if not beside and (differs := graded_apart([root, own])):
            raise ConflictError(
                f"{plan.label} is graded apart from {stood_by} of {name} on {', '.join(differs)}; "
                "nothing was minted: declare them alike, or name a campaign that holds no root yet",
                code="root_off_bench_set",
                details={"differs_on": differs, "roots": taken},
            )
        if plan.label in taken:
            raise ConflictError(
                f"{plan.label} of {name} is root {taken[plan.label]} already; nothing was minted",
                code="root_label_taken",
            )


def refuse_root_named(stores: Stores, name: str) -> None:
    """A campaign's name is no root's id: one word would address both."""
    if name in stores.campaigns.list_campaign_ids():
        raise ConflictError(f"{name} is a root's own id: name the campaign another word", code="campaign_name_taken")


def _drawn(plan: CyclePlan, campaign_name: str) -> tuple[CyclePlan, int]:
    """*plan* as a root of *campaign_name*, read under its hold: a comparison at the ruler version its oldest standing
    fenced root holds, whose rounds have moved the tenant's since, and the draw after the last one filed there."""
    stores = plan.session.store
    if isinstance(plan.purpose, Compare):
        fences = (root.declaration.purpose for root in stores.campaigns.roots(campaign_name).held.values())
        held = next((fence for fence in fences if isinstance(fence, Compare)), None)
        plan = replace(plan, purpose=Compare(ruler_version=stores.ruler.version()) if held is None else held)
    last = stores.commands.book().last_draw(campaign_name, plan.origin_hash, plan.treatment.digest)
    return plan, last + 1


def _copied(session: Launch, source: Campaign, dataset: Sequence[Sample]) -> CyclePlan:
    """*source* planned again whole, its filed declaration, own start and purpose, through a resume's checks: refused
    as well on a default that moved, which a resume goes on over."""
    plan, drift = _resumed(session.bound(source.root_cycle), source, dataset)
    if drift.details["stored_hash"] != drift.details["current_hash"] or drift.moved or drift.details["defaults_moved"]:
        raise drift
    start = _started(plan.cycle.own_start or CycleStart(), source.campaign_id, {})
    spec = source.declaration.spec
    cycle = CycleConfig.laid(effective_config(spec, session.store.root), [LaidSpan(start=start)])
    return replace(_planned(plan.session, spec, source.declaration.purpose, dataset, cycle), copied=source)


async def root_plans(
    session: Launch,
    layers: ConfigLayers,
    roots: Sequence[RootStart],
    dataset: Sequence[Sample],
    *,
    campaign_name: str,
    compared: bool,
    copies: bool = False,
    only: str | None = None,
    start: CycleStart | None = None,
) -> list[CyclePlan]:
    """THE one place a named root is planned, over the act's *layers* and the origin it starts from (*start*): every
    refusal it owes, before any label is taken or anything paid. *only* plans that label's root, for its own job."""
    stores = session.store
    sources = {root.label: root_source(stores, root.from_) for root in roots if root.from_ is not None}
    plans: list[CyclePlan] = []
    # Over every root of the act, *only* one of them planned: whose a typed node is, is the act's to say.
    alone = len(roots) == 1 and not compared
    bare, shared = (layers, roots) if copies else typed_shares(stores, layers, roots, alone=alone)
    for root in shared:
        if only not in (None, root.label):
            continue
        source = sources[root.label][1] if root.label in sources else None
        if copies:
            assert source is not None, "a copy names the root it copies"
            plan = _copied(session, source, dataset)
        else:
            own, laid = root_lay(stores, bare, root, alone=alone, start=start)
            armed, config = laid_session(session, own)
            ran = None if source is None else stores.campaigns.read(source.root_hop, RESOLVED_RUN)
            # The origin it starts from is sent under its campaign's framing, not its dataset's.
            if ran is not None and ran.read.laid.framing and config.task_framing != "off":
                armed = armed.framed(ran.read.laid.framing)
            held = Optimize() if source is None else source.declaration.purpose
            purpose = root_purpose(stores, campaign_name, held, compared=compared)
            if isinstance(purpose, Compare) and config.optimization.halt_at_fitness is not None:
                raise ConflictError(
                    "a compared root stops on its budget, never on a fitness: drop the halt fitness",
                    code="arm_halt_refused",
                )
            plan = resolve_cycle_plan(armed, config, purpose, dataset, start=laid)
        plans.append(replace(plan, campaign_name=campaign_name, label=root.label))
    # What `stands_in` will read of them once minted: the act's roots share its budget.
    grades_origins = not copies and plans[0].spec.budget.rounds == 0
    places = frozenset(
        source.campaign_id
        for root in roots
        if (named := sources.get(root.label)) is not None
        for subject, source in (named,)
        if subject.candidate_id or (grades_origins and not root.patch.model_fields_set and not elected(stores, source))
    )
    plans = [replace(plan, places=places) for plan in plans]
    await refuse_unjoinable(plans)
    return plans


async def refuse_unjoinable(plans: Sequence[CyclePlan]) -> None:
    """What the campaign *plans* join refuses of them, and of each comparison's: a budget that closes no round, and no
    row held out to grade it on."""
    _refuse_unalike(plans)
    for plan in plans:
        if not isinstance(plan.purpose, Compare):
            continue
        assert plan.campaign_name is not None
        bound = await point_bound(plan.session, plan.origin_point, plan.partition.search)
        measured = measured_cell_price(plan.session.store, plan.session.bank.dataset_hash, plan.pipeline_params)
        refuse_root_below_round(
            f"{plan.label} of {plan.campaign_name}",
            plan.session.bound_resolution,
            search=len(plan.partition.search),
            cell_usd=None if bound is None else bound.usd,
            unpriced=() if bound is None else bound.unpriced,
            measured_cell_usd=None if measured is None else measured.usd,
        )
        if not plan.partition.bench:
            raise OperatorInputError(
                "A comparison grades on held-out rows and this start holds none out: add "
                "--set config.dataset_split.bench=N. Those rows leave every root's search.",
                code="roots_hold_out_none",
            )


def _compared_trigger(campaign_config: CampaignConfig) -> BenchTrigger:
    return "at_end" if campaign_config.bench_trigger == "manual" else campaign_config.bench_trigger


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
    draw, command_id = None, None
    if plan.campaign_name is not None:
        assert opening is not None, "a root joins a campaign on its job"
        command = opening.job_registry.known(opening.job_id).command
        command_id = None if command is None else command.command_id
        # A campaign this copy opens holds its source too, which so far stood in none.
        held = plan.session.store.campaigns
        if (
            (source := plan.copied) is not None
            and held.standing(source) is None
            and not held.roots(plan.campaign_name).ids
        ):
            called = root_name(plan.session.store, source)
            file_root(plan.session.store, source, plan.campaign_name, called, command_id=command_id)
        plan, draw = _drawn(plan, plan.campaign_name)
    # Never sweep the inner tree here: its name carries the campaign id, so only ANOTHER's dies.
    hop = CycleHop(campaign_id=campaign_id, cycle_id=plan.cycle_id)
    validate_path_component(hop.cycle_id)
    validate_path_component(hop.campaign_id)
    declaration = plan.declaration
    now = utcnow_iso()
    # Before the gate, which holds no slow read; over the framing its launch paid since the plan was read.
    session = bind_resolution(plan.session, plan.cycle)
    campaigns = session.store.campaigns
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
    # One gate from its first write to its manifest: a stop asked of its job (`JobRegistry.withdraw`) ends it before the
    # draft is taken, or finds a cycle it can address. It holds the mint's own lines, some 30 ms of them.
    with nullcontext() if opening is None else opening.job_registry.admission_gate():
        if opening is not None:
            opening.job_registry.refuse_withdrawn(opening.job_id)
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
        # Its job lands with its admission on a ledger that exists, before any sibling can list the campaign.
        if opening is not None:
            land_admitted(opening, at)
        session = session.bound(at).on(session.bound_resolution)
        session.record_resolved_run()
        declare_run_wiring(session, plan.cycle.config.optimization.budget)
        # Before its manifest, so a draw taken is counted whatever cuts the mint short.
        if plan.campaign_name is not None:
            file_root(session.store, campaign, plan.campaign_name, plan.label, command_id=command_id)
        # The mint's commit, last: a mint that dies before it leaves no campaign to list.
        campaigns.create_campaign(campaign)
    # The name labels the bank its newest campaign declares; an inner tree's datasets are the account's.
    if not session.store.campaigns.inner:
        session.store.tenant_datasets.relabel(session.measured_dataset, declaration.spec.dataset_hash)
    return session


def file_root(
    stores: Stores,
    root: Campaign,
    campaign_name: str,
    label: str | None,
    *,
    command_id: str | None,
    state: Literal["joined", "left"] = "joined",
) -> None:
    """Files that *root* stands in *campaign_name*, called *label*, its `bare_name` where none is given, or that it left
    it: its draw is its manifest's, so one that leaves and joins again is the same measurement."""
    line = CampaignRootRecord(
        subject=stores.campaigns.root_subject(root.campaign_id).key,
        campaign_name=campaign_name,
        name=label or bare_name(root),
        state=state,
        origin=root.root_content_hash,
        treatment=root.treatment.digest,
        draw=root.draw,
        command_id=command_id,
    )
    stores.commands.append(line)


@asynccontextmanager
async def _campaign_held(plans: Sequence[CyclePlan], openings: Sequence[Opening]) -> AsyncIterator[None]:
    """The name of the campaign its roots join, held for the act by its first job on the account's book
    (`CampaignStore.hold_campaign`) and let go at its end, or with that job."""
    stores, name = plans[0].session.store, plans[0].campaign_name
    if name is None:
        yield
        return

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
    """Each answered as it lands, so a raise at a later root leaves the earlier ones owned."""
    if plans[0].campaign_name is not None:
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
    """THE mint of a launch's campaigns, at every door, one per *openings*' job, each filing the framing its plan holds
    (`Launch.framed`): a launch pays the one it owes once its plans passed their refusals
    (`commands/launching.py::framing_paid`), on the draft the first mint is *adopting*."""
    assert campaign_id is None or len(plans) == 1, "a caller's campaign id names one cycle"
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
        fixed_answers=bool(draft.fixed_answers),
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
    """THE opened source of a launch's plans; a check-in's carries the start its origin rides and its landing."""

    session: Launch
    layers: ConfigLayers
    start: CycleStart | None = None
    draft: DraftFile | None = None
    documents: DefinitionDocuments | None = None

    def land(self) -> None:
        """Once every plan passed its refusals, so a refused Start takes no slug; answer terms land on
        a tenant's dataset only."""
        if (draft := self.draft) is None:
            return
        stores, slug = self.session.store, draft.dataset_name
        if self.documents is not None:
            write_own_definition(stores.dataset_roots, self.documents)
        if draft.answer_terms and own_definition(stores.dataset_roots, slug) is not None:
            stores.tenant_datasets.write_answer_terms(slug, draft.answer_terms)


@asynccontextmanager
async def open_source(
    stores: Stores,
    dataset: RunnableDefinition,
    layers: ConfigLayers,
    *,
    program: object | None = None,
    rows: Sequence[Sample] | None = None,
) -> AsyncIterator[OpenedSource]:
    """A definition's, on a host's own *program* and *rows* where its run is one (`embedded_run.py`)."""
    async with init_services(dataset, stores=stores, program=program) as session:
        if rows is not None:
            bank = Bank.of(rows).stating(dataset.fixed_answers)
            stores.tenant_datasets.put_bank(bank)
            session = replace(session, bank=bank)
        yield OpenedSource(session, layers)


@asynccontextmanager
async def open_draft(
    stores: Stores, draft: DraftFile, pipeline: Resolution, served: ServedPipeline
) -> AsyncIterator[OpenedSource]:
    """A check-in's *draft*, on the *pipeline* and bank its Start's one backend read (*served*) resolved: a read of it,
    which only a caller holding its claim lands."""
    documents = upload_documents(stores, draft, pipeline)
    # Off the loop: the slug's claim reads every tier.
    definition = await asyncio.to_thread(draft_definition, stores, draft, documents)
    # Its typed task is its framing where no turn decomposed one: a check-in's Start owes none.
    if draft.raw_task_description and not committed_task_context(stores, definition):
        framing = DatasetFraming(draft.confirmed_task(), draft_task_context(draft))
        definition = replace(definition, framing=framing)
    # An origin authored over an existing slug writes no dataset: only the start its draft lays carries it.
    start = pipeline.cycle.own_start
    async with init_services(definition, stores=stores, served=served, bank=pipeline.bank) as session:
        layers = draft_source(stores, draft).layers
        yield OpenedSource(session, layers, start, draft, documents)
