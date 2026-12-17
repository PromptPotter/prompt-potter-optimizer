"""EMISSION, not validation; the parse twin is ``schemas.py::build_l1_response_model``, and a rename map the two disagree on fails every parse."""

from collections.abc import Collection, Mapping, Sequence
from typing import Any, NamedTuple, cast

from promptpotter.application.optimizer_contract import llm_nodes
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    BLOCK_ID_INSTRUCTION,
    LAYOUT_SCHEMA_INSTRUCTION,
    LENGTH_BUDGET_TEXT,
    SCHEMA_DESCRIPTION_MAX_CHARS,
    SCHEMA_DESCRIPTIONS_INSTRUCTION,
    SCHEMA_RENAME_INSTRUCTION,
    RecombinationOffer,
)
from promptpotter.application.optimizers.potter.dispatch.injections.registry import LayoutNode
from promptpotter.application.optimizers.potter.dispatch.layout import layout_json_schema
from promptpotter.application.optimizers.potter.dispatch.schemas import (
    L1GenerateOutput,
    L1Variant,
    recombinations_schema,
    rows_bound,
)
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_template import unbounded_arrays, wire_closed
from promptpotter.domain.pipeline_schema import (
    NESTED_PARAM_TYPES,
    SCHEMA_RENAME_PARAM,
    NodeParam,
    NodePromptInfo,
    PipelineNode,
    PipelineSchema,
)


def _inline_refs(node: Any, defs: dict[str, dict[str, Any]]) -> Any:
    """Provider ``response_format`` wants a self-contained schema; the answer shares no dict or list with its inputs."""
    if isinstance(node, dict):
        if "$ref" in node:
            key = node["$ref"].split("/")[-1]
            return _inline_refs(defs[key], defs)
        return {k: _inline_refs(v, defs) for k, v in node.items() if k != "title"}
    if isinstance(node, list):
        return [_inline_refs(v, defs) for v in node]
    return node


def _arm(field: dict[str, Any]) -> dict[str, Any]:
    return cast("dict[str, Any]", next(a for a in field["anyOf"] if a.get("type") != "null"))


def _said(field: dict[str, Any]) -> dict[str, Any]:
    """The field's non-null arm alone, its description kept."""
    return {**_arm(field), **{k: field[k] for k in ("description",) if k in field}}


def effective_l1_field_names(levers: Mapping[str, Any]) -> dict[str, str]:
    """Unconditional: gating on the INNER cycle's own config would emit a rename nothing applied, then score it."""
    return dict(levers.get(SCHEMA_RENAME_PARAM, {}))


def _rename_variant_schema(variant: dict[str, Any], field_names: Mapping[str, str]) -> None:
    props = variant["properties"]
    variant["properties"] = {field_names.get(k, k): v for k, v in props.items()}
    required = variant.get("required")
    if isinstance(required, list):
        variant["required"] = [field_names.get(k, k) for k in required]


_LEVERS = ("layout", SCHEMA_RENAME_PARAM)


def _lever(node: PipelineNode, param: str, *, schema_field_rename: bool) -> dict[str, Any] | None:
    """A lever's wire property, keyed by a CLOSED set so the optimizer edits and never invents; ``None``
    off a node with a layout, for the rename until unlocked, and for a key that is no lever."""
    member = llm_nodes().get(node.name)
    if param not in _LEVERS or not isinstance(member, LayoutNode) or not (param == "layout" or schema_field_rename):
        return None
    if param == "layout":
        return layout_json_schema(member.layout_spec, description=LAYOUT_SCHEMA_INSTRUCTION)
    return {
        "type": "object",
        "description": SCHEMA_RENAME_INSTRUCTION,
        "properties": {f: {"type": "string"} for f in L1Variant.model_fields},
        "additionalProperties": False,
    }


def offers_param(schema: PipelineSchema, node: PipelineNode, param: str, *, schema_field_rename: bool) -> bool:
    """Whether a proposal may set *param* on *node*: an empty menu offers nothing, a lever only
    where `_lever` grafts it; the critique's axes ask it per key, and `param_offers` of every key."""
    if param in _LEVERS:
        return _lever(node, param, schema_field_rename=schema_field_rename) is not None
    return schema.param_options(node, param) != []


