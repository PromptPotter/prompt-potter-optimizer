"""Rules of the carrier's calls (`domain/pipeline_params.py`): what a call reads back, equals and refuses, and the
contract a reply answers into."""

import copy
from collections.abc import Callable
from typing import Any, cast

import pytest
from factories import PROMPT_INFO, pipeline_schema
from pydantic import ValidationError

from promptpotter.application.datasets.authored import read_dataset_definition
from promptpotter.application.pipeline_resolve import ParamLayers, ServedPipeline, resolved_output_schemas
from promptpotter.config.paths import install_datasets_root
from promptpotter.connectors import CONNECTORS
from promptpotter.domain.pipeline_params import NodeCall, PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.pipeline_schema import (
    ANSWER_AS_JSON,
    ANSWER_AS_TEXT,
    SCHEMA_TOGGLE_PARAM,
    NodeKind,
    PipelineNode,
    PipelineSchema,
    description_key,
)
from promptpotter.infrastructure.store.dataset_access import ResolvedDataset, install_dataset

_DATASETS = install_datasets_root()


def _install(name: str) -> ResolvedDataset:
    return install_dataset(_DATASETS, name)


def _folded(nodes: dict[str, Any], schema: PipelineSchema) -> dict[str, dict[str, Any]]:
    return ParamLayers(schema, {"evolved": nodes}).fold().params.laid_nodes


def test_answering_in_text_sends_no_contract_to_answer_into() -> None:
    definition = read_dataset_definition(_install("justlogic/d234"))
    d234 = None if definition is None else definition.pipeline
    assert d234 is not None
    # TermNorm serves its prompt's fields and no slot: its node template declares the slot.
    served_llm = {"type": "llm", "prompt_info": {"fields": list(PROMPT_INFO.fields)}}
    text_pipeline = ServedPipeline(
        CONNECTORS.get("termnorm"), None, {"nodes": {"llm_only": served_llm}}, frozenset()
    ).over(d234)
    text_schema = parse_pipeline_response(text_pipeline)
    base = {n.name: n.current_config.laid_keys() for n in text_schema.declared_nodes}
    assert {"output_schema", "answer_fields"} <= base["llm_only"].keys(), (
        "the instrument declares no contract — the rest proves nothing"
    )
    assert _folded(base, text_schema) == base, "an unmoved point must hash as it always did"
    chose_text = copy.deepcopy(base)
    chose_text["llm_only"][SCHEMA_TOGGLE_PARAM] = ANSWER_AS_TEXT
    chose_text["llm_only"][description_key("answer")] = "IGNORED"
    folded = _folded(chose_text, text_schema)["llm_only"]
    assert not {"output_schema", "answer_fields", description_key("answer")} & folded.keys(), (
        "a point answering in text still carries the contract it left"
    )
    assert resolved_output_schemas(text_schema, PipelineParams().with_nodes(base))["llm_only"] is not None, (
        "a point answering in the contract was sent none"
    )
    text_point = {**base, "llm_only": {**base["llm_only"], SCHEMA_TOGGLE_PARAM: ANSWER_AS_TEXT}}
    assert resolved_output_schemas(text_schema, PipelineParams().with_nodes(text_point))["llm_only"] is None, (
        "a point answering in TEXT was sent a contract to answer INTO"
    )
    joint_pipeline = copy.deepcopy(text_pipeline)
    joint_pipeline["nodes"]["llm_only"]["config"]["answer_fields"] = ["reasoning", "answer"]
    joint_schema = parse_pipeline_response(joint_pipeline)
    joint_node = joint_schema.get_node("llm_only")
    assert joint_node is not None
    assert joint_schema.param_options(joint_node, SCHEMA_TOGGLE_PARAM) == [ANSWER_AS_JSON], (
        "a node graded on several slots was offered prose, where every field misses"
    )


