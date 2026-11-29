from __future__ import annotations

import functools
from collections.abc import Mapping, Sequence
from contextlib import aclosing
from dataclasses import dataclass, field, replace
from typing import Any, NamedTuple, Self, assert_never, get_args

from pydantic import BaseModel, ValidationError

from promptpotter import connectors
from promptpotter.application.config_map import KNOBS, NODES_PATH, bench_defaults_pin
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    dataset_campaign_layers,
    dataset_connector,
    dataset_experiment,
    effective_config,
    runnable_definition,
    selected_config,
    with_node_templates,
)
from promptpotter.application.datasets.draft_campaign import (
    UPLOAD_DEFINITION_KEYS,
    DraftCriterion,
    draft_criterion,
    upload_pipeline_json,
)
from promptpotter.application.datasets.prompts import (
    pipeline_node_overlay,
)
from promptpotter.application.datasets.startability import draft_bank
from promptpotter.application.free_tier import (
    free_fence,
    free_tier_layers,
    free_tier_overlay,
)
from promptpotter.application.optimizer_contract import MintFacts
from promptpotter.application.optimizer_manifest import ManifestSelection, select_optimizer
from promptpotter.application.scoring.evaluators import NameOwner, refuse_unowned_terms
from promptpotter.application.scoring.formula.compiler import (
    campaign_terms,
    compile_scorer,
    split_scoring_block,
)
from promptpotter.application.scoring.formula.matchers import admits, matcher_of
from promptpotter.application.scoring.judges.registry import judge_instrument, two_valued_terms
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.archive_row import Grading
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign import (
    Campaign,
    CampaignCycle,
)
from promptpotter.domain.campaign_config import (
    CAMPAIGN_RULE,
    CampaignConfig,
    CycleConfig,
    LaidSpan,
    node_config_stamps,
)
from promptpotter.domain.checkin_draft import DatasetBasis, DraftBasis, DraftFile, UploadBasis
from promptpotter.domain.connector import PROBE_WORKLOAD
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import RESOLVED_RUN, ResolvedRun
from promptpotter.domain.layer_fold import Layer, fold_layers, laid_by
from promptpotter.domain.pipeline_overlay import (
    SteerVerdict,
    fold_output_contract,
    steers_disallowed_model,
)
from promptpotter.domain.pipeline_params import (
    NodeCall,
    PipelineParams,
    laid_calls,
    node_rule,
)
from promptpotter.domain.pipeline_parsing import (
    merge_node_blocks,
    parse_pipeline_response,
    parse_resolved_schema,
)
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_TEXT,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_TOGGLE_PARAM,
    KnobLayer,
    NodeOutputSchema,
    NodeSearchNarrowing,
    ParamLayer,
    ParamSource,
    PipelineSchema,
    running_only,
)
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import (
    DefaultsDrift,
    DefaultsPin,
    PipelineRead,
    ScoringLockedRecord,
)
from promptpotter.domain.scoring import Scorer
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.llm.capabilities import resolve_menu, resolve_schema_menu
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.dataset_access import (
    ResolvedDataset,
    declared_pipelines,
    resolve_dataset,
)
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    FileKind,
    FileUnreadableError,
    validation_reason,
)
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP, has_capability

PARAM_LAYERS: tuple[ParamLayer, ...] = get_args(ParamLayer)


@dataclass(frozen=True)
class FoldedParams:
    params: PipelineParams
    provenance: dict[str, dict[str, ParamSource]]