class ParamOffer(NamedTuple):
    """A key a proposal may write on a node (`param_offers`)."""

    row: NodeParam
    options: list[str] | None  # its menu (`PipelineSchema.param_options`); `None` on a described key
    prop: dict[str, Any] | None  # its wire property; `None`: a nested key no lever grafts, never on the wire
    described: bool  # an output-schema description, rendered beside the schema it describes


def param_offers(schema: PipelineSchema, *, schema_field_rename: bool) -> dict[str, list[ParamOffer]]:
    """Per node with a movable key, what a proposal may write there, in the order the wire teaches:
    the plain keys sorted, the nested sorted, the described in the node's declared order."""
    out: dict[str, list[ParamOffer]] = {}
    for name, keys in schema.node_param_keys().items():
        node = schema.get_node(name)
        assert node is not None, "node_param_keys reads the declared nodes"
        rows = {
            k: node.param_row(k) for k in keys if offers_param(schema, node, k, schema_field_rename=schema_field_rename)
        }
        nested = sorted(k for k, row in rows.items() if row.json_type in NESTED_PARAM_TYPES)
        described = [k for k in node.description_keys if k in rows]
        out[name] = []
        for key in [*sorted(rows.keys() - {*nested, *described}), *nested, *described]:
            prop: dict[str, Any] | None
            if key in described:
                options = None
                # Stated, never a `maxLength`: `validators.py::l1_prose_within_ceiling` rejects past it.
                prop = {"type": "string", "description": f"At most {SCHEMA_DESCRIPTION_MAX_CHARS} characters."}
            else:
                options = schema.param_options(node, key)
                plain = {"type": "string", "enum": list(options)} if options else {"type": rows[key].json_type}
                prop = _lever(node, key, schema_field_rename=schema_field_rename) if key in nested else plain
            out[name].append(ParamOffer(rows[key], options, prop, described=key in described))
    return out


def _pooled_edit(props: dict[str, Any], locus: str, block_ids: Sequence[str]) -> dict[str, Any]:
    """A whole-field replace by an offered id: `op` and `anchor` are pinned, the id alone decides."""
    return {
        **props,
        "at": {**props["at"], "enum": [locus]},
        "op": {**props["op"], "enum": ["replace"]},
        "anchor": {**props["anchor"], "enum": [""]},
        "text": {**props["text"], "enum": list(block_ids)},
    }


# A field whose panel produced nothing is withdrawn: L1 cannot fill a value space it was not shown.
_FIELD_PANEL: dict[str, str] = {
    "edits": "rendered_prompt",
    "pipeline_overlay": "pipeline_param_catalogue",
    "shots": "demo_pool",
}


