"""One model call answers each row, made here through the client every optimizer's call goes by."""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic import RootModel

from promptpotter.connectors.protocol import Connector, cell_envelope_of
from promptpotter.domain.bank import Sample
from promptpotter.domain.connector import InProcessWorkload, PricedPair
from promptpotter.domain.failures import ReplyParseError
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.pipeline_params import CALL_CONFIG_KEYS, PARAM_SCOPE_KEYS, NodeCall, PipelineParams
from promptpotter.domain.pipeline_schema import (
    ANSWER_FIELDS_KEY,
    DEFAULT_PIPELINE,
    OUTPUT_CONTRACT_KEYS,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_TOGGLE_PARAM,
)
from promptpotter.infrastructure.llm.base import ChatMessage, ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.openai_compat import MAX_ROUND_TRIPS, request_bound
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.llm.spend_book import CallLabel, SendBound
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ErrorCategory, cell_failure

NODE = "llm_only"
RESULT_KEY = "final_ranking"

# One call, its resends and its repairs.
_CELL_ENVELOPE_S = 600.0


class Answer(RootModel[dict[str, Any]]):
    """The name a node's own `output_schema` is sent under, which states the shape; this, that it is an object."""


def wire_adapter(sample: Sample, pipeline_params: PipelineParams) -> dict[str, Any]:
    return {"query": sample.query, "call": pipeline_params.nodes[NODE].laid_keys()}


def _asked(payload: dict[str, Any]) -> tuple[str, ChatRequest]:
    call = NodeCall.model_validate(laid := payload["call"])
    schema = laid.get(OUTPUT_SCHEMA_KEY)
    # In the prompt beside the wire's own: a host holds the model to a schema and may never show it one, so it answers in
    # labels it was told nothing of.
    said = f"Answer as JSON of this schema:\n{json.dumps(schema, ensure_ascii=False)}" if schema else None
    prompt = "\n\n".join(part for part in (laid.get("prompt"), said) if part)
    system: list[ChatMessage] = [{"role": "system", "content": prompt}] if prompt else []
    turns: list[ChatMessage] = [*system, {"role": "user", "content": payload["query"]}]
    request = ChatRequest.of(call, turns, response_model=Answer if schema else None, response_schema=schema or None)
    return call.answered_by()[0], request


async def _payload_bound(home: Path, payload: dict[str, Any]) -> SendBound | None:
    provider, request = _asked(payload)
    if (spec := openai_compat_spec(provider)) is None:
        return None
    return (await request_bound(home, spec, provider, request)).times(MAX_ROUND_TRIPS)


def _text(value: object) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _read(reply: LLMResponse, slots: list[str]) -> tuple[str, str]:
    """The answer, and the working the reply shows beside it: the slots asked for, and every other one."""
    if reply.parsed is None:
        return reply.content.strip(), ""
    said: dict[str, Any] = reply.parsed.root
    asked = {k: v for k, v in said.items() if k in slots} if slots else said
    answer = asked.get(slots[0], "") if len(slots) == 1 else asked
    return _text(answer).strip(), "\n".join(f"{k}: {_text(v)}" for k, v in said.items() if v and k not in asked)


async def _run(
    _workload: InProcessWorkload, sample: Sample, payload: dict[str, Any], _pairs: Mapping[str, PricedPair]
) -> dict[str, Any]:
    provider, request = _asked(payload)
    try:
        reply = await keyed_client(provider).chat(request, label=CallLabel(NODE, "backend"))
    except ReplyParseError as exc:
        spent = {NODE: exc.spent.wire()}
        raise cell_failure(f"row {sample.id}: {exc}", ErrorCategory.REPLY_UNPARSED, spent=spent) from exc
    answer, working = _read(reply, payload["call"].get(ANSWER_FIELDS_KEY) or [])
    return {
        "data": {
            RESULT_KEY: [{"candidate": answer, "relevance_score": 1.0}] if answer else [],
            "terminal_node": NODE,
            "step_tokens": {NODE: reply.step.wire()},
            "reasoning_trace": "\n\n".join(part for part in (reply.reasoning, working) if part),
        }
    }


def _declaration(_stores: Stores, _experiment: object) -> dict[str, Any]:
    return {
        "nodes": {
            NODE: {
                "type": "llm",
                "node_role": "ranker",
                "description": "One LLM call answers each row.",
                "prompt_info": {"fields": list(PROMPT_FIELDS), "rewrite_field": "instruction"},
                "accepts": sorted(CALL_CONFIG_KEYS | {"prompt", SCHEMA_TOGGLE_PARAM, *OUTPUT_CONTRACT_KEYS}),
                "optimizer": {
                    "param_keys": ["provider", "model", *sorted(PARAM_SCOPE_KEYS), *PROMPT_FIELDS],
                    # The ladder an unlisted model is floored on (`pipeline_schema.py::effort_floor`).
                    "param_allowed_values": {"reasoning_effort": ["none", "default", "low", "medium", "high"]},
                    "observation_name": NODE,
                    "observation_mappings": [{"pipeline_key": RESULT_KEY, "is_llm": True}],
                },
            }
        },
        "pipelines": {DEFAULT_PIPELINE: [NODE]},
    }


CONNECTOR = Connector(
    name="direct",
    execution="in_process",
    wire_adapter=wire_adapter,
    cell_envelope_s=cell_envelope_of(_CELL_ENVELOPE_S),
    # Each send is admitted where it is made, at its own text's size.
    sent_spend_bound=None,
    cells_priced=True,
    holds_own_sends=True,
    payload_bound=_payload_bound,
    in_process_run=_run,
    # Past it the wall clock stops falling and the call tail grows.
    max_cells_in_flight=16,
    pipeline_declaration=_declaration,
    upload_chain=(NODE,),
    says="PromptPotter asks the model itself",
    # No `reasoning_effort`: a rung named here follows no model the tenant swaps in.
    node_templates={
        NODE: {
            "config": {"provider": "openrouter", "model": "tencent/hy4-flash", "temperature": 0.0, "max_tokens": 8192}
        }
    },
)
