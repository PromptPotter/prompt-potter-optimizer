from __future__ import annotations

import json
import logging
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Annotated, Any, TypedDict, TypeVar

import httpx
from pydantic import AliasPath, BaseModel, Field, TypeAdapter, ValidationError

from promptpotter.domain.backend import BackpressureReading
from promptpotter.domain.failures import (
    MIN_CONTENT_CHARS,
    RETRY_CLEAN_REASK,
    RETRY_SCHEMA_REPAIR,
    OptimizerPromptParseError,
)
from promptpotter.domain.pipeline_params import PARAM_SCOPE_KEYS
from promptpotter.domain.round_audit import RepairAttempt
from promptpotter.domain.spend import TokenAccount
from promptpotter.infrastructure.llm import send_pacing
from promptpotter.infrastructure.llm.base import (
    WIRE_TIMEOUT_S,
    ChatMessage,
    ChatRequest,
    LLMResponse,
    ProviderKey,
    SendPacing,
    Tool,
    ToolCall,
    hold_ceiling,
    send_bound,
    sent_effort,
    strip_titles,
    wire_client,
)
from promptpotter.infrastructure.llm.json_parse import failed_generation, parse_response_content
from promptpotter.infrastructure.llm.pricing import PriceTier, RateCeiling
from promptpotter.infrastructure.llm.send_failure import FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import (
    OPENAI_RPM_HEADER,
    OPENAI_TPM_HEADER,
    Backpressure,
    apply_discovered_caps,
    drawn_budget,
    raise_if_context_overflow,
    raise_if_request_too_large,
    window_slot,
)
from promptpotter.infrastructure.llm.spend_book import (
    Billed,
    CallLabel,
    admitted,
    answered,
    booked_sum,
    replied,
)
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.errors import (
    ErrorCategory,
    SendRefusedError,
    validation_reason,
)

logger = logging.getLogger(__name__)

_R = TypeVar("_R")


class _WireToolCall(BaseModel):
    id: str
    name: str = Field(validation_alias=AliasPath("function", "name"))
    # A JSON string on this wire, parsed at the client so no reader sees the wire's spelling.
    arguments: str = Field("{}", validation_alias=AliasPath("function", "arguments"))

    def parsed(self, provider_name: str) -> ToolCall:
        try:
            arguments = json.loads(self.arguments or "{}")
        except json.JSONDecodeError as err:
            raise ValueError(
                f"{provider_name} returned tool call {self.name!r} whose arguments are "
                f"no JSON: {truncate(self.arguments, 300)}"
            ) from err
        if not isinstance(arguments, dict):
            raise ValueError(
                f"{provider_name} returned tool call {self.name!r} whose arguments are "
                f"no object: {truncate(self.arguments, 300)}"
            )
        return ToolCall(id=self.id, name=self.name, arguments=arguments)


class _Choice(BaseModel):
    content: str | None = Field(None, validation_alias=AliasPath("message", "content"))
    reasoning: str | None = Field(None, validation_alias=AliasPath("message", "reasoning"))
    tool_calls: list[_WireToolCall] | None = Field(
        None, validation_alias=AliasPath("message", "tool_calls")
    )
    finish_reason: str | None = None


class ReportedUsage(BaseModel):
    """An OpenAI-shaped ``usage`` block: the one reader of it for every connector's bill."""

    # Every `usage` names its prompt count, so its absence is the reply's: a bill that never came.
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    reasoning_tokens: int | None = Field(
        None, validation_alias=AliasPath("completion_tokens_details", "reasoning_tokens")
    )
    cached_tokens: int | None = Field(
        None, validation_alias=AliasPath("prompt_tokens_details", "cached_tokens")
    )
    cache_write_tokens: int | None = Field(
        None, validation_alias=AliasPath("prompt_tokens_details", "cache_write_tokens")
    )
    # ``None`` where the provider reports none (Groq, OpenAI) — never a zero nobody measured.
    cost: float | None = None

    @property
    def tokens(self) -> TokenAccount:
        return TokenAccount(
            input=self.prompt_tokens or 0,
            output=self.completion_tokens or 0,
            reasoning=self.reasoning_tokens,
            cache_read=self.cached_tokens,
            cache_write=self.cache_write_tokens,
        )


