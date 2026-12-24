import typing
from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from typing import Any, NamedTuple

from pydantic import Field

from promptpotter.application.config_map import KNOBS, check_couplings, declared_couplings, node_decls
from promptpotter.application.free_tier import free_tier
from promptpotter.application.optimizer_contract import (
    Adapter,
    Controller,
    Eliminator,
    Initializer,
    KnobDraw,
    MintFacts,
    NodeMember,
    Proposer,
    Sampler,
    Selector,
    Survivor,
)
from promptpotter.application.optimizer_manifest import (
    ManifestSelection,
    bench_choice,
    optimizer_directory,
    optimizer_names,
    running_prompt,
    select_optimizer,
)
from promptpotter.application.pipeline_resolve import (
    Resolution,
    basis_source,
    campaign_admits,
    cycle_config,
    drawn_partition,
    merge_outside_run,
    resolved,
    resolved_output_schemas,
    source_served,
)
from promptpotter.config.paths import optimizers_root
from promptpotter.domain.arms import Concluded
from promptpotter.domain.bench import partition_bank
from promptpotter.domain.campaign import Campaign, CampaignCycle, CampaignRunsWith, RunsWithParam, VendorModels
from promptpotter.domain.campaign_config import CampaignConfig, Estimand, is_node_knob
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.command_payloads import ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import RESOLVED_RUN
from promptpotter.domain.layer_fold import Folded
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phase_acts import Coupling, CouplingSeverity
from promptpotter.domain.pipeline_manifest import prompt_edits, prompt_key
from promptpotter.domain.pipeline_overlay import SteerOutside, SteerVerdict, normalize_model_id
from promptpotter.domain.pipeline_params import NODES_PATH, laid_calls
from promptpotter.domain.pipeline_schema import (
    OUTPUT_SCHEMA_KEY,
    CapabilityMenu,
    NestedPipelineRef,
    NodeConfigParam,
    NodeOutputSchema,
    ParamLayer,
    PipelineGraph,
    PipelineSchema,
    knob_row,
)
from promptpotter.domain.pool import Access, Pool, PoolEntry, PoolOffer, PoolSource, kept, offers
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Tone
from promptpotter.domain.scoring import ScoringFormulaError
from promptpotter.domain.search_point import SHOTS_KEY, strip_rendered_prompt
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.value_tree import LeafKind
from promptpotter.infrastructure.llm.capabilities import resolve_schema_menu
from promptpotter.infrastructure.llm.pricing import remembered_priced
from promptpotter.infrastructure.store.dataset_access import DEFINITION_READ_ERRORS, campaign_defaults
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.shared.errors import BadRequestError, PotterError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP, has_capability
from promptpotter.shared.worded import Worded


# One knob of one optimizer node, `(node, knob)`: its row is `node_config_schema[node]`'s `knob`.
type KnobAt = tuple[str, str]


class PoolDraw(StrictModel):
    """The nodes that read a pool under one knob: one knob, one access, however many readers."""

    switch: KnobAt = Field(description="The knob that sets `access`")
    access: Access = Field(description="How they draw: `off` not at all, `open` a window, `closed` ids")
    nodes: list[str] = Field(description="Every node reading the pool as this knob sets it, walk order")


class PoolFill(StrictModel):
    """One part of a candidate a pool's entries in play reach: the place a surface draws the pool."""

    part: str = Field(description="A prompt field a target prompt node opens to search, or `shots`")
    entries: int = Field(description="How many entries in play land there")
    most: int | None = Field(description="The most shots one candidate carries; null for a field")


class PackOffer(StrictModel):
    """One block pack this account reads, as a pool's `packs` knob names it."""

    name: str = Field(description="The value `packs` holds for it")
    entries: int = Field(description="The pool entries it holds that this run admits")
    on: bool = Field(description="Whether `packs` names it under this config")


