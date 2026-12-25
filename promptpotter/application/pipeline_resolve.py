import functools
import json
import re
from collections.abc import Mapping, Sequence
from contextlib import aclosing
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, NamedTuple, Self, assert_never, get_args

from pydantic import BaseModel, TypeAdapter, ValidationError

from promptpotter import connectors
from promptpotter.application.config_map import KNOBS
from promptpotter.application.datasets.authored import (
    ConfigLayers,
    DatasetDefinition,
    RunnableDefinition,
    dataset_experiment,
    effective_config,
    load_dataset_campaign_config,
    runnable_definition,
    selected_config,
    with_node_templates,
)
from promptpotter.application.datasets.draft_campaign import UPLOAD_DEFINITION_KEYS, upload_pipeline_json
from promptpotter.application.datasets.prompts import declared_origin_prompts
from promptpotter.application.datasets.startability import draft_bank
from promptpotter.application.free_tier import FreeFence, declared_call, free_fence, free_tier_layers, free_tier_overlay
from promptpotter.application.optimizer_manifest import ManifestSelection, select_optimizer
from promptpotter.application.scoring.formula.compiler import (
    campaign_bindings,
    compile_evaluator,
    fitness_rows,
    gold_may_break,
    grader_calls,
    proven_text,
    reads_closed_set,
    refuse_gold_outside_contract,
)
from promptpotter.application.scoring.formula.matchers import admits, reply_form
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import Campaign, CampaignCycle
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig, CycleConfig, LaidSpan, is_node_knob
from promptpotter.domain.cell_bindings import CellBinding, bound
from promptpotter.domain.checkin_draft import DatasetBasis, DraftBasis, DraftFile, UploadBasis
from promptpotter.domain.connector import PROBE_WORKLOAD
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import RESOLVED_RUN
from promptpotter.domain.evaluator import BoundValue, Evaluator, ReplyRead
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers, laid_by
from promptpotter.domain.opt_search_point import NodePrompt, OptSearchPoint, render_prompt
from promptpotter.domain.pipeline_overlay import (
    SteerVerdict,
    node_rule,
    output_contract,
    pin_default_routes,
    steers_disallowed_model,
)
from promptpotter.domain.pipeline_params import (
    NODES_PATH,
    PRICE_CAP_KEY,
    STEPS_KEY,
    NodeCall,
    OperatorCall,
    PipelineParams,
    laid_calls,
    node_config_path,
)
from promptpotter.domain.pipeline_parsing import (
    merge_node_blocks,
    parse_dataset_declaration,
    parse_pipeline_response,
    parse_resolved_schema,
    refuse_unowned_models,
    refuse_unplaced_variables,
    refuse_unreached_prompts,
)
from promptpotter.domain.pipeline_schema import (
    OUTPUT_SCHEMA_KEY,
    REPLY_FORM_FIELD,
    THINKING_KINDS,
    NodeOutputSchema,
    NodeSearchNarrowing,
    ParamLayer,
    PipelineSchema,
    ReplyForm,
    answers_in_json,
    running_only,
)
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import (
    DefaultsDrift,
    EvaluatorBoundRecord,
    MintLaid,
    MovedDefault,
    PipelineRead,
    RunWiringRecord,
)
from promptpotter.domain.scoring import MeasuredCell, PipelineData, ScoringFormulaError
from promptpotter.domain.search_point import TaskDecomposition, strip_rendered_prompt
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.llm.capabilities import resolve_menu, resolve_schema_menu
from promptpotter.infrastructure.llm.model_catalogue import stated_range_breaches
from promptpotter.infrastructure.llm.registry import default_routes
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.dataset_access import declared_pipelines, resolve_dataset
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.errors import FileKind, FileUnreadableError, InputAuthor, OperatorInputError, validation_reason
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP, has_capability

# The layers a target's params fold, in `ParamLayer`'s order.
PARAM_LAYERS: tuple[ParamLayer, ...] = get_args(ParamLayer)[1:-1]


class LaidParams(NamedTuple):
    """What `ParamLayers.fold` lays: the params a subject runs with, and the fold that names each leaf's layer."""

    params: PipelineParams
    fold: Folded[ParamLayer]


@dataclass(frozen=True)
class ParamLayers:
    """What a subject's nodes run with, as ONE fold over `PARAM_LAYERS` in their declared order.
    A subject picks its layers by the data it lays: an empty layer lays nothing. Only the running
    set is laid, the chain's steps ride the wire; the floors are read off the params laid before them."""

    schema: PipelineSchema
    # The data root whose model cards answer a running model the schema's menu lacks (`_floors`).
    home: Path
    # Each layer's node document; `model_floor` and `output_contract` read the params laid before them.
    laid: Mapping[ParamLayer, Mapping[str, Any]] = field(default_factory=dict)

    def fold(self) -> LaidParams:
        layers = [Layer(source, functools.partial(self._running, source)) for source in PARAM_LAYERS]
        folded = fold_layers(node_rule(self.schema), layers)
        return LaidParams(self._params(folded.document), folded)

    def _params(self, nodes: Mapping[str, Mapping[str, Any]]) -> PipelineParams:
        return PipelineParams.model_validate({STEPS_KEY: list(self.schema.active_steps), **nodes})

    def _running(self, source: ParamLayer, laid: Mapping[str, Any]) -> dict[str, Any]:
        running = self.schema.running
        layer = self._layer(source, self._params(laid))
        return {node: cfg for node, cfg in layer.items() if node in running}

    def _layer(self, source: ParamLayer, params: PipelineParams) -> Mapping[str, Any]:
        if source == "model_floor":
            return laid_calls(self._floors(params))
        if source == "output_contract":
            return output_contract(params.laid_nodes, self.schema)
        return self.laid.get(source, {})

    def _floors(self, params: PipelineParams) -> dict[str, NodeCall]:
        if not params.nodes:
            return {}
        answering = schema_as_run(self.home, self.schema, params)
        floors: dict[str, NodeCall] = {}
        for name in self.schema.running:
            node = answering.get_node(name)
            cfg = params.nodes.get(name)
            if node is None or cfg is None or "reasoning_effort" in cfg.model_fields_set:
                continue
            if "reasoning_effort" not in node.param_keys | node.param_keys_held:
                continue
            if not answering.sends(name, "reasoning_effort", node.provider):
                continue
            floor = answering.effort_floor(node)
            if floor is not None:
                floors[name] = NodeCall(reasoning_effort=floor)
        return floors