class ChatReply(BaseModel):
    model: str
    choices: list[_Choice] = Field(default_factory=list)
    usage: ReportedUsage | None = None
    served_by: str | None = Field(None, validation_alias="provider")

    @property
    def tokens(self) -> TokenAccount | None:
        """``None``: the provider reported no count (a refusal's repaired generation), never 0."""
        return None if self.usage is None or self.usage.prompt_tokens is None else self.usage.tokens

    @property
    def cost(self) -> float | None:
        return None if self.usage is None else self.usage.cost

    def bill(self) -> Billed | None:
        tokens = self.tokens
        return None if tokens is None else Billed(tokens, self.cost, self.served_by, self.model)

    @property
    def finish_reason(self) -> str | None:
        return self.choices[0].finish_reason


class _ReplyFault(TypedDict):
    code: int


class _FaultReply(TypedDict):
    """A gateway failing after its 200 left says so in the body, ``code`` its status (OpenRouter)."""

    error: _ReplyFault


# Left to right: a body naming an `error` is the fault, whatever else it carries.
_REPLY: TypeAdapter[_FaultReply | ChatReply] = TypeAdapter(
    Annotated[_FaultReply | ChatReply, Field(union_mode="left_to_right")]
)


def _plus(a: TokenAccount | None, b: TokenAccount | None) -> TokenAccount | None:
    """An unknown part leaves the sum unknown."""
    return None if a is None or b is None else a + b


def _failure_diagnostics(response: ChatReply, first: TokenAccount | None) -> dict[str, Any]:
    return {
        "model": response.model,
        "finish_reason": response.finish_reason,
        "usage": _plus(response.tokens, first),
        "reasoning_chars": len(response.choices[0].reasoning or ""),
    }


# Exactly the node-config keys `_request_params` puts on the wire; every other is the BACKEND's.
PROVIDER_REQUEST_PARAMS: frozenset[str] = frozenset(
    {"temperature", "max_tokens", "reasoning_effort", "seed", "response_format", "top_p"}
)

# An axis outside this set is one the optimizer can open, search and never move.
assert PARAM_SCOPE_KEYS <= PROVIDER_REQUEST_PARAMS


@dataclass(frozen=True)
class ProviderSpec:
    display_name: str
    api_key_attr: str
    base_url: str
    timeout: float = WIRE_TIMEOUT_S
    # False by default: a gateway body extension is a 400 on a provider that lacks it.
    gateway: bool = False
    # A GET under `base_url` that needs the key and spends nothing: how a dead key is told apart.
    key_check: str = "/models"
    # The reply header stating the per-MINUTE request cap; `None` where none does.
    rpm_header: str | None = OPENAI_RPM_HEADER
    # OpenAI's reasoning models refuse `max_tokens`; its every model takes `max_completion_tokens`.
    max_tokens_key: str = "max_tokens"


def _gateway_body(
    spec: ProviderSpec | None,
    provider: str,
    *,
    route_order: Sequence[str] | None,
    allow_fallbacks: bool,
    max_price: PriceTier | None,
    reasoning_effort: str | None,
) -> dict[str, Any] | None:
    if spec is None or not spec.gateway:
        if route_order:
            raise ValueError(
                f"route_order names a gateway's hosts, and {provider!r} is not a gateway. Unset "
                "it on the node, or name a gateway as its `provider`."
            )
        return None
    body: dict[str, Any] = {"usage": {"include": True}}
    route: dict[str, Any] = {}
    if max_price is not None:
        route["max_price"] = {
            "prompt": max_price.input * 1_000_000,
            "completion": max_price.output * 1_000_000,
        }
    if route_order:
        route |= {"order": list(route_order), "allow_fallbacks": allow_fallbacks}
    if route:
        body["provider"] = route
    # The gateway's spelling: a third party's sender drops the top-level field for unlisted models.
    if (effort := sent_effort(reasoning_effort)) is not None:
        body["reasoning"] = {"effort": effort}
    return body


def gateway_body(
    spec: ProviderSpec | None,
    provider: str,
    *,
    route_order: Sequence[str] | None,
    reasoning_effort: str | None,
    max_price: PriceTier | None,
) -> dict[str, Any] | None:
    """OUR send: held at the dearest host, so fallbacks stay on and ``max_price`` caps the answerer."""
    return _gateway_body(
        spec,
        provider,
        route_order=route_order,
        allow_fallbacks=True,
        max_price=max_price,
        reasoning_effort=reasoning_effort,
    )


