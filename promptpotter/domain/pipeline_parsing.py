from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple, NoReturn

from pydantic import BaseModel, TypeAdapter, ValidationError

from promptpotter.domain.layer_fold import Laid, Lay, Layer, fold_layers
from promptpotter.domain.optimizer_template import PROMPT_FIELDS, OptimizerPromptTemplate
from promptpotter.domain.pipeline_manifest import PipelineManifest
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams, resolved_key
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_JSON,
    ANSWER_AS_TEXT,
    ANSWER_FIELDS_KEY,
    DEFAULT_PIPELINE,
    MEMBER_KINDS,
    OUTPUT_CONTRACT_KEYS,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_TOGGLE_PARAM,
    THINKING_KINDS,
    NodeKind,
    NodeOutputSchema,
    NodePromptInfo,
    NodeRole,
    ObservationMapping,
    PipelineNode,
    PipelineSchema,
    PipelineView,
    PipelineViewEdge,
    PipelineViewNode,
    ViewKind,
    description_key,
    description_paths,
    json_type_of,
)
from promptpotter.domain.search_point import missing_template_vars
from promptpotter.shared.errors import OperatorInputError


def _call_type(annotation: object) -> str:
    """A `NodeCall` field's JSON type: its one non-null arm, `number` where it admits a float."""
    schema = TypeAdapter(annotation).json_schema()
    arms = [a["type"] for a in schema.get("anyOf") or [schema] if a["type"] != "null"]
    return "number" if "number" in arms else arms[0]


# Typed, not inferred from a value: the call keys, the prompt fields and the output contract, which
# must resolve on a node declaring NO schema.
WELL_KNOWN_PARAM_TYPES: dict[str, str] = {
    **{key: _call_type(field.annotation) for key, field in NodeCall.model_fields.items()},
    **dict.fromkeys(PROMPT_FIELDS, "string"),
    OUTPUT_SCHEMA_KEY: "object",
    ANSWER_FIELDS_KEY: "array",
}

# Every other key replaces wholesale: a shallow-merged `output_schema` keeps a `required` naming a dropped property.
_MERGED_NODE_SUB_BLOCKS = ("config", "optimizer", "prompt_info")

# Keyed BY PARAM: merged one level up, a layer naming one axis deletes every other axis's value space.
_MERGED_OPTIMIZER_MAPS = ("param_allowed_values", "param_descriptions")


def _block_rule(at: tuple[str, ...]) -> Laid:
    keyed = (
        len(at) == 1
        or (len(at) == 2 and at[1] in _MERGED_NODE_SUB_BLOCKS)
        or (len(at) == 3 and at[1] == "optimizer" and at[2] in _MERGED_OPTIMIZER_MAPS)
    )
    return Laid(Lay.KEYS if keyed else Lay.WHOLE)


def merge_node_blocks(base: Mapping[str, Any], overlay: Mapping[str, Any]) -> dict[str, Any]:
    """``param_keys`` is a SET declaration, so it replaces: a layer restating the axes answers for all."""
    return fold_layers(_block_rule, [Layer("base", base), Layer("overlay", overlay)]).document


