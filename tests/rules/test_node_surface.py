"""Rules of the node surface (`domain/pipeline_schema.py`, `domain/round_audit.py`): the axis, the
authored contract and the audit block it serves."""

from typing import Any

import pytest
from pydantic import ValidationError

from promptpotter.domain.draft_edit import NodeOutputEdit
from promptpotter.domain.pipeline_schema import ModelCapability, NodeConfigParam, PipelineGraph, PipelineSchema
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.round_audit import build_node_block
from promptpotter.domain.spend import TokenAccount


def test_an_axis_flags_each_value_against_its_nodes_served_model() -> None:
    # the ladder the model answers (None: unknown) -> (value, inert, user_added) in drawn order
    effort = NodeConfigParam(
        key="reasoning_effort",
        value="low",
        kind="enum",
        role="effort",
        pickable="any",
        options=["low", "medium"],
        permitted=["low", "added"],
    )
    model = NodeConfigParam(key="model", value="m", kind="model", options=["m"], pickable="any")
    table: list[tuple[list[str] | None, list[tuple[str, int, int]]]] = [
        (["low", "high"], [("low", 0, 0), ("high", 0, 0), ("added", 1, 1), ("medium", 1, 0)]),
        (None, [("low", 0, 0), ("medium", 0, 0), ("added", 0, 1)]),
    ]
    for ladder, drawn in table:
        caps = ModelCapability(model="m", provider="", reasoning_efforts=ladder, reasoning_note="", source="t")
        rows = PipelineGraph.of(PipelineSchema(), {"n": [model, effort]}, {"": {"m": caps}}).node_config_schema["n"]
        assert [(a.value, a.inert, a.user_added) for a in rows[1].axis] == drawn, ladder


def test_an_authored_contract_is_closed_by_the_server_and_an_open_one_refused() -> None:
    leaf = {"type": "string", "description": ""}
    nested = {"type": "object", "properties": {"a": leaf}}
    sent = {"type": "object", "properties": {"r": leaf, "n": {"type": "array", "items": nested}}}
    held = NodeOutputEdit(node="n", output_schema=sent).output_schema
    inner = held["properties"]["n"]["items"]
    for obj in (held, inner):
        assert obj["required"] == list(obj["properties"]) and obj["additionalProperties"] is False
    for refused in (
        {**nested, "additionalProperties": True},
        {"type": "object", "properties": {"x": {"type": "integer"}}},
        {"type": "object", "properties": {"x": {"description": "untyped"}}},
    ):
        with pytest.raises(ValidationError):
            NodeOutputEdit(node="n", output_schema=refused)


def test_an_audit_block_serves_the_asked_model_and_a_total_only_where_usage_was_reported() -> None:
    # (config, echo, usage) -> (asked_model, tokens_total)
    said = TokenAccount(input=7, output=5)
    table: list[tuple[dict[str, Any], str | None, TokenAccount | None, str, int | None]] = [
        ({"model": "m:nitro"}, "m", said, "m:nitro", 12),
        ({}, "m", said, "m", 12),
        ({"model": "m"}, None, None, "m", None),
        ({}, None, None, "", None),
    ]
    for config, echo, usage, asked, total in table:
        payload = {"config": config, "model": echo}
        block = build_node_block(LLMCallRecord(node="l1", usage=usage, payload=payload))
        assert (block.asked_model, block.tokens_total) == (asked, total), config