def cell_gateway_body(
    spec: ProviderSpec | None,
    provider: str,
    *,
    route_order: Sequence[str] | None,
    reasoning_effort: str | None,
) -> dict[str, Any] | None:
    """A THIRD PARTY's sender: nothing here caps a host, so none off the route may answer."""
    return _gateway_body(
        spec,
        provider,
        route_order=route_order,
        allow_fallbacks=False,
        max_price=None,
        reasoning_effort=reasoning_effort,
    )


def _retried(err: ValidationError, content: str, reply: ChatReply) -> RepairAttempt:
    broke = f"{validation_reason(err, shown=5)} || emitted: {truncate(content, 1500)}"
    return RepairAttempt(
        finish_reason=reply.finish_reason, usage=reply.tokens, chars=len(content), broke=broke
    )


@dataclass(frozen=True)
class _ParsedReply:
    response: ChatReply
    content: str
    parsed: Any
    # What every send of the call booked, *response*'s included.
    booked_usd: float | None
    # What the rungs before *response* billed.
    earlier: TokenAccount | None = field(default_factory=TokenAccount)
    repair_errors: list[RepairAttempt] = field(default_factory=list)


def _wire_messages(messages: list[ChatMessage]) -> list[dict[str, Any]]:
    wire: list[dict[str, Any]] = []
    for message in messages:
        turn: dict[str, Any] = {"role": message["role"], "content": message["content"]}
        if calls := message.get("tool_calls"):
            turn["tool_calls"] = [
                {
                    "id": call["id"],
                    "type": "function",
                    "function": {"name": call["name"], "arguments": json.dumps(call["arguments"])},
                }
                for call in calls
            ]
        if (answers := message.get("tool_call_id")) is not None:
            turn["tool_call_id"] = answers
        wire.append(turn)
    return wire


def _wire_tools(tools: tuple[Tool, ...]) -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": strip_titles(tool.parameters),
            },
        }
        for tool in tools
    ]


def _llm_response(landed: _ParsedReply, provider_name: str) -> LLMResponse:
    response = landed.response
    choice = response.choices[0]
    # ``reasoning_tokens`` is a SUBSET of ``completion_tokens``, never a fourth total.
    return LLMResponse(
        content=landed.content,
        reasoning=choice.reasoning or "",
        tool_calls=[call.parsed(provider_name) for call in choice.tool_calls or ()],
        model=response.model,
        usage=_plus(response.tokens, landed.earlier),
        cost_usd=landed.booked_usd,
        served_by=response.served_by,
        finish_reason=response.finish_reason,
        parsed=landed.parsed,
        schema_repair_errors=landed.repair_errors,
    )


