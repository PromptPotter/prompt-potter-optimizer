import functools
import time
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ValidationError

from promptpotter.domain.campaign import DeterminismClamp
from promptpotter.domain.failures import OptimizerPromptParseError
from promptpotter.domain.optimizer_template import (
    NO_INJECTIONS,
    FilledPrompt,
    InjectionBreakdown,
    OptimizerPromptTemplate,
)
from promptpotter.domain.pipeline_overlay import pinned_route
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.llm_calls import (
    REPLY_KINDS,
    FiledReply,
    LLMCallRecord,
    LLMCallStartRecord,
    offered_paths,
)
from promptpotter.domain.spend import TokenAccount
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.heartbeat import CallBeat, heartbeat
from promptpotter.infrastructure.ledger import append_record
from promptpotter.infrastructure.llm.base import ChatMessage, ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.json_parse import try_parse_json
from promptpotter.infrastructure.llm.openai_compat import OpenAICompatibleClient
from promptpotter.infrastructure.llm.reuse_cache import Answered, LLMReuseCache, hash_call
from promptpotter.infrastructure.llm.send_failure import FailedSendError
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import CallLabel
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import OptimizerTimeoutError


@dataclass(frozen=True, kw_only=True)
class LLMCallContext:
    # The calling node, its config and the template that config runs, as one selection resolved them.
    node: str
    config: NodeCall
    template: OptimizerPromptTemplate
    cache: LLMReuseCache
    # The run's clamp (`run_clamp`), and the seed drawn per call off it (`Cycle.rng`), which keys
    # the reuse cache; both None outside a run.
    clamp: DeterminismClamp | None
    seed: int | None
    round_num: int | None = None
    candidate_idx: int | None = None


# What a node declaring no temperature samples at.
_DEFAULT_TEMPERATURE = 0.0

# Per round trip: the client's own httpx timeout is per-read-gap, so a slow stream never trips it.
OPTIMIZER_CALL_DEADLINE_S: float = 180.0

# The parse ladder inside `chat()` is a repair then a clean re-ask, each a whole round trip.
_MAX_ROUND_TRIPS_PER_CALL = 3

_REASONING_LEDGER_CAP = 4000


def _ledger_reasoning(text: str) -> str:
    if len(text) <= _REASONING_LEDGER_CAP:
        return text
    half = _REASONING_LEDGER_CAP // 2
    return f"{text[:half]}\n[… {len(text) - 2 * half} chars …]\n{text[-half:]}"


async def _chat_under_deadline(
    llm_client: OpenAICompatibleClient, request: ChatRequest, *, node_label: str
) -> LLMResponse:
    """Bounds the provider WORKING: held time (throttle, rate limiter, 5xx backoff) is given back."""
    budget = SendBudget(OPTIMIZER_CALL_DEADLINE_S * _MAX_ROUND_TRIPS_PER_CALL, attempts=SEND_ATTEMPTS)
    try:
        async with budget.clock:
            with scoped(send_budget=budget):
                return await llm_client.chat(request, label=CallLabel(node_label, "optimizer"))
    except TimeoutError as exc:
        said = f"optimizer call {node_label} exceeded the {budget.deadline_s:.0f}s deadline"
        raise OptimizerTimeoutError(said) from exc


def _parsed_dump(response: LLMResponse) -> Any:
    """A fresh send's model and a replay's dict alike."""
    return response.parsed.model_dump() if isinstance(response.parsed, BaseModel) else response.parsed


def _reply_kind(model: type[BaseModel] | None) -> str | None:
    """The kind a call's reply model files; a model no kind files is a wiring fault, refused before the send."""
    if model is None:
        return None
    if (kind := REPLY_KINDS.kind_filing(model)) is None:
        raise TypeError(f"reply model {model.__name__} files no kind: its member registers one (`REPLY_KINDS.files`)")
    return kind


def _filed_reply(request: ChatRequest, response: LLMResponse) -> FiledReply | None:
    """The parsed reply as the line files it: under the kind the REQUEST's model files, with the paths its own wire
    schema offered, never a second copy of ``content``. A reply its kind refuses raises ``ValidationError``."""
    if response.parsed is None or (kind := _reply_kind(model := request.response_model)) is None:
        return None
    offered = offered_paths(request.wire_schema or {}, model)
    return FiledReply.model_validate({"kind": kind, "offered": offered, "said": _parsed_dump(response)})