class PoolRow(StrictModel):
    pool: str = Field(description="The pool's state kind, e.g. `block_pool`")
    source: PoolSource = Field(description="Where its entries come from")
    initializer: str = Field(description="The run-init node writing it once, before round 0")
    active: list[str] = Field(description="The initializer's `active` paths: the entries in play")
    offered: list[PoolOffer] = Field(description="Every path `active` may name, with what it keeps")
    drawn_by: list[PoolDraw]
    fills: list[PoolFill] = Field(description="The candidate parts its entries in play reach")
    packs: list[PackOffer] = Field(description="The block packs it may draw from, in name order")
    refused: list[Refusal] = Field(description="The packs it would offer but refuses, each with why")


class OptimizerNodePrompt(StrictModel):
    """The prompt an optimizer node runs under a config, before any L4 override."""

    fields: dict[str, str] = Field(description="Every prompt field by name, its edits laid on")
    edited: list[str] = Field(description="The fields this config sets over the template")
    version: str = Field(description="The `prompt_version` the node's config names")
    versions_declared: int = Field(description="The versions the manifest declares for its family")


class ProposerRow(StrictModel):
    node: str = Field(description="The manifest node making the arms")
    makes: str = Field(description="What its arms are, in plain words: the manifest node's `makes`")


# What a member does in a round, by the seat of the round its class takes, in a reader's words.
_SEAT_DOES: Mapping[type[NodeMember], str] = {
    Initializer: "Fills a pool once, before the first round, for the steps after it to draw from.",
    Sampler: "Picks the examples this round asks, and in which order.",
    Proposer: "Writes or combines the new versions this round tries.",
    Eliminator: "Stops asking a version once it can hardly win any more.",
    Selector: "Compares what was measured and says which version leads now.",
    Survivor: "Keeps the versions the next round starts from.",
    Adapter: "Reads the round just over and tells the next one what to try.",
    Controller: "Decides what changes when the rounds stop finding better versions.",
}


_MEASUREMENT_DOES = "Asks each new version the chosen examples and marks every answer."


def _does(member: NodeMember) -> str | None:
    return next((said for seat, said in _SEAT_DOES.items() if seat in type(member).__mro__), None)


class OptimizerSetup(PipelineGraph):
    """What the selected optimizer runs under a config: its graph, knobs, prompts and pools."""

    measurement_node: str = Field(description="The node of `view` a campaign's pipeline nests under")
    node_output_schema: dict[str, NodeOutputSchema | None]
    model_capabilities: CapabilityMenu = Field(description="The locked models' rungs and prices")
    main: list[KnobAt] = Field(description="The knobs a setup surface leads with, in order")
    knobs: dict[str, list[str]] = Field(description="Each member taking a knob to its knobs' keys")
    does: dict[str, str] = Field(description="By node, what it does in a round, in a reader's words")
    prompts: dict[str, OptimizerNodePrompt] = Field(description="By node, each running a prompt")
    arms_per_round: int = Field(description="Arms each round tests")
    proposers: list[ProposerRow] = Field(description="The nodes making each round's arms, walk order")
    pools: list[PoolRow] = Field(description="What the members draw from")


class CampaignPipelineResponse(PipelineGraph):
    """One campaign's pipeline at one searchpoint: which values it runs (``architecture.md`` § Two resolution seams)."""

    campaign_id: str
    cycle_id: str
    dataset_name: str
    connector: str = Field(description="The connector the cycle runs on, the id `GET /backends` lists")
    self_optimization: bool = Field(description="This campaign optimizes the optimizer itself (L4)")
    optimizer: str = Field(description="The optimizer manifest the addressed cycle runs")
    optimizer_setup: OptimizerSetup = Field(description="That optimizer as the addressed cycle runs it")
    params: dict[str, Any] = Field(description="Resolved config: each arm's `resolved_params` bytes")
    leaves: dict[str, dict[str, LeafKind]] = Field(
        description="By node and key, what each leaf a point may differ on is"
    )
    node_output_schema: dict[str, NodeOutputSchema | None]
    model_capabilities: CapabilityMenu = Field(description="By each node's provider and model here")
    nests: list[NestedPipelineRef] = Field(description="The inner pipelines this chain nests")
    is_single_node: bool