class OpenAICompatibleClient:
    SENDS = frozenset(
        {
            "messages",
            "model",
            "temperature",
            "max_tokens",
            "response_model",
            "response_schema",
            "reasoning_effort",
            "top_p",
            "seed",
            "route_order",
            "tools",
        }
    )

    def __init__(
        self,
        key: ProviderKey,
        pacing: SendPacing,
        *,
        provider: str,
        spec: ProviderSpec,
    ):
        """Lives as long as its caller's key resolution: the key is never held past it."""
        self._provider = provider
        self._provider_name = spec.display_name
        self._key = key
        self._rate_limiter = pacing.rate_limiter
        self._backpressure = pacing.backpressure
        self._spec = spec

    def pushback(self, model: str) -> BackpressureReading | None:
        held = self._backpressure.get(model)
        return None if held is None else held.reading()

    def silence_detail(self, model: str | None, *, role: str) -> str:
        name = model or "(unnamed)"
        held = self.pushback(model) if model else None
        if held is not None and held.since is not None:
            return f"{role} {name} is held by a rate limit: {held.detail}"
        return f"{role} {name} has not answered"

    async def chat(self, request: ChatRequest, *, label: CallLabel) -> LLMResponse:
        # A field that silently reaches no wire still scores, crediting a mutation nothing carried.
        if unsent := sorted(request.asked() - self.SENDS):
            raise ValueError(
                f"{self._provider_name} cannot send {', '.join(unsent)}. Close the axis on the "
                "node (`optimizer.param_keys`) or unset the field, so it never reads as searched."
            )
        return await self._chat(request, label)

    async def _admitted_send(
        self,
        label: CallLabel,
        *,
        model: str,
        messages: Sequence[Mapping[str, object]],
        sent: object,
        max_tokens: int | None,
        ceiling: RateCeiling | None,
        send: Callable[[], Awaitable[tuple[object | None, _R]]],
        billed: Callable[[_R], Billed | None],
    ) -> tuple[_R, float | None]:
        """``billed`` answers ``None`` for a reply that reports no usage, which leaves the send
        unreported; beside the reply, what every attempt booked."""
        bound = send_bound(ceiling, sent=sent, max_tokens=max_tokens)
        backpressure = self._backpressure.setdefault(
            model, Backpressure(f"{self._provider_name} {model}")
        )
        budget = drawn_budget()
        booked: float | None = None
        while True:
            # Queued for the window BEFORE it is held: one cancelled while it waits holds nothing.
            async with (
                backpressure.send() as ticket,
                window_slot(
                    self._rate_limiter, messages, max_tokens, provider_name=self._provider_name
                ) as slot,
            ):
                with admitted(
                    label, bound, model=model, provider=self._provider, paid_by=self._key.paid_by
                ) as admission:
                    slot.leaves()
                    try:
                        headers, reply = await send()
                    except Exception as exc:
                        outcome = failed_send(exc)
                        admission.close(outcome)
                        booked = booked_sum(booked, admission.booked_usd)
                        if outcome.failure is ErrorCategory.PROVIDER_CREDIT:
                            raise SendRefusedError(
                                f"{self._provider_name} refused the call for lack of credit: "
                                f"{outcome.detail[:300]}",
                                category=ErrorCategory.PROVIDER_CREDIT,
                            ) from exc
                        if outcome.failure is ErrorCategory.PROVIDER_THROTTLED and outcome.sent:
                            backpressure.throttled(
                                ticket, headers=outcome.headers, body=outcome.detail
                            )
                            continue
                        what = f"{self._provider_name} {label.node}"
                        cause = type(exc).__name__
                        wait = budget.resend_wait(what, cause) if outcome.resendable else None
                        if wait is None:
                            # The wire's failure carries its close, a raw `ConnectionError` too;
                            # a typed refusal, a model's missing remedy or a bug raises as itself.
                            wire = isinstance(exc, httpx.HTTPError)
                            if not wire and outcome.failure is not ErrorCategory.CONNECTION:
                                raise
                            raise FailedSendError(outcome) from exc
                    else:
                        backpressure.eased(ticket)
                        apply_discovered_caps(
                            self._rate_limiter,
                            headers,
                            rpm_header=self._spec.rpm_header,
                            tpm_header=OPENAI_TPM_HEADER,
                        )
                        spent = billed(reply)
                        admission.close(answered(spent))
                        if spent is not None:
                            slot.billed(spent.usage.total)
                        return reply, booked_sum(booked, admission.booked_usd)
            await send_pacing.held_wait(wait, f"{label.node} {self._provider_name}")

    async def _post(self, body: dict[str, Any]) -> httpx.Response:
        http = wire_client(self._spec.base_url, timeout_s=self._spec.timeout)
        reply = await http.post(
            "chat/completions",
            json=body,
            headers={"Authorization": f"Bearer {self._key.secret.get_secret_value()}"},
        )
        if not reply.is_success:
            # httpx's own message names the status alone; the provider's words are the diagnosis.
            raise httpx.HTTPStatusError(
                f"HTTP {reply.status_code} from {reply.url}: {reply.text[:500]}",
                request=reply.request,
                response=reply,
            )
        return reply

    async def _chat(self, request: ChatRequest, label: CallLabel) -> LLMResponse:
        response_model, response_schema = request.response_model, request.response_schema
        # One read per call: the price its body caps a host at is the one each send is admitted on.
        ceiling = await hold_ceiling(request.model, self._provider)
        request_params = self._request_params(request, ceiling)
        response, content, validation_err, parsed, booked = await self._one_attempt(
            request_params, response_model, response_schema, label, ceiling
        )
        if validation_err is None:
            return _llm_response(
                _ParsedReply(response, content, parsed, booked), self._provider_name
            )
        landed = await self._climb_retry_ladder(
            request_params,
            response_model,
            response_schema,
            label,
            ceiling,
            response,
            content,
            validation_err,
            booked,
        )
        return _llm_response(landed, self._provider_name)

    def _request_params(self, request: ChatRequest, ceiling: RateCeiling | None) -> dict[str, Any]:
        seed, top_p = request.seed, request.top_p
        request_params: dict[str, Any] = {
            "model": request.model,
            "messages": _wire_messages(request.messages),
        }
        if request.temperature is not None:
            request_params["temperature"] = request.temperature
        if request.tools:
            request_params["tools"] = _wire_tools(request.tools)
        if request.max_tokens is not None:
            request_params[self._spec.max_tokens_key] = request.max_tokens
        body = gateway_body(
            self._spec,
            self._provider,
            route_order=request.route_order,
            reasoning_effort=request.reasoning_effort,
            max_price=None if ceiling is None else ceiling.dearest(),
        )
        # Top-level only off a gateway, and omitted when unset: a provider must never see a null.
        if body is None and request.reasoning_effort is not None:
            request_params["reasoning_effort"] = request.reasoning_effort
        if seed is not None:
            request_params["seed"] = seed
        if top_p is not None:
            request_params["top_p"] = top_p
        if body is not None:
            request_params |= body

        if (wire_schema := request.wire_schema) is not None:
            request_params["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": (
                        request.response_model.__name__
                        if request.response_model
                        else "response_schema"
                    ),
                    "schema": wire_schema,
                    "strict": True,
                },
            }
        return request_params

    async def _climb_retry_ladder(
        self,
        request_params: dict[str, Any],
        response_model: type[BaseModel] | None,
        response_schema: dict[str, Any] | None,
        label: CallLabel,
        ceiling: RateCeiling | None,
        response: ChatReply,
        content: str,
        rejected: ValidationError,
        booked: float | None,
    ) -> _ParsedReply:
        validation_err: ValidationError | None
        validation_err = rejected
        repair_errors: list[RepairAttempt] = []
        # Captured before `response` is rebound to a retry's: the FAILING attempt's own account.
        first = response.tokens
        earlier = first
        first_finish_reason = response.finish_reason
        schema_name = response_model.__name__ if response_model else "<schema>"
        content_len = len(content.strip())

        # No repair rung: it re-sends the whole failed output under the same `max_tokens`.
        clean_reask = first_finish_reason == "length" or content_len < MIN_CONTENT_CHARS
        cause = (
            "truncated at max_tokens — the prompt asks for more than the budget carries"
            if first_finish_reason == "length"
            else "provider returned empty/truncated content"
            if content_len < MIN_CONTENT_CHARS
            else "response is schema-noncompliant"
        )
        repair_params = {
            **request_params,
            "messages": [
                *request_params["messages"],
                {"role": "assistant", "content": content},
                {
                    "role": "user",
                    "content": (
                        "Your previous response failed schema validation. Errors:\n"
                        f"{truncate(str(validation_err), 600)}\n\n"
                        "Return ONLY a JSON object that strictly matches the "
                        "requested schema. No prose, no markdown fences, no "
                        "extra fields."
                    ),
                },
            ],
        }
        # A pinned seed is ADVANCED, not dropped: dropping it leaves the route the campaign declared.
        reask_params = dict(request_params)
        if (pinned_seed := reask_params.get("seed")) is not None:
            reask_params["seed"] = pinned_seed + 1
        ladder = (
            [(RETRY_CLEAN_REASK, reask_params)]
            if clean_reask
            else [
                (RETRY_SCHEMA_REPAIR, repair_params),
                (RETRY_CLEAN_REASK, reask_params),
            ]
        )
        for attempt_no, (retry_kind, retry_params) in enumerate(ladder, start=1):
            repair_errors.append(_retried(validation_err, content, response))
            logger.warning(
                "%s: %s parse failed (%d errors, %d content chars, finish=%s) on %s — %s. "
                "Retrying via %s (rung %d of %d; each is a full call). Errors: %s",
                self._provider_name,
                schema_name,
                validation_err.error_count(),
                content_len,
                first_finish_reason,
                request_params.get("model", "?"),
                cause,
                retry_kind,
                attempt_no,
                len(ladder),
                truncate(repair_errors[-1].broke, 900),
            )
            response, content, validation_err, parsed, rung = await self._one_attempt(
                retry_params, response_model, response_schema, label, ceiling
            )
            booked = booked_sum(booked, rung)
            if validation_err is None:
                break
            if attempt_no == len(ladder):
                err = OptimizerPromptParseError(
                    raw=content,
                    error=validation_err,
                    attempts=attempt_no + 1,
                    first_finish_reason=first_finish_reason,
                    first_content_chars=content_len,
                    first=first,
                    retry_kind=retry_kind,
                    **_failure_diagnostics(response, earlier),
                )
                logger.error(
                    "%s: %s parse failed on every rung (%d errors, %d content chars on the "
                    "last) — %s. Raising to the caller. [%s]",
                    self._provider_name,
                    schema_name,
                    validation_err.error_count(),
                    len(content.strip()),
                    cause,
                    err.diagnosis(),
                )
                raise err from validation_err
            earlier = _plus(earlier, response.tokens)
        return _ParsedReply(response, content, parsed, booked, earlier, repair_errors)

    async def _one_attempt(
        self,
        request_params: dict[str, Any],
        response_model: type[BaseModel] | None,
        response_schema: dict[str, Any] | None,
        label: CallLabel,
        ceiling: RateCeiling | None,
    ) -> tuple[ChatReply, str, ValidationError | None, Any, float | None]:
        async def send() -> tuple[object | None, ChatReply]:
            try:
                reply = await self._post(request_params)
            except httpx.HTTPStatusError as refused:
                if (generated := self._refused_generation(refused, request_params)) is None:
                    raise
                return None, generated
            said = _REPLY.validate_json(reply.content)
            if not isinstance(said, ChatReply):
                # The envelope's status, not the 200 it rode: the close reads the fault by it.
                code = said["error"]["code"]
                raise FailedSendError(replied(code, headers=reply.headers, said=reply.text))
            return reply.headers, said

        response, booked = await self._admitted_send(
            label,
            model=request_params["model"],
            messages=request_params["messages"],
            sent={
                k: request_params[k]
                for k in ("messages", "response_format", "tools")
                if k in request_params
            },
            max_tokens=request_params.get(self._spec.max_tokens_key),
            ceiling=ceiling,
            send=send,
            billed=ChatReply.bill,
        )
        if not response.choices:
            raise ValueError(f"{self._provider_name} returned empty choices")
        content = response.choices[0].content or ""
        if response.choices[0].tool_calls:
            # The calls are the answer: no schema governs a turn that asks for tools.
            return response, content, None, None, booked
        if response.finish_reason == "length" and response_model is not None:
            # Cut at max_tokens, the JSON is a prefix: no repair may close it into a reply.
            cut = ValidationError.from_exception_data(
                response_model.__name__,
                [{"type": "json_invalid", "loc": (), "input": content, "ctx": {"error": "cut"}}],
            )
            return response, content, cut, None, booked
        try:
            parsed = parse_response_content(
                content, response_model, response_schema, self._provider_name
            )
        except ValidationError as err:
            return response, content, err, None, booked
        return response, content, None, parsed, booked

    def _refused_generation(
        self, exc: httpx.HTTPStatusError, request_params: dict[str, Any]
    ) -> ChatReply | None:
        """A refusal that carries its generation, read as the reply it would have been: no usage
        rides a 400, so it reports no bill."""
        raise_if_request_too_large(exc, self._provider_name)
        raise_if_context_overflow(exc, self._provider_name)
        if exc.response.status_code == 404:
            model_name = request_params.get("model", "unknown")
            raise ValueError(
                f"Model '{model_name}' not found on {self._provider_name}. "
                f"Update the optimizer node `model` in "
                f"promptpotter/assets/optimizers/potter/pipeline.yaml (or the dataset's pipeline "
                f"overlay for a backend node)."
            ) from exc
        if (generated := failed_generation(exc)) is None:
            return None
        return ChatReply.model_validate(
            {"model": request_params["model"], "choices": [{"message": {"content": generated}}]}
        )
