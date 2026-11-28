from __future__ import annotations

import typing
from collections import Counter
from dataclasses import replace
from typing import TYPE_CHECKING, Any, Literal, NamedTuple

from pydantic import Field

from promptpotter.application.config_map import (
    KNOBS,
    NODES_PATH,
    check_couplings,
    declared_couplings,
    node_decls,
)
from promptpotter.application.free_tier import free_fence, free_task_models
from promptpotter.application.optimizer_contract import (
    MANIFESTS,
    NODE_MEMBERS,
    CouplingSeverity,
    KnobDraw,
    MintFacts,
)
from promptpotter.application.optimizer_manifest import (
    ManifestSelection,
    bench_choice,
    running_prompt,
    select_optimizer,
)
from promptpotter.application.pipeline_resolve import (
    DraftPipeline,
    FoldedParams,
    RunResolution,
    basis_source,
    campaign_connector,
    cycle_config,
    drawn_partition,
    merge_outside_run,
    mint_facts,
    permitted_narrowing,
    resolved,
    resolved_output_schemas,
    schema_as_run,
    source_served,
    steer_verdict,
)
from promptpotter.application.scoring.formula.compiler import split_scoring_block
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.arms import Concluded
from promptpotter.domain.bench import partition_bank
from promptpotter.domain.campaign import (
    Campaign,
    CampaignCycle,
    CampaignRunsWith,
    RunsWithParam,
    VendorModels,
)
from promptpotter.domain.campaign_config import CampaignConfig, Estimand, knob_label
from promptpotter.domain.cell_terms import CellTerm
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.pipeline_manifest import prompt_key
from promptpotter.domain.pipeline_overlay import (
    SteerOutside,
    SteerVerdict,
    normalize_model_id,
    permitted_models_from_narrowing,
)
from promptpotter.domain.pipeline_params import laid_calls
from promptpotter.domain.pipeline_schema import (
    OUTPUT_SCHEMA_KEY,
    CapabilityMenu,
    KnobLayer,
    KnobLayers,
    NestedPipelineRef,
    NodeConfigParam,
    NodeOutputSchema,
    NodeReach,
    PipelineSchema,
    PipelineView,
    reach_map,
)
from promptpotter.domain.pool import Access, Pool, PoolEntry, PoolOffer, PoolSource, kept, offers
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Tone
from promptpotter.domain.scoring import ScoringFormulaError
from promptpotter.domain.search_point import SHOTS_KEY, strip_rendered_prompt
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.capabilities import resolve_schema_menu
from promptpotter.infrastructure.llm.pricing import remembered_priced
from promptpotter.infrastructure.store.campaign_store.ledger_scan import RESOLVED_RUN
from promptpotter.infrastructure.store.dataset_access import (
    DEFINITION_READ_ERRORS,
    campaign_defaults,
)
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.infrastructure.store.stores import Stores, descend_store
from promptpotter.shared.errors import BadRequestError, PotterError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP, has_capability
from promptpotter.shared.plugin_registry import BUILT_IN
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.application.optimizer_contract import Initializer


class KnobRef(StrictModel):
    """One knob of one optimizer node, written to `optimization.nodes.{node}.config.{knob}`."""

    node: str = Field(description="The manifest node that owns the knob")
    knob: str = Field(description="The knob's name under `nodes.{node}.config`")


class PoolDraw(StrictModel):
    """The nodes that read a pool under one knob: one knob, one access, however many readers."""

    switch: KnobRef = Field(description="The knob that sets `access`")
    access: Access = Field(
        description="How they draw under this config: `off` not at all, `open` a window to "
        "suggest from, `closed` an entry's id only"
    )
    nodes: list[str] = Field(
        description="Every node reading the pool as this knob sets it, in walk order; potter's "
        "critique, L2 and L3 read it as `l1_generate` is shown it, to lay out what L1 sees"
    )


class PoolFill(StrictModel):
    """One part of a candidate a pool's entries in play reach: the place a surface draws the pool."""

    part: str = Field(description="A prompt field a target prompt node opens to search, or `shots`")
    entries: int = Field(description="How many entries in play land there")
    most: int | None = Field(
        description="The most one candidate carries there: the shots any member writing them may "
        "attach; null for a field, whose text a candidate takes or adapts"
    )