class SteerOutsideInfo(NamedTuple):
    title: str
    detail: str
    tone: Tone


STEER_OUTSIDE_INFO: Worded[SteerOutside, SteerOutsideInfo] = Worded(
    {
        "babysat": SteerOutsideInfo(
            "This steer leaves what the campaign permits, so the branch is marked babysat.",
            "Steering to it marks this branch — and every round after it — operator-babysat: a "
            "head-to-head reads it as not controlled, and no difficulty ruler is fitted on its cells. "
            "Its cells replay wherever the same configuration is measured. Pick a permitted model to keep it clean.",
            "warn",
        ),
        "refused": SteerOutsideInfo(
            "This steer leaves what the campaign permits.",
            "Steering outside it is a babysit act this account may not take. Pick a permitted model.",
            "danger",
        ),
    }
)


class ForkPreviewResponse(StrictModel):
    """What `POST /commands/fork-cycle` would decide about this ask, asked without forking."""

    steer: SteerVerdict = Field(description="`clean` inside what each node permits; `babysat` or `refused` outside it")
    permitted: dict[str, list[str]] = Field(description="Each node's permitted models")
    refusal: Refusal | None = Field(
        description="What the fork is refused with, its steer's or its launch's money, or null"
    )
    press: ForkCyclePayload | None = Field(
        description="The `fork-cycle` press of this ask, posted as served: every field as asked, its `start` cut to "
        "what moved off what the fork starts from; null where `steer` is `refused`."
    )


class DatasetPipelineResponse(PipelineGraph):
    """One dataset's pipeline as DECLARED, topology only: no campaign has to have run it."""

    connector: str = Field(description="The connector the definition declares")
    nests: list[NestedPipeline] = Field(description="The pipelines this one nests, read whole")


class NestedPipeline(NestedPipelineRef):
    pipeline: DatasetPipelineResponse | None = Field(description="Null where it did not resolve")
    unread: str | None = Field(description="Why `pipeline` is null")


class OptimizerEntry(StrictModel):
    """One optimizer this install can run, as a picker offers it."""

    name: str = Field(description="The manifest name, as `optimization.optimizer` names it")
    version: str = Field(description="The manifest's own version")
    paper: str | None = Field(description="The citation a paper preset reproduces, or null")
    origin: str | None = Field(description="The install's own folder it is read from, or null where it ships")


class OptimizerRoster(StrictModel):
    """The optimizers this install can run, the default first: one per manifest the registry holds."""

    default: str = Field(description="What a campaign naming no `optimization.optimizer` runs")
    optimizers: list[OptimizerEntry] = Field(description="The roster, the default first")


def _pool_draws(selected: ManifestSelection, pool: type[Pool]) -> list[PoolDraw]:
    grouped: dict[tuple[str, str], PoolDraw] = {}
    for member in selected.members:
        if not isinstance(draw := member.draws.get(pool), KnobDraw):
            continue
        at = (selected.knob_owner(member, draw.knobs), draw.knob)
        held = grouped.setdefault(at, PoolDraw(switch=at, access=selected.access(member, pool), nodes=[]))
        held.nodes.append(member.name)
    return list(grouped.values())


def _pool_fills(
    selected: ManifestSelection, initializer: Initializer, held: list[PoolEntry], opened: list[str]
) -> list[PoolFill]:
    in_play = set(kept(initializer.active(selected), ((e.id, e.group) for e in held)))
    landed = Counter(initializer.pool.part(e) for e in held if e.id in in_play)
    return [
        PoolFill(part=part, entries=landed[part], most=selected.shot_cap if part == SHOTS_KEY else None)
        for part in opened
        if landed[part]
    ]


def _pack_offers(
    selected: ManifestSelection, initializer: Initializer, mint: MintFacts | None
) -> tuple[list[PackOffer], list[Refusal]]:
    if (named := initializer.packs(selected)) is None or mint is None:
        return [], []
    offered = [
        PackOffer(name=name, entries=len(mint.shelf.entries([name], admits=mint.admits)), on=name in named)
        for name in mint.shelf.names()
    ]
    return offered, mint.shelf.refusals()