def schema_as_run(home: Path, schema: PipelineSchema, pipeline_params: PipelineParams) -> PipelineSchema:
    running = {
        name: route
        for name in schema.running
        if (route := {k: v for k in ("provider", "model") if (v := getattr(pipeline_params.node(name), k))})
    }
    routed = schema.model_copy(
        update={
            "declared_nodes": [
                n.model_copy(update={"current_config": n.current_config.model_copy(update=running[n.name])})
                if n.name in running
                else n
                for n in schema.declared_nodes
            ]
        }
    )
    answered = schema.model_capabilities
    fresh = resolve_menu(
        home,
        sorted(
            (n.provider, model)
            for n in routed.running_nodes
            if (model := n.current_config.model) is not None and model not in answered.get(n.provider, {})
        ),
    )
    if not fresh:
        return routed
    return routed.model_copy(
        update={
            "model_capabilities": {
                provider: {**answered.get(provider, {}), **fresh.get(provider, {})} for provider in {*answered, *fresh}
            }
        }
    )


Route = tuple[str, str, tuple[str, ...] | None]


def task_routes(pipeline_params: PipelineParams, schema: PipelineSchema) -> list[Route]:
    """Each task node's model, and each model its axis offers: ``(model, provider, hosts)``."""
    routes: dict[Route, None] = {}
    for cfg in pipeline_params.nodes.values():
        model, provider, hosts = cfg.model, cfg.provider, cfg.route_order
        if model and provider:
            routes[model, provider, tuple(hosts) if hosts else None] = None
    for node in schema.running_nodes:
        if node.provider and "model" in node.param_keys:
            for model in schema.model_options(node):
                routes[model, node.provider, None] = None
    return list(routes)


@dataclass(frozen=True)
class ServedPipeline:
    """What a connector serves of its pipeline; each reader lays its own local definition on it."""

    connector: Connector
    # The connector endpoint it was read at (`DatasetDefinition.endpoint`).
    endpoint: str | None
    # `None`: the connector serves none, so the local definition is the whole of it.
    doc: Mapping[str, Any] | None
    # What the connector declares 0/1 of the experiment it was read for.
    two_valued_observations: frozenset[str]

    def declared(self, local: Mapping[str, Any]) -> tuple[dict[str, Any], PipelineSchema]:
        """*local* laid over what is served, and its parse: the served layer parsed alone first, so a
        refusal of the fold is the operator's layer's (`None` served: the whole declaration is theirs)."""
        if self.doc is not None:
            parse_pipeline_response(dict(self.doc))
        declaration = self.over(local)
        return declaration, parse_dataset_declaration(declaration)

    def over(self, local: Mapping[str, Any]) -> dict[str, Any]:
        if self.doc is None:
            return dict(local)
        out = dict(self.doc)
        if pipelines := declared_pipelines(local):
            out["pipelines"] = pipelines
        # The operator's model MENU bounds the L1 enum; dropped, the service's catalogue is searched.
        if local.get("available_models"):
            out["available_models"] = local["available_models"]
        # A served node the definition's walks leave on none is no node the graph fires: it leaves.
        walked = {n for steps in declared_pipelines(out).values() for n in steps}
        displaced = {n for steps in declared_pipelines(self.doc).values() for n in steps} - walked
        nodes = merge_node_blocks(out.get("nodes") or {}, local.get("nodes") or {})
        out["nodes"] = {n: block for n, block in nodes.items() if n not in displaced}
        return out


async def served_pipeline(
    stores: Stores, connector: Connector, *, endpoint: str | None, experiment: BaseModel | None
) -> ServedPipeline:
    """Read live at every moment that needs it; raises ``BackendUnreachableError``, never a stand-in."""
    served: Mapping[str, Any] | None = None
    if connector.serves_pipeline:
        probe = BackendClient(
            connector, endpoint=endpoint, workload=PROBE_WORKLOAD, jobs_dir=stores.jobs_dir, home=stores.root.home
        )
        async with aclosing(probe) as client:
            served = await client.fetch_pipeline()
    elif connector.pipeline_declaration is not None:
        served = connector.pipeline_declaration(stores, experiment)
    return ServedPipeline(connector, endpoint, served, connector.two_valued_observations(experiment))