@dataclass(frozen=True)
class ParamLayers:
    """What a subject's nodes run with, as ONE fold over `PARAM_LAYERS` in their declared order.
    A subject picks its layers by the data it lays: an empty layer lays nothing. Only the running
    set is laid, the chain's steps ride the wire; the floors are read off the params laid before them."""

    schema: PipelineSchema
    dataset: Mapping[str, NodeCall] = field(default_factory=dict)
    campaign: Mapping[str, NodeCall] = field(default_factory=dict)
    free_tier: Mapping[str, Any] = field(default_factory=dict)
    start: Mapping[str, Any] = field(default_factory=dict)
    evolved: Mapping[str, Any] = field(default_factory=dict)

    def fold(self) -> FoldedParams:
        layers = [
            Layer(source, functools.partial(self._running, source)) for source in PARAM_LAYERS
        ]
        folded = fold_layers(node_rule(self.schema), layers)
        provenance: dict[str, dict[str, ParamSource]] = {
            node: dict(stamps) for node, stamps in folded.stamped().items()
        }
        return FoldedParams(self._params(folded.document), provenance)

    def _params(self, nodes: Mapping[str, Mapping[str, Any]]) -> PipelineParams:
        return PipelineParams().with_steps(list(self.schema.active_steps)).with_nodes(nodes)

    def _running(self, source: ParamLayer, laid: Mapping[str, Any]) -> dict[str, Any]:
        running = self.schema.running
        layer = self._layer(source, self._params(laid))
        return {node: cfg for node, cfg in layer.items() if node in running}

    def _layer(self, source: ParamLayer, params: PipelineParams) -> Mapping[str, Any]:
        match source:
            case "dataset":
                return laid_calls(self.dataset)
            case "campaign":
                return laid_calls(self.campaign)
            case "free_tier":
                return self.free_tier
            case "start":
                return self.start
            case "model_floor":
                return self._floors(params)
            case "evolved":
                return self.evolved
            case _:
                assert_never(source)

    def _floors(self, params: PipelineParams) -> dict[str, dict[str, Any]]:
        answering = schema_as_run(self.schema, params)
        floors: dict[str, dict[str, Any]] = {}
        for name in self.schema.running:
            node = answering.get_node(name)
            cfg = params.nodes.get(name)
            if node is None or cfg is None or "reasoning_effort" in cfg.model_fields_set:
                continue
            if "reasoning_effort" not in node.param_keys | node.param_keys_held:
                continue
            floor = answering.effort_floor(node, model=None)
            if floor is not None:
                floors[name] = {"reasoning_effort": floor}
        return floors


def _routed_as_run(schema: PipelineSchema, pipeline_params: PipelineParams) -> PipelineSchema:
    running = {
        name: route
        for name in schema.running
        if (
            route := {
                key: value
                for key in ("provider", "model")
                if (value := getattr(pipeline_params.node(name), key))
            }
        )
    }
    if not running:
        return schema
    return schema.model_copy(
        update={
            "declared_nodes": [
                n.model_copy(
                    update={"current_config": n.current_config.model_copy(update=running[n.name])}
                )
                if n.name in running
                else n
                for n in schema.declared_nodes
            ]
        }
    )


def schema_as_run(
    schema: PipelineSchema,
    pipeline_params: PipelineParams,
) -> PipelineSchema:
    routed = _routed_as_run(schema, pipeline_params)
    answered = schema.model_capabilities
    fresh = resolve_menu(
        sorted(
            (n.provider, model)
            for n in routed.running_nodes
            if (model := n.current_config.model) is not None
            and model not in answered.get(n.provider, {})
        )
    )
    if not fresh:
        return routed
    return routed.model_copy(
        update={
            "model_capabilities": {
                provider: {**answered.get(provider, {}), **fresh.get(provider, {})}
                for provider in {*answered, *fresh}
            }
        }
    )


def overlay_dataset_pipeline(served: Mapping[str, Any], local: Mapping[str, Any]) -> dict[str, Any]:
    out = dict(served)
    if pipelines := declared_pipelines(local):
        out["pipelines"] = pipelines
    # The operator's model MENU bounds the L1 enum; dropped, the service's catalogue is searched.
    if local.get("available_models"):
        out["available_models"] = local["available_models"]
    # A served node the definition's walks leave on none is no node the graph fires: it leaves.
    walked = {n for steps in declared_pipelines(out).values() for n in steps}
    displaced = {n for steps in declared_pipelines(served).values() for n in steps} - walked
    nodes = merge_node_blocks(out.get("nodes") or {}, local.get("nodes") or {})
    out["nodes"] = {n: block for n, block in nodes.items() if n not in displaced}
    return out


@dataclass(frozen=True)
class ServedPipeline:
    """What a connector serves of its pipeline; each reader lays its own local definition on it."""

    connector: Connector
    # The connector endpoint it was read at (`DatasetDefinition.endpoint`).
    endpoint: str | None
    # `None`: the connector serves none, so the local definition is the whole of it.
    doc: Mapping[str, Any] | None

    def over(self, local: Mapping[str, Any]) -> dict[str, Any]:
        return dict(local) if self.doc is None else overlay_dataset_pipeline(self.doc, local)