def _opened_parts(target: PipelineSchema) -> list[str]:
    """Each part an edit may write, in the target nodes' own field order, then the shots."""
    nodes = target.prompt_nodes()
    fields = [f for node in nodes for f in node.open_prompt_fields]
    return list(dict.fromkeys([*fields, *([SHOTS_KEY] if nodes else [])]))


def _node_prompts(selected: ManifestSelection) -> dict[str, OptimizerNodePrompt]:
    out: dict[str, OptimizerNodePrompt] = {}
    declared = list(selected.manifest.resolved_prompts)
    for node in selected.llm_nodes:
        config = selected.node_config(node)
        if prompt_key(config) is None:
            continue
        family = config.prompt_family
        out[node] = OptimizerNodePrompt(
            fields=running_prompt(node, config, selected.manifest).model_dump(),
            edited=list(prompt_edits(config)),
            version=str(config.prompt_version or ""),
            versions_declared=sum(k.partition("/")[0] == family for k in declared),
        )
    return out


def _pool_row(
    selected: ManifestSelection, initializer: Initializer, mint: MintFacts | None, opened: list[str]
) -> PoolRow:
    held = initializer.held(selected, mint)
    drawn = any(initializer.pool in selected.draws(member) for member in selected.members)
    packs, refused = _pack_offers(selected, initializer, mint) if drawn else ([], [])
    return PoolRow(
        pool=initializer.pool.kind,
        source=initializer.pool.source,
        initializer=initializer.name,
        active=initializer.active(selected),
        offered=offers(held),
        drawn_by=_pool_draws(selected, initializer.pool),
        fills=_pool_fills(selected, initializer, held, opened) if drawn else [],
        packs=packs,
        refused=refused,
    )


def optimizer_setup(
    selected: ManifestSelection,
    mint: MintFacts | None,
    target: PipelineSchema,
    stamps: Mapping[tuple[str, ...], ParamLayer],
) -> OptimizerSetup:
    """*stamps*: the run config's fold (`Resolution.stamps`); a knob none laid is its manifest's."""
    opened = _opened_parts(target)
    schema = selected.schema
    laid: dict[tuple[str, ...], ParamLayer] = {(p[2], p[4]): layer for p, layer in stamps.items() if is_node_knob(p)}
    # An optimizer node's config is no steer: nothing binds its rows.
    menu = resolve_schema_menu(selected.root.home, schema)
    rows = schema.node_config_schema(selected.steered_axes, steer_bound=False, laid=Folded(stamps=laid))
    initializers = {initializer.name for initializer in selected.plan.initializers}
    return OptimizerSetup.of(
        schema,
        rows,
        menu,
        declared=schema,
        measurement_node=selected.plan.measurement,
        node_output_schema=schema.node_output_schemas(),
        model_capabilities=menu,
        main=[(node, knob) for node, _, knob in (r.partition(".") for r in selected.manifest.main)],
        knobs={
            node: [k for k in keys if any(r.key == k for r in rows.get(node, ()))]
            for node in selected.member_nodes
            if node not in initializers and (keys := list(selected.member(node).knobs.model_fields))
        },
        does={selected.plan.measurement: _MEASUREMENT_DOES}
        | {node: said for node in selected.member_nodes if (said := _does(selected.member(node))) is not None},
        prompts=_node_prompts(selected),
        arms_per_round=selected.arms_per_round,
        proposers=[ProposerRow(node=p.name, makes=selected.makes(p)) for p in selected.proposing],
        pools=[_pool_row(selected, i, mint, opened) for i in selected.plan.initializers],
    )