def strip_lone_surrogates(obj: Any) -> Any:
    """A lone surrogate is a valid Python codepoint that raises ``UnicodeEncodeError`` at the wire."""
    if isinstance(obj, str):
        return obj.encode("utf-8", errors="replace").decode("utf-8")
    if isinstance(obj, dict):
        return {k: strip_lone_surrogates(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [strip_lone_surrogates(v) for v in obj]
    return obj


def _refuse(message: str, **details: Any) -> NoReturn:
    raise OperatorInputError(message, code="pipeline_config_invalid", details=details)


def _block(value: object, where: str) -> Mapping[str, Any]:
    """An absent block is empty; a present one that is no mapping is refused where it stands."""
    if value is None:
        return {}
    if isinstance(value, Mapping):
        return value
    _refuse(f"`{where}` is {type(value).__name__}, not a mapping.", at=where)


def _items(value: object, where: str) -> list[object]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    _refuse(f"`{where}` is {type(value).__name__}, not a list.", at=where)


def _names(value: object, where: str) -> list[str]:
    items = _items(value, where)
    if all(isinstance(item, str) for item in items):
        return [str(item) for item in items]
    _refuse(f"`{where}` must list names only.", at=where)


def _text(config: Mapping[str, Any], key: str) -> str:
    value = config.get(key)
    if value is None or isinstance(value, str):
        return value or ""
    _refuse(f"`{key}` is {type(value).__name__}, not text.", at=key)


def _built[M: BaseModel](model: type[M], where: str, **fields: Any) -> M:
    try:
        return model(**fields)
    except ValidationError as exc:
        _refuse(f"`{where}` does not parse as {model.__name__}: {exc}", at=where)


def _node_kind(name: str, raw: object) -> NodeKind | None:
    if raw is None or raw == "":
        return None
    if isinstance(raw, str):
        try:
            return NodeKind(raw)
        except ValueError:
            pass
    raise OperatorInputError(
        f"node {name!r} declares type {raw!r}, which is not a node kind. One of: "
        f"{', '.join(sorted(k.value for k in NodeKind))}.",
        code="pipeline_config_invalid",
        details={"node": name, "declared_type": str(raw)},
    )


def _derive_node_kind(node: PipelineNode) -> ViewKind:
    if node.role is NodeRole.CACHE:
        return "cache"
    kind = node.kind
    if kind is None:
        return "tool"
    if kind in THINKING_KINDS:
        return "llm"
    if kind in MEMBER_KINDS:
        return "member"
    match kind:
        case NodeKind.GATEWAY:
            return "measurement"
        case NodeKind.RETRIEVER:
            return "retriever"
        case NodeKind.TOOL | NodeKind.CACHE:
            return "tool"
        case _:  # pragma: no cover — THINKING_KINDS covers the rest, and the assert pins that
            raise AssertionError(f"NodeKind {kind!r} has no view kind")


def derive_pipeline_view(
    nodes: Mapping[str, PipelineNode],
    pipelines: Mapping[str, Sequence[str]],
    descriptions: Mapping[str, str],
) -> PipelineView:
    declared = list(nodes)
    chain = [n for n in (pipelines.get(DEFAULT_PIPELINE) or declared) if n in nodes]
    in_chain = set(chain)
    others = sorted(
        (name, [s for s in seq if s in nodes])
        for name, seq in pipelines.items()
        if name != DEFAULT_PIPELINE
    )
    # Sharing no step with the chain makes a pipeline a PHASE, drawn ahead of it; sharing steps, an ALTERNATIVE.
    spine = [*(s for _n, seq in others if not (set(seq) & in_chain) for s in seq), *chain]
    rank_of = {name: i for i, name in enumerate(spine)}
    placed: dict[str, tuple[int, int]] = {n: (0, i) for i, n in enumerate(spine)}

    # Shortest first: an alternative re-running another's steps is the deeper, so length is containment.
    ordered = sorted(
        ((name, seq) for name, seq in others if set(seq) & in_chain),
        key=lambda kv: (len(kv[1]), kv[0]),
    )
    depth = 0
    introduced: list[tuple[list[str], list[str]]] = []
    for _name, seq in ordered:
        fresh = [s for s in seq if s not in placed]
        if not fresh:
            continue
        depth += 1
        for step in fresh:
            following = seq[seq.index(step) + 1 :]
            placed[step] = (
                depth,
                next((rank_of[t] for t in following if t in rank_of), max(len(spine) - 1, 0)),
            )
        introduced.append((fresh, seq))

    view_nodes = [PipelineViewNode(id="input", kind="io", rank=-1)]
    for name, (tier, rank) in sorted(placed.items(), key=lambda kv: kv[1]):
        view_nodes.append(
            PipelineViewNode(
                id=name,
                description=descriptions[name],
                kind=_derive_node_kind(nodes[name]),
                tier=tier,
                rank=rank,
            )
        )
    view_nodes.append(PipelineViewNode(id="output", kind="io", rank=len(spine)))

    edges: list[PipelineViewEdge] = []

    def _edge(source: str, target: str, kind: str) -> None:
        edges.append(PipelineViewEdge.model_validate({"from": source, "to": target, "kind": kind}))

    sequence = ["input", *spine, "output"]
    for i in range(len(sequence) - 1):
        _edge(sequence[i], sequence[i + 1], "forward")
    repeats = bool(introduced) or any(n.kind in MEMBER_KINDS for n in nodes.values())
    cycle = chain if repeats else []
    if cycle:
        _edge(cycle[-1], cycle[0], "loop")
    for fresh, seq in introduced:
        for step in fresh:
            if chain:
                _edge(chain[-1], step, "alternative")
            after = seq[seq.index(step) + 1 :]
            if after:
                _edge(step, after[0], "directive")

    return PipelineView(nodes=view_nodes, edges=edges, cycle=cycle)


def parse_resolved_schema(resolved: Mapping[str, Any]) -> NodeOutputSchema:
    """``fields`` order is the generation order; an empty ``description`` is a searchpoint, not an absence."""
    json_schema = dict(_block(resolved.get("json_schema"), "json_schema"))
    props = _block(json_schema.get("properties"), "json_schema.properties")
    fields = _names(resolved.get("fields"), "fields") or list(props)
    if props and set(fields) != set(props):
        _refuse(
            f"output schema `fields` {fields} does not name exactly the schema's "
            f"properties {list(props)} — the order declaration must cover the schema",
            fields=fields,
            properties=list(props),
        )
    if props and list(props) != fields:
        json_schema = {**json_schema, "properties": {f: props[f] for f in fields}}
    return _built(NodeOutputSchema, "output_schema", fields=fields, json_schema=json_schema)


def _registered(
    registry: Mapping[str, object], family: object, version: object, where: str
) -> Mapping[str, Any] | None:
    if not (key := resolved_key(family, version)):
        return None
    entry = registry.get(key)
    return None if entry is None else _block(entry, f"{where}.{family}")


def _infer_param_types(
    opt: Mapping[str, Any], node_config: Mapping[str, Any], where: str
) -> dict[str, str]:
    """Covers config-only keys too: the steer panel renders them, so their widget kind must resolve."""
    declared: dict[str, str] = dict(_block(opt.get("param_types"), f"{where}.param_types"))
    param_keys = _names(opt.get("param_keys"), f"{where}.param_keys")
    config_only = [k for k in node_config if k not in param_keys]
    for param in (*param_keys, *config_only):
        if param in declared:
            continue
        if param in WELL_KNOWN_PARAM_TYPES:
            declared[param] = WELL_KNOWN_PARAM_TYPES[param]
            continue
        if param in node_config and (json_type := json_type_of(node_config[param])):
            declared[param] = json_type
    return declared


def _check_member_structure(
    parsed: Mapping[str, PipelineNode], pipelines: Mapping[str, Sequence[str]]
) -> None:
    def kind(name: str) -> NodeKind | None:
        node = parsed.get(name)
        return node.kind if node is not None else None

    if not any(node.kind in MEMBER_KINDS for node in parsed.values()):
        return
    for pipeline, steps in pipelines.items():
        for i, step in enumerate(steps):
            if kind(step) is NodeKind.ELIMINATOR and not any(
                kind(s) is NodeKind.SAMPLER for s in steps[:i]
            ):
                _refuse(
                    f"pipeline {pipeline!r}: eliminator {step!r} has no sampler before it — a cut "
                    "decides between blocks, and only a sampler cuts the panel into blocks.",
                    pipeline=pipeline,
                    eliminator=step,
                )


def parse_pipeline_response(data: dict[str, Any]) -> PipelineSchema:
    """The declaration UNWRAPPED; one naming no ``nodes`` is refused, since every measurement is keyed on them."""
    if "nodes" not in data:
        _refuse(
            "The pipeline declaration names no `nodes`: every measurement is keyed on them.",
            declared_keys=sorted(map(str, data)),
        )
    config = strip_lone_surrogates(data)
    config = strip_lone_surrogates(data)
    nodes = {n: _wire_node(n, node) for n, node in _block(config["nodes"], "nodes").items()}
    return _parsed(
        nodes,
        _block(config.get("pipelines"), "pipelines"),
        _block(config.get("resolved_schemas"), "resolved_schemas"),
        _block(config.get("resolved_prompts"), "resolved_prompts"),
        _text(config, "description"),
        _names(config.get("available_models"), "available_models"),
    )


class _Node(NamedTuple):
    kind: NodeKind | None
    optimizer: Mapping[str, Any]
    config: Mapping[str, Any]
    description: str
    # The keys only a connector's declaration carries (`node_role`, `accepts`, `prompt_info`, …).
    wire: Mapping[str, Any]


def _wire_node(name: str, declared: object) -> _Node | None:
    if not declared:
        return None
    node = _block(declared, at := f"nodes.{name}")
    opt, config = (
        _block(node.get("optimizer"), f"{at}.optimizer"),
        _block(node.get("config"), f"{at}.config"),
    )
    return _Node(
        _node_kind(name, node.get("type")), opt, config, str(node.get("description") or ""), node
    )


def parse_manifest(manifest: PipelineManifest, schemas: Mapping[str, object]) -> PipelineSchema:
    """Each prompt a manifest resolves is an `OptimizerPromptTemplate`, so its loci are that class's."""
    fields = list(OptimizerPromptTemplate.RENDER_ORDER)
    prompts = {key: {"fields": fields} for key in manifest.resolved_prompts}
    nodes = {
        n: _Node(node.type, node.optimizer or {}, config, node.description or "", {})
        for n, node in manifest.nodes.items()
        for config in [strip_lone_surrogates(node.config.laid_keys())]
    }
    return _parsed(nodes, manifest.pipelines, schemas, prompts, "", manifest.available_models)


def _parsed(
    nodes: Mapping[str, _Node | None],
    declared_pipelines: Mapping[str, object],
    resolved_schemas: Mapping[str, object],
    resolved_prompts: Mapping[str, object],
    description: str,
    available_models: list[str],
) -> PipelineSchema:
    pipelines = {DEFAULT_PIPELINE: list(nodes)} | {
        name: _names(steps, f"pipelines.{name}") for name, steps in declared_pipelines.items()
    }

    # The chain stays `pipelines["default"]` alone, which keeps `active_steps` and `sp_hash` facts about the round.
    parsed: dict[str, PipelineNode] = {}
    for name, declared_node in nodes.items():
        if declared_node is None:
            continue
        where, (kind, opt, nc, _, node) = f"nodes.{name}", declared_node
        pk = set(_names(opt.get("param_keys"), f"{where}.optimizer.param_keys"))
        # Refused, not filtered downstream: a key left in EITHER block becomes a row on every surface.
        if kind is NodeKind.GATEWAY and (declared := sorted(set(nc) | pk)):
            raise OperatorInputError(
                f"node {name!r} is a gateway ({kind.value}): it runs another pipeline, so its "
                f"tunables belong to that pipeline and it declares none of its own. Remove "
                f"{declared} from its `config` / `optimizer.param_keys`.",
                code="pipeline_config_invalid",
                details={"node": name, "kind": kind.value, "declared_keys": declared},
            )

        step_kwargs: dict[str, Any] = {
            "name": name,
            "kind": kind,
            "role": node.get("node_role") or None,
            "param_keys": pk,
            "param_descriptions": dict(
                _block(opt.get("param_descriptions"), f"{where}.optimizer.param_descriptions")
            ),
            "param_allowed_values": dict(
                _block(opt.get("param_allowed_values"), f"{where}.optimizer.param_allowed_values")
            ),
            "param_types": _infer_param_types(opt, nc, f"{where}.optimizer"),
            "current_config": nc,
            "spend_bound": node.get("spend_bound"),
        }
        if "accepts" in node:
            step_kwargs["wire_keys"] = frozenset({*nc, *pk, *_names(node["accepts"], where)})
        if "nested_datasets" in node:
            if kind is not NodeKind.GATEWAY:
                _refuse(
                    f"node {name!r} names `nested_datasets`, which only a gateway runs.", node=name
                )
            step_kwargs["nested_datasets"] = _names(
                node["nested_datasets"], f"{where}.nested_datasets"
            )
        if "fired_on" in node:
            fired_on = _names(node["fired_on"], f"{where}.fired_on")
            if unknown := sorted(set(fired_on) - set(pipelines)):
                _refuse(
                    f"node {name!r} is fired on {unknown}, which `pipelines` does not declare.",
                    node=name,
                    fired_on=fired_on,
                )
            step_kwargs["fired_on"] = fired_on

        obs_name = opt.get("observation_name")
        if obs_name:
            step_kwargs["observation_name"] = obs_name
        mappings_at = f"{where}.optimizer.observation_mappings"
        mappings = [
            _built(ObservationMapping, mappings_at, **_block(m, mappings_at))
            for m in _items(opt.get("observation_mappings"), mappings_at)
        ]
        if mappings:
            step_kwargs["observation_mappings"] = mappings

        resolved = _registered(
            resolved_schemas, nc.get("schema_family"), nc.get("schema_version"), "resolved_schemas"
        )
        if resolved is not None:
            step_kwargs["output_schema"] = parse_resolved_schema(resolved)
        prompt = _registered(
            resolved_prompts, nc.get("prompt_family"), nc.get("prompt_version"), "resolved_prompts"
        )
        prompt_at = f"{where}.prompt_info"
        if prompt is not None:
            step_kwargs["prompt_info"] = _built(
                NodePromptInfo,
                prompt_at,
                template_variables=_names(prompt.get("template_variables"), prompt_at),
                fields=_names(prompt.get("fields"), prompt_at),
            )
        elif "prompt_info" in node:
            step_kwargs["prompt_info"] = _built(
                NodePromptInfo, prompt_at, **_block(node["prompt_info"], prompt_at)
            )
        # A declared prompt field is open by its declaration: `param_keys` holds config axes alone.
        if (prompt_info := step_kwargs.get("prompt_info")) is not None:
            pk -= set(prompt_info.fields)
            step_kwargs["param_keys"] = pk
        step_kwargs["tunes_llm"] = kind in THINKING_KINDS and (bool(pk) or prompt_info is not None)

        # Read from `config`, the declaration the connector forwards: never a display copy beside the wire copy.
        if "output_schema" not in step_kwargs and isinstance(nc.get("output_schema"), dict):
            step_kwargs["output_schema"] = parse_resolved_schema(
                {"json_schema": nc["output_schema"]}
            )
            # Checked at load: an undeclared field reads "" on every sample, and the run grades NO_RESULT.
            answer_fields = nc.get(ANSWER_FIELDS_KEY)
            props = step_kwargs["output_schema"].json_schema.get("properties") or {}
            if answer_fields is not None and (
                not isinstance(answer_fields, list)
                or not answer_fields
                or len(set(answer_fields)) != len(answer_fields)
                or not set(answer_fields) <= set(props)
            ):
                _refuse(
                    f"node {name!r}: {ANSWER_FIELDS_KEY} {answer_fields!r} is not a list of "
                    f"distinct properties of its output_schema (have: {sorted(props)})",
                    node=name,
                    answer_fields=answer_fields,
                )

        # Schema-driven, never a `param_keys` opt-in; the field NAME stays locked (`SCHEMA_OWNED_FIELDS`).
        out_schema = step_kwargs.get("output_schema")
        described = (
            [description_key(p) for p in description_paths(out_schema.json_schema)]
            if out_schema is not None
            else []
        )
        if described:
            step_kwargs["param_keys"] = pk | set(described)
            step_kwargs["param_types"] = {
                **step_kwargs["param_types"],
                **dict.fromkeys(described, "string"),
            }

        # Synthesized, never connector-declared: whether a request carries a schema is ours to decide.
        # Offered only where the node's door reads it: elsewhere every cell is a 400.
        toggled = step_kwargs["tunes_llm"] and SCHEMA_TOGGLE_PARAM in step_kwargs.get(
            "wire_keys", {SCHEMA_TOGGLE_PARAM}
        )
        if step_kwargs["tunes_llm"]:
            # Types only: outside `param_keys`, so no layer's `narrow` can intersect the row away.
            # `route_order` too: the resolve pins a routed node's host (`pin_default_routes`), so a
            # seed copied off a run's resolved config names it.
            step_kwargs["param_types"] = {
                **step_kwargs["param_types"],
                **({SCHEMA_TOGGLE_PARAM: "string"} if toggled else {}),
                **{k: WELL_KNOWN_PARAM_TYPES[k] for k in (*OUTPUT_CONTRACT_KEYS, "route_order")},
            }
        if toggled:
            modes = [ANSWER_AS_TEXT, ANSWER_AS_JSON] if out_schema else [ANSWER_AS_TEXT]
            # Several graded slots have no prose form: the toggle is pinned to the schema.
            if out_schema and len(nc.get(ANSWER_FIELDS_KEY) or ()) > 1:
                modes = [ANSWER_AS_JSON]
            step_kwargs["param_keys"] = step_kwargs["param_keys"] | {SCHEMA_TOGGLE_PARAM}
            step_kwargs["param_allowed_values"] = {
                **step_kwargs["param_allowed_values"],
                SCHEMA_TOGGLE_PARAM: modes,
            }
            # Operator-facing only: L1 reads this axis through `catalogues::_schema_toggle_block`.
            step_kwargs["param_descriptions"] = {
                SCHEMA_TOGGLE_PARAM: (
                    f"How this node answers: {ANSWER_AS_JSON!r} fills the declared output "
                    f"schema, {ANSWER_AS_TEXT!r} sends no schema and answers in prose."
                ),
                **step_kwargs["param_descriptions"],
            }

        # Refused at load: an axis with no type has no strict wire form, and its widget kind is a guess.
        if untyped := sorted(
            step_kwargs["param_keys"]
            - set(step_kwargs["param_types"])
            - set(step_kwargs["param_allowed_values"])
        ):
            _refuse(
                f"node {name!r}: {untyped} name no type. Declare each in `optimizer.param_types`, "
                "or give it a value in `config`.",
                node=name,
                untyped=untyped,
            )

        parsed[name] = _built(PipelineNode, where, **step_kwargs)

    _check_member_structure(parsed, pipelines)
    schema = _built(
        PipelineSchema,
        "pipeline",
        description=description,
        declared_nodes=list(parsed.values()),
        pipelines=pipelines,
        available_models=available_models,
    )

    # Derived, never read off the manifest: a declared ``view`` is a second roster beside `nodes`.
    descriptions = {name: node.description for name, node in nodes.items() if node is not None}
    view = derive_pipeline_view(parsed, pipelines, descriptions) if parsed else None

    return schema.model_copy(update={"view": view})


def refuse_unreached_prompts(schema: PipelineSchema, *, ships_prompts: bool, dataset: str) -> None:
    """A chain no running node of which declares `prompt_info` sends no prompt anywhere."""
    if schema.prompt_nodes():
        return
    running = list(schema.running)
    raise OperatorInputError(
        f"dataset {dataset!r} ships starting prompts but no running node in {running} "
        f"declares `prompt_info`, so the rendered prompt is dropped before the wire and "
        f"every cell runs with an empty system prompt. An LLM node must declare it, in "
        f"GET /pipeline or in the dataset's `dataset.yaml::pipeline`."
        if ships_prompts
        else f"dataset {dataset!r}: no running node in {running} declares `prompt_info`, and "
        f"this backend sends a node only its prompt, so every candidate scores as the same "
        f"no-skill call and the round reports a tie it never measured. Declare `prompt_info` "
        f"with its `fields` on the node the prompt is meant for.",
        code="pipeline_config_invalid",
    )


def refuse_unplaced_variables(node: PipelineNode, rendered: str, *, dataset: str) -> None:
    """A starting prompt holds a `{{name}}` for each variable its node declares."""
    assert node.prompt_info is not None
    declared = node.prompt_info.template_variables
    if missing := missing_template_vars(rendered, declared, fields=node.prompt_fields):
        raise OperatorInputError(
            f"Dataset {dataset!r} prompt for node {node.name!r} is missing required "
            f"template variables {missing} — the backend injects these by literal "
            f"{{{{name}}}} substitution, so without them the query / research / output "
            f"schema never reach the model. Add the placeholders to "
            f"{dataset}'s origin.yaml under `{node.name}` "
            f"(node declares: {declared}).",
            code="pipeline_config_invalid",
        )


def refuse_unowned_models(params: PipelineParams, schema: PipelineSchema, *, dataset: str) -> None:
    """The dataset owns its task model, never the backend default."""
    for node in schema.running_nodes:
        if node.is_llm and not params.node(node.name).model:
            raise OperatorInputError(
                f"dataset {dataset!r}: LLM node {node.name!r} has no owned model. "
                f"Declare it in the dataset's dataset.yaml::pipeline.nodes.{node.name}.config.model "
                f"— the dataset owns its task model, never the backend default.",
                code="pipeline_config_invalid",
            )
