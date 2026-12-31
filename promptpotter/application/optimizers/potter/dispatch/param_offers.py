"""The settings a reply of `l1_generate`'s may write."""

from typing import NamedTuple

from promptpotter.domain.pipeline_schema import NESTED_PARAM_TYPES, NodeParam, PipelineNode, PipelineSchema


def offers_param(schema: PipelineSchema, node: PipelineNode, param: str) -> bool:
    """Whether a proposal may set *param* on *node*: a nested key only where its node states its schema, any other where
    its menu is not empty; the critique's axes ask it per key, and `param_offers` of every key."""
    row = node.param_row(param)
    if row.json_type in NESTED_PARAM_TYPES:
        return row.value_schema is not None
    return schema.param_options(node, param) != []


class ParamOffer(NamedTuple):
    """A key a proposal may write on a node (`param_offers`)."""

    row: NodeParam
    options: list[str] | None  # its menu (`PipelineSchema.param_options`); `None` on a described key
    described: bool  # an output-schema description, rendered beside the schema it describes


def param_offers(schema: PipelineSchema) -> dict[str, list[ParamOffer]]:
    """Per running node with a movable key, what a proposal may write there: the plain keys sorted, the nested sorted,
    the described in the node's declared order. An off-chain node a walk fires is running: it is what L4 tunes."""
    out: dict[str, list[ParamOffer]] = {}
    for name, keys in schema.node_param_keys().items():
        node = schema.get_node(name)
        assert node is not None, "node_param_keys reads the declared nodes"
        rows = {k: node.param_row(k) for k in keys if offers_param(schema, node, k)}
        if not rows or name not in schema.running:
            continue
        nested = sorted(k for k, row in rows.items() if row.json_type in NESTED_PARAM_TYPES)
        described = [k for k in node.description_keys if k in rows]
        out[name] = [
            *(
                ParamOffer(rows[key], schema.param_options(node, key), described=False)
                for key in (*sorted(rows.keys() - {*nested, *described}), *nested)
            ),
            *(ParamOffer(rows[key], None, described=True) for key in described),
        ]
    return out