@dataclass(frozen=True)
class DraftSource:
    """The first seam's answer for one request: the dataset a basis names, resolved once (``None`` for an upload), the
    backend its Start runs, the edit laid over its basis, and an upload's picked chain (`UploadBasis.chain`)."""

    dataset: RunnableDefinition | None
    connector: Connector
    endpoint: str | None
    edit: Mapping[str, Any]
    # The install its edit selects an optimizer under.
    root: Root
    chain: tuple[str, ...] | None = None

    @property
    def layers(self) -> ConfigLayers:
        """The edit over its basis: an upload's `defaults.yaml` campaign, its definition's half
        (`UPLOAD_DEFINITION_KEYS`) left to `local`; a reused dataset's own block."""
        if self.dataset is None:
            edit = {k: v for k, v in self.edit.items() if k not in UPLOAD_DEFINITION_KEYS}
            return ConfigLayers.over_defaults(self.root, edit)
        return ConfigLayers(self.dataset.campaign_layers, self.edit)

    @property
    def local(self) -> dict[str, Any]:
        """What run init lays over the served pipeline once Start lands: an upload's definition,
        the edit's definition half laid in, which its Start writes; a reused dataset's own file."""
        if self.dataset is None:
            half = ConfigLayers.over_defaults(self.root, self.edit).config(self.root)
            return upload_pipeline_json(self.connector, self.chain, half.pipeline_overlay)
        return self.dataset.pipeline


def basis_source(stores: Stores, basis: DraftBasis, edit: Mapping[str, Any]) -> DraftSource:
    """An upload runs its pick on its connector's one endpoint; a dataset the pair its definition names."""
    match basis:
        case UploadBasis(connector=name, chain=chain):
            return DraftSource(None, connectors.uploading(name), None, edit, stores.root, chain)
        case DatasetBasis(dataset=name):
            dataset = runnable_definition(resolve_dataset(stores.dataset_roots, name))
            return DraftSource(dataset, dataset.owner, dataset.endpoint, edit, stores.root)
        case _:
            assert_never(basis)


def draft_source(stores: Stores, draft: DraftFile) -> DraftSource:
    return basis_source(stores, draft.basis, draft.config)


async def source_served(stores: Stores, source: DraftSource) -> ServedPipeline:
    return await served_pipeline(
        stores, source.connector, endpoint=source.endpoint, experiment=experiment_outside_run(stores, source.dataset)
    )


def experiment_outside_run(stores: Stores, dataset: RunnableDefinition | None) -> BaseModel | None:
    read = None if dataset is None else dataset_experiment(stores, dataset, dataset.owner)
    return None if read is None else read.experiment


def resolved_output_schemas(schema: PipelineSchema, params: PipelineParams) -> dict[str, NodeOutputSchema | None]:
    """Off *params* as folded (`ParamLayers`); ``None`` is a point that answers as text."""
    out: dict[str, NodeOutputSchema | None] = {}
    for node, declared in schema.node_output_schemas().items():
        js = params.node(node).laid_keys().get(OUTPUT_SCHEMA_KEY)
        if not answers_in_json(params.node(node), declared):
            out[node] = None
        else:
            out[node] = (
                parse_resolved_schema({"json_schema": js}, author=InputAuthor.OPERATOR)
                if isinstance(js, dict) and js
                else declared
            )
    return out


def configured(home: Path, point: OptSearchPoint, schema: PipelineSchema) -> OptSearchPoint:
    """The one resolution of a point's params: what it lays, less a rendered prompt, as the fold's
    `evolved` layer (`ParamLayers`), each node keyed as the host it gets."""
    stripped = strip_rendered_prompt(point.pipeline_params).laid_nodes
    laid = ParamLayers(schema, home, {"evolved": stripped}).fold()
    return point.model_copy(update={"pipeline_params": pin_default_routes(laid.params, schema)})


def laid_reply_form(schema: PipelineSchema, form: ReplyForm | None) -> PipelineSchema:
    """*schema* with *form* laid on the node scoring reads, the last that runs, where it bears a
    prompt declaring `REPLY_FORM_FIELD`: that node renders the form, and takes it from no one."""
    scored = schema.scored_node
    if form is None or scored is None or REPLY_FORM_FIELD not in scored.prompt_fields:
        return schema
    laid = [n.model_copy(update={"reply_form": form}) if n.name == scored.name else n for n in schema.declared_nodes]
    return schema.model_copy(update={"declared_nodes": laid})


def laid_config(
    stores: Stores, layers: ConfigLayers, *, connector: Connector, schema: PipelineSchema | None
) -> tuple[CampaignConfig, MintLaid]:
    """THE read of a run's config, the draft's and the mint's: the dataset's block, the door's edit, an L4 seat's arm,
    then a free account's tier, bound to each node of *schema* (``None`` binds none), and what its mint lays of the read."""
    folded = layers.folded()
    config, selected = selected_config(folded.document, stores.root)
    if (arm := layers.outer_arm) is not None:
        # The fold beneath it selected, so what the arm breaks is its author's.
        folded = fold_layers(CAMPAIGN_RULE, [Layer("outer_arm", arm.edit)], under=folded)
        config, selected = selected_config(folded.document, stores.root, author=arm.author)
    # Asked of the declared nodes, before the tier's layer, which lays a model and its bounds on them.
    calls = None if schema is None else [declared_call(config, n) for n in schema.declared_nodes if n.is_llm]
    fence = free_fence(stores, connector, calls)
    if fence is not None and (tier := free_tier_layers(schema, fence)):
        folded = fold_layers(CAMPAIGN_RULE, tier, under=folded)
        # The tier's layer is last and the operator's; any arm beneath it was judged above as its author's.
        config, selected = selected_config(folded.document, stores.root)
    # A key the call target lays is set by the layer that set `call_target`; a node's own wins.
    stamps = {
        node_config_path(node, key): folded.stamps[("optimization", "call_target", key)]
        for node, keys in selected.called.items()
        for key in keys
    } | {path: layer for path, layer in folded.stamps.items() if is_node_knob(path)}
    for path in KNOBS:
        if path != NODES_PATH:
            stamps[path] = laid_by(CAMPAIGN_RULE, folded.stamps, path) or "default"
    laid = MintLaid(
        free_tier_overlay={} if schema is None else free_tier_overlay(config, schema, fence),
        stamps={".".join(path): layer for path, layer in stamps.items()},
        # Its mint's own to lay (`session.py::Launch.framed`).
        framing=TaskDecomposition(),
    )
    return config, laid