async def served_pipeline(
    stores: Stores,
    connector: Connector,
    *,
    endpoint: str | None,
    experiment: BaseModel | None,
) -> ServedPipeline:
    """Read live at every moment that needs it; raises ``BackendUnreachableError``, never a stand-in."""
    served: Mapping[str, Any] | None = None
    if connector.serves_pipeline:
        probe = BackendClient(
            connector, endpoint=endpoint, workload=PROBE_WORKLOAD, jobs_dir=stores.jobs_dir
        )
        async with aclosing(probe) as client:
            served = await client.fetch_pipeline()
    elif connector.pipeline_declaration is not None:
        served = connector.pipeline_declaration(stores, experiment)
    return ServedPipeline(connector, endpoint, served)


def campaign_connector(campaign: Campaign) -> Connector:
    """The connector *campaign* named at its mint, the one lookup of it."""
    return connectors.CONNECTORS.get(campaign.connector)


@dataclass(frozen=True)
class DraftSource:
    """The first seam's answer for one request: the dataset a basis names, resolved once (``None``
    for an upload), the backend its Start runs, the edit laid over its basis, and an upload's
    picked chain (`UploadBasis.chain`)."""

    dataset: ResolvedDataset | None
    connector: Connector
    endpoint: str | None
    edit: Mapping[str, Any]
    chain: tuple[str, ...] | None = None

    @property
    def layers(self) -> ConfigLayers:
        """The edit over its basis: an upload's `defaults.yaml` campaign, its definition's half
        (`UPLOAD_DEFINITION_KEYS`) left to `local`; a reused dataset's own block."""
        if self.dataset is None:
            edit = {k: v for k, v in self.edit.items() if k not in UPLOAD_DEFINITION_KEYS}
            return ConfigLayers.over_defaults(edit)
        return ConfigLayers(dataset_campaign_layers(self.dataset), self.edit)

    @property
    def local(self) -> dict[str, Any]:
        """What run init lays over the served pipeline once Start lands: an upload's definition,
        the edit's definition half laid in, which its Start writes; a reused dataset's own file."""
        if self.dataset is None:
            half = ConfigLayers.over_defaults(self.edit).config()
            return upload_pipeline_json(self.connector, self.chain, half.pipeline_overlay)
        return runnable_definition(self.dataset).pipeline


def basis_source(stores: Stores, basis: DraftBasis, edit: Mapping[str, Any]) -> DraftSource:
    """An upload runs its pick on its connector's one endpoint; a dataset the pair its
    definition names."""
    match basis:
        case UploadBasis(connector=name, chain=chain):
            return DraftSource(None, connectors.CONNECTORS.get(name), None, edit, chain)
        case DatasetBasis(dataset=name):
            dataset = resolve_dataset(stores, name)
            definition = runnable_definition(dataset)
            return DraftSource(dataset, definition.owner, definition.endpoint, edit)
        case _:
            assert_never(basis)


def draft_source(stores: Stores, draft: DraftFile) -> DraftSource:
    return basis_source(stores, draft.basis, draft.config)


async def source_served(stores: Stores, source: DraftSource) -> ServedPipeline:
    return await served_pipeline(
        stores,
        source.connector,
        endpoint=source.endpoint,
        experiment=experiment_outside_run(stores, source.dataset),
    )


async def draft_served(stores: Stores, draft: DraftFile) -> ServedPipeline:
    return await source_served(stores, draft_source(stores, draft))


def experiment_outside_run(stores: Stores, dataset: ResolvedDataset | None) -> BaseModel | None:
    if dataset is None:
        return None
    connector = dataset_connector(dataset)
    read = None if connector is None else dataset_experiment(stores, dataset, connector)
    return None if read is None else read.experiment


def _resolve_active_schema(
    pipeline_schema: PipelineSchema,
    *,
    exclude: list[str],
    narrowing: dict[str, NodeSearchNarrowing],
    reads_menu: bool,
) -> PipelineSchema:
    filtered = running_only(pipeline_schema, exclude=exclude)
    if narrowing:
        filtered = filtered.narrow(narrowing)
    # Every run keys its cells with the pins, menu or not.
    filtered = filtered.model_copy(update={"default_routes": default_routes()})
    # LAST, over the narrowed schema, so `resolve_schema_menu` reads the nodes as the run holds them.
    if reads_menu:
        filtered = filtered.model_copy(update={"model_capabilities": resolve_schema_menu(filtered)})
    return filtered