@dataclass(frozen=True)
class _Call:
    label: str
    provider: str
    merged: NodeCall
    request: ChatRequest
    context: LLMCallContext
    injections: InjectionBreakdown
    started: float
    call_id: str

    def elapsed_s(self) -> float:
        return round(time.monotonic() - self.started, 2)

    @functools.cached_property
    def client(self) -> OpenAICompatibleClient:
        """Resolved only for a send: a replay goes out on no key, so no coupon refuses it."""
        return keyed_client(self.provider)


def _merged_config(context: LLMCallContext, model: str) -> NodeCall:
    laid: dict[str, object] = {}
    # The determinism clamp goes LAST: it must beat every per-call setting, steered temperature included.
    if (clamp := context.clamp) is not None:
        laid |= clamp.model_dump(exclude_none=True, exclude={"route_order"})
        # A route names one model's hosts: it pins only a call to the model it keys.
        if hosts := (clamp.route_order or {}).get(model):
            laid["route_order"] = hosts
    # Except the call's own draw, drawn FROM the clamp's seed: it keys the call on every provider.
    if context.seed is not None:
        laid["seed"] = context.seed
    return context.config.model_copy(update=laid)


def routed(config: NodeCall, routes: Mapping[str, Mapping[str, list[str]]]) -> NodeCall:
    """Keyed and sent as the host it gets, as a target node is (`pin_default_routes`): a run's
    calls on the routes its resolution pinned, a call outside one on the host's."""
    if route := pinned_route(config.model, config.route_order, config.provider, routes):
        return config.model_copy(update={"route_order": route})
    return config


def _sampled_at(merged: NodeCall) -> float:
    return _DEFAULT_TEMPERATURE if merged.temperature is None else merged.temperature


def _announce(call: _Call) -> None:
    context, label, injections = call.context, call.label, call.injections
    prompt_chars = sum(len(m.get("content") or "") for m in call.request.messages)
    start_record = LLMCallStartRecord(
        call_id=call.call_id,
        node=label,
        round=context.round_num,
        model=call.merged.model,
        prompt_chars=prompt_chars,
        injection_chars=dict(injections.chars),
        injection_dropped=dict(injections.dropped),
    )
    append_record(start_record)


async def _provider_reply(call: _Call) -> LLMResponse:
    context, label, merged = call.context, call.label, call.merged
    async with heartbeat(
        CallBeat(call.call_id, label),
        round_num=context.round_num,
        start_monotonic=call.started,
        detail_fn=lambda: call.client.silence_detail(merged.model, role="provider"),
    ):
        return await _chat_under_deadline(call.client, call.request, node_label=label)


def _call_record(
    call: _Call,
    trace_meta: dict[str, Any] | None,
    said: dict[str, Any],
    usage: TokenAccount | None,
    reply: FiledReply | None = None,
) -> LLMCallRecord:
    """Enough to rebuild the request beside what came back: the config, prompt and schema sent."""
    merged = call.merged
    config = {"temperature": _sampled_at(merged), "route_order": call.request.route_order}
    keys = ("model", "max_tokens", "reasoning_effort", "top_p", "seed")
    asked = {"config": merged.model_dump(include=set(keys)) | config}
    asked |= trace_meta or {"messages": call.request.messages}
    return LLMCallRecord(
        node=call.label,
        round=call.context.round_num,
        candidate_idx=call.context.candidate_idx,
        call_id=call.call_id,
        usage=usage,
        payload=asked | {"response_schema": call.request.wire_schema} | said,
        reply=reply,
    )


