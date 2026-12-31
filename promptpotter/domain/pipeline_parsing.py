from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple, NoReturn

from pydantic import BaseModel, TypeAdapter, ValidationError

from promptpotter.domain.bank import Bank
from promptpotter.domain.layer_fold import Laid, Lay, Layer, fold_layers
from promptpotter.domain.optimizer_template import PROMPT_FIELDS, OptimizerPromptTemplate
from promptpotter.domain.pipeline_manifest import NodeOptimizerBlock, PipelineManifest
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams, resolved_key
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_JSON,
    ANSWER_AS_TEXT,
    ANSWER_FIELDS_KEY,
    DEFAULT_PIPELINE,
    JSON_TYPES,
    MEMBER_KINDS,
    OUTPUT_CONTRACT_KEYS,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_TOGGLE_PARAM,
    THINKING_KINDS,
    NodeKind,
    NodeOutputSchema,
    NodePromptInfo,
    NodeRole,
    PipelineNode,
    PipelineSchema,
    PipelineView,
    PipelineViewEdge,
    PipelineViewNode,
    ViewKind,
    json_type_admits,
    param_arm,
    typed_arm,
)
from promptpotter.domain.search_point import braced, missing_template_vars, unfilled
from promptpotter.shared.errors import REFUSED_BY, InputAuthor, PlainAct

