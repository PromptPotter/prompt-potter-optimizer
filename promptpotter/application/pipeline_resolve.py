import functools
import json
import re
from collections.abc import Iterable, Mapping, Sequence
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
from promptpotter.application.datasets.draft_campaign import upload_pipeline_json
from promptpotter.application.datasets.prompts import declared_origin_prompts, starting_point
from promptpotter.application.datasets.startability import campaign_dataset, draft_bank
from promptpotter.application.free_tier import FreeFence, declared_call, free_fence, free_tier_layers, free_tier_overlay
from promptpotter.application.optimizer_manifest import ManifestSelection, manifest_files, seat_place, select_optimizer
from promptpotter.application.scoring.formula.compiler import (
    campaign_bindings,
    compile_evaluator,
    fitness_rows,
    proven_text,
)
from promptpotter.application.scoring.formula.matchers import contracts, refuse_gold_outside_contract, reply_form
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.bank import Bank, BankFacts
from promptpotter.domain.campaign import Campaign, CampaignCycle, CampaignRunsWith, RunsWithParam, VendorModels
from promptpotter.domain.campaign_config import CAMPAIGN_RULE, CampaignConfig
from promptpotter.domain.cell_bindings import CellBinding, bound
from promptpotter.domain.change import forebears, moved_value, taken_over
from promptpotter.domain.checkin_draft import DatasetBasis, DraftBasis, DraftFile, ForkBasis, UploadBasis
from promptpotter.domain.command_kinds import MINT_FRESH
from promptpotter.domain.connector import PROBE_WORKLOAD
from promptpotter.domain.cycle_config import CycleConfig, LaidSpan, is_node_knob
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import RESOLVED_RUN, StandingRounds
from promptpotter.domain.evaluator import BoundValue, Evaluator, ReplyRead
from promptpotter.domain.fork import ForkRemainder
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers, laid_by
from promptpotter.domain.money_admit import BackendCells, Send
from promptpotter.domain.opt_search_point import IndividualLineage, NodePrompt, OptSearchPoint, render_prompt
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.pipeline_overlay import (
    SteerVerdict,
    node_rule,
    normalize_model_id,
    output_contract,
    pin_default_routes,
    steers_disallowed_model,
)
from promptpotter.domain.pipeline_params import (
    NODES_PATH,
    STEPS_KEY,
    NodeCall,
    OperatorCall,
    PipelineParams,
    laid_calls,
    lay_nodes,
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
    NodeOutputSchema,
    ParamLayer,
    PipelineSchema,
    ReplyForm,
    answers_in_json,
    running_only,
    schema_laying,
)
from promptpotter.domain.records.lineage import CutRead, CycleStart
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.records.run_wiring import DefaultsDrift, MintLaid, PipelineRead, RunWiringRecord
from promptpotter.domain.run_standing import closed_after_origin, line_reference
from promptpotter.domain.scoring import MeasuredCell, PipelineData, ScoringFormulaError
from promptpotter.domain.search_point import TaskDecomposition, strip_rendered_prompt
from promptpotter.domain.spend import Budget
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.backend import BackendClient
from promptpotter.infrastructure.llm.capabilities import resolve_menu, resolve_schema_menu, snapshot_path
from promptpotter.infrastructure.llm.model_catalogue import catalogue_files
from promptpotter.infrastructure.llm.pricing import cache_path
from promptpotter.infrastructure.llm.registry import default_routes, menu
from promptpotter.infrastructure.llm.wallet import cell_places, cells_paid_by, provider_send, start_keys
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.dataset_access import DEFAULTS_FILE, declared_pipelines, resolve_dataset
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.lines import derived
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import (
    ConflictError,
    FileKind,
    FileUnreadableError,
    InputAuthor,
    OperatorInputError,
    validation_reason,
)
from promptpotter.shared.identity import CAMPAIGN_BABYSIT_CAP, has_capability
from promptpotter.shared.measurement_context import MeasurementRole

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
    # Each layer's node document, a line's *starts* one each; `_running` reads the two that stand on the params before them.
    laid: Mapping[ParamLayer, Mapping[str, Any]] = field(default_factory=dict)
    starts: Sequence[Mapping[str, Any]] = ()

    def fold(self) -> LaidParams:
        laid = {at: self.starts if at == "start" else [self.laid.get(at, {})] for at in PARAM_LAYERS}
        layers = [Layer(at, functools.partial(self._running, at, nodes)) for at in laid for nodes in laid[at]]
        # A null stays over the dataset's own value alone: where it set none, its backend's still runs.
        folded = fold_layers(node_rule(self.schema), layers, onto=self.laid.get("dataset", {}))
        return LaidParams(self._params(folded.document), folded)

    def _params(self, nodes: Mapping[str, Mapping[str, Any]]) -> PipelineParams:
        return PipelineParams.model_validate({STEPS_KEY: list(self.schema.active_steps), **nodes})

    def _running(self, source: ParamLayer, nodes: Mapping[str, Any], laid: Mapping[str, Any]) -> dict[str, Any]:
        if source == "model_floor":
            nodes = laid_calls(self._floors(self._params(laid)))
        elif source == "output_contract":
            nodes = output_contract(self._params(laid).laid_nodes, self.schema)
        return {node: cfg for node, cfg in nodes.items() if node in self.schema.running}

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
            if "reasoning_effort" not in node.params:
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
    routed = schema_laying(schema, running)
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
    backend its Start runs, the edit laid over its basis, an upload's picked chain (`UploadBasis.chain`), and what the
    campaign it copies hands it."""

    dataset: RunnableDefinition | None
    connector: Connector
    endpoint: str | None
    edit: Mapping[str, Any]
    # The install its edit selects an optimizer under.
    root: Root
    chain: tuple[str, ...] | None = None
    copied: RunStart | None = None

    @property
    def layers(self) -> ConfigLayers:
        """The edit over its basis: `defaults.yaml`'s campaign for an upload, a reused dataset's own block."""
        if self.dataset is None:
            return ConfigLayers.over_defaults(self.root, self.edit)
        return ConfigLayers(self.dataset.campaign_layers, self.edit)

    @property
    def local(self) -> dict[str, Any]:
        """What run init lays over the served pipeline once Start lands: the definition an upload's Start writes, a
        reused dataset's own file."""
        if self.dataset is None:
            overlay = self.layers.config(self.root).pipeline_overlay
            return upload_pipeline_json(self.connector, self.chain, overlay, menu(self.root.home, "task"))
        return self.dataset.pipeline