def optimizer_roster(root: Root) -> OptimizerRoster:
    default = campaign_defaults(root)["optimization"]["optimizer"]
    entries = []
    for name in sorted(optimizer_names(root), key=lambda n: (n != default, n)):
        selected = select_optimizer(bench_choice(root, name), root)
        shipped = optimizer_directory(root, name).is_relative_to(optimizers_root())
        origin = None if shipped else f"this install's optimizers/{name}/"
        entries.append(
            OptimizerEntry(name=name, version=selected.manifest.version, paper=selected.manifest.paper, origin=origin)
        )
    return OptimizerRoster(default=default, optimizers=entries)


def _evolved_overlay(stores: Stores, at: Subject) -> dict[str, Any]:
    """The sparse delta: the complete config read as one would stamp every param ``evolved``."""
    if at.kind != "candidate" or at.round is None:
        return {}
    hop = CycleHop(campaign_id=at.campaign_id, cycle_id=at.cycle_id)
    held = stores.campaigns.standing_rounds(hop, moment=None).rounds.get(at.round)
    arm = None if held is None else held.arms.get(ArmKey(at.candidate_id))
    return dict(arm.overlay) if isinstance(arm, Concluded) else {}


def _nests(schema: PipelineSchema) -> list[NestedPipelineRef]:
    """One per dataset a gateway's measurement runs, as the served declaration names it."""
    refs = [
        NestedPipelineRef(node=node.name, dataset=dataset)
        for node in schema.declared_nodes
        for dataset in node.nested_datasets
    ]
    return sorted(refs, key=lambda ref: (ref.dataset, ref.node))


def _draft_mint(stores: Stores, pipeline: Resolution) -> MintFacts | None:
    """The demo split the draft's Start will draw, so its pool offers the keys before Start."""
    if pipeline.bank is None:
        return None
    cfg = pipeline.cycle.config
    demo = partition_bank(pipeline.bank.samples, cfg.dataset_split, seed=cfg.run_seed).demo
    return MintFacts(demo, campaign_admits(cfg, pipeline.schema), stores.block_packs)


def _cycle_mint(stores: Stores, hop: CycleHop, res: Resolution) -> MintFacts | None:
    """``None`` where the bank the cycle drew is no longer held."""
    drawn = drawn_partition(stores.campaigns, hop)
    if (bank := stores.tenant_datasets.bank(drawn.dataset_hash)) is None:
        return None
    demo = drawn.restored(bank.samples).demo
    return MintFacts(demo, campaign_admits(res.cycle.config, res.schema), stores.block_packs)


def node_rows(stores: Stores, res: Resolution, *, steer_bound: bool = False) -> dict[str, list[NodeConfigParam]]:
    """*steer_bound*: whether a steer binds the reader to what `pickable` leaves it, a campaign
    read by an account without `campaign.babysit`; a draft sets what it permits, so none binds."""
    free = (fence := res.fence(stores)) is not None and fence.task
    return res.schema.node_config_schema(
        steer_bound=steer_bound, laid=res.param_fold, model_menu=_admitted_menu(res, free=free), declared=res.declared
    )


def _admitted_menu(res: Resolution, *, free: bool) -> list[str]:
    """Offers no model the Start would refuse: one no rate prices under a dollar ceiling, or one
    the free tier does not list for a free account. A model is priced on the provider *ran* lays
    its node on, never the one the backend declares. A served read never fetches a price list: a
    route's answer is the last any process's fetch gave (`pricing.remembered_priced`), kept fresh by
    the API's sweep, and a route none answered stays offered, as through an outage."""
    models = res.declared.selectable_models()
    if free:
        models = [model for model in models if model in free_tier(res.root).task_models]
    providers = {n.provider for n in res.chain.declared_nodes if n.provider}
    if not providers or res.cycle.config.optimization.budget.usd is None:
        return models
    return [
        model for model in models if any(remembered_priced(res.root.home, model, p) is not False for p in providers)
    ]