def source_config(stores: Stores, source: DraftSource) -> CampaignConfig:
    """The draft's config, bound to no node: what its Start sends reads no pipeline."""
    return laid_config(stores, source.layers, connector=source.connector, schema=None)[0]


def defaults_drift(
    before: RunWiringRecord | None, treatment: Treatment, manifest: dict[str, Any]
) -> DefaultsDrift | None:
    """The one answer to what moved since the launch before (*before*, the chain's last wiring), value by
    value: its manifest leaves, and each other part of its *treatment*. `Treatment.manifest`, a
    hash of those leaves, is compared nowhere, so a recipe moved with no value says nothing. It warns."""
    if before is None:
        return None
    parts = [
        p for p in Treatment.model_fields if p != "manifest" and getattr(before.treatment, p) != getattr(treatment, p)
    ]
    filed = before.manifest_laid
    paths = sorted(p for p in {*filed, *manifest} if filed.get(p) != manifest.get(p))
    moved = [MovedDefault(path=p, filed=filed.get(p), now=manifest.get(p)) for p in paths]
    return DefaultsDrift(manifest=moved, parts=parts) if moved or parts else None


def cycle_config(stores: Stores, at: CampaignCycle) -> CycleConfig:
    """The declaration's effective config under every start of *at*'s line, each ``rows=origin`` value its line
    bound held beside it."""
    return CycleConfig.laid(_declared(stores, at.campaign), stores.campaigns.read_laid_spans(at.hop))


# Each kind of reply a target may give that holds no number, by what a refusal calls it.
_PROBE_REPLIES = {"a reply of words": "It is unclear.", "a bold reply": "**unclear**", "an empty reply": ""}
# A gold of each shape a bank's may take: words, a number, an object, none.
_MADE_GOLDS = ["unclear", "1", '{"label": ["unclear"]}', ""]


def _raised(evaluator: Evaluator, cell: MeasuredCell) -> ScoringFormulaError | None:
    try:
        evaluator.reads_cell(cell, {})
    except ScoringFormulaError as exc:
        return exc
    return None