def basis_source(stores: Stores, basis: DraftBasis, edit: Mapping[str, Any]) -> DraftSource:
    """An upload runs its pick on its connector's one endpoint; a dataset the pair its definition names."""
    match basis:
        case UploadBasis(connector=name, chain=chain):
            return DraftSource(None, connectors.uploading(name), None, edit, stores.root, chain)
        case DatasetBasis(dataset=name, campaign_id=copied):
            dataset, start = runnable_definition(resolve_dataset(stores.dataset_roots, name)), None
            if copied is not None:
                start = run_start(stores, (source := stores.campaigns.campaign(copied)).root_cycle, root=True)
                declared = {**source.declaration.spec.config.stated, "keys": start.stood.cycle.config.keys}
                layers = ConfigLayers.over_defaults(stores.root, declared).under({})
                dataset = replace(dataset, campaign_layers=layers.basis)
            return DraftSource(dataset, dataset.owner, dataset.endpoint, edit, stores.root, copied=start)
        case ForkBasis():
            raise OperatorInputError(
                "this draft is a fork's: it runs its campaign's backend, and `start-fork` starts it."
            )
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
    stores: Stores, layers: ConfigLayers, *, connector: Connector, read: PipelineRead
) -> tuple[CampaignConfig, MintLaid]:
    """THE read of a run's config, the draft's and the mint's: the dataset's block, the door's edit, an L4 seat's arm,
    then a free account's tier, bound to each node *read* declares, and what its mint lays of it."""
    schema = read.declared_schema()
    folded = layers.folded(laid_calls(read.dataset_overlay))
    if layers.basis:
        # A provider no layer names a key for, or one cleared; a seat pays as its outer does.
        unnamed = {p: key for p, key in start_keys(stores).items() if p not in folded.document.get("keys", {})}
        folded = fold_layers(CAMPAIGN_RULE, [Layer("default", {"keys": unnamed})], under=folded)
    config, selected = selected_config(folded.document, stores.root)
    if (arm := layers.outer_arm) is not None:
        # The fold beneath it selected, so what the arm breaks is its author's.
        folded = fold_layers(CAMPAIGN_RULE, [Layer("outer_arm", arm.edit)], under=folded)
        config, selected = selected_config(folded.document, stores.root, author=arm.author)
    # Asked of the declared nodes, before the tier's layer, which lays a model and its bounds on them.
    calls = [(n.name, declared_call(config, n)) for n in schema.declared_nodes if n.is_llm]
    fence = free_fence(stores, config.keys, cell_places(connector, calls, stores.root.home))
    if fence is not None:
        folded = fold_layers(
            CAMPAIGN_RULE, free_tier_layers(config, folded, selected.manifest.nodes, schema, fence), under=folded
        )
        # The tier's is the operator's; any arm beneath it was judged above as its author's.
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
        free_tier_overlay=free_tier_overlay(config, schema, fence),
        stamps={".".join(path): layer for path, layer in stamps.items()},
        # Its mint's own to lay (`session.py::Launch.framed`).
        framing=TaskDecomposition(),
    )
    return config, laid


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
    moved = [moved_value(p, filed.get(p), manifest.get(p)) for p in paths]
    return DefaultsDrift(manifest=moved, parts=parts) if moved or parts else None