def resolved_output_schemas(
    schema: PipelineSchema, params: PipelineParams
) -> dict[str, NodeOutputSchema | None]:
    """Folded as the WIRE folds it, never the declaration; ``None`` is a point that answers as text."""
    folded = fold_output_contract(params, schema)
    out: dict[str, NodeOutputSchema | None] = {}
    for node, declared in schema.node_output_schemas().items():
        if params.node(node).laid_keys().get(SCHEMA_TOGGLE_PARAM) == ANSWER_AS_TEXT:
            out[node] = None
            continue
        js = folded.node(node).laid_keys().get(OUTPUT_SCHEMA_KEY)
        out[node] = (
            parse_resolved_schema({"json_schema": js}) if isinstance(js, dict) and js else declared
        )
    return out


class LaidConfig(NamedTuple):
    config: CampaignConfig
    # Per optimizer-node key `optimization.nodes` or `call_target` lays, the last layer that SET it.
    knob_layers: dict[str, dict[str, KnobLayer]]
    # Per bench knob, by its dotted path, the layer that laid its value; `default` where none did.
    bench_layers: dict[str, KnobLayer]


def laid_config(
    stores: Stores, layers: ConfigLayers, *, connector: Connector, schema: PipelineSchema | None
) -> LaidConfig:
    """THE read of a run's config, the draft's and the mint's: the dataset's block, the door's
    edit, then a free account's tier, bound to each node of *schema* (``None`` binds none)."""
    folded = layers.folded()
    config = selected_config(folded.document)
    fence = free_fence(stores, connector)
    if fence is not None and (tier := free_tier_layers(schema, fence)):
        folded = fold_layers(CAMPAIGN_RULE, tier, under=folded)
        config = CampaignConfig.model_validate(folded.document)
    # A key the call target lays is set by the layer that set `call_target`; a node's own wins.
    knob_layers = {
        node: {key: folded.stamps[("optimization", "call_target", key)] for key in keys}
        for node, keys in select_optimizer(config.optimization).called.items()
    }
    for node, key, layer in node_config_stamps(folded.stamps):
        knob_layers.setdefault(node, {})[key] = layer
    bench_layers: dict[str, KnobLayer] = {
        decl.dotted: laid_by(CAMPAIGN_RULE, folded.stamps, path) or "default"
        for path, decl in KNOBS.items()
        if path != NODES_PATH
    }
    return LaidConfig(config, knob_layers, bench_layers)


def source_config(stores: Stores, source: DraftSource) -> CampaignConfig:
    """The draft's config, bound to no node: what its Start admits and sends reads no pipeline."""
    return laid_config(stores, source.layers, connector=source.connector, schema=None).config


def draft_config(stores: Stores, draft: DraftFile) -> CampaignConfig:
    return source_config(stores, draft_source(stores, draft))


def defaults_drift(campaign: Campaign, *, running: Treatment) -> DefaultsDrift | None:
    """The one answer to whether what the declaration is a delta over moved since its mint."""
    declared = DefaultsPin(
        bench=campaign.declaration.spec.bench_defaults_pin, treatment=campaign.treatment
    )
    now = DefaultsPin(bench=bench_defaults_pin(), treatment=running)
    return None if now == declared else DefaultsDrift(declared=declared, running=now)


def cycle_config(stores: Stores, at: CampaignCycle) -> CycleConfig:
    """The declaration's effective config under every start of *at*'s line, the criterion its dials
    lock on the origin laid on."""
    return CycleConfig.laid(
        _declared(stores, at.campaign), stores.campaigns.read_laid_spans(at.hop)
    )


def graded_scorer(grading: Grading, *, verifier_graded: bool) -> Scorer:
    """The ONE compile of a scorer: a run's (`Resolution.scorer`) or a filed answer's grading."""
    spec = split_scoring_block(grading.scoring, judge_instrument=None)
    return compile_scorer(
        spec.per_sample,
        spec.per_cell,
        verifier_graded=verifier_graded,
        judge_instrument=judge_instrument(grading.judges),
        two_valued_terms=two_valued_terms(grading.judges),
    )


@dataclass(frozen=True)
class Resolution:
    """What a run grades by: its config's grading and its bank's recorded answer to whether it
    carries no label (`bank.py::Bank.verifier_graded`)."""

    config: CampaignConfig
    verifier_graded: bool

    @property
    def grading(self) -> Grading:
        return Grading(scoring=self.config.scoring, judges=self.config.judges)

    @functools.cached_property
    def scorer(self) -> Scorer:
        return graded_scorer(self.grading, verifier_graded=self.verifier_graded)

    def proven_scorer(self, owners: Sequence[NameOwner]) -> Scorer:
        """`scorer`, each term it names held by an owner of this campaign's cells (`owners`, its
        judges beside them): asked where the resolution meets its connector, before an answer is
        filed under its grading, so `open_cell` compiles a grading proven once."""
        judges = NameOwner("a judge of this campaign", frozenset(self.config.judges))
        refuse_unowned_terms(self.scorer.terms, (*owners, judges))
        return self.scorer

    def overlaid(self, *layers: Layer[str]) -> Self:
        return replace(self, config=self.config.overlaid(*layers))