# Typed, not inferred from a value: the call keys, the prompt fields and the output contract, which
# must resolve on a node declaring NO schema.
WELL_KNOWN_PARAM_TYPES: dict[str, str] = {
    **{
        key: typed_arm(TypeAdapter(f.annotation).json_schema(), {}).json_type
        for key, f in NodeCall.model_fields.items()
    },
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


def _refuse(message: str, *, author: InputAuthor, acts: tuple[PlainAct, ...] = (), **details: Any) -> NoReturn:
    raise REFUSED_BY[author](message, code="pipeline_config_invalid", details=details, next_acts=acts)


def _block(value: object, where: str, *, author: InputAuthor) -> Mapping[str, Any]:
    """An absent block is empty; a present one that is no mapping is refused where it stands."""
    if value is None:
        return {}
    if isinstance(value, Mapping):
        return value
    _refuse(f"`{where}` is {type(value).__name__}, not a mapping.", at=where, author=author)


def _items(value: object, where: str, *, author: InputAuthor) -> list[object]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    _refuse(f"`{where}` is {type(value).__name__}, not a list.", at=where, author=author)


def _names(value: object, where: str, *, author: InputAuthor) -> list[str]:
    items = _items(value, where, author=author)
    if all(isinstance(item, str) for item in items):
        return [str(item) for item in items]
    _refuse(f"`{where}` must list names only.", at=where, author=author)


def _built[M: BaseModel](model: type[M], where: str, author: InputAuthor, /, **fields: Any) -> M:
    try:
        return model(**fields)
    except ValidationError as exc:
        _refuse(f"`{where}` does not parse as {model.__name__}: {exc}", at=where, author=author)


def _node_kind(name: str, raw: object, *, author: InputAuthor) -> NodeKind | None:
    if raw is None or raw == "":
        return None
    if isinstance(raw, str):
        try:
            return NodeKind(raw)
        except ValueError:
            pass
    _refuse(
        f"node {name!r} declares type {raw!r}, which is not a node kind. One of: "
        f"{', '.join(sorted(k.value for k in NodeKind))}.",
        node=name,
        declared_type=str(raw),
        author=author,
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
    nodes: Mapping[str, PipelineNode], pipelines: Mapping[str, Sequence[str]], descriptions: Mapping[str, str]
) -> PipelineView:
    declared = list(nodes)
    chain = [n for n in (pipelines.get(DEFAULT_PIPELINE) or declared) if n in nodes]
    in_chain = set(chain)
    others = sorted(
        (name, [s for s in seq if s in nodes]) for name, seq in pipelines.items() if name != DEFAULT_PIPELINE
    )
    # Sharing no step with the chain makes a pipeline a PHASE, drawn ahead of it; sharing steps, an ALTERNATIVE.
    spine = [*(s for _n, seq in others if not (set(seq) & in_chain) for s in seq), *chain]
    rank_of = {name: i for i, name in enumerate(spine)}
    placed: dict[str, tuple[int, int]] = {n: (0, i) for i, n in enumerate(spine)}

    # Shortest first: an alternative re-running another's steps is the deeper, so length is containment.
    ordered = sorted(((name, seq) for name, seq in others if set(seq) & in_chain), key=lambda kv: (len(kv[1]), kv[0]))
    depth = 0
    introduced: list[tuple[list[str], list[str]]] = []
    for _name, seq in ordered:
        fresh = [s for s in seq if s not in placed]
        if not fresh:
            continue
        depth += 1
        for step in fresh:
            following = seq[seq.index(step) + 1 :]
            placed[step] = (depth, next((rank_of[t] for t in following if t in rank_of), max(len(spine) - 1, 0)))
        introduced.append((fresh, seq))

    view_nodes = [PipelineViewNode(id="input", kind="io", rank=-1)]
    for name, (tier, rank) in sorted(placed.items(), key=lambda kv: kv[1]):
        view_nodes.append(
            PipelineViewNode(
                id=name, description=descriptions[name], kind=_derive_node_kind(nodes[name]), tier=tier, rank=rank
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


def parse_resolved_schema(resolved: Mapping[str, Any], *, author: InputAuthor) -> NodeOutputSchema:
    """``fields`` order is the generation order; an empty ``description`` is a searchpoint, not an absence."""
    json_schema = dict(_block(resolved.get("json_schema"), "json_schema", author=author))
    props = _block(json_schema.get("properties"), "json_schema.properties", author=author)
    fields = _names(resolved.get("fields"), "fields", author=author) or list(props)
    if props and set(fields) != set(props):
        _refuse(
            f"output schema `fields` {fields} does not name exactly the schema's "
            f"properties {list(props)} — the order declaration must cover the schema",
            fields=fields,
            properties=list(props),
            author=author,
        )
    if props and list(props) != fields:
        json_schema = {**json_schema, "properties": {f: props[f] for f in fields}}
    return _built(NodeOutputSchema, "output_schema", author, fields=fields, json_schema=json_schema)


def _registered(
    registry: Mapping[str, object], key: str, where: str, *, node: str, author: InputAuthor
) -> Mapping[str, Any]:
    """The entry *key* names in *registry*, refused where none is registered: a node naming a family nothing
    resolves would parse as declaring none."""
    if (entry := registry.get(key)) is None:
        _refuse(
            f"node {node!r} names {key!r}, which `{where}` does not register.", node=node, family=key, author=author
        )
    return _block(entry, f"{where}.{key}", author=author)


def _infer_param_types(declared: dict[str, str], param_keys: list[str], node_config: NodeCall) -> dict[str, str]:
    """Covers config-only keys too: a fork's setup renders them, so their widget kind must resolve."""
    laid = node_config.laid_keys()
    config_only = [k for k in laid if k not in param_keys]
    for param in (*param_keys, *config_only):
        if param in declared:
            continue
        if param in WELL_KNOWN_PARAM_TYPES:
            declared[param] = WELL_KNOWN_PARAM_TYPES[param]
            continue
        # The first type admitting its value, in `JSON_TYPES`' order.
        if param in laid and (typed := [t for t in JSON_TYPES if json_type_admits(t, laid[param])]):
            declared[param] = typed[0]
    return declared


def _check_member_structure(
    parsed: Mapping[str, PipelineNode], pipelines: Mapping[str, Sequence[str]], *, author: InputAuthor
) -> None:
    def kind(name: str) -> NodeKind | None:
        node = parsed.get(name)
        return node.kind if node is not None else None

    if not any(node.kind in MEMBER_KINDS for node in parsed.values()):
        return
    for pipeline, steps in pipelines.items():
        for i, step in enumerate(steps):
            if kind(step) is NodeKind.ELIMINATOR and not any(kind(s) is NodeKind.SAMPLER for s in steps[:i]):
                _refuse(
                    f"pipeline {pipeline!r}: eliminator {step!r} has no sampler before it — a cut "
                    "decides between blocks, and only a sampler cuts the panel into blocks.",
                    pipeline=pipeline,
                    eliminator=step,
                    author=author,
                )


def parse_pipeline_response(data: dict[str, Any]) -> PipelineSchema:
    """A backend's declaration, as served: what refuses is its answer (`BackendAnswerError`)."""
    return _declaration(data, author=InputAuthor.BACKEND)


def parse_dataset_declaration(data: dict[str, Any]) -> PipelineSchema:
    """A declaration with a dataset's layer laid on: once its served layer parsed alone, what refuses is the
    operator's input."""
    return _declaration(data, author=InputAuthor.OPERATOR)


def _declaration(data: dict[str, Any], *, author: InputAuthor) -> PipelineSchema:
    """The declaration UNWRAPPED; one naming no ``nodes`` is refused, since every measurement is keyed on them."""
    if "nodes" not in data:
        _refuse(
            "The pipeline declaration names no `nodes`: every measurement is keyed on them.",
            declared_keys=sorted(map(str, data)),
            author=author,
        )
    config = strip_lone_surrogates(data)
    if not isinstance(description := config.get("description"), str | None):
        _refuse(f"`description` is {type(description).__name__}, not text.", at="description", author=author)
    nodes = {
        n: _wire_node(n, node, author=author) for n, node in _block(config["nodes"], "nodes", author=author).items()
    }
    return _parsed(
        nodes,
        _block(config.get("pipelines"), "pipelines", author=author),
        _block(config.get("resolved_schemas"), "resolved_schemas", author=author),
        _block(config.get("resolved_prompts"), "resolved_prompts", author=author),
        description or "",
        _names(config.get("available_models"), "available_models", author=author),
        author=author,
    )


class _Node(NamedTuple):
    kind: NodeKind | None
    optimizer: NodeOptimizerBlock
    config: NodeCall
    description: str
    # The keys only a connector's declaration carries (`node_role`, `accepts`, `prompt_info`, …).
    wire: Mapping[str, Any]


def _wire_node(name: str, declared: object, *, author: InputAuthor) -> _Node | None:
    if not declared:
        return None
    node = _block(declared, at := f"nodes.{name}", author=author)
    opt = _built(
        NodeOptimizerBlock, f"{at}.optimizer", author, **_block(node.get("optimizer"), f"{at}.optimizer", author=author)
    )
    config = _built(NodeCall, f"{at}.config", author, **_block(node.get("config"), f"{at}.config", author=author))
    return _Node(
        _node_kind(name, node.get("type"), author=author), opt, config, str(node.get("description") or ""), node
    )


def parse_manifest(manifest: PipelineManifest, schemas: Mapping[str, object], menu: Sequence[str]) -> PipelineSchema:
    """*menu* is what its nodes are offered (`registry.py::menu`). Each prompt a manifest resolves is an `OptimizerPromptTemplate`, so its loci are that class's. Of a row's
    `optimizer` block the menus of its other keys alone are this schema's: `param_keys`, and a menu on one, are what an
    OUTER run may write."""
    fields = list(OptimizerPromptTemplate.RENDER_ORDER)
    prompts = {key: {"fields": fields} for key in manifest.resolved_prompts}
    nodes = {
        n: _Node(node.type, NodeOptimizerBlock(param_allowed_values=menus), config, node.description or "", {})
        for n, node in manifest.nodes.items()
        for block in [node.optimizer or NodeOptimizerBlock()]
        for menus in [
            {k: menu for k, menu in (block.param_allowed_values or {}).items() if k not in (block.param_keys or ())}
        ]
        for config in [NodeCall.model_validate(strip_lone_surrogates(node.config.laid_keys()))]
    }
    return _parsed(nodes, manifest.pipelines, schemas, prompts, "", list(menu), author=InputAuthor.OPERATOR)


def _parsed(
    nodes: Mapping[str, _Node | None],
    declared_pipelines: Mapping[str, object],
    resolved_schemas: Mapping[str, object],
    resolved_prompts: Mapping[str, object],
    description: str,
    available_models: list[str],
    *,
    author: InputAuthor,
) -> PipelineSchema:
    pipelines = {DEFAULT_PIPELINE: list(nodes)} | {
        name: _names(steps, f"pipelines.{name}", author=author) for name, steps in declared_pipelines.items()
    }

    # The chain stays `pipelines["default"]` alone, which keeps `active_steps` and `sp_hash` facts about the round.
    parsed: dict[str, PipelineNode] = {}
    for name, declared_node in nodes.items():
        if declared_node is None:
            continue
        where, (kind, opt, call, _, node) = f"nodes.{name}", declared_node
        nc = call.laid_keys()
        pk = set(named := opt.param_keys or [])
        # Refused, not filtered downstream: a key left in EITHER block becomes a row on every surface.
        if kind is NodeKind.GATEWAY and (declared := sorted(set(nc) | pk)):
            _refuse(
                f"node {name!r} is a gateway ({kind.value}): it runs another pipeline, so its "
                f"tunables belong to that pipeline and it declares none of its own. Remove "
                f"{declared} from its `config` / `optimizer.param_keys`.",
                node=name,
                kind=kind.value,
                declared_keys=declared,
                author=author,
            )

        descriptions = dict(opt.param_descriptions or {})
        allowed = dict(opt.param_allowed_values or {})
        schemas = dict(opt.param_schemas or {})
        stated = dict(opt.param_types or {})
        # Refused at load: a stated schema's typed arm IS the key's type, so it holds one and agrees with `param_types`.
        arms = {k: arm for k, s in schemas.items() if (arm := param_arm(s)) is not None}
        if clash := sorted(
            k for k in schemas if k not in arms or stated.get(k, arms[k].json_type) != arms[k].json_type
        ):
            _refuse(
                f"node {name!r}: the `optimizer.param_schemas` of {clash} state no one type, or one its "
                "`optimizer.param_types` contradicts.",
                node=name,
                mistyped=clash,
                author=author,
            )
        types = _infer_param_types({k: arm.json_type for k, arm in arms.items()} | stated, named, call)
        step_kwargs: dict[str, Any] = {
            "name": name,
            "kind": kind,
            "role": node.get("node_role") or None,
            "current_config": call,
            "spend_bound": node.get("spend_bound"),
        }
        if "accepts" in node:
            step_kwargs["wire_keys"] = frozenset({*nc, *pk, *_names(node["accepts"], where, author=author)})
        if "nested_datasets" in node:
            if kind is not NodeKind.GATEWAY:
                _refuse(f"node {name!r} names `nested_datasets`, which only a gateway runs.", node=name, author=author)
            step_kwargs["nested_datasets"] = _names(node["nested_datasets"], f"{where}.nested_datasets", author=author)
        if "fired_on" in node:
            fired_on = _names(node["fired_on"], f"{where}.fired_on", author=author)
            if unknown := sorted(set(fired_on) - set(pipelines)):
                _refuse(
                    f"node {name!r} is fired on {unknown}, which `pipelines` does not declare.",
                    node=name,
                    fired_on=fired_on,
                    author=author,
                )
            step_kwargs["fired_on"] = fired_on

        if opt.observation_name:
            step_kwargs["observation_name"] = opt.observation_name
        if opt.observation_mappings:
            step_kwargs["observation_mappings"] = opt.observation_mappings

        if schema_key := resolved_key(call.schema_family, call.schema_version):
            resolved = _registered(resolved_schemas, schema_key, "resolved_schemas", node=name, author=author)
            step_kwargs["output_schema"] = parse_resolved_schema(resolved, author=author)
        prompt_key = resolved_key(call.prompt_family, call.prompt_version)
        prompt = (
            None
            if prompt_key is None
            else _registered(resolved_prompts, prompt_key, "resolved_prompts", node=name, author=author)
        )
        prompt_at = f"{where}.prompt_info"
        if prompt is not None:
            step_kwargs["prompt_info"] = _built(
                NodePromptInfo,
                prompt_at,
                author,
                template_variables=_names(prompt.get("template_variables"), prompt_at, author=author),
                fields=_names(prompt.get("fields"), prompt_at, author=author),
            )
        elif "prompt_info" in node:
            step_kwargs["prompt_info"] = _built(
                NodePromptInfo, prompt_at, author, **_block(node["prompt_info"], prompt_at, author=author)
            )
        # A declared prompt field is open by its declaration: `param_keys` holds config axes alone.
        if (prompt_info := step_kwargs.get("prompt_info")) is not None:
            pk -= set(prompt_info.fields)
        tunes_llm = kind in THINKING_KINDS and (bool(pk) or prompt_info is not None)

        # Read from `config`, the declaration the connector forwards: never a display copy beside the wire copy.
        if "output_schema" not in step_kwargs and isinstance(nc.get("output_schema"), dict):
            step_kwargs["output_schema"] = parse_resolved_schema({"json_schema": nc["output_schema"]}, author=author)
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
                    author=author,
                )

        # Schema-driven, never a `param_keys` opt-in; the field NAME stays locked (`SCHEMA_OWNED_FIELDS`).
        out_schema = step_kwargs.get("output_schema")
        described = [] if out_schema is None else out_schema.description_keys
        pk |= set(described)
        types |= dict.fromkeys(described, "string")

        # Synthesized, never connector-declared: whether a request carries a schema is ours to decide.
        # Offered only where the node's door reads it: elsewhere every cell is a 400.
        toggled = tunes_llm and SCHEMA_TOGGLE_PARAM in step_kwargs.get("wire_keys", {SCHEMA_TOGGLE_PARAM})
        if tunes_llm:
            # Types only: outside `param_keys`, so no layer's `narrow` can intersect the row away.
            # `route_order` too: the resolve pins a routed node's host (`pin_default_routes`), so a
            # seed copied off a run's resolved config names it.
            types |= {SCHEMA_TOGGLE_PARAM: "string"} if toggled else {}
            types |= {k: WELL_KNOWN_PARAM_TYPES[k] for k in (*OUTPUT_CONTRACT_KEYS, "route_order")}
        if toggled:
            modes = [ANSWER_AS_TEXT, ANSWER_AS_JSON] if out_schema else [ANSWER_AS_TEXT]
            # Several graded slots have no prose form: the toggle is pinned to the schema.
            if out_schema and len(nc.get(ANSWER_FIELDS_KEY) or ()) > 1:
                modes = [ANSWER_AS_JSON]
            pk.add(SCHEMA_TOGGLE_PARAM)
            allowed[SCHEMA_TOGGLE_PARAM] = modes
            # Operator-facing only: L1 reads this axis through `catalogues::_schema_toggle_block`.
            descriptions = {
                SCHEMA_TOGGLE_PARAM: (
                    f"How this node answers: {ANSWER_AS_JSON!r} fills the declared output "
                    f"schema, {ANSWER_AS_TEXT!r} sends no schema and answers in prose."
                ),
                **descriptions,
            }

        # Refused at load: an axis with no type has no strict wire form, and its widget kind is a guess.
        if untyped := sorted(pk - set(types) - set(allowed)):
            _refuse(
                f"node {name!r}: {untyped} name no type. Declare each in `optimizer.param_types`, "
                "or give it a value in `config`.",
                node=name,
                untyped=untyped,
                author=author,
            )

        parsed[name] = _built(
            PipelineNode,
            where,
            author,
            **step_kwargs,
            params={
                key: {
                    "json_type": types.get(key),
                    "description": descriptions.get(key),
                    "allowed": allowed.get(key),
                    "open": key in pk,
                    "value_schema": schemas.get(key),
                }
                for key in dict.fromkeys([*allowed, *types, *descriptions, *sorted(pk)])
            },
            tunes_llm=tunes_llm,
        )

    _check_member_structure(parsed, pipelines, author=author)
    schema = _built(
        PipelineSchema,
        "pipeline",
        author,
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
    _refuse(
        f"dataset {dataset!r} ships starting prompts but no running node in {running} declares `prompt_info`, so the "
        "rendered prompt is dropped before the wire and every cell runs with an empty system prompt. An LLM node must "
        "declare it, in GET /pipeline or in the dataset's `dataset.yaml::pipeline`."
        if ships_prompts
        else f"dataset {dataset!r}: no running node in {running} declares `prompt_info`, and this backend sends a node "
        "only its prompt, so every candidate scores as the same no-skill call and the round reports a tie it never "
        "measured. Declare `prompt_info` with its `fields` on the node the prompt is meant for.",
        author=InputAuthor.OPERATOR,
    )


def refuse_unplaced_variables(node: PipelineNode, rendered: str, *, whose: str, bank: Bank | None) -> None:
    """A starting prompt holds each `{{name}}` its node declares, and none that nothing fills (`Bank.names_on`)."""
    assert node.prompt_info is not None
    declared = node.prompt_info.template_variables
    if missing := missing_template_vars(rendered, declared, fields=node.prompt_fields):
        _refuse(
            f"{whose} prompt for node {node.name!r} is missing required template variables {missing} — the backend "
            "injects these by literal {{name}} substitution, so without them the query / research / output schema never "
            f"reach the model. Add the placeholders to its `{node.name}` (node declares: {declared}).",
            author=InputAuthor.OPERATOR,
        )
    if bank is not None and (unknown := unfilled(rendered, bank.names_on(declared))):
        _refuse(
            f"{whose} prompt for node {node.name!r} names {braced(unknown)}, which nothing fills. It may name "
            f"{braced(bank.names_on(declared))}, and a column once its dataset keeps it, never the right answer's. Braces "
            "meant as text take a space between them: { {name} }.",
            author=InputAuthor.OPERATOR,
        )


def refuse_unowned_models(params: PipelineParams, schema: PipelineSchema, *, bare: str) -> None:
    """A model is named by its dataset or its setup, never the backend's default. *bare*: a connector bringing none."""
    for node in schema.running_nodes:
        if node.is_llm and not params.node(node.name).model:
            said = f"LLM node {node.name!r} has no model: one has to be named."
            if bare:
                said += f" For a plain prompt, delete `connector: {bare}` from dataset.yaml: the default brings one."
            names = {"model": "MODEL", "provider": "PROVIDER"}.items()
            acts = tuple(PlainAct(field=f"config.pipeline_overlay.{node.name}.{key}", value=v) for key, v in names)
            _refuse(said, author=InputAuthor.OPERATOR, acts=acts)