def _response(
    stores: Stores,
    res: Resolution,
    *,
    steer_bound: bool,
    campaign_id: str,
    cycle_id: str,
    dataset_name: str,
    mint: MintFacts | None,
) -> CampaignPipelineResponse:
    filtered, connector = res.schema, res.connector
    menu = resolve_schema_menu(stores.root.home, res.chain)
    return CampaignPipelineResponse.of(
        filtered,
        node_rows(stores, res, steer_bound=steer_bound),
        menu,
        declared=res.declared,
        campaign_id=campaign_id,
        cycle_id=cycle_id,
        dataset_name=dataset_name,
        connector=connector.name,
        self_optimization=connector.self_optimization,
        optimizer=res.cycle.config.optimization.optimizer,
        optimizer_setup=optimizer_setup(res.optimizer, mint, filtered, res.stamps),
        params=res.params.dump(),
        leaves={
            n.name: {
                key: filtered.locus_kind(n.name, key)
                for key in (*n.prompt_fields, *([SHOTS_KEY] if n.prompt_info else []), *n.params)
            }
            for n in filtered.declared_nodes
        },
        node_output_schema=resolved_output_schemas(filtered, res.params),
        model_capabilities=menu,
        nests=_nests(res.declared),
        is_single_node=filtered.is_single_node,
    )


def resolve_pipeline_for_draft(stores: Stores, draft: DraftFile, pipeline: Resolution) -> CampaignPipelineResponse:
    """*pipeline* is *draft*'s (`draft_pipeline`), resolved once by the caller."""
    return _response(
        stores,
        pipeline,
        steer_bound=False,
        # A draft is no campaign and runs no cycle until its Start mints both.
        campaign_id=draft.draft_id,
        cycle_id="",
        dataset_name=draft.slug,
        mint=_draft_mint(stores, pipeline),
    )


def resolve_pipeline_for_campaign(stores: Stores, campaign: Campaign, *, at: Subject) -> CampaignPipelineResponse:
    """``stores`` is already the store *campaign* lives in: the caller descends ``at.inside`` first.
    Off its mint's records alone, so a campaign outlives its dataset dir."""
    on = CampaignCycle(campaign, at.cycle_id or campaign.root_cycle_id)
    res = replace(resolved(stores, on), evolved=_evolved_overlay(stores, at))
    return _response(
        stores,
        res,
        steer_bound=not has_capability(stores.identity, CAMPAIGN_BABYSIT_CAP),
        campaign_id=campaign.campaign_id,
        cycle_id=on.cycle_id,
        dataset_name=campaign.dataset_name,
        mint=_cycle_mint(stores, on.hop, res),
    )


def pipeline_subject(at: str, campaign_id: str) -> Subject:
    campaign = Subject.parse_address(campaign_id)
    if not at:
        return campaign
    spec = Subject.parse(at)
    if spec.lens or spec.samples:
        raise BadRequestError(
            f"Subject {at!r} carries a scoring mask, and a mask cannot change what config a "
            "point RAN. Drop `lens=` / `samples=` — this read is configuration, not scoring."
        )
    if (held := Subject(spec.campaign_id, inside=spec.inside)) != campaign:
        raise BadRequestError(
            f"Subject {at!r} addresses campaign {held.address!r} but the path names "
            f"{campaign_id!r} — one request, one subject."
        )
    return spec


def resolve_pipeline_at(stores: Stores, campaign_id: str, at: str) -> CampaignPipelineResponse:
    spec = pipeline_subject(at, campaign_id)
    # An inner searchpoint lives in the inner tree its chain names; the tenant tree answers for the OUTER.
    leaf = inner_tree(stores, spec.inside)
    return resolve_pipeline_for_campaign(leaf, leaf.campaigns.campaign(spec.campaign_id), at=spec)


def campaign_config_map(stores: Stores, campaign_id: str) -> ConfigMapResponse:
    return config_map(resolved(stores, stores.campaigns.campaign(campaign_id).root_cycle))