@dataclass(frozen=True, kw_only=True)
class Resolution:
    """A run's ONE resolution: bound once for a launch (`wiring.py::bind_resolution`), read off a cycle's records
    (`resolved`) or before any mint (`merge_outside_run`). It grades by its config and its bank's recorded answer to
    whether it carries no label (`bank.py::Bank.verifier_graded`) and which closed set its labels are, and runs the params and optimizer the ONE fold
    (`ParamLayers`) lays over *recorded*. A ledger that lost its read still grades: only its pipeline refuses."""

    verifier_graded: bool
    # `Bank.closed_labels` of the bank it grades; ``None`` where it is open, or no bank is drawn yet.
    closed_labels: tuple[str, ...] | None
    # `Connector.two_valued_observations` of the experiment it grades.
    two_valued_observations: frozenset[str]
    recorded: PipelineRead | FileUnreadableError
    cycle: CycleConfig
    # The backend that serves it.
    connector: Connector
    # The install it selects its optimizer under.
    root: Root
    # The account's reply store, read unmetered: what its grade reads of a part that sends.
    replies: ReplyRead
    # A launch reads today's menu; a read off records reads none.
    reads_menu: bool = False
    # What a point of the line laid over its start, where one is read.
    evolved: Mapping[str, Any] = field(default_factory=dict)
    # The bank it grades, where held: a launch's, or a draft's once its Start would draw one.
    bank: Bank | None = None
    # A launch's dataset that ships starting prompts: the `origin_prompt` layer renders them.
    prompted_by: DatasetDefinition | None = None
    # The part the line's last launch filed its optimizer to elect on; ``None`` asks the installed one (a launch, a draft).
    elects_on: str | None = None

    @functools.cached_property
    def evaluator(self) -> Evaluator:
        """The run's map (B16), each value its line bound read in."""
        return self._compiled({text: held.value for text, held in self.cycle.bound.items()})

    def _compiled(self, bound_values: Mapping[str, float]) -> Evaluator:
        """THE compile of the run's map, over its campaign's table."""
        try:
            config = self.cycle.config
            return compile_evaluator(
                config.evaluator,
                config.graded_parts,
                self.bindings,
                verifier_graded=self.verifier_graded,
                labels=self.closed_labels,
                bound_values=bound_values,
                nodes=self.chain.running_nodes,
                replies=self.replies,
                elects_on=self.elects_on or self.optimizer.elects_on(config.graded_parts),
            )
        except ScoringFormulaError as exc:
            raise OperatorInputError(str(exc), code="pipeline_config_invalid", details=exc.details) from exc

    def grading_id(self, origin: str) -> str:
        """The id two roots share where one map grades both: the map as declared, each value its origin's rows bind
        left out, so a root that ran and one not yet minted answer alike. Where the fitness itself reads such a value,
        each origin is graded on its own quantity, so *origin* is part of it."""
        declared = replace(self, cycle=CycleConfig.laid(self.cycle.config, ())).evaluator
        anchored = any(declared.part("fitness") in readers for readers in declared.pending.values())
        return f"{declared.id}@{origin}" if anchored else declared.id

    @functools.cached_property
    def bindings(self) -> dict[str, CellBinding]:
        """Every name this campaign's cells bind: its connector's, its observations on the chain as run.
        A name declared twice is refused here, naming both."""
        try:
            return campaign_bindings(self.connector, self.chain.observation_keys, self.two_valued_observations)
        except ValueError as exc:
            raise OperatorInputError(str(exc), code="pipeline_config_invalid") from exc

    def proven_evaluator(self) -> Evaluator:
        """`evaluator`, each name its parts read held by a row of this campaign's table (`bindings`): asked
        where the resolution meets its connector (a launch's bind, `session.py::Launch.on`; a draft's evaluator
        patch), before an answer is filed under its grading, so `open_cell` compiles a grading proven once."""
        rows = self.bindings.values()
        read = frozenset().union(*(part.reads for part in self.evaluator.facts.parts.values()))
        # A name no row holds would compile, then leave its part off every cell.
        if unowned := sorted(name for name in read if bound(rows, name) is None):
            said = f"the evaluator names {unowned}, which no cell of this campaign carries"
            raise OperatorInputError(said, code="pipeline_config_invalid", details={"unowned_terms": unowned})
        refuse_gold_outside_contract(self.cycle.config, self.bank)
        self._refuse_reply_raises()
        self._refuse_knob_texts()
        return self.evaluator

    def _refuse_reply_raises(self) -> None:
        """A target may answer anything, and a role's part that raises on a reply ends the run at that cell: each part
        is read here on *_PROBE_REPLIES* beside each gold its bank holds, or one where none may break it
        (`gold_may_break`), refused where it raises beside any, or where no bank is held beside *_MADE_GOLDS*, refused
        where it raises beside them all. A gold it raises beside whatever the reply, the gold itself and a number too,
        is that row's fault, never the reply's. An origin's value not yet measured is unknown: read twice, the values
        apart and in the other order, a raise one reading spares is theirs."""
        held: dict[str, list[int]] = {}
        rows = () if self.bank is None else self.bank.samples
        for row in rows if gold_may_break(self.cycle.config) else rows[:1]:
            held.setdefault(row.ground_truth or "", []).append(row.id)
        golds = {gold: f" beside row {ids[0]}'s gold" for gold, ids in held.items()}
        golds = golds or dict.fromkeys(_MADE_GOLDS, "")
        known = {text: held.value for text, held in self.cycle.bound.items()}
        unknown = sorted({held.reads for held in self.evaluator.pending.values()})
        stands = (
            {text: 0.37 / n for n, text in enumerate(unknown, 1)},
            {text: 1000.37 * n for n, text in enumerate(unknown, 1)},
        )
        evaluators = [self._compiled(known | stand) for stand in stands] if unknown else [self.evaluator]
        sent = PipelineData.from_wire({"step_tokens": {"_": {"input": 100, "output": 100}}})

        def raises(gold: str, reply: str) -> ScoringFormulaError | None:
            cell = MeasuredCell(sample_key="_", query="_", ground_truth=gold, predicted=reply, pipeline=sent)
            exc = _raised(evaluators[0], cell)
            return exc if exc is not None and _raised(evaluators[-1], cell) is not None else None

        for kind, reply in _PROBE_REPLIES.items():
            raised = {gold: exc for gold in golds if (exc := raises(gold, reply)) is not None}
            if held and (broken := [g for g in raised if raises(g, g) is not None and raises(g, "1") is not None]):
                gold, at = broken[0], sorted(i for g in broken for i in held[g])
                raise OperatorInputError(
                    f"{raised[gold]} That is row {held[gold][0]}'s answer {truncate(gold, 80)!r}, whatever the reply, and it would "
                    f"end the run: {len(at)} of this bank's answers break it (row ids {at[:5]}), so correct those rows, "
                    "or read them by a formula they fit",
                    code="gold_outside_contract",
                    details={"rows": at[:5], "count": len(at)},
                ) from raised[gold]
            if raised and (held or len(raised) == len(golds)):
                gold, first = next(iter(raised.items()))
                raise OperatorInputError(
                    f"{first} That is {kind}{golds[gold]}, which a target may give, and it would end the run: grade a "
                    "number by `gsm8k_match(predicted, ground_truth)`, which reads one out of a reply and scores a "
                    "reply with none 0",
                    code="pipeline_config_invalid",
                    details=first.details,
                ) from first

    def _refuse_knob_texts(self) -> None:
        """E8: each text the selected optimizer's knobs hold (`ManifestSelection.knob_texts`), proven over this
        campaign's map and table, each refusal naming the knob, its text and the line to state."""
        selected, graded = self.optimizer, self.evaluator.graded_parts
        # A shipped text names a role's default part: where `graded_parts` gives the role another, the line names it.
        moved = {
            word: held for word, held in (("fitness", graded.fitness), ("objective", graded.composite)) if word != held
        }
        for held in selected.knob_texts:
            if held.shipped and (said := {word for word in moved if re.search(rf"\b{word}\b", held.text)}):
                knobs = selected.knobs(held.node).model_dump(mode="json")[held.knob]
                stated = re.sub(r"\b(fitness|objective)\b", lambda m: moved.get(m[1], m[1]), json.dumps(knobs))
                raise OperatorInputError(
                    f"the shipped {held.subject} names {sorted(said)}, which `graded_parts` gives to "
                    f"{sorted(moved[w] for w in said)}: state optimization.nodes.{held.node}.config.{held.knob}: {stated}",
                    code="pipeline_config_invalid",
                )
            try:
                compiled = proven_text(held.text, held.marker, self.evaluator, self.bindings, subject=held.subject)
            except ScoringFormulaError as exc:
                raise OperatorInputError(str(exc), code="pipeline_config_invalid", details=exc.details) from exc
            if "parent" in compiled.aggregates and not selected.reads_parent:
                raise OperatorInputError(
                    f"the {held.subject} reads `parent`, whose cells no proposer of optimizer {selected.name!r} buys "
                    f"in every round under `arm_gate: {selected.plan.gate}`",
                    code="pipeline_config_invalid",
                )
            if "initial" in compiled.aggregates and (selected.plan.gate == "author" or not selected.initial_sources):
                raise OperatorInputError(
                    f"the {held.subject} reads `initial`, which no `initial_population` of optimizer "
                    f"{selected.name!r} makes under `arm_gate: {selected.plan.gate}`",
                    code="pipeline_config_invalid",
                )

    def over_origin(self, cells: Sequence[MeasuredCell]) -> Resolution:
        """THE bind of ``rows=origin``: itself with each pending aggregate at its value over *cells*, the root's filed
        origin rows, one reading another's part after it. Refused by name, before anything files it, where a role's
        part reads one the rows give no value, or where a value breaks that part on those rows."""
        if not self.evaluator.pending:
            return self
        res = self
        while found := res.evaluator.bind(cells):
            values = {text: BoundValue(value=v, n=n) for text, (v, n) in found.items()}
            res = replace(res, cycle=res.cycle.binding(values))
        roles = frozenset(res.evaluator.graded_parts.model_dump().values())
        if unread := sorted(text for text, held in res.evaluator.pending.items() if held.parts & roles):
            said = f"the evaluator reads {unread}, which no unerrored cell of the origin gives a value"
            raise OperatorInputError(said, code="pipeline_config_invalid", details={"pending": unread})
        try:
            res.evaluator.sheet(cells)
        except ScoringFormulaError as exc:
            said = f"its `rows=origin` values break the evaluator on the origin's own cells: {exc}"
            raise OperatorInputError(said, code="pipeline_config_invalid", details=exc.details) from exc
        return res

    def refuse_unrunnable(self, *, dataset: str, ships_prompts: bool) -> None:
        """What run init refuses before its first row read (`wiring.py::bind_resolution`), asked as well
        where no bank is held: so a channel the connector cannot run stops init, not every cell of the origin,
        and a Start's origin stops before its mint opens a campaign."""
        narrowed = self.cycle.config.optimizer_narrowing
        if unknown := sorted(narrowed.keys() - {n.name for n in self.declared.declared_nodes}):
            raise OperatorInputError(
                f"dataset {dataset!r}: optimizer_narrowing names {unknown}, which its pipeline does not declare",
                code="pipeline_config_invalid",
            )
        refuse_unreached_prompts(self.schema, ships_prompts=ships_prompts, dataset=dataset)
        self.refuse_untaken_start()
        self._refuse_unsent_keys(dataset)
        refuse_unowned_models(self.params, self.schema, dataset=dataset)
        # Each llm node's laid call against its model's stated ranges: the operator's, who laid the
        # layers or moved the row since an evolved value was judged at the arms gate.
        breached: list[str] = []
        for node in (n for n in self.schema.running_nodes if n.is_llm):
            call = self.params.node(node.name)
            sent, model = call.laid_keys(), str(call.model)
            breached += [
                f"node {node.name!r}: {key} {sent[key]} lies outside {s.low}..{s.high}, which model {model!r} states"
                for key, s in stated_range_breaches(self.root.home, model, sent).items()
            ]
        if breached:
            raise OperatorInputError(f"dataset {dataset!r}: " + "; ".join(breached), code="pipeline_config_invalid")
        self.connector.prompt_delivery(self.params)

    def _refuse_unsent_keys(self, dataset: str) -> None:
        """A key laid on a node, or open as its axis, that its connector sends to no provider it runs on: every cell
        would be filed under a value no request carried."""
        said: list[str] = []
        for node in (n for n in self.schema.running_nodes if n.kind in THINKING_KINDS):
            call = self.params.node(node.name)
            provider = call.provider or node.provider
            asked = call.laid_keys().keys() | node.param_keys
            for key in sorted(k for k in asked if not self.schema.sends(node.name, k, provider)):
                to = f" to {provider}" if provider else ""
                said.append(f"node {node.name!r}: {self.connector.name} sends no `{key}`{to}")
                if key == "route_order" and self.schema.sends(node.name, PRICE_CAP_KEY, provider):
                    said[-1] += f", where `{PRICE_CAP_KEY}` ({{prompt, completion}}, $/M tokens) keeps out dearer hosts"
        if said:
            raise OperatorInputError(
                f"dataset {dataset!r}: {'; '.join(said)}. Take each key off the node's config, and off its search axes",
                code="pipeline_config_invalid",
            )

    def refuse_untaken_start(self) -> None:
        """C0's prompts as its start states them (`CycleConfig.origin`) on each node the origin reads them on
        (`origin.py::resolve_origin_opt_search_point`), each field taken there (`PipelineNode.taking`), as a
        dataset's are in `rendered_origin`."""
        if (span := self.cycle.origin) is None:
            return
        prompts = span.origin_prompts
        for node in self.schema.prompt_nodes():
            if node.name in prompts:
                node.taking(prompts[node.name].fields, by="the start's origin", author=InputAuthor.OPERATOR)

    def overlaid(self, *layers: Layer[str]) -> Self:
        return self.configured_as(self.cycle.config.overlaid(*layers))

    def configured_as(self, config: CampaignConfig) -> Self:
        return replace(self, cycle=CycleConfig(**{**dict(self.cycle), "config": config}))

    @property
    def read(self) -> PipelineRead:
        if isinstance(self.recorded, FileUnreadableError):
            raise self.recorded
        return self.recorded

    @functools.cached_property
    def declared(self) -> PipelineSchema:
        """The read's pipeline, its evaluator's reply form laid (`laid_reply_form`) with the closed
        labels of the bank it grades."""
        form = reply_form(fitness_rows(self.cycle.config), self.labels)
        return laid_reply_form(self.read.declared_schema(), form)

    def asks_as(self, ran: Resolution) -> bool:
        """Whether its scored node asks the reply form *ran*'s was sent under: one that does not replays no round of it."""
        return self.declared == ran.declared

    @functools.cached_property
    def schema(self) -> PipelineSchema:
        """The running chain, narrowed and excluded as the config declares, keyed with the route pins."""
        config = self.cycle.config
        narrowed = running_only(self.declared, exclude=config.exclude_nodes).narrow(config.optimizer_narrowing)
        sent = {n.name: self.connector.sent_keys(n.name) for n in narrowed.declared_nodes}
        held = narrowed.model_copy(update={"default_routes": default_routes(self.root.home), "sent_keys": sent})
        # LAST, over the narrowed schema, so `resolve_schema_menu` reads the nodes as the run holds them.
        return (
            held.model_copy(update={"model_capabilities": resolve_schema_menu(self.root.home, held)})
            if self.reads_menu
            else held
        )

    @functools.cached_property
    def labels(self) -> tuple[str, ...] | None:
        """The bank's closed label set, where its `fitness` reads one."""
        return self.closed_labels if reads_closed_set(self.cycle.config) else None

    @functools.cached_property
    def _laid(self) -> LaidParams:
        laid: dict[ParamLayer, Mapping[str, Any]] = {
            "dataset": laid_calls(self.read.dataset_overlay),
            "campaign": laid_calls(self.cycle.config.pipeline_overlay),
            "free_tier": laid_calls(self.read.laid.free_tier_overlay),
            "start": self.cycle.start_overlay,
            "evolved": self.evolved,
            "origin_prompt": self.rendered_origin(),
        }
        return ParamLayers(self.schema, self.root.home, laid).fold()

    def rendered_origin(self) -> dict[str, dict[str, str]]:
        """Its dataset's starting prompts, rendered on its own nodes: a field a node takes from no one and a
        variable it places nowhere refuse here."""
        if self.prompted_by is None:
            return {}
        nodes = self.schema.prompt_nodes()
        authored = declared_origin_prompts(self.prompted_by, nodes)
        out: dict[str, dict[str, str]] = {}
        for node in nodes:
            if node.name in authored:
                rendered = render_prompt(authored[node.name].fields, node.prompt_fields)
                refuse_unplaced_variables(node, rendered, dataset=self.prompted_by.name)
                out[node.name] = {"prompt": rendered}
        return out

    @property
    def params(self) -> PipelineParams:
        return self._laid.params

    @property
    def param_fold(self) -> Folded[ParamLayer]:
        return self._laid.fold

    @property
    def model_floors(self) -> dict[str, NodeCall]:
        """Per node, each key the `model_floor` layer laid and runs: all it read of a card."""
        fold = self.param_fold
        return {
            node: NodeCall.model_validate(laid)
            for node, stamps in fold.stamped().items()
            if (laid := {k: fold.document[node][k] for k, s in stamps.items() if s == "model_floor"})
        }

    @functools.cached_property
    def chain(self) -> PipelineSchema:
        """The chain as run (`schema_as_run`): each node on its laid provider and model. A
        launch's starting prompts lay no route, so its chain is this one."""
        return schema_as_run(self.root.home, self.schema, self.params)

    @functools.cached_property
    def optimizer(self) -> ManifestSelection:
        return select_optimizer(self.cycle.config.optimization, self.root)

    def fence(self, stores: Stores) -> FreeFence | None:
        """The free tier's fence as the account stands now, asked of the nodes as laid."""
        return free_fence(stores, self.connector, self.params.nodes.values())

    @functools.cached_property
    def routes(self) -> tuple[Route, ...]:
        """THE roster of every route the run may send on: its task nodes', then its optimizer's llm nodes', then its
        graders' (J18)."""
        routes = dict.fromkeys(task_routes(self.params, self.chain))
        clamp = self.cycle.config.optimization.determinism
        clamped = (clamp and clamp.route_order) or {}
        for cfg in map(self.optimizer.node_config, self.optimizer.llm_nodes):
            provider, model = cfg.answered_by()
            hosts = clamped.get(model) or cfg.route_order
            routes[model, provider, tuple(hosts) if hosts else None] = None
        for call in grader_calls(self.cycle.config.evaluator):
            routes[call.model, call.provider, None] = None
        return tuple(routes)

    @functools.cached_property
    def stamps(self) -> dict[tuple[str, ...], ParamLayer]:
        return self.cycle.stamps(self.read.laid.stamps)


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