def cycle_config(stores: Stores, at: CampaignCycle) -> CycleConfig:
    """The declaration's effective config under every start of *at*'s line, each ``rows=origin`` value its line
    bound held beside it."""
    return CycleConfig.laid(_declared(stores, at.campaign), stores.campaigns.read_laid_spans(at.hop))


# Each kind of reply a target may give that holds no number, by what a refusal calls it.
_PROBE_REPLIES = {"a reply of words": "It is unclear.", "a bold reply": "**unclear**", "an empty reply": ""}


@dataclass(frozen=True, kw_only=True)
class Resolution:
    """A run's ONE resolution: bound once for a launch (`wiring.py::bind_resolution`), read off a cycle's records
    (`resolved`) or before any mint (`merge_outside_run`). It grades by its config and what its bank tells its grader
    (`bank.py::BankFacts`), and runs the params and optimizer the ONE fold
    (`ParamLayers`) lays over *recorded*. A ledger that lost its read still grades: only its pipeline refuses."""

    bank_facts: BankFacts
    recorded: PipelineRead | FileUnreadableError
    cycle: CycleConfig
    # The backend that serves it.
    connector: Connector
    # The install it selects its optimizer under.
    root: Root
    # The account's reply store, read unmetered: what its grade reads of a part that sends. Each opening reads alike.
    replies: ReplyRead = field(compare=False)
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
        """THE compile of the run's map (B16), over its campaign's table, each value its line bound read in."""
        try:
            config = self.cycle.config
            return compile_evaluator(
                config.evaluator,
                config.graded_parts,
                self.bindings,
                verifier_graded=self.bank_facts.verifier_graded,
                labels=self.bank_facts.closed_labels,
                bound_values={text: held.value for text, held in self.cycle.bound.items()},
                nodes=self.chain.running_nodes,
                replies=self.replies,
                elects_on=self.elects_on or self.optimizer.elects_on(config),
            )
        except ScoringFormulaError as exc:
            raise OperatorInputError(str(exc), code="pipeline_config_invalid", details=exc.details) from exc

    def grading_id(self, origin: str) -> str:
        """The id two roots share where one map grades both: the map as declared, each value its origin's rows bind
        left out, so a root that ran and one not yet minted answer alike. Where the fitness itself reads such a value,
        each origin is graded on its own quantity, so *origin* is part of it."""
        declared = self._as_declared
        anchored = any(declared.part("fitness") in readers for readers in declared.pending.values())
        return f"{declared.id}@{origin}" if anchored else declared.id

    @functools.cached_property
    def _as_declared(self) -> Evaluator:
        return replace(self, cycle=CycleConfig.laid(self.cycle.config, ())).evaluator

    @functools.cached_property
    def bindings(self) -> dict[str, CellBinding]:
        """Every name this campaign's cells bind: its connector's, its observations on the chain as run.
        A name declared twice is refused here, naming both."""
        try:
            two_valued = self.bank_facts.two_valued_observations
            return campaign_bindings(self.connector, self.chain.observation_keys, two_valued)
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
        refuse_gold_outside_contract(self.evaluator.contract_rows, self.bank)
        self._refuse_reply_raises()
        self._refuse_knob_texts()
        return self.evaluator

    def _refuse_reply_raises(self) -> None:
        """A target may answer anything, and a role's part that raises on a reply ends the run at that cell: each part
        is read here on *_PROBE_REPLIES*, beside a gold of the bank it grades."""
        if self.bank is None or not (asked := self.bank.asked):
            return
        gold = asked[0].ground_truth or ""
        sent = PipelineData.from_wire({"step_tokens": {"_": {"input": 100, "output": 100}}})
        for kind, reply in _PROBE_REPLIES.items():
            try:
                cell = MeasuredCell(sample_key="_", query="_", ground_truth=gold, predicted=reply, pipeline=sent)
                self.evaluator.reads_cell(cell)
            except ScoringFormulaError as exc:
                raise OperatorInputError(
                    f"{exc} That is {kind}, which a target may give, and it would end the run: grade a number by "
                    "`gsm8k_match(predicted, ground_truth)`, which reads one out of a reply and scores a reply with "
                    "none 0",
                    code="pipeline_config_invalid",
                    details=exc.details,
                ) from exc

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
            if "initial" in compiled.aggregates and not selected.initial_sources:
                raise OperatorInputError(
                    f"the {held.subject} reads `initial`, which no `initial_population` of optimizer "
                    f"{selected.name!r} makes",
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
        if unread := sorted(text for text, readers in res.evaluator.pending.items() if readers & roles):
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
        self.refuse_unoffered()
        refuse_unreached_prompts(self.schema, ships_prompts=ships_prompts, dataset=dataset)
        self.refuse_untaken_start()
        bare = "" if self.connector.node_templates else self.connector.name
        refuse_unowned_models(self.params, self.schema, bare=bare)
        self.connector.prompt_delivery(self.params)

    def refuse_unoffered(self) -> None:
        """A value its start sets that no key of the pipeline takes, a lock on a node or key it does not declare, or one
        opened that its dataset does not offer."""
        nodes = {n.name: n for n in self.declared.declared_nodes}
        for name, keys in (self.cycle.spans[-1].edit if self.cycle.spans else {}).items():
            kinds = nodes[name].param_types if name in nodes else {}
            untaken = [
                key
                for key, value in keys.items()
                if value is not None and (key not in kinds or isinstance(value, str) is not (kinds[key] == "string"))
            ]
            if untaken:
                path = f"start.config.pipeline_overlay.{name}.{untaken[0]}"
                takes = ", ".join(f"{k} ({kind})" for k, kind in kinds.items()) or f"its nodes are {', '.join(nodes)}"
                raise OperatorInputError(
                    f"{path} is no value its pipeline takes: {takes}", code="pipeline_config_invalid"
                )
        for name, locks in self.cycle.config.optimizer_narrowing.items():
            node, said = nodes.get(name), ""
            pressed = {key: lock.open for key, lock in locks.items() if lock.open is not None}
            if node is None:
                said = f"names {[name]}, which its pipeline does not declare"
            elif unknown := sorted(pressed.keys() - {*node.params, *node.prompt_fields}):
                said = f"locks or opens {unknown} on {name!r}, which carries no such key"
            elif closed := sorted(k for k, opened in pressed.items() if opened and not node.param_row(k).open):
                said = f"opens {closed} on {name!r}, which its dataset does not offer (`optimizer.param_keys`)"
            if said:
                raise OperatorInputError(f"optimizer_narrowing {said}", code="pipeline_config_invalid")

    def refuse_untaken_start(self) -> None:
        """C0's prompts as its starts state them (`CycleConfig.origin_over`) on each node the origin reads them on
        (`origin.py::resolve_origin_opt_search_point`), each field taken there (`PipelineNode.taking`), as a
        dataset's are in `rendered_origin`."""
        prompts = self.cycle.origin_over({})
        for node in self.schema.prompt_nodes():
            if node.name in prompts:
                fields = prompts[node.name].fields
                node.taking(fields, by="the start's origin", author=InputAuthor.OPERATOR)
                rendered = render_prompt(fields, node.prompt_fields)
                refuse_unplaced_variables(node, rendered, whose="The start's", bank=self.bank)

    def overlaid(self, *layers: Layer[str]) -> Self:
        config = self.cycle.config.overlaid(*layers)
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
        laid = laid_calls(self.cycle.config.pipeline_overlay), *self.cycle.start_nodes
        return laid_reply_form(self.read.declared_schema(*laid), form)

    def asks_as(self, ran: Resolution) -> bool:
        """Whether its scored node asks the reply form *ran*'s was sent under: one that does not replays no round of it."""
        return self.declared == ran.declared

    @functools.cached_property
    def schema(self) -> PipelineSchema:
        """The running chain, narrowed and excluded as the config declares, keyed with the route pins."""
        config = self.cycle.config
        laid = laid_calls(self.read.laid.free_tier_overlay), laid_calls(config.pipeline_overlay)
        runs = lay_nodes(*laid, *self.cycle.start_nodes, as_patch=True)
        narrowed = config.searched(running_only(self.declared, exclude=config.exclude_nodes), runs=runs)
        held = narrowed.model_copy(update={"default_routes": default_routes(self.root.home)})
        # LAST, over the narrowed schema, so `resolve_schema_menu` reads the nodes as the run holds them.
        return (
            held.model_copy(update={"model_capabilities": resolve_schema_menu(self.root.home, held)})
            if self.reads_menu
            else held
        )

    @functools.cached_property
    def labels(self) -> tuple[str, ...] | None:
        """The bank's closed label set, where its `fitness` reads one (`AnswerContract.equates`)."""
        read = contracts(fitness_rows(self.cycle.config))
        return self.bank_facts.closed_labels if any(c.equates for c in read) else None

    @functools.cached_property
    def _laid(self) -> LaidParams:
        laid: dict[ParamLayer, Mapping[str, Any]] = {
            "dataset": laid_calls(self.read.dataset_overlay),
            "campaign": laid_calls(self.cycle.config.pipeline_overlay),
            "free_tier": laid_calls(self.read.laid.free_tier_overlay),
            "evolved": self.evolved,
            "origin_prompt": self.rendered_origin(),
        }
        return ParamLayers(self.schema, self.root.home, laid, self.cycle.start_nodes).fold()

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
                refuse_unplaced_variables(node, rendered, whose=f"Dataset {self.prompted_by.name}'s", bank=self.bank)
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
        laid: dict[str, dict[str, Any]] = {}
        for path, name in self.param_fold.stamps.items():
            if name == "model_floor" and len(path) == 2:
                laid.setdefault(path[0], {})[path[1]] = self.param_fold.document[path[0]][path[1]]
        return {node: NodeCall.model_validate(keys) for node, keys in laid.items()}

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
        return free_fence(stores, self.cycle.config.keys, self.cell_places(self.params))

    @functools.cached_property
    def routes(self) -> tuple[Route, ...]:
        """THE roster of every route the run may send on: its task nodes', then its optimizer's llm nodes', then its
        graders' (J18)."""
        routes = dict.fromkeys(task_routes(self.params, self.chain))
        for _, call in self.optimizer.model_calls(self.cycle.config.evaluator):
            provider, model = call.answered_by()
            routes[model, provider, tuple(call.route_order) if call.route_order else None] = None
        return tuple(routes)

    def cell_places(self, *params: PipelineParams) -> list[tuple[str, str]]:
        """Each place a cell of *params* is paid at and its provider (`wallet.py::cell_places`), an L4 cell's its inner
        campaigns' and what its own nodes name beside."""
        inner = self.read.inner_places
        calls = ((node.name, each.node(node.name)) for each in params for node in self.chain.nodes)
        own = cell_places(self.connector, calls, self.root.home)
        return [*inner, *((at, on) for at, on in own if on or not inner)]

    @functools.cached_property
    def called_places(self) -> list[tuple[str, str]]:
        """The place and provider of each of its `ManifestSelection.model_calls`."""
        calls = self.optimizer.model_calls(self.cycle.config.evaluator)
        return [(seat_place(seat), call.answered_by()[0]) for seat, call in calls]

    @functools.cached_property
    def paid_places(self) -> list[tuple[str, str]]:
        """Each place a key may pay (`CampaignConfig.keys`) and its provider: its optimizer's declared nodes', its
        calls', its cells'."""
        declared = ((seat_place(node), call.answered_by()[0]) for node, call in self.optimizer.declared_node_configs())
        return [*declared, *self.called_places, *self.cell_places(self.params)]

    @functools.cached_property
    def runs_with(self) -> CampaignRunsWith:
        stripped, stamps = strip_rendered_prompt(self.params).laid_nodes, self.param_fold.stamps
        nodes = {node.name: node for node in self.schema.declared_nodes}
        out: list[RunsWithParam] = []
        by_vendor: dict[str, dict[str, None]] = {}
        for name in self.schema.running:
            cfg = stripped.get(name, {})
            for key in sorted(set(cfg) - {OUTPUT_SCHEMA_KEY}):
                kind = nodes[name].param_row(key).kind
                # A prompt, a description and a nested value are no setting one line can print.
                if kind in {"model", "enum", "number", "bool", "string"}:
                    out.append(RunsWithParam(node=name, key=key, value=cfg[key], source=stamps[name, key]))
                if kind == "model" and (model := cfg[key]) is not None:
                    by_vendor.setdefault(normalize_model_id(model).partition("/")[0], {})[model] = None
        return CampaignRunsWith(
            params=out,
            vendors=[VendorModels(vendor=vendor, models=list(models)) for vendor, models in by_vendor.items()],
            optimizer=self.cycle.config.optimization.optimizer,
            budget_rounds=self.cycle.config.optimization.budget.rounds,
        )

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


def home_files(root: Root) -> tuple[Path, ...]:
    """What a cycle's config, optimizer and prices read past its records: the bench's defaults, the model cards and the
    optimizers' manifests."""
    home, defaults = root.home, root.install_datasets_root / DEFAULTS_FILE
    return defaults, snapshot_path(home), cache_path(home), *catalogue_files(home), *manifest_files(root)


def resolved(stores: Stores, at: CampaignCycle) -> Resolution:
    """*at*'s resolution off its records alone: its line, the bank its mint drew and its read. It is shared while they
    and its `home_files` stand, so read-only."""
    hop, root = at.hop, stores.root
    drawn = drawn_partition(stores.campaigns, hop)
    wiring = stores.campaigns.last(hop, RunWiringRecord)
    res = Resolution(
        bank_facts=drawn,
        recorded=_recorded_read(stores, hop),
        cycle=cycle_config(stores, at),
        connector=connectors.CONNECTORS.get(at.campaign.connector),
        root=root,
        replies=stores.evaluator_reuse.held,
        elects_on=None if wiring is None else wiring.elects_on,
    )
    return derived(("resolved", root, stores.base_dir, hop), lambda: res, of=home_files(root), sig=res)


def sends_on(stores: Stores, res: Resolution) -> tuple[Send, ...]:
    """What a run of *res* sends, and who pays each: what its cells send at each place, the cells as one
    (`cells_paid_by`), then its optimizer's and graders' calls."""
    keys, connector, places = res.cycle.config.keys, res.connector, res.cell_places(res.params)
    cells = BackendCells(connector.name, cells_paid_by(stores, keys, places), connector.cells_priced)
    keyed, called = ([provider_send(stores, keys, at, on) for at, on in at if on] for at in (places, res.called_places))
    return tuple(dict.fromkeys((*keyed, cells, *called)))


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
        bank_facts=Bank.of(()).facts(frozenset()),
        recorded=_recorded_read(stores, max(campaigns, key=lambda campaign: campaign.created_at).root_hop),
        cycle=CycleConfig.laid(load_dataset_campaign_config(dataset), ()),
        connector=dataset.owner,
        root=stores.root,
        replies=stores.evaluator_reuse.held,
        prompted_by=dataset,
    ).rendered_origin()
    return True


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
    declaration: dict[str, Any],
    local: Mapping[str, Any],
    *,
    endpoint: str | None = None,
    inner_places: Iterable[tuple[str, str]] = (),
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
    return PipelineRead(
        declaration=declaration,
        dataset_overlay=overlay,
        endpoint=endpoint,
        laid=unlaid,
        inner_places=tuple(inner_places),
    )