async def resolve_pipeline_for_dataset(
    stores: Stores, dataset_name: str, *, above: frozenset[str] = frozenset()
) -> DatasetPipelineResponse:
    """A reused dataset's draft before any edit, as its check-in would resolve it; *above*: the
    datasets enclosing this one on its branch, which it may not nest."""
    source = basis_source(stores, DatasetBasis(dataset=dataset_name), {})
    served = await source_served(stores, source)
    res = merge_outside_run(stores, source.local, source.layers, served, bank=None)
    # Declared, valueless: nothing steers it.
    return DatasetPipelineResponse.of(
        res.schema,
        res.schema.node_config_schema(steer_bound=False, laid=Folded()),
        resolve_schema_menu(stores.root.home, res.schema),
        declared=res.declared,
        connector=source.connector.name,
        nests=[await _nested(stores, ref, above | {dataset_name}) for ref in _nests(res.declared)],
    )


async def _nested(stores: Stores, ref: NestedPipelineRef, above: frozenset[str]) -> NestedPipeline:
    if ref.dataset in above:
        return NestedPipeline(**dict(ref), pipeline=None, unread=f"{ref.dataset} nests itself")
    try:
        nested = await resolve_pipeline_for_dataset(stores, ref.dataset, above=above)
    except PotterError as exc:
        return NestedPipeline(**dict(ref), pipeline=None, unread=str(exc))
    return NestedPipeline(**dict(ref), pipeline=nested, unread=None)


# A prompt, a description and a nested value are no setting one line can print.
_RUNS_WITH_KINDS = frozenset({"model", "enum", "number", "bool", "string"})


# The typed refusals a root's own data raises; any other exception is a defect and propagates.
ROOT_UNRESOLVED = (*DEFINITION_READ_ERRORS, ScoringFormulaError)


class Unread[T](NamedTuple):
    """``value`` ``None`` serves the readings bound to it null, never a failed list: a broken
    dataset drops its own row only, and the row serves the refusal it raised."""

    value: T | None
    # The typed refusal, as raised; ``None`` where it resolved.
    unread: str | None


def campaign_runs_with(stores: Stores, campaign: Campaign) -> Unread[CampaignRunsWith]:
    try:
        key = _root_key(stores, campaign)
    except ROOT_UNRESOLVED as exc:
        return Unread(None, str(exc))

    def resolved() -> Unread[CampaignRunsWith]:
        try:
            return Unread(_runs_with(stores, campaign), None)
        except ROOT_UNRESOLVED as exc:
            return Unread(None, str(exc))

    ledger = stores.campaigns.ledger(campaign.root_hop)
    held = derived(("runs_with", ledger), of=[ledger], sig=key, compute=resolved)
    assert held is not None, "a keyed derivation always answers"
    return held


def _root_key(stores: Stores, campaign: Campaign) -> tuple[Any, ...]:
    # VALUES, never the ledger's stat: a running root appends there on every sample.
    cycle = cycle_config(stores, campaign.root_cycle)
    record = stores.campaigns.read(campaign.root_hop, RESOLVED_RUN)
    read = None if record is None else record.read
    return (
        stable_hash(cycle.config.model_dump(mode="json")),
        stable_hash(cycle.start_overlay),
        campaign.root_cycle_id,
        stable_hash(
            None
            if read is None
            else [read.declaration, laid_calls(read.dataset_overlay), laid_calls(read.laid.free_tier_overlay)]
        ),
    )


def _runs_with(stores: Stores, campaign: Campaign) -> CampaignRunsWith:
    res = resolved(stores, campaign.root_cycle)
    stripped = strip_rendered_prompt(res.params)
    nodes, stamps = {n.name: n for n in res.schema.declared_nodes}, res.param_fold.stamps
    out: list[RunsWithParam] = []
    by_vendor: dict[str, list[str]] = {}
    for name in res.schema.running:
        if (cfg := stripped.laid_nodes.get(name)) is None:
            continue
        for key in sorted(set(cfg) - {OUTPUT_SCHEMA_KEY}):
            kind = nodes[name].param_row(key).kind
            if kind not in _RUNS_WITH_KINDS:
                continue
            out.append(RunsWithParam(node=name, key=key, value=cfg[key], source=stamps[name, key]))
            if kind == "model" and cfg[key] is not None:
                models = by_vendor.setdefault(_vendor_of(cfg[key]), [])
                if cfg[key] not in models:
                    models.append(cfg[key])
    return CampaignRunsWith(
        params=out,
        vendors=[VendorModels(vendor=v, models=ms) for v, ms in by_vendor.items()],
        optimizer=res.cycle.config.optimization.optimizer,
        budget_rounds=res.cycle.config.optimization.budget.rounds,
    )