@dataclass(frozen=True)
class RunResolution(Resolution):
    """Its grading, params and optimizer as the ONE fold (`ParamLayers`) lays its line over *read*:
    its mint's record (`resolved`), a launch's own, which `Launch.bound` lays the mint's layers
    into (`wiring.py::bind_resolution`), or a read before any mint (`DraftPipeline`). A ledger that lost its
    read still grades: only its pipeline refuses. *reads_menu*: a launch reads today's menu; a read
    off records reads none."""

    recorded: PipelineRead | FileUnreadableError
    reads_menu: bool
    cycle: CycleConfig

    @property
    def read(self) -> PipelineRead:
        if isinstance(self.recorded, FileUnreadableError):
            raise self.recorded
        return self.recorded

    @functools.cached_property
    def declared(self) -> PipelineSchema:
        return self.read.declared_schema()

    @functools.cached_property
    def schema(self) -> PipelineSchema:
        """The running chain, narrowed and excluded as the config declares."""
        return _resolve_active_schema(
            self.declared,
            exclude=list(self.config.exclude_nodes),
            narrowing=self.config.optimizer_narrowing,
            reads_menu=self.reads_menu,
        )

    @functools.cached_property
    def layers(self) -> ParamLayers:
        return ParamLayers(
            schema=self.schema,
            dataset=self.read.dataset_overlay,
            campaign=self.config.pipeline_overlay,
            free_tier=self.read.free_tier_overlay,
            start=self.cycle.start_overlay,
        )

    @functools.cached_property
    def folded(self) -> FoldedParams:
        return self.layers.fold()

    @property
    def params(self) -> PipelineParams:
        return self.folded.params

    @functools.cached_property
    def chain(self) -> PipelineSchema:
        """The chain as run (`schema_as_run`): each node on its laid provider and model. A
        launch's starting prompts lay no route, so its chain is this one."""
        return schema_as_run(self.schema, self.params)

    @functools.cached_property
    def optimizer(self) -> ManifestSelection:
        return select_optimizer(self.config.optimization)

    @property
    def knob_layers(self) -> dict[str, dict[str, KnobLayer]]:
        return self.cycle.knob_layers(self.read.knob_layers)

    @property
    def bench_layers(self) -> dict[str, KnobLayer]:
        return self.cycle.bench_layers(self.read.bench_layers)


def drawn_partition(campaigns: CampaignStore, hop: CycleHop) -> PartitionRecord:
    """THE read of what *hop*'s chain drew: its mint draws one and a fork stands on its parent's.
    Never tolerant: the mint appends the draw before it writes the campaign, so a cycle a reader
    can address has drawn, and one without its draw is a torn mint, refused as unreadable."""
    drawn = campaigns.last(hop, PartitionRecord)
    if drawn is None:
        raise FileUnreadableError(
            FileKind.LEDGER,
            path=f"campaigns/{hop.campaign_id}/cycles/{hop.cycle_id}",
            reason="it holds no bank partition, which its mint appends",
        )
    return drawn


def resolved(stores: Stores, at: CampaignCycle) -> RunResolution:
    """*at*'s resolution off its records alone: its line, the bank its mint drew and its read."""
    hop = at.hop
    cycle = cycle_config(stores, at)
    return RunResolution(
        cycle.config,
        drawn_partition(stores.campaigns, hop).verifier_graded,
        recorded=_recorded_read(stores.campaigns.read(hop, RESOLVED_RUN), hop),
        cycle=cycle,
        reads_menu=False,
    )


def declared_config(stores: Stores, campaign: Campaign) -> CycleConfig:
    """The declaration alone, which no start moved, its root's criterion lock laid on."""
    root_lock = stores.campaigns.last(campaign.root_hop, ScoringLockedRecord)
    spans = [LaidSpan(start=None, scoring_lock=root_lock)]
    return CycleConfig.laid(_declared(stores, campaign), spans)


def _declared(stores: Stores, campaign: Campaign) -> CampaignConfig:
    try:
        return effective_config(campaign.declaration.spec)
    except ValidationError as exc:
        raise FileUnreadableError(
            FileKind.MANIFEST,
            path=str(
                CampaignLayout(stores.campaigns.campaign_root_dir(campaign.campaign_id)).manifest
            ),
            reason=validation_reason(exc, shown=1),
        ) from exc