def test_whatever_the_carrier_builds_reads_back_in_laid_order_and_is_one_call() -> None:
    # One door: each node's keys in laid order; the laid order is the wire's, never the identity.
    as_laid: dict[str, object] = {"prompt": "p", "temperature": 0.2, "model": "m"}
    for built in (
        PipelineParams().with_nodes({"solve": as_laid}).with_steps(["solve"]),
        PipelineParams.model_validate({"steps": ["solve"], "solve": as_laid}),
    ):
        assert PipelineParams.model_validate(built.dump()).dump() == built.dump()
        assert [list(cfg) for cfg in built.laid_nodes.values()] == [list(as_laid)], (
            "the wire sent a node's keys out of their laid order"
        )
    # The laid order is the wire's, never the call's identity: one call laid in two orders is one.
    relaid = dict(reversed(as_laid.items()))
    assert (NodeCall.model_validate(relaid), PipelineParams.model_validate({"solve": relaid})) == (
        NodeCall.model_validate(as_laid),
        PipelineParams.model_validate({"solve": as_laid}),
    ), "two calls with the same keys compared unequal for their laid order"


def test_call_equality_reads_the_fields_alone_however_a_call_was_built() -> None:
    # A copy validates nothing.
    seeded_call = NodeCall.model_validate({"model": "m", "seed": 3})
    for one_call in (
        NodeCall.model_validate({"model": "m"}).model_copy(update={"seed": 3}),
        NodeCall(model="m", seed=3),
        NodeCall.model_validate({"seed": 3, "model": "m"}),
    ):
        assert one_call == seeded_call and one_call.model_copy(update={"seed": 4}) != seeded_call, (
            "two calls with the same fields compared unequal, or a moved field compared equal"
        )
    nulled = PipelineParams.model_validate({"solve": {"model": "m", "seed": None}})
    assert nulled.laid_nodes == PipelineParams.model_validate({"solve": {"model": "m"}}).laid_nodes, (
        "a call laid `seed: null` hashed apart from one laid without it"
    )


def test_no_door_builds_a_mistyped_call_or_a_node_named_for_a_carrier_field() -> None:
    as_laid: dict[str, object] = {"prompt": "p", "temperature": 0.2, "model": "m"}
    for build in (PipelineParams.model_validate, PipelineParams().with_nodes):
        with pytest.raises(ValidationError):
            build({"solve": {"max_tokens": 1024.0}})
    with pytest.raises(ValidationError):
        pipeline_schema(nodes=[PipelineNode(name="steps", tunes_llm=False)])
    # No door builds a node named for a carrier field, the keyword `nodes=` included.
    reserving: tuple[Callable[[], PipelineParams], ...] = (
        lambda: PipelineParams(nodes={"solve": NodeCall.model_validate(as_laid)}),
        lambda: PipelineParams().with_nodes({"nodes": as_laid}),
        lambda: PipelineParams().with_nodes({"steps": as_laid}),
        lambda: PipelineParams.model_validate({"nodes": as_laid}),
    )
    for build_reserved in reserving:
        with pytest.raises(ValidationError):
            build_reserved()


def test_a_nested_fields_description_folds_into_the_contract_it_names() -> None:
    amount_items: dict[str, Any] = {"type": "object", "properties": {"amount": {"type": "string"}}}
    invoice = {"lines": {"type": "array", "items": amount_items}, "total": {"type": "number"}}
    nested = pipeline_schema(
        [
            PipelineNode(
                name="llm_only",
                kind=NodeKind.LLM,
                current_config=NodeCall.model_validate(
                    {"model": "m", "output_schema": {"type": "object", "properties": invoice}}
                ),
                tunes_llm=False,
            )
        ]
    )
    amount = description_key("lines.amount")
    declared = cast(Any, nested.get_node("llm_only")).current_config.laid_keys()
    pp = _folded({"llm_only": {**declared, amount: "Net, in CHF."}}, nested)
    line = pp["llm_only"]["output_schema"]["properties"]["lines"]["items"]["properties"]["amount"]
    assert line["description"] == "Net, in CHF." and amount not in pp["llm_only"], (
        "a nested field's description did not fold into the contract it names"
    )
    assert "description" not in amount_items["properties"]["amount"], (
        "the fold mutated the declared schema it read: the parent individual still holds it"
    )