def _answered_record(call: _Call, answered: Answered, trace_meta: dict[str, Any] | None) -> LLMCallRecord:
    """A reply its kind refuses is the call's parse fault, its bill kept: the line files it as such."""
    response = answered.response
    said: dict[str, Any] = {
        # The reply as the provider sent it: a free-text node's whole answer.
        "content": response.content,
        "model": response.model,
        "duration_s": answered.duration_s,
        "finish_reason": response.finish_reason,
        "schema_repair_errors": [filed_dump(a) for a in response.schema_repair_errors],
    }
    # EVIDENCE FOR A HUMAN: nothing downstream reads this key and nothing may start.
    if response.reasoning:
        said["reasoning"] = _ledger_reasoning(response.reasoning)
    if answered.replayed:
        said["cached"] = True
    try:
        return _call_record(call, trace_meta, said, response.usage, _filed_reply(call.request, response))
    except ValidationError as refused:
        raise OptimizerPromptParseError(
            response.content,
            refused,
            attempts=len(response.schema_repair_errors) + 1,
            model=response.model,
            finish_reason=response.finish_reason,
            usage=response.usage,
        ) from refused


def _failed_record(call: _Call, failure: BaseException, trace_meta: dict[str, Any] | None) -> LLMCallRecord:
    """The reply text a failure carries: the last rung's where the repair ladder ran out, a refusal's body."""
    parse = failure if isinstance(failure, OptimizerPromptParseError) else None
    sent = failure.outcome if isinstance(failure, FailedSendError) else None
    refused = None if sent is None or sent.status is None else sent.detail
    said = {
        "error": f"{type(failure).__name__}: {failure}",
        "content": refused if parse is None else parse.raw,
        "duration_s": call.elapsed_s(),
        "finish_reason": None if parse is None else parse.finish_reason,
    }
    return _call_record(call, trace_meta, said, None if parse is None else parse.usage)


async def llm_call(
    messages: list[ChatMessage],
    *,
    context: LLMCallContext,
    injections: InjectionBreakdown = NO_INJECTIONS,
    trace_meta: dict[str, Any] | None = None,
    response_model: type[BaseModel] | None = None,
    response_schema: dict[str, Any] | None = None,
) -> LLMResponse:
    node = context.node
    _reply_kind(response_model)
    provider, model = context.config.answered_by()
    merged = _merged_config(context, model)
    call = _Call(
        label=node,
        provider=provider,
        merged=merged,
        request=ChatRequest(
            messages=messages,
            model=model,
            temperature=_sampled_at(merged),
            max_tokens=merged.max_tokens,
            response_model=response_model,
            response_schema=response_schema,
            reasoning_effort=merged.reasoning_effort,
            top_p=merged.top_p,
            seed=merged.seed,
            route_order=merged.route_order,
        ),
        context=context,
        injections=injections,
        started=time.monotonic(),
        call_id=uuid.uuid4().hex,
    )

    async def send() -> LLMResponse:
        _announce(call)
        return await _provider_reply(call)

    try:
        answered = await context.cache.answer(
            hash_call(call.request, provider=provider),
            send,
            node=node,
            kind="optimizer",
            provider=provider,
            request=call.request,
        )
        line = _answered_record(call, answered, trace_meta)
    # A pause's cancel included: an `llm_call_start` with no close reads as a call still waiting.
    except BaseException as failure:
        append_record(_failed_record(call, failure, trace_meta))
        raise
    append_record(line)
    return answered.response


async def answer[M: BaseModel](
    context: LLMCallContext,
    reply: type[M],
    filled: FilledPrompt,
    *,
    response_schema: dict[str, Any] | None = None,
    user_content: str | None = None,
) -> tuple[M, int]:
    """With its schema repairs; every fault is one `OptimizerPromptParseError`, an unbound reply included."""
    template = filled.compose(context.template)
    prompt = template.render()
    if user_content is not None:
        messages: list[ChatMessage] = [{"role": "system", "content": prompt}, {"role": "user", "content": user_content}]
    else:
        messages = [{"role": "user", "content": prompt}]
    response = await llm_call(
        messages=messages,
        response_model=reply,
        response_schema=response_schema,
        context=context,
        injections=filled.injections,
        trace_meta={"template_name": context.node, "template_fields": template.prompt_fields()},
    )
    repairs = len(response.schema_repair_errors)
    landed = response.parsed
    if isinstance(landed, reply):
        return landed, repairs
    try:
        bound = reply.model_validate(try_parse_json(response.content, context.node) if landed is None else landed)
    except ValidationError as unbound:
        raise OptimizerPromptParseError(
            response.content, unbound, attempts=repairs + 1, model=response.model, finish_reason=response.finish_reason
        ) from unbound
    return bound, repairs