def resolved(stores: Stores, at: CampaignCycle) -> Resolution:
    """*at*'s resolution off its records alone: its line, the bank its mint drew and its read."""
    hop = at.hop
    cycle = cycle_config(stores, at)
    drawn = drawn_partition(stores.campaigns, hop)
    wiring = stores.campaigns.last(hop, RunWiringRecord)
    return Resolution(
        verifier_graded=drawn.verifier_graded,
        closed_labels=drawn.closed_labels,
        two_valued_observations=drawn.two_valued_observations,
        recorded=_recorded_read(stores, hop),
        cycle=cycle,
        connector=connectors.CONNECTORS.get(at.campaign.connector),
        root=stores.root,
        replies=stores.evaluator_reuse.held,
        elects_on=None if wiring is None else wiring.elects_on,
    )


def _recorded_read(stores: Stores, hop: CycleHop) -> PipelineRead | FileUnreadableError:
    if (record := stores.campaigns.read(hop, RESOLVED_RUN)) is not None:
        return record.read
    return FileUnreadableError(
        FileKind.LEDGER,
        path=f"campaigns/{hop.campaign_id}/cycles/{hop.cycle_id}",
        reason="it holds no resolved run, which its mint appends before the campaign exists",
    )


def refuse_origin_as_resolved(stores: Stores, dataset: RunnableDefinition, name: str) -> bool:
    """What a Start refuses of *dataset*'s origin on the graph it last resolved on, its newest campaign's root's
    read: the scored node, a served node's displacement and each node's own fields are the run's
    (`Resolution.rendered_origin`). ``False`` where no campaign of this account resolved *name*."""
    if not (campaigns := stores.campaigns.list_campaigns(name, lifecycle="all")):
        return False
    Resolution(
        verifier_graded=False,
        closed_labels=None,
        two_valued_observations=frozenset(),
        recorded=_recorded_read(stores, max(campaigns, key=lambda campaign: campaign.created_at).root_hop),
        cycle=CycleConfig.laid(load_dataset_campaign_config(dataset), ()),
        connector=dataset.owner,
        root=stores.root,
        replies=stores.evaluator_reuse.held,
        prompted_by=dataset,
    ).rendered_origin()
    return True