@dataclass(frozen=True, kw_only=True)
class DraftPipeline(RunResolution):
    """A resolution before a Start commits any of it, as its mint would lay it (a draft's, or a
    head-to-head arm's): what its nodes run with, the chain they run in as its mint holds it
    (`schema_as_run`: each node on its laid provider and model), the layers its mint lays, the
    definition an upload's Start writes (`local`), the backend that serves it and the bank its
    Start draws (``None`` before one is held)."""

    config_layers: ConfigLayers
    local: dict[str, Any]
    connector: Connector
    # The free tier fences the target's nodes: it is offered only the tier's task models.
    free: bool
    bank: Bank | None

    @functools.cached_property
    def criterion(self) -> DraftCriterion:
        """``config.scoring`` as a check-in picks it, its dials over this backend's terms."""
        return draft_criterion(self.config.scoring, campaign_terms(self.connector))


def merge_outside_run(
    stores: Stores,
    local: dict[str, Any],
    config_layers: ConfigLayers,
    served: ServedPipeline,
    *,
    bank: Bank | None,
) -> DraftPipeline:
    """*config_layers* over *local* as a mint would lay them, graded as *bank* is (``None``: no
    bank yet, so labelled), opening no session."""
    templated = with_node_templates(local)
    declaration = served.over(templated)
    declared = parse_pipeline_response(declaration)
    laid = laid_config(stores, config_layers, connector=served.connector, schema=declared)
    fence = free_fence(stores, served.connector)
    read = PipelineRead(
        declaration=declaration,
        dataset_overlay=pipeline_node_overlay(templated),
        free_tier_overlay=free_tier_overlay(laid.config, declared, fence),
        knob_layers=laid.knob_layers,
        bench_layers=laid.bench_layers,
    )
    return DraftPipeline(
        laid.config,
        bank is not None and bank.verifier_graded,
        recorded=read,
        reads_menu=False,
        cycle=CycleConfig.laid(laid.config, ()),
        config_layers=config_layers,
        local=local,
        connector=served.connector,
        free=fence is not None and fence.task,
        bank=bank,
    )


def draft_pipeline(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftPipeline:
    source = draft_source(stores, draft)
    bank = draft_bank(stores, draft, source.dataset)
    return merge_outside_run(stores, source.local, source.layers, served, bank=bank)


def _recorded_read(resolved: ResolvedRun, hop: CycleHop) -> PipelineRead | FileUnreadableError:
    if resolved.read is None:
        return FileUnreadableError(
            FileKind.LEDGER,
            path=f"campaigns/{hop.campaign_id}/cycles/{hop.cycle_id}",
            reason="it holds no resolved run, which its mint appends before the campaign exists",
        )
    return resolved.read


def campaign_admits(cfg: CampaignConfig, schema: PipelineSchema) -> frozenset[Presumption]:
    """What a campaign's chain and scorer let a block presume: its pools draw and its treatment hashes this one set."""
    per_sample = split_scoring_block(cfg.scoring, judge_instrument=None).per_sample
    return admits(schema, matcher_of(per_sample))


def mint_facts(
    cfg: CampaignConfig, demo: Sequence[Sample], schema: PipelineSchema, shelf: PackShelf
) -> MintFacts:
    return MintFacts(demo, campaign_admits(cfg, schema), shelf)


def permitted_narrowing(stores: Stores, at: CampaignCycle) -> dict[str, NodeSearchNarrowing]:
    """What each node permits *at* a cycle: its recorded schema's value spaces narrowed by its line,
    never the root's nor the campaign's own layer alone, which holds none of the dataset's optimizer
    blocks. A steer launched at *at* outside them is the babysit act (decisions.md § 0005)."""
    return {
        n.name: NodeSearchNarrowing(param_allowed_values=dict(n.param_allowed_values))
        for n in resolved(stores, at).schema.declared_nodes
        if n.param_allowed_values
    }


def steer_verdict(
    stores: Stores, narrowing: Mapping[str, NodeSearchNarrowing], overlay: dict[str, Any] | None
) -> SteerVerdict:
    """The babysit act (decisions.md § 0005): a steer outside what the node permits needs `campaign.babysit`."""
    if not steers_disallowed_model(narrowing, overlay):
        return "clean"
    return "babysat" if has_capability(stores.identity, CAMPAIGN_BABYSIT_CAP) else "refused"