class PackOffer(StrictModel):
    """One block pack this account reads, as a pool's `packs` knob names it."""

    name: str = Field(description="The value `packs` holds for it")
    entries: int = Field(
        description="The pool entries it holds that this run admits, one per part a snippet suits"
    )
    on: bool = Field(description="Whether `packs` names it under this config")


class PoolRow(StrictModel):
    pool: str = Field(description="The pool's state kind, e.g. `block_pool`")
    source: PoolSource = Field(description="Where its entries come from")
    initializer: str = Field(description="The run-init node writing it once, before round 0")
    active: list[str] = Field(description="The initializer's `active` paths: the entries in play")
    offered: list[PoolOffer] = Field(
        description="Every path `active` may name — `*` first, each leading run of an entry's "
        "group before what it holds, each entry id — with what it reads as and the entries it "
        "keeps; a demo pool's are the split its Start draws, none before that split is known"
    )
    drawn_by: list[PoolDraw]
    fills: list[PoolFill] = Field(
        description="The candidate parts its entries in play reach under this config, in render "
        "order, shots last: empty where no member draws it or nothing is in play, and then a "
        "surface draws the pool nowhere"
    )
    packs: list[PackOffer] = Field(
        description="The block packs it may draw from, the install's and the account's, in name "
        "order; none for a pool no pack feeds or no member draws, and none before the facts a "
        "Start mints against are known"
    )
    refused: list[Refusal] = Field(
        description="The packs it would offer but refuses, each with why and its pack in "
        "`details.pack`, served beside `packs`: one bad pack never hides the rest"
    )


class OptimizerNodePrompt(StrictModel):
    """The prompt an optimizer node runs under a config, before any L4 override."""

    fields: dict[str, str] = Field(description="Every prompt field by name, its edits laid on")
    edited: list[str] = Field(
        description="The fields this config sets over the template, each written to "
        "`optimization.nodes.{node}.config.{field}`"
    )
    version: str = Field(description="The `prompt_version` the node's config names")
    versions_declared: int = Field(
        description="How many versions the manifest declares for the node's prompt family — a "
        "surface showing this one says so where there are more"
    )


class ProposerRow(StrictModel):
    node: str = Field(description="The manifest node making the arms")
    makes: str = Field(description="What its arms are, in plain words: the manifest node's `makes`")


class OptimizerSetup(StrictModel):
    """What the selected optimizer runs under a config, derived once for check-in and campaign:
    its graph, knobs, prompts and pools as that config selects them."""

    view: PipelineView | None = Field(
        description="The graph topology — the same shape a campaign pipeline serves"
    )
    measurement_node: str = Field(
        description="The node of `view` that runs the measurement — where a campaign's pipeline "
        "nests under this graph, as each `nests[].node` names it per campaign"
    )
    node_output_schema: dict[str, NodeOutputSchema | None]
    model_capabilities: CapabilityMenu = Field(
        description="Optimizer-LOCKED is not unpriced: the model is fixed, but which effort rungs "
        "it accepts and what a round costs are the facts every other node's rows need too"
    )
    main: list[KnobRef] = Field(description="The knobs a setup surface leads with, in order")
    knobs: list[ConfigNodeKnobs] = Field(
        description="Every member taking a knob, in declared order, but a pool initializer: its "
        "knobs are its `pools` row"
    )
    prompts: dict[str, OptimizerNodePrompt] = Field(
        description="By node, each node running a prompt; a node naming no `prompt_family` has "
        "no entry"
    )
    arms_per_round: int = Field(description="Arms each round tests")
    proposers: list[ProposerRow] = Field(
        description="The nodes making each round's arms under this config, in walk order: one "
        "that opens or adds arms and adds none here is off, and absent"
    )
    pools: list[PoolRow] = Field(description="What the members draw from")
    node_config_schema: dict[str, list[NodeConfigParam]] = Field(
        description="Per optimizer node, its typed config rows at this config — an llm node's "
        "call config and prompt fields, a member's knobs: what its pipeline graph and node detail "
        "draw"
    )
    reach: dict[str, NodeReach] = Field(
        description="Where the search reaches per optimizer node at this config, summed off "
        "`node_config_schema`"
    )