def declared_config(stores: Stores, campaign: Campaign) -> CycleConfig:
    """The declaration alone, which no start moved, each ``rows=origin`` value its root bound held beside it."""
    root_bound = stores.campaigns.last(campaign.root_hop, EvaluatorBoundRecord)
    return CycleConfig.laid(_declared(stores, campaign), [LaidSpan(start=None, bound=root_bound)])


def _declared(stores: Stores, campaign: Campaign) -> CampaignConfig:
    try:
        return effective_config(campaign.declaration.spec, stores.root)
    except ValidationError as exc:
        raise FileUnreadableError(
            FileKind.MANIFEST,
            path=str(CampaignLayout(stores.campaigns.campaign_root_dir(campaign.campaign_id)).manifest),
            reason=validation_reason(exc, shown=1),
        ) from exc


def pipeline_read(
    declaration: dict[str, Any], local: Mapping[str, Any], *, endpoint: str | None = None
) -> PipelineRead:
    """*declaration* as read over *local*, the definition's pipeline, no mint's layers on it yet: each node's
    ``config`` it sets is the read's dataset overlay, a mistyped one refused under its path, never a 500."""
    overlay: dict[str, NodeCall] = {}
    for node, block in (local.get("nodes") or {}).items():
        try:
            if block and block.get("config"):
                overlay[node] = TypeAdapter(OperatorCall).validate_python(block["config"])
        except ValidationError as exc:
            path = f"pipeline.nodes.{node}.config"
            reason = validation_reason(exc, shown=1)
            raise OperatorInputError(
                f"{path}: {reason}", code="pipeline_config_invalid", details={"path": path}
            ) from exc
    unlaid = MintLaid(framing=TaskDecomposition())
    return PipelineRead(declaration=declaration, dataset_overlay=overlay, endpoint=endpoint, laid=unlaid)


