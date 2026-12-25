import copy
from collections.abc import Mapping
from typing import Any, Literal

from promptpotter.domain.layer_fold import Laid, Lay, Layer, Rule, fold_layers, patch_between
from promptpotter.domain.pipeline_params import WHO_ANSWERS_KEYS, NodeCall, PipelineParams, call_rule
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_TEXT,
    OUTPUT_CONTRACT_KEYS,
    SCHEMA_TOGGLE_PARAM,
    NodeSearchNarrowing,
    PipelineNode,
    PipelineSchema,
    described_field,
    description_path,
    pickable,
    runs_at,
)

# What a steer outside its permitted set meets (decisions.md § 0005): `campaign.babysit` caps its cells at B.
SteerOutside = Literal["babysat", "refused"]
SteerVerdict = Literal["clean", SteerOutside]


def node_rule(schema: PipelineSchema) -> Rule:
    """A node document's rule: each node a call, an ``object`` param *schema* declares laid key by key."""

    def rule(at: tuple[str, ...]) -> Laid:
        node = schema.get_node(at[0]) if len(at) == 2 else None
        typed = node is not None and node.param_row(at[1]).json_type == "object"
        return Laid(Lay.KEYS) if typed else call_rule(at)

    return rule


def overlaid(
    params: PipelineParams, overlay: Mapping[str, Mapping[str, Any]], schema: PipelineSchema
) -> PipelineParams:
    """*overlay* laid over *params*' nodes; a node *schema* does not declare refuses."""
    if undeclared := sorted(overlay.keys() - {n.name for n in schema.declared_nodes}):
        raise ValueError(f"an overlay names undeclared nodes {undeclared}")
    layers = [Layer("node", params.laid_nodes), Layer("node", overlay)]
    return params.with_nodes(fold_layers(node_rule(schema), layers).document) if overlay else params


def runs_or_default(node: PipelineNode, key: str, laid: Mapping[str, object]) -> object:
    """`runs_at`, else the default *node* declares for *key*; ``None`` where neither says one."""
    runs = runs_at(node, key, laid)
    return (node.param_row(key).value_schema or {}).get("default") if runs is None else runs


def moved_writes(
    params: PipelineParams, overlay: Mapping[str, Mapping[str, object]], schema: PipelineSchema
) -> dict[str, dict[str, object]]:
    """*overlay* less each value its node runs already under *params*, an ``object`` param's key by key; every node
    stays, emptied or not, and what *schema* does not declare passes as written."""
    rule = node_rule(schema)
    out: dict[str, dict[str, object]] = {}
    for name, written in overlay.items():
        held: dict[str, object] = params.node(name).laid_keys()
        if (node := schema.get_node(name)) is not None:
            for key in written.keys() - held.keys():
                if (runs := runs_or_default(node, key, held)) is not None:
                    held[key] = runs
        laid = fold_layers(rule, [Layer("node", {name: held}), Layer("node", {name: written})]).document
        moved = patch_between(rule, held, laid[name], name)
        # The lay clears a route its new model did not name: the overlay's own keys alone are its writes.
        out[name] = {key: moved[key] for key in written if key in moved}
    return out


def overlay_is_locked_axis_only(overlay: Mapping[str, NodeCall]) -> bool:
    """Gates the C0 inherit. :data:`WHO_ANSWERS_KEYS`, not the forbidden subset, which misses a model-only steer."""
    keys = [k for call in overlay.values() for k in call.laid_keys()]
    return bool(keys) and all(k in WHO_ANSWERS_KEYS for k in keys)


def permitted_models_from_narrowing(narrowing: Mapping[str, NodeSearchNarrowing]) -> dict[str, list[str]]:
    return {
        node: list(block.param_allowed_values["model"])
        for node, block in narrowing.items()
        if "model" in block.param_allowed_values
    }


def steers_disallowed_model(
    narrowing: Mapping[str, NodeSearchNarrowing], overlay: Mapping[str, Mapping[str, Any]] | None
) -> bool:
    """The babysit trigger: *overlay* moves a key past what a bound steer may pick, a model past
    its node's permitted list (:func:`permitted_models_from_narrowing`, which a surface naming that
    list serves); a ``null`` clears, and moves nothing past either."""
    permitted = permitted_models_from_narrowing(narrowing)
    return any(
        (pick := pickable(key, steer_bound=True)) == "none"
        or (pick == "permitted" and value not in permitted.get(node, ()))
        for node, cfg in (overlay or {}).items()
        for key, value in cfg.items()
        if value is not None
    )


def normalize_model_id(model: str) -> str:
    """``:nitro`` picks a HOST, and every host of one model takes the same parameters."""
    return model.split(":", 1)[0].strip().lower()


def pinned_route(
    model: object, route_order: object, provider: str | None, routes: Mapping[str, Mapping[str, list[str]]]
) -> list[str] | None:
    """The host a node left to the gateway gets; an explicit ``route_order``, ``[]`` included, opts out."""
    if route_order is not None or not isinstance(model, str):
        return None
    route = routes.get(str(provider), {}).get(normalize_model_id(model))
    return None if route is None else list(route)


def pin_default_routes(pp: PipelineParams, schema: PipelineSchema) -> PipelineParams:
    """Before the key: a node left to the gateway's choice of host is keyed as the host it gets, where its
    connector asks for one."""
    out = dict(pp.nodes)
    for node, cfg in pp.nodes.items():
        declared = schema.get_node(node)
        provider = cfg.provider or (declared.provider if declared else None)
        route = pinned_route(cfg.model, cfg.route_order, provider, schema.default_routes)
        if route and schema.sends(node, "route_order", provider):
            out[node] = cfg.model_copy(update={"route_order": route})
    return pp.with_nodes(out)


def output_contract(laid: Mapping[str, Mapping[str, object]], schema: PipelineSchema) -> dict[str, dict[str, object]]:
    """The `output_contract` param layer over the nodes *laid* so far: each description key is
    cleared into the output schema it describes. The toggle is read, never WRITTEN: an unmoved
    node keeps a byte-identical payload, and so its banked hash."""
    patch: dict[str, dict[str, object]] = {}
    for node, cfg in laid.items():
        descriptions = {p: text for key, text in cfg.items() if (p := description_path(key))}
        # In text, BOTH keys go: `answer_fields` read off a slotless response is "" (NO_RESULT).
        in_text = cfg.get(SCHEMA_TOGGLE_PARAM) == ANSWER_AS_TEXT
        cleared: dict[str, object] = {
            key: None for key in cfg if description_path(key) is not None or (in_text and key in OUTPUT_CONTRACT_KEYS)
        }
        if cleared:
            patch[node] = cleared
        declared = cfg.get("output_schema")
        if not isinstance(declared, dict) and (resolved := schema.get_node(node)):
            declared = resolved.output_schema.json_schema if resolved.output_schema else None
        if in_text or not descriptions or not isinstance(declared, dict) or not declared:
            continue
        # A copy: the declared schema is the node's or the registry's.
        patch[node]["output_schema"] = out_schema = copy.deepcopy(declared)
        for path, text in descriptions.items():
            field = described_field(out_schema, path)
            if field is not None and isinstance(text, str) and text.strip():
                field["description"] = text
    return patch