def _vendor_of(model: str) -> str:
    return normalize_model_id(model).partition("/")[0]


# How a changed value names the layer that set it; null where none set it over its default.
LAYER_SET_BY: Worded[ParamLayer, str | None] = Worded(
    {
        "default": None,
        "dataset": "by the dataset",
        "campaign": "by this campaign",
        "outer_arm": "by the outer run's arm",
        "free_tier": "by the free tier",
        "start": "by a steer",
        "model_floor": "by the model's floor",
        "evolved": "by the search",
        "origin_prompt": "by the origin's prompt",
        "output_contract": "by the output contract",
        "unset": None,
    }
)


class ConfigEstimandGroup(StrictModel):
    key: str = Field(description="Estimand key (selection, difficulty, ability, …)")
    label: str = Field(description="Human-readable estimand name")
    knobs: list[NodeConfigParam] = Field(description="Knobs moving this estimand, by dotted config path")


class ConfigMapResponse(StrictModel):
    """Off the couplings the preflight warning reads, so no surface disagrees on which knobs collide."""

    groups: list[ConfigEstimandGroup] = Field(description="Estimand groups, in declared order")
    couplings: list[Coupling] = Field(description="Declared couplings: violated first, then gravest severity first")
    active: list[str] = Field(description="The `couplings` this config violates: what the preflight notes")


_MISSING = object()


def _at(data: Any, path: tuple[str, ...]) -> Any:
    cur: Any = data
    for part in path:
        if not isinstance(cur, dict) or part not in cur:
            return _MISSING
        cur = cur[part]
    return cur


def _knob_rows(res: Resolution) -> list[tuple[NodeConfigParam, frozenset[Estimand]]]:
    """``source`` read off the fold's stamps (`Resolution.stamps`)."""
    config, selected, stamps = res.cycle.config, res.optimizer, res.stamps
    dumped = config.model_dump(mode="json")
    nodes = {n: selected.knobs(n).model_dump(mode="json") for n in selected.member_nodes}
    dumped["optimization"]["nodes"] = {n: {"config": v} for n, v in nodes.items()}
    bench = {p: d for p, d in KNOBS.items() if p != NODES_PATH}
    return [
        (
            NodeConfigParam(
                key=decl.dotted,
                value=None if (value := _at(dumped, path)) is _MISSING else value,
                source=stamps.get(path[:5] if path[:2] == NODES_PATH else path, "unset"),
                pickable="any",
                **knob_row(decl.prop, decl.defs),
            ),
            frozenset(decl.knob.estimands),
        )
        for path, decl in {**bench, **node_decls(selected)}.items()
    ]


def config_map(res: Resolution) -> ConfigMapResponse:
    config, selected = res.cycle.config, res.optimizer
    rows = _knob_rows(res)
    groups = [
        ConfigEstimandGroup(
            key=estimand.value,
            label=estimand.value.replace("_", " ").title(),
            knobs=[knob for knob, estimands in rows if estimand in estimands],
        )
        for estimand in Estimand
    ]
    active = [c.name for c in check_couplings(selected, config, config.optimization.budget)]
    severities = typing.get_args(CouplingSeverity)
    return ConfigMapResponse(
        groups=[g for g in groups if g.knobs],
        couplings=sorted(
            declared_couplings(selected), key=lambda c: (c.name not in active, severities.index(c.severity))
        ),
        active=active,
    )


def line_config(stores: Stores, at: CampaignCycle) -> Unread[CampaignConfig]:
    """Compiles no evaluator: a part's own refusal is the bench's, the one reading that grades."""
    try:
        config = cycle_config(stores, at).config
    except ROOT_UNRESOLVED as exc:
        return Unread(None, str(exc))
    return Unread(config, None)