def merge_outside_run(
    stores: Stores, local: dict[str, Any], config_layers: ConfigLayers, served: ServedPipeline, *, bank: Bank | None
) -> Resolution:
    """A resolution before a Start commits any of it (a draft's):
    *config_layers* over *local* as a mint would lay them, graded as *bank* is (``None``: no bank
    yet, so labelled), opening no session."""
    templated = with_node_templates(local)
    declaration, declared = served.declared(templated)
    config, laid = laid_config(stores, config_layers, connector=served.connector, schema=declared)
    read = pipeline_read(declaration, templated).laying(laid)
    return Resolution(
        verifier_graded=bank is not None and bank.verifier_graded,
        closed_labels=None if bank is None else bank.closed_labels,
        two_valued_observations=served.two_valued_observations,
        recorded=read,
        cycle=CycleConfig.laid(config, ()),
        connector=served.connector,
        root=stores.root,
        replies=stores.evaluator_reuse.held,
        bank=bank,
    )


def draft_pipeline(stores: Stores, draft: DraftFile, served: ServedPipeline) -> Resolution:
    """*draft*'s, its Start's start laid: an origin it authors over a dataset's rides it (`mint.py::open_draft`),
    so what run init refuses of that origin reads on the draft as on its mint."""
    source = draft_source(stores, draft)
    bank = draft_bank(stores, draft, source.dataset)
    res = merge_outside_run(stores, source.local, source.layers, served, bank=bank)
    # An upload's origin is its definition's own (`mint.py::upload_documents`).
    if not isinstance(draft.basis, DatasetBasis) or not draft.authored_prompts():
        return res
    prompts = draft.committed_prompts(res.schema)
    start = CycleStart(origin_prompts={step: NodePrompt(fields=fields) for step, fields in prompts.items()})
    return replace(res, cycle=CycleConfig.laid(res.cycle.config, [LaidSpan(start=start)]))


def unrunnable_refusal(res: Resolution, name: str, dataset: DatasetDefinition | None) -> OperatorInputError | None:
    """What run init refuses of *res* before its first row read (`Resolution.refuse_unrunnable`), on the
    dataset *name* its mint holds: *dataset*'s shipped prompts, or ``None`` for an upload, whose prompts
    its prompt nodes hold, so it ships none where a node-less chain is refused. Answered, so a draft
    stays readable and patchable; a door that pays raises it."""
    try:
        res.refuse_unrunnable(dataset=name, ships_prompts=dataset is not None and bool(dataset.origin))
    except OperatorInputError as refused:
        return refused
    return None


def campaign_admits(cfg: CampaignConfig, schema: PipelineSchema) -> frozenset[Presumption]:
    """What a campaign's chain and evaluator let a block presume: its pools draw and its treatment hashes this one
    set."""
    return admits(schema, fitness_rows(cfg))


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