class CampaignPipelineResponse(StrictModel):
    """One campaign's pipeline at one searchpoint — the body of ``GET /campaigns/{id}/pipeline``.
    The peer of ``resolve_dataset`` one question up: that seam answers which bytes are on disk,
    this one which values a campaign runs (``architecture.md`` § Two resolution seams)."""

    campaign_id: str
    cycle_id: str
    dataset_name: str
    connector: str = Field(
        description="The connector the cycle runs on, as `dataset.yaml::pipeline.connector` "
        "names it: the id `GET /backends` lists"
    )
    self_optimization: bool = Field(
        description="This campaign optimizes the optimizer itself (L4): its connector is "
        "`promptpotter`, and one measured row is a whole inner campaign, so it has no per-sample "
        "data of its own"
    )
    optimizer: str = Field(
        description="The optimizer manifest the addressed cycle runs — the one answer a surface "
        "reads which optimizer's graph, knobs and analytics apply by, a check-in's draft included"
    )
    optimizer_setup: OptimizerSetup = Field(
        description="That optimizer as the addressed cycle runs it — the manifest's knobs under "
        "the campaign's and the cycle start's overlays, its arms and its pools"
    )
    params: dict[str, Any] = Field(
        description="Resolved config as the engine holds it — the bytes each arm of a round file "
        "carries as `resolved_params`, which makes that field this endpoint's check"
    )
    node_config_schema: dict[str, list[NodeConfigParam]]
    view: PipelineView | None
    node_output_schema: dict[str, NodeOutputSchema | None]
    model_capabilities: CapabilityMenu = Field(
        description="Keyed by the provider and model each node's rows carry AT this searchpoint"
    )
    reach: dict[str, NodeReach]
    nests: list[NestedPipelineRef] = Field(
        description="The inner pipelines this chain nests, one per dataset its cells measure — "
        "the L4 drill-in, on this read"
    )
    is_single_node: bool
    cell_terms: list[CellTerm] = Field(
        description="The per-cell terms this campaign's connector adds to `CELL_TERM_META`'s core "
        "ones, each a key of the connector's cell report a criterion, dial or lens may name"
    )


class SteerOutsideInfo(NamedTuple):
    title: str
    detail: str
    tone: Tone