def merge_outside_run(
    stores: Stores, local: dict[str, Any], config_layers: ConfigLayers, served: ServedPipeline, *, bank: Bank | None
) -> Resolution:
    """A resolution before a Start commits any of it (a draft's):
    *config_layers* over *local* as a mint would lay them, graded as *bank* is (``None``: no bank
    yet, so labelled), opening no session."""
    templated = with_node_templates(local)
    read = pipeline_read(served.declared(templated)[0], templated)
    config, laid = laid_config(stores, config_layers, connector=served.connector, read=read)
    return Resolution(
        bank_facts=(bank or Bank.of(())).facts(served.two_valued_observations),
        recorded=read.laying(laid),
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
    start = CycleStart() if source.copied is None else source.copied.whole
    prompts = dict(start.origin_prompts)
    # An upload's origin is its definition's own (`mint.py::upload_documents`): its start says who wrote it alone.
    if isinstance(draft.basis, DatasetBasis):
        prompts |= edited_prompts({n: f for n, f in draft.origin_prompts.items() if res.schema.get_node(n)}, prompts)
    start = start.model_copy(update={"origin_prompts": prompts, "written": draft.written or start.written})
    return replace(res, cycle=CycleConfig.laid(res.cycle.config, [LaidSpan(start=start)]))


@dataclass(frozen=True, kw_only=True)
class RunStart:
    """THE value a run that begins from another begins with, every part of it: `run_start` alone makes one, and each
    way in takes its parts off it."""

    at: CampaignCycle
    declared: CampaignConfig
    # What it begins from, as that runs now.
    stood: Resolution
    # What its line runs under its own span (`own`): its edit over what its cut read.
    cycle: CycleConfig
    # The prompts it is handed, and who wrote each line of them.
    ran: OptSearchPoint
    # The same as another campaign's root files them, every prompt stated.
    whole: CycleStart
    limits: Budget
    drawn: PartitionRecord

    @property
    def own(self) -> LaidSpan:
        return self.cycle.spans[-1]

    @property
    def runs(self) -> Resolution:
        return replace(self.stood, cycle=self.cycle)

    @property
    def start(self) -> CycleStart:
        """`whole` as a root files it that edits nothing: of an origin, the prompts its own start states alone."""
        if self.own.candidate is not None:
            return self.whole
        stated = self.stood.cycle.own_start or CycleStart()
        written = self.whole.written if stated.written else []
        return self.whole.model_copy(update={"origin_prompts": stated.origin_prompts, "written": written})

    def laying(self, edit: CycleStart) -> RunStart:
        """*edit* its own, laid as its mint reads back."""
        spans = [*self.cycle.spans[:-1], self.own.model_copy(update={"start": edit})]
        return replace(self, cycle=CycleConfig.laid(self.declared, spans))


def run_start(
    stores: Stores, at: CampaignCycle, named: RoundArm | None = None, *, lifts: int | None = None, root: bool = False
) -> RunStart:
    """What a run from *at*'s origin, or its candidate *named*, begins with, off disk alone. Money and tokens are the
    campaign's, given anew only to another's *root*; rounds and clock are as they stand on *at*. A fork that asks its
    rounds afresh (an offshoot, a rebase) has what the cap leaves past those it *lifts*."""
    campaigns, declared = stores.campaigns, _declared(stores, at.campaign)
    stood = replace(resolved(stores, at), reads_menu=True)
    limits = campaigns.read_standing_budget(at.hop).budget
    if root and (given := campaigns.given_ceiling(at.hop.campaign_id)) is not None:
        limits = limits.over(given.bound)
    if lifts is not None:
        cap = stood.cycle.config.optimization.budget.over(limits).rounds
        if (left := rounds_remainder(stores, at.hop, cap).rounds) is not None:
            limits = limits.over(Budget(rounds=max(lifts - 1, 0) + left))
    nodes, came_from = stood.chain.prompt_nodes(), at.hop.campaign_id
    if named is None:
        ran = starting_point(campaign_dataset(stores, at.campaign), nodes, stood.cycle)
        taken = taken_over(came_from, "C0", ran.lineage.variations)
    else:
        edge = fork_edge(standing := campaigns.standing_rounds(at.hop, moment=None), named.round, named)
        arm, line = standing.at(edge.round).arms[edge.arm].state, Subject.of((at.hop,))
        came_from = line._replace(round=named.round, candidate_id=named.arm).address
        by = line._replace(round=edge.round, candidate_id=edge.arm).address
        taken = taken_over(by, arm.label, forebears(arm.individual, standing.through(edge.round)))
        ran = arm.individual.model_copy(update={"lineage": IndividualLineage(variations=taken)})
    prompts = {node.name: NodePrompt() for node in nodes} | ran.prompts
    span = campaigns.cut_span(at.hop, CycleStart(), CutRead(candidate=named, budget=limits), moment=None)
    return RunStart(
        at=at,
        declared=declared,
        stood=stood,
        cycle=CycleConfig.laid(declared, [*stood.cycle.spans, span]),
        ran=ran,
        whole=CycleStart(origin_prompts=prompts, came_from=came_from, written=taken),
        limits=limits,
        drawn=drawn_partition(campaigns, at.hop),
    )


def rounds_remainder(stores: Stores, hop: CycleHop, cap: int | None) -> ForkRemainder:
    closed = closed_after_origin(list(stores.campaigns.standing_rounds(hop, moment=None).rounds))
    return ForkRemainder.of(rounds_closed=closed, rounds=cap)


def fork_edge(standing: StandingRounds, cut_round: int, named: RoundArm | None) -> RoundArm:
    """The parent CANDIDATE a fork branches from: *named* — a round's re-read named as the candidate it re-read — else
    the pick the parent's line stood on going into *cut_round*: its origin until an election crowned another."""
    if named is not None:
        arm = standing.at(named.round).arms.get(named.arm)
        if arm is None:
            raise OperatorInputError(f"round {named.round} of the parent holds no arm {named.arm}")
        if arm.state.invalid:
            raise OperatorInputError(
                f"{arm.state.label} of round {named.round} is a refused proposal, keyed by its "
                "position: it measured no individual to fork from"
            )
        if arm.state.role.is_proposal:
            return named
        if (position := arm.state.position) is None:
            raise OperatorInputError(
                f"round {named.round} re-read {named.arm}, which no round of the parent walked: "
                "name the candidate itself"
            )
        return RoundArm(round=position.round, arm=named.arm)
    # Off the announced arms: a line whose origin walk never closed still names its origin.
    walked = standing.at(0).arms.items()
    origin = next((key for key, arm in walked if arm.state.role is MeasurementRole.ORIGIN), None)
    if origin is None:
        raise ConflictError("the parent's line measured no origin to branch from", next_acts=(MINT_FRESH,))
    below = [close for r, close in sorted(standing.rounds.items()) if r < max(cut_round, 1)]
    return line_reference(below, origin=origin)


def edited_prompts(held: Mapping[str, Mapping[str, str]], ran: Mapping[str, NodePrompt]) -> dict[str, NodePrompt]:
    """Each prompt a draft *held* off what *ran*, on that node's own example rows, which no draft shows."""
    prompts = {n: NodePrompt(fields=dict(f), shots=ran.get(n, NodePrompt()).shots) for n, f in held.items()}
    return {node: prompt for node, prompt in prompts.items() if prompt != ran.get(node)}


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


def permitted_models(stores: Stores, campaign: Campaign) -> dict[str, list[str]]:
    """The models each node permits all along *campaign*: its root's locks over what its recorded pipeline offers, never
    the value it runs. A steer outside them is the hands-on act (decisions.md § 0005)."""
    res = resolved(stores, campaign.root_cycle)
    nodes = res.cycle.config.searched(res.declared).declared_nodes
    return {n.name: n.param_allowed_values.get("model", []) for n in nodes}


def steer_verdict(stores: Stores, permitted: Mapping[str, list[str]], overlay: Mapping[str, Any]) -> SteerVerdict:
    """The hands-on act (decisions.md § 0005): a steer outside what the node permits needs `campaign.babysit`."""
    if not steers_disallowed_model(permitted, overlay):
        return "clean"
    return "hands_on" if has_capability(stores.identity, CAMPAIGN_BABYSIT_CAP) else "refused"