def build_l1_response_schema(
    pipeline_schema: PipelineSchema,
    *,
    silent_panels: Collection[str] = (),
    schema_field_rename: bool = False,
    n_variants: int | None = None,
    pooled_fields: Mapping[str, Sequence[str]] | None = None,
    recombination: RecombinationOffer | None = None,
    field_names: Mapping[str, str],
    length_budget: int,
    marked: int,
    k_max: int,
) -> dict[str, Any]:
    """Returns the BARE schema: an envelope nests it where the provider reads no ``type`` and every constraint goes inert.
    ``None`` *recombination* withdraws the field."""
    raw_schema = L1GenerateOutput.model_json_schema()
    defs = raw_schema.pop("$defs", {})
    inlined = _inline_refs(raw_schema, defs)

    # Without `maxItems` an over-generating model is BILLED for every variant the slice then discards.
    if n_variants is not None:
        inlined["properties"]["variants"].update(minItems=n_variants, maxItems=n_variants)
    if recombination is None:
        del inlined["properties"]["recombinations"]
    else:
        inlined["properties"]["recombinations"]["anyOf"] = [recombinations_schema(recombination), {"type": "null"}]

    variant_items = inlined["properties"]["variants"]["items"]
    variant_props = variant_items["properties"]

    pp_properties = _arm(variant_props["pipeline_overlay"])["properties"]

    # The nodes the GRAPH reaches, never the chain alone: an off-chain escalation node is what L4 tunes.
    # No view means no projection to narrow by, never "narrow to nothing".
    reachable = {n.id for n in pipeline_schema.view.nodes} if pipeline_schema.view else None
    for node_name, offered in param_offers(pipeline_schema, schema_field_rename=schema_field_rename).items():
        if reachable is not None and node_name not in reachable:
            continue
        # Field ORDER is what this schema teaches, so the groups emit in `param_offers`' sequence, never one sort.
        param_props = {o.row.key: o.prop for o in offered if o.prop is not None}
        if not param_props:
            continue
        pp_properties[node_name] = {
            "type": "object",
            **({"description": SCHEMA_DESCRIPTIONS_INSTRUCTION} if any(o.described for o in offered) else {}),
            "properties": param_props,
            "additionalProperties": False,
        }

    # The roster's prompt nodes, each by ITS open fields; under `closed` only a field the pool holds.
    prompt_nodes = pipeline_schema.prompt_nodes()
    loci = {
        Locus(n.name, f).name: f
        for n in prompt_nodes
        for f in n.open_prompt_fields
        if pooled_fields is None or pooled_fields.get(f)
    }
    # STRICTER than the parse twin on purpose: tolerated missing at the parse boundary, never OFFERED as `null`.
    if loci:
        # Stated, never a `maxLength`: `children.py::length_failures` refuses past it at the mint.
        stated = LENGTH_BUDGET_TEXT.format(length_budget)
        edits = variant_props["edits"] = {**_said(variant_props["edits"]), "minItems": 1, "description": stated}
        edit = edits["items"]
        if pooled_fields is None:
            edit["properties"]["at"]["enum"] = list(loci)
        else:
            # One branch per locus: a block id is legal only for the field whose pool lists it.
            edits["items"] = {
                "anyOf": [
                    {**edit, "properties": _pooled_edit(edit["properties"], locus, pooled_fields[f])}
                    for locus, f in loci.items()
                ]
            }
            edits["description"] = f"{BLOCK_ID_INSTRUCTION} {stated}"
    else:
        del variant_props["edits"]
    if prompt_nodes:
        # `validators.py::l1_shots_in_demo_pool` refuses the arm past it.
        shot_list = {"type": "array", "items": {"type": "integer"}, "maxItems": k_max}
        _arm(variant_props["shots"])["properties"] = {node.name: shot_list for node in prompt_nodes}
    else:
        del variant_props["shots"]

    for field, panel in _FIELD_PANEL.items():
        if panel in silent_panels:
            variant_props.pop(field, None)

    variant_props["evidence_grounding"] = _said(variant_props["evidence_grounding"])
    # A host may ignore it: `schemas.py::build_l1_response_model` cuts the list at the same bound.
    variant_props["targets_rows"] = {**_said(variant_props["targets_rows"]), "maxItems": rows_bound(marked)}

    # Rename LAST: every key above is addressed by its real field name.
    if field_names:
        _rename_variant_schema(variant_items, field_names)

    return wire_closed(inlined)


# At import, as `schemas.py` checks the other wires: L1's at its smallest legal call (one prompt node, one variant,
# the least rows, one shot, a one-locus recombination), with no array unbounded.
_smallest = build_l1_response_schema(
    PipelineSchema(
        declared_nodes=[PipelineNode(name="n", tunes_llm=False, prompt_info=NodePromptInfo(fields=("f",)))],
        pipelines={"default": ["n"]},
    ),
    n_variants=1,
    recombination=RecombinationOffer(children=1, mains=("a",), ids=("b",), loci=("f",)),
    field_names={},
    length_budget=1,
    marked=2,
    k_max=1,
)
if _open := unbounded_arrays(_smallest):
    raise RuntimeError(f"The L1 response schema sends arrays with no `maxItems`: {_open}")
del _smallest, _open