STEER_OUTSIDE_INFO: Worded[SteerOutside, SteerOutsideInfo] = Worded(
    {
        "babysat": SteerOutsideInfo(
            "This steer leaves what the campaign permits, so the branch goes grade C.",
            "Steering to it marks this branch — and every round after it — operator-babysat: excluded "
            "from clean comparison, origin reuse, and the L4 rollup. The measurement is still "
            "recorded; it just isn't a clean one. Pick a permitted model to keep a clean branch.",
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
    """What `POST /commands/fork-cycle` would decide about this steer, asked without forking."""

    steer: SteerVerdict = Field(
        description=(
            "`clean` where the overlay stays inside what each node permits: its recorded schema's "
            "value spaces, the dataset's optimizer blocks among them, under the campaign's narrowing. "
            "Outside it — a responder never sanctioned, or a cost lever no permitted set can "
            "sanction — the fork is the babysit act: `babysat` for a caller holding "
            "`campaign.babysit` (the branch is graded C), `refused` for any other."
        )
    )
    permitted: dict[str, list[str]] = Field(
        description="Each node's permitted models, the set `steer` is decided against"
    )


class DatasetPipelineResponse(StrictModel):
    """One dataset's pipeline as DECLARED — the body of ``GET /datasets/{name}/pipeline``. Topology
    only: the level a ``nests`` pointer names, which no campaign has to have run."""

    connector: str = Field(
        description="The connector the definition declares, as `CampaignPipelineResponse.connector` names it"
    )
    view: PipelineView | None
    node_config_schema: dict[str, list[NodeConfigParam]] = Field(
        description="Every param each node carries, valueless — what `reach` is summed over"
    )
    reach: dict[str, NodeReach]
    nests: list[NestedPipeline] = Field(
        description="The pipelines this one nests in turn, one per dataset its cells measure, "
        "each read whole down to its innermost: the only wire naming them before a cell has spawned"
    )


class NestedPipeline(NestedPipelineRef):
    pipeline: DatasetPipelineResponse | None = Field(description="Null where it did not resolve")
    unread: str | None = Field(
        description="Why `pipeline` is null: the typed refusal, or that it nests a dataset above it"
    )


class OptimizerEntry(StrictModel):
    """One optimizer this install can run, as a picker offers it."""

    name: str = Field(description="The manifest name, as `optimization.optimizer` names it")
    version: str = Field(description="The manifest's own version")
    paper: str | None = Field(
        description="The citation a paper preset reproduces; its declared knob values are that "
        "paper's configuration. Null for an optimizer reproducing none"
    )
    origin: str | None = Field(
        description="The installed package that registered it, as `<distribution>: <entry point>`; "
        "null for one shipped with PromptPotter"
    )


class OptimizerRoster(StrictModel):
    """The optimizers this install can run, the default first: one per manifest the registry holds."""

    default: str = Field(description="What a campaign naming no `optimization.optimizer` runs")
    optimizers: list[OptimizerEntry] = Field(description="The roster, the default first")


def _pool_draws(selected: ManifestSelection, pool: type[Pool]) -> list[PoolDraw]:
    grouped: dict[tuple[str, str], PoolDraw] = {}
    for member in selected.members:
        if not isinstance(draw := member.draws.get(pool), KnobDraw):
            continue
        ref = KnobRef(node=selected.knob_owner(member, draw.knobs), knob=draw.knob)
        held = grouped.setdefault(
            (ref.node, ref.knob),
            PoolDraw(switch=ref, access=selected.access(member, pool), nodes=[]),
        )
        held.nodes.append(member.name)
    return list(grouped.values())


def _pool_fills(
    selected: ManifestSelection, initializer: Initializer, held: list[PoolEntry], opened: list[str]
) -> list[PoolFill]:
    in_play = set(kept(initializer.active(selected), ((e.id, e.group) for e in held)))
    landed = Counter(initializer.pool.part(e) for e in held if e.id in in_play)
    return [
        PoolFill(
            part=part,
            entries=landed[part],
            most=selected.shot_cap if part == SHOTS_KEY else None,
        )
        for part in opened
        if landed[part]
    ]


def _pack_offers(
    selected: ManifestSelection, initializer: Initializer, mint: MintFacts | None
) -> tuple[list[PackOffer], list[Refusal]]:
    if (named := initializer.packs(selected)) is None or mint is None:
        return [], []
    offered = [
        PackOffer(
            name=name,
            entries=len(mint.shelf.entries([name], admits=mint.admits)),
            on=name in named,
        )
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
            edited=list(config.prompt_edits()),
            version=str(config.prompt_version or ""),
            versions_declared=sum(k.partition("/")[0] == family for k in declared),
        )
    return out


def _pool_row(
    selected: ManifestSelection,
    initializer: Initializer,
    mint: MintFacts | None,
    opened: list[str],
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
    knob_layers: KnobLayers,
) -> OptimizerSetup:
    opened = _opened_parts(target)
    schema = selected.schema
    # An optimizer node's config is no steer: nothing binds its rows.
    rows = schema.node_config_schema(selected.steered_axes, steer_bound=False, sources=knob_layers)
    return OptimizerSetup(
        view=schema.view,
        measurement_node=selected.plan.measurement,
        node_output_schema=schema.node_output_schemas(),
        model_capabilities=resolve_schema_menu(schema),
        main=[
            KnobRef(node=node, knob=knob)
            for node, _, knob in (ref.partition(".") for ref in selected.manifest.main)
        ],
        knobs=node_knobs(selected),
        prompts=_node_prompts(selected),
        arms_per_round=selected.arms_per_round,
        proposers=[ProposerRow(node=p.name, makes=selected.makes(p)) for p in selected.proposing],
        pools=[_pool_row(selected, i, mint, opened) for i in selected.plan.initializers],
        node_config_schema=rows,
        reach=reach_map(rows),
    )


def optimizer_roster() -> OptimizerRoster:
    default = campaign_defaults()["optimization"]["optimizer"]
    names = sorted(MANIFESTS.table, key=lambda n: (n != default, n))
    origins = MANIFESTS.origins
    entries = []
    for name in names:
        selected = select_optimizer(bench_choice(name))
        origin = None if origins[name] == BUILT_IN else origins[name]
        entries.append(
            OptimizerEntry(name=name, version=selected.version, paper=selected.paper, origin=origin)
        )
    return OptimizerRoster(default=default, optimizers=entries)


def _evolved_overlay(stores: Stores, at: Subject) -> dict[str, Any]:
    """The sparse delta: the complete config read as one would stamp every param ``evolved``."""
    if at.kind != "candidate" or at.round is None:
        return {}
    hop = CycleHop(campaign_id=at.campaign_id, cycle_id=at.cycle_id)
    held = stores.campaigns.standing_rounds(hop, moment=None).rounds.get(at.round)
    arm = None if held is None else held.close.arms.get(ArmKey(at.candidate_id))
    return dict(arm.overlay) if isinstance(arm, Concluded) else {}


def _nests(schema: PipelineSchema) -> list[NestedPipelineRef]:
    """One per dataset a gateway's measurement runs, as the served declaration names it."""
    refs = [
        NestedPipelineRef(node=node.name, dataset=dataset)
        for node in schema.declared_nodes
        for dataset in node.nested_datasets
    ]
    return sorted(refs, key=lambda ref: (ref.dataset, ref.node))


def _draft_mint(stores: Stores, pipeline: DraftPipeline) -> MintFacts | None:
    """The demo split the draft's Start will draw, so its pool offers the keys before Start."""
    if pipeline.bank is None:
        return None
    cfg = pipeline.config
    demo = partition_bank(pipeline.bank.samples, cfg.dataset_split, seed=cfg.run_seed).demo
    return mint_facts(cfg, demo, pipeline.schema, stores.block_packs)


def _cycle_mint(stores: Stores, hop: CycleHop, res: RunResolution) -> MintFacts | None:
    """``None`` where the bank the cycle drew is no longer held."""
    drawn = drawn_partition(stores.campaigns, hop)
    if (bank := stores.tenant_datasets.bank(drawn.dataset_hash)) is None:
        return None
    return mint_facts(res.config, drawn.restored(bank.samples).demo, res.schema, stores.block_packs)


def _rows(
    res: RunResolution, folded: FoldedParams, ran: PipelineSchema, *, free: bool, steer_bound: bool
) -> dict[str, list[NodeConfigParam]]:
    """*steer_bound*: whether a steer binds the reader to what `pickable` leaves it, a campaign
    read by an account without `campaign.babysit`."""
    return res.schema.node_config_schema(
        steer_bound=steer_bound,
        values=folded.params.laid_nodes,
        sources=folded.provenance,
        model_menu=_admitted_menu(res, ran, free=free),
        declared=res.declared,
    )


def draft_rows(pipeline: DraftPipeline) -> dict[str, list[NodeConfigParam]]:
    """A draft sets what it permits, so no steer binds its reader."""
    return _rows(pipeline, pipeline.folded, pipeline.chain, free=pipeline.free, steer_bound=False)


def _admitted_menu(res: RunResolution, ran: PipelineSchema, *, free: bool) -> list[str]:
    """Offers no model the Start would refuse: one no rate prices under a dollar ceiling, or one
    the free tier does not list for a free account. A model is priced on the provider *ran* lays
    its node on, never the one the backend declares. A served read never fetches a price list: a
    route's answer is the last any process's fetch gave (`pricing.remembered_priced`), kept fresh by
    the API's sweep, and a route none answered stays offered, as through an outage."""
    models = res.schema.selectable_models()
    if free:
        models = [model for model in models if model in free_task_models()]
    providers = {n.provider for n in ran.declared_nodes if n.provider}
    if not providers or res.config.optimization.budget.usd is None:
        return models
    return [
        model
        for model in models
        if any(remembered_priced(model, p) is not False for p in providers)
    ]


def _response(
    stores: Stores,
    res: RunResolution,
    folded: FoldedParams,
    *,
    steer_bound: bool,
    campaign_id: str,
    cycle_id: str,
    dataset_name: str,
    connector: Connector,
    mint: MintFacts | None,
) -> CampaignPipelineResponse:
    filtered = res.schema
    ran = schema_as_run(filtered, folded.params)
    rows = _rows(
        res,
        folded,
        ran,
        free=(fence := free_fence(stores, connector)) is not None and fence.task,
        steer_bound=steer_bound,
    )
    return CampaignPipelineResponse(
        campaign_id=campaign_id,
        cycle_id=cycle_id,
        dataset_name=dataset_name,
        connector=connector.name,
        self_optimization=connector.self_optimization,
        cell_terms=list(connector.cell_terms),
        optimizer=res.config.optimization.optimizer,
        optimizer_setup=optimizer_setup(res.optimizer, mint, filtered, res.knob_layers),
        params=folded.params.dump(),
        node_config_schema=rows,
        view=filtered.view,
        node_output_schema=resolved_output_schemas(filtered, folded.params),
        model_capabilities=resolve_schema_menu(ran),
        reach=reach_map(rows),
        nests=_nests(res.declared),
        is_single_node=filtered.is_single_node,
    )


def resolve_pipeline_for_draft(
    stores: Stores, draft: DraftFile, pipeline: DraftPipeline
) -> CampaignPipelineResponse:
    """*pipeline* is *draft*'s (`draft_pipeline`), resolved once by the caller."""
    return _response(
        stores,
        pipeline,
        pipeline.folded,
        steer_bound=False,
        # A draft is no campaign and runs no cycle until its Start mints both.
        campaign_id=draft.draft_id,
        cycle_id="",
        dataset_name=draft.slug,
        connector=pipeline.connector,
        mint=_draft_mint(stores, pipeline),
    )


def resolve_pipeline_for_campaign(
    stores: Stores,
    campaign: Campaign,
    *,
    at: Subject,
) -> CampaignPipelineResponse:
    """``stores`` is already the store *campaign* lives in: the caller descends ``at.inside`` first.
    Off its mint's records alone, so a campaign outlives its dataset dir."""
    on = CampaignCycle(campaign, at.cycle_id or campaign.root_cycle_id)
    res = resolved(stores, on)
    folded = replace(res.layers, evolved=_evolved_overlay(stores, at)).fold()
    return _response(
        stores,
        res,
        folded,
        steer_bound=not has_capability(stores.identity, CAMPAIGN_BABYSIT_CAP),
        campaign_id=campaign.campaign_id,
        cycle_id=on.cycle_id,
        dataset_name=campaign.dataset_name,
        connector=campaign_connector(campaign),
        mint=_cycle_mint(stores, on.hop, res),
    )


def pipeline_subject(at: str, campaign_id: str) -> Subject:
    if not at:
        return Subject(campaign_id)
    spec = Subject.parse(at)
    if spec.lens or spec.samples:
        raise BadRequestError(
            f"Subject {at!r} carries a scoring mask, and a mask cannot change what config a "
            "point RAN. Drop `lens=` / `samples=` — this read is configuration, not scoring."
        )
    if spec.campaign_id != campaign_id:
        raise BadRequestError(
            f"Subject {at!r} addresses campaign {spec.campaign_id!r} but the path names "
            f"{campaign_id!r} — one request, one subject."
        )
    return spec


def resolve_pipeline_at(stores: Stores, campaign_id: str, at: str) -> CampaignPipelineResponse:
    spec = pipeline_subject(at, campaign_id)
    # An inner searchpoint lives in the sandbox `;in=` names; the tenant tree answers for the OUTER.
    leaf = descend_store(stores, spec.inside)
    return resolve_pipeline_for_campaign(leaf, leaf.campaigns.campaign(campaign_id), at=spec)


def fork_preview(stores: Stores, hop: CycleHop, overlay: dict[str, Any]) -> ForkPreviewResponse:
    """The verdict a fork cut at *hop* would meet, asked without forking."""
    at = CampaignCycle(stores.campaigns.campaign(hop.campaign_id), hop.cycle_id)
    narrowing = permitted_narrowing(stores, at)
    return ForkPreviewResponse(
        steer=steer_verdict(stores, narrowing, overlay),
        permitted=permitted_models_from_narrowing(narrowing),
    )


def campaign_config_map(stores: Stores, campaign_id: str) -> ConfigMapResponse:
    res = resolved(stores, stores.campaigns.campaign(campaign_id).root_cycle)
    return config_map(res.config, res.optimizer, res.knob_layers)


async def resolve_pipeline_for_dataset(
    stores: Stores, dataset_name: str, *, above: frozenset[str] = frozenset()
) -> DatasetPipelineResponse:
    """A reused dataset's draft before any edit, as its check-in would resolve it; *above*: the
    datasets enclosing this one on its branch, which it may not nest."""
    source = basis_source(stores, DatasetBasis(dataset=dataset_name), {})
    served = await source_served(stores, source)
    res = merge_outside_run(stores, source.local, source.layers, served, bank=None)
    # Declared, valueless: nothing steers it.
    rows = res.schema.node_config_schema(steer_bound=False)
    return DatasetPipelineResponse(
        connector=source.connector.name,
        view=res.schema.view,
        node_config_schema=rows,
        reach=reach_map(rows),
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

    held = derived(
        ("runs_with", stores.campaigns.cycle_dir(campaign.root_hop)), sig=key, compute=resolved
    )
    assert held is not None, "a keyed derivation always answers"
    return held


def _root_key(stores: Stores, campaign: Campaign) -> tuple[Any, ...]:
    # VALUES, never the ledger's stat: a running root appends there on every sample.
    cycle = cycle_config(stores, campaign.root_cycle)
    read = stores.campaigns.read(campaign.root_hop, RESOLVED_RUN).read
    return (
        stable_hash(cycle.config.model_dump(mode="json")),
        stable_hash(cycle.start_overlay),
        campaign.root_cycle_id,
        stable_hash(
            None
            if read is None
            else [
                read.declaration,
                laid_calls(read.dataset_overlay),
                read.free_tier_overlay,
            ]
        ),
    )


def _runs_with(stores: Stores, campaign: Campaign) -> CampaignRunsWith:
    res = resolved(stores, campaign.root_cycle)
    folded = res.folded
    stripped = strip_rendered_prompt(folded.params)
    nodes = {n.name: n for n in res.schema.declared_nodes}
    out: list[RunsWithParam] = []
    by_vendor: dict[str, list[str]] = {}
    for name in res.schema.running:
        if (cfg := stripped.laid_nodes.get(name)) is None:
            continue
        for key in sorted(set(cfg) - {OUTPUT_SCHEMA_KEY}):
            kind = nodes[name].param_kind(key)
            if kind not in _RUNS_WITH_KINDS:
                continue
            out.append(
                RunsWithParam(
                    node=name, key=key, value=cfg[key], source=folded.provenance[name][key]
                )
            )
            if kind == "model" and cfg[key] is not None:
                models = by_vendor.setdefault(_vendor_of(cfg[key]), [])
                if cfg[key] not in models:
                    models.append(cfg[key])
    return CampaignRunsWith(
        params=out,
        vendors=[VendorModels(vendor=v, models=ms) for v, ms in by_vendor.items()],
        optimizer=res.config.optimization.optimizer,
        budget_rounds=res.config.optimization.budget.rounds,
    )


def _vendor_of(model: str) -> str:
    return normalize_model_id(model).partition("/")[0]


# A set optimizer-node knob names the layer that set it last; a set bench knob is `campaign`.
KnobSource = Literal["default", KnobLayer, "manifest"]


# How a changed knob names the layer that set it; null where no layer did.
KNOB_SOURCE_SET_BY: Worded[KnobSource, str | None] = Worded(
    {
        "default": None,
        "dataset": "by the dataset",
        "campaign": "by this campaign",
        "free_tier": "by the free tier",
        "start": "by a steer",
        "manifest": None,
    }
)


class ConfigKnob(StrictModel):
    path: str = Field(
        description="Dotted CampaignConfig path (or const.<NAME> for a hardcoded floor)"
    )
    label: str = Field(description="Short display name (prefix-stripped)")
    value: Any = Field(description="Effective value in this campaign's frozen config")
    source: KnobSource = Field(
        description="Where the value came from: default (`defaults.yaml`) | manifest (an optimizer "
        "node's knob, as its manifest declares it) | the layer that set it: campaign (the "
        "operator's edit; any set bench knob), and on an optimizer node's knob dataset, "
        "free_tier or seed"
    )


class ConfigEstimandGroup(StrictModel):
    key: str = Field(description="Estimand key (selection, difficulty, ability, …)")
    label: str = Field(description="Human-readable estimand name")
    knobs: list[ConfigKnob] = Field(description="Knobs that move this estimand, in declared order")


class ConfigCoupling(StrictModel):
    name: str = Field(description="Coupling id")
    labels: list[str] = Field(description="Short display names for those knobs")
    relation: str = Field(description="The relationship rule, plain language")
    consequence: str = Field(description="What goes wrong when the combination is violated")
    severity: CouplingSeverity = Field(
        description="refused (no run may take it) | collision (soundness) | inert (wasted knob)"
    )
    active: bool = Field(
        description="True when this campaign's config is in the violating combination"
    )


class ConfigMapResponse(StrictModel):
    """Built off the couplings the pre-run preflight warning reads, so no surface disagrees with
    the engine on which knobs collide."""

    groups: list[ConfigEstimandGroup] = Field(description="Estimand groups, in declared order")
    couplings: list[ConfigCoupling] = Field(
        description="Declared couplings in reading order: the ones this config violates first, "
        "then gravest severity first, declaration order within a severity"
    )


class ConfigNodeKnobs(StrictModel):
    node: str = Field(description="The manifest node that owns these knobs")
    kind: str = Field(description="The node's type: sampler | eliminator | selector | …")
    keys: list[str] = Field(
        description="Its knobs' keys, in declared order, each a row of `node_config_schema[node]`"
    )


def node_knobs(selected: ManifestSelection) -> list[ConfigNodeKnobs]:
    initializers = {initializer.name for initializer in selected.plan.initializers}
    return [
        ConfigNodeKnobs(node=node, kind=str(selected.node(node).kind), keys=list(keys))
        for node in selected.member_nodes
        if node not in initializers and (keys := NODE_MEMBERS.get(node).knobs.model_fields)
    ]


_MISSING = object()


def _at(data: Any, path: tuple[str, ...]) -> Any:
    cur: Any = data
    for part in path:
        if not isinstance(cur, dict) or part not in cur:
            return _MISSING
        cur = cur[part]
    return cur


def _knob_rows(
    config: CampaignConfig, selected: ManifestSelection, laid_by: KnobLayers
) -> list[tuple[ConfigKnob, frozenset[Estimand]]]:
    """``value`` is ``None`` where an opt-in submodel is off, not merely unset; *laid_by* names
    the layer behind each ``optimization.nodes`` key *config* sets (`CycleConfig.knob_layers`); a
    bench knob holding `defaults.yaml`'s value, or an unset opt-in's, is the default."""
    dumped = config.model_dump(mode="json")
    defaults = campaign_defaults()
    authored = config.model_dump(mode="json", exclude_defaults=True)
    nodes = {n: selected.knobs(n).model_dump(mode="json") for n in selected.member_nodes}
    dumped["optimization"]["nodes"] = {n: {"config": v} for n, v in nodes.items()}
    rows: list[tuple[ConfigKnob, frozenset[Estimand]]] = []
    bench = {p: d for p, d in KNOBS.items() if p != NODES_PATH}
    for path, decl in {**bench, **node_decls(selected)}.items():
        value = _at(dumped, path)
        set_by_operator = _at(authored, path) is not _MISSING
        source: KnobSource
        if path[: len(NODES_PATH)] == NODES_PATH:
            node, _, key = path[len(NODES_PATH) : len(NODES_PATH) + 3]
            source = laid_by[node][key] if set_by_operator else "manifest"
        else:
            stated = set_by_operator and value != _at(defaults, path)
            source = "campaign" if stated else "default"
        knob = ConfigKnob(
            path=decl.dotted,
            label=knob_label(decl.dotted),
            value=None if value is _MISSING else value,
            source=source,
        )
        rows.append((knob, frozenset(decl.knob.estimands)))
    return rows


def config_map(
    config: CampaignConfig, selected: ManifestSelection, laid_by: KnobLayers
) -> ConfigMapResponse:
    rows = _knob_rows(config, selected, laid_by)
    groups = [
        ConfigEstimandGroup(
            key=estimand.value,
            label=estimand.value.replace("_", " ").title(),
            knobs=[knob for knob, estimands in rows if estimand in estimands],
        )
        for estimand in Estimand
    ]
    active = {c.name for c in check_couplings(config, selected)}
    couplings = [
        ConfigCoupling(
            name=c.name,
            labels=[knob_label(k) for k in c.knobs],
            relation=c.relation,
            consequence=c.consequence,
            severity=c.severity,
            active=c.name in active,
        )
        for c in declared_couplings(selected)
    ]
    severities = typing.get_args(CouplingSeverity)
    return ConfigMapResponse(
        groups=[g for g in groups if g.knobs],
        couplings=sorted(couplings, key=lambda c: (not c.active, severities.index(c.severity))),
    )


def line_config(stores: Stores, at: CampaignCycle) -> Unread[CampaignConfig]:
    """Compiles no scorer: a formula's own refusal is the bench's, the one reading that grades. A
    config naming no formula grades nothing, so it is ``None`` with nothing unread."""
    try:
        config = cycle_config(stores, at).config
        if not split_scoring_block(config.scoring, judge_instrument=None).per_sample:
            return Unread(None, None)
    except ROOT_UNRESOLVED as exc:
        return Unread(None, str(exc))
    return Unread(config, None)
