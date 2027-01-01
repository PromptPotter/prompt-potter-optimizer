import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Annotated, Any, TypedDict, TypeVar

import httpx
from pydantic import AliasPath, BaseModel, Field, TypeAdapter, ValidationError

from promptpotter.domain.backend import BackpressureReading
from promptpotter.domain.export import SentRequest
from promptpotter.domain.failures import MIN_CONTENT_CHARS, RETRY_CLEAN_REASK, RETRY_SCHEMA_REPAIR, ReplyParseError
from promptpotter.domain.optimizer_template import NOTES_SLOT
from promptpotter.domain.pipeline_params import PARAM_SCOPE_KEYS
from promptpotter.domain.pipeline_schema import sent_effort
from promptpotter.domain.round_audit import RepairAttempt
from promptpotter.domain.spend import TokenAccount, key_said
from promptpotter.infrastructure.llm import send_pacing
from promptpotter.infrastructure.llm.base import (
    WIRE_TIMEOUT_S,
    ChatMessage,
    ChatRequest,
    LLMResponse,
    ProviderKey,
    Tool,
    ToolCall,
    hold_ceiling,
    send_bound,
    strip_titles,
    wire_client,
)
from promptpotter.infrastructure.llm.json_parse import failed_generation, parse_response_content
from promptpotter.infrastructure.llm.model_catalogue import model_row
from promptpotter.infrastructure.llm.pricing import SLOW_BELOW_TPS, RateCeiling
from promptpotter.infrastructure.llm.send_failure import FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import (
    Backpressure,
    drawn_budget,
    provider_words,
    raise_if_context_overflow,
    raise_if_request_too_large,
    refusing_host,
)
from promptpotter.infrastructure.llm.spend_book import (
    Billed,
    Booked,
    CallLabel,
    HeldOut,
    SendAsk,
    SendBound,
    admitted,
    answered,
    replied,
    room,
)
from promptpotter.infrastructure.run_scope import bound_account
from promptpotter.shared.answer_text import truncate
from promptpotter.shared.errors import ErrorCategory, SendRefusedError, validation_reason

logger = logging.getLogger(__name__)

# The parse ladder inside `chat()` is a repair then a clean re-ask, each a whole round trip.
MAX_ROUND_TRIPS = 3

# What a cut reply's continuation (`ChatRequest.on_cut`) may write: the finished text alone, its thinking off.
CONTINUATION_TOKENS = 8000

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
    tool_calls: list[_WireToolCall] | None = Field(None, validation_alias=AliasPath("message", "tool_calls"))
    finish_reason: str | None = None


class ReportedUsage(BaseModel):
    """An OpenAI-shaped ``usage`` block: the one reader of it for every connector's bill."""

    # Every `usage` names its prompt count, so its absence is the reply's: a bill that never came.
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    reasoning_tokens: int | None = Field(
        None, validation_alias=AliasPath("completion_tokens_details", "reasoning_tokens")
    )
    cached_tokens: int | None = Field(None, validation_alias=AliasPath("prompt_tokens_details", "cached_tokens"))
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


def _reasoning_chars(reply: ChatReply) -> int | None:
    """A host that returns no reasoning leaves its length unobserved, never zero."""
    reasoning = reply.choices[0].reasoning
    return None if reasoning is None else len(reasoning)


# Exactly the node-config keys `sent_request` puts on the wire; every other is the BACKEND's.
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
    # OpenAI's reasoning models refuse `max_tokens`; its every model takes `max_completion_tokens`.
    max_tokens_key: str = "max_tokens"


def gateway_body(
    spec: ProviderSpec, *, model: str, route_order: Sequence[str] | None, reasoning_effort: str | None
) -> dict[str, Any] | None:
    """A route names the hosts that may answer, and no other steps in for them; a *model*'s variant (`:nitro`) is a
    person's own choice of host; with neither, the cheapest host answers, a slow one last."""
    if not spec.gateway:
        return None
    body: dict[str, Any] = {}
    if route_order:
        body["provider"] = {"order": list(route_order), "allow_fallbacks": False}
    elif ":" not in model:
        body["provider"] = {"sort": "price", "preferred_min_throughput": SLOW_BELOW_TPS}
    # The gateway's spelling: a third party's sender drops the top-level field for unlisted models.
    if (effort := sent_effort(reasoning_effort)) is not None:
        body["reasoning"] = {"effort": effort}
    return body


def _retried(err: ValidationError, content: str, reply: ChatReply) -> RepairAttempt:
    broke = f"{validation_reason(err, shown=5)} || emitted: {truncate(content, 1500)}"
    return RepairAttempt(
        finish_reason=reply.finish_reason,
        usage=reply.tokens,
        chars=len(content),
        reasoning_chars=_reasoning_chars(reply),
        broke=broke,
    )


@dataclass(frozen=True)
class _ParsedReply:
    response: ChatReply
    content: str
    parsed: Any
    # What every send of the call booked, *response*'s included.
    booked: Booked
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
        usage=TokenAccount.sum((response.tokens, landed.earlier)),
        sends=landed.booked.sends,
        served_by=response.served_by,
        finish_reason=response.finish_reason,
        parsed=landed.parsed,
        schema_repair_errors=landed.repair_errors,
    )


# A gateway's list of what a host takes names a strict schema by its own word.
_LISTED_AS = {"response_format": "structured_outputs"}


def _asked(body: dict[str, Any]) -> frozenset[str]:
    """The settings a host must take to answer *body* as sent."""
    said = body.keys() - {"model", "messages", "provider", "session_id"}
    return frozenset(_LISTED_AS.get(key, key) for key in said)


def _past_host(sent: SentRequest, host: str | None, ceiling: RateCeiling | None) -> SentRequest | None:
    """*sent* with *host* left out too; ``None`` where no other host that may answer it is listed."""
    route, listed = sent.body.get("provider", {}), () if ceiling is None else ceiling.hosts
    before, asked = route.get("ignore", []), _asked(sent.body) if route.get("require_parameters") else frozenset()
    out = [*before, *(h.tag for h in listed if h.name == host)]
    if len(out) == len(before) or not any(h.tag not in out and asked <= h.takes for h in listed):
        return None
    return sent.model_copy(update={"body": {**sent.body, "provider": {**route, "ignore": out}}})


def sent_request(
    spec: ProviderSpec, request: ChatRequest, listed: RateCeiling | None
) -> tuple[SentRequest, RateCeiling | None]:
    """*request* exactly as *spec*'s wire is sent it, and what its body leaves of *listed*, its route's ceiling."""
    seed, top_p = request.seed, request.top_p
    request_params: dict[str, Any] = {"model": request.model, "messages": _wire_messages(request.messages)}
    if request.temperature is not None:
        request_params["temperature"] = request.temperature
    if request.tools:
        request_params["tools"] = _wire_tools(request.tools)
    if request.max_tokens is not None:
        request_params[spec.max_tokens_key] = request.max_tokens
    body = gateway_body(
        spec, model=request.model, route_order=request.route_order, reasoning_effort=request.reasoning_effort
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
        if request.session is not None:
            request_params["session_id"] = request.session

    if request.response_model is not None:
        request_params["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": request.response_model.__name__, "schema": request.wire_schema, "strict": True},
        }
    if body is not None and listed is not None:
        asked, route = _asked(request_params), request_params.setdefault("provider", {})
        if "sort" in route:
            listed = listed.near_cheapest(asked - {"seed"})
            # A seed only tells two draws of one request apart: it never passes over a cheapest host that takes none.
            if not all("seed" in host.takes for host in listed.hosts):
                request_params.pop("seed", None)
                asked -= {"seed"}
        most = listed.max_price()
        route["max_price"] = {"prompt": most.input * 1_000_000, "completion": most.output * 1_000_000}
        # A host that would drop a setting unsaid is passed over, where another takes them all: a model whose every
        # host lacks one (a temperature, a strict schema) would have none left to answer.
        if any(asked <= host.takes for host in listed.hosts):
            route["require_parameters"] = True
    address = f"{spec.base_url}/chat/completions"
    return SentRequest(address=address, key_variable=spec.api_key_attr, body=request_params), listed


async def _listed_ceiling(home: Path, provider: str, request: ChatRequest) -> RateCeiling | None:
    """The dearest host of *request*'s route."""
    return await hold_ceiling(home, request.model, provider, hosts=tuple(request.route_order or ()) or None)


def _sent_bound(spec: ProviderSpec, sent: SentRequest, ceiling: RateCeiling | None) -> SendBound:
    """The most one send of *sent* may cost, as its door holds it."""
    texts = {k: sent.body[k] for k in ("messages", "response_format", "tools") if k in sent.body}
    return send_bound(ceiling, sent=texts, max_tokens=sent.body.get(spec.max_tokens_key))


async def request_bound(home: Path, spec: ProviderSpec, provider: str, request: ChatRequest) -> SendBound:
    """THE bound of one send of *request*, unsent and keyless: its body as `_chat` builds it, held as its door
    holds it."""
    return _sent_bound(spec, *sent_request(spec, request, await _listed_ceiling(home, provider, request)))


def continuation(home: Path, request: ChatRequest, reply: ChatReply) -> ChatRequest | None:
    """The one more request that finishes *reply*, a schemaless one cut at `max_tokens`, from its own notes, thinking off
    where the model takes that; ``None`` where *request* asked for none, it was not cut or it left no notes."""
    if request.on_cut is None or request.response_model is not None or reply.finish_reason != "length":
        return None
    choice = reply.choices[0]
    notes = "\n\n".join(part.strip() for part in (choice.reasoning, choice.content) if part and part.strip())
    if not notes:
        return None
    asked: ChatMessage = {"role": "user", "content": request.on_cut.replace(NOTES_SLOT, notes)}
    return replace(
        request,
        messages=[*request.messages, asked],
        reasoning_effort="low" if "none" in model_row(home, request.model).measured.refuses_efforts else "none",
        max_tokens=CONTINUATION_TOKENS,
        on_cut=None,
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
            "on_cut",
            "session",
        }
    )

    def __init__(
        self, key: ProviderKey, brakes: dict[str, Backpressure], *, provider: str, spec: ProviderSpec, home: Path
    ):
        """Lives as long as its caller's key resolution: the key is never held past it; *home*'s price
        lists bound its sends. *brakes* are per MODEL: a gateway throttles one model's upstream while the
        rest answer."""
        self._provider = provider
        self._home = home
        self._provider_name = spec.display_name
        self._key = key
        self._backpressure = brakes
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
        ask: SendAsk,
        backpressure: Backpressure,
        *,
        hosts: str,
        send: Callable[[], Awaitable[_R]],
        rerouted: Callable[[], bool],
        billed: Callable[[_R], Billed | None],
    ) -> tuple[_R, Booked]:
        """``billed`` answers ``None`` for a reply that reports no usage, which leaves the send
        unreported; beside the reply, what every attempt booked, each read as its admission closed.
        ``rerouted`` moves a refused *send* past the host that refused, false where no other may answer."""
        budget = drawn_budget()
        booked = Booked()
        waited = None
        while True:
            # The spend book's room first, then the brake: a send waiting on either holds nothing.
            waited = await room(ask, waited)
            try:
                async with backpressure.send() as ticket:
                    with admitted(ask, waited) as admission:
                        waited = None
                        try:
                            reply = await send()
                        except Exception as exc:
                            outcome = failed_send(exc, self._key.secret)
                            admission.close(outcome)
                            booked = booked.plus(admission.booked)
                            refused = {
                                ErrorCategory.PROVIDER_CREDIT: "refused the call for lack of credit on",
                                ErrorCategory.KEY_REJECTED: "rejected",
                            }
                            if outcome.failure in refused:
                                payer = key_said(ask.paid_by, bound_account("a refused key").identity.tenant_id)
                                raise SendRefusedError(
                                    f"{self._provider_name} {refused[outcome.failure]} {payer}: "
                                    f"HTTP {outcome.status}, {outcome.detail}",
                                    category=outcome.failure,
                                ) from exc
                            if outcome.failure is ErrorCategory.PROVIDER_THROTTLED and outcome.sent:
                                backpressure.throttled(ticket, headers=outcome.headers, body=outcome.detail)
                                continue
                            # A gateway passes a host's 4xx on and asks no other host.
                            if outcome.sent and not outcome.may_have_billed and rerouted():
                                continue
                            # The wire's failure carries its close, a raw `ConnectionError` too;
                            # a typed refusal, a model's missing remedy or a bug raises as itself.
                            wire = isinstance(exc, httpx.HTTPError | FailedSendError)
                            if not wire and outcome.failure is not ErrorCategory.CONNECTION:
                                raise
                            what = f"{self._provider_name} {ask.label.node}{hosts}"
                            wait = budget.resend_wait(what, type(exc).__name__, lost=not outcome.resendable)
                            if wait is None:
                                said = f"asked{hosts}: {outcome.detail}" if hosts else outcome.detail
                                raise FailedSendError(outcome._replace(detail=said)) from exc
                        else:
                            backpressure.eased(ticket)
                            admission.close(answered(billed(reply)))
                            return reply, booked.plus(admission.booked)
            except HeldOut:
                # Its ticket is given back: it waits for the room again.
                continue
            await send_pacing.held_wait(wait, f"{ask.label.node} {self._provider_name}")

    async def _post(self, sent: SentRequest) -> httpx.Response:
        http = wire_client(self._spec.base_url, timeout_s=self._spec.timeout)
        key = {"Authorization": f"Bearer {self._key.secret.get_secret_value()}"}
        left = at = time.monotonic()

        async def moved(event: str, _: object) -> None:
            nonlocal left, at
            at = time.monotonic()
            # The pool, the connection and a proxy's own request come before it leaves.
            if not event.startswith("http") or event.endswith("send_request_headers.started"):
                left = at

        try:
            # httpx bounds each read's gap alone, which a provider trickling its reply never trips.
            async with asyncio.timeout(self._spec.timeout):
                reply = await http.post(sent.address, json=sent.body, headers=key, extensions={"trace": moved})
        except TimeoutError as exc:
            raise httpx.ReadTimeout(f"no whole reply within {self._spec.timeout:.0f}s") from exc
        finally:
            drawn_budget().wire_s += at - left
        if not reply.is_success:
            # httpx's own message names the status alone; the provider's words are the diagnosis.
            said = provider_words(reply.text, self._key.secret)
            raise httpx.HTTPStatusError(f"HTTP {reply.status_code}: {said}", request=reply.request, response=reply)
        return reply

    async def _chat(self, request: ChatRequest, label: CallLabel) -> LLMResponse:
        # One read per call: the price its body caps a host at is the one each send is admitted on.
        listed = await _listed_ceiling(self._home, self._provider, request)
        sent, ceiling = sent_request(self._spec, request, listed)
        response, content, validation_err, parsed, booked = await self._one_attempt(
            sent, request.response_model, label, ceiling
        )
        if validation_err is None:
            landed = _ParsedReply(response, content, parsed, booked)
            if (rest := continuation(self._home, request, response)) is not None:
                landed = await self._continued(landed, *sent_request(self._spec, rest, listed), label)
            return _llm_response(landed, self._provider_name)
        assert request.response_model is not None  # only a model's validation fails a reply
        landed = await self._climb_retry_ladder(
            sent, request.response_model, label, ceiling, response, content, validation_err, booked
        )
        return _llm_response(landed, self._provider_name)

    async def _continued(
        self, cut: _ParsedReply, rest: SentRequest, ceiling: RateCeiling | None, label: CallLabel
    ) -> _ParsedReply:
        """*cut* finished by its one more send: that reply's text and stop, the cut one's thinking kept, both billed."""
        response, content, _, parsed, booked = await self._one_attempt(rest, None, label, ceiling)
        choice = response.choices[0].model_copy(update={"reasoning": cut.response.choices[0].reasoning})
        response = response.model_copy(update={"choices": [choice]})
        return _ParsedReply(response, content, parsed, cut.booked.plus(booked), cut.response.tokens)

    async def _climb_retry_ladder(
        self,
        sent: SentRequest,
        response_model: type[BaseModel],
        label: CallLabel,
        ceiling: RateCeiling | None,
        response: ChatReply,
        content: str,
        rejected: ValidationError,
        booked: Booked,
    ) -> _ParsedReply:
        validation_err: ValidationError | None
        validation_err = rejected
        repair_errors: list[RepairAttempt] = []
        # Captured before `response` is rebound to a retry's: the FAILING attempt's own account.
        first = response.tokens
        earlier = first
        first_finish_reason = response.finish_reason
        schema_name = response_model.__name__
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
        repair = {
            **sent.body,
            "messages": [
                *sent.body["messages"],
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
        # A session stays on the host that answered it, which would cut the reply again: another is asked.
        reask = dict((_past_host(sent, response.served_by, ceiling) or sent).body)
        if (pinned_seed := reask.get("seed")) is not None:
            reask["seed"] = pinned_seed + 1
        ladder = (
            [(RETRY_CLEAN_REASK, reask)] if clean_reask else [(RETRY_SCHEMA_REPAIR, repair), (RETRY_CLEAN_REASK, reask)]
        )
        for attempt_no, (retry_kind, body) in enumerate(ladder, start=1):
            repair_errors.append(_retried(validation_err, content, response))
            logger.warning(
                "%s: %s parse failed (%d errors, %d content chars, finish=%s) on %s — %s. "
                "Retrying via %s (rung %d of %d; each is a full call). Errors: %s",
                self._provider_name,
                schema_name,
                validation_err.error_count(),
                content_len,
                first_finish_reason,
                sent.body["model"],
                cause,
                retry_kind,
                attempt_no,
                len(ladder),
                truncate(repair_errors[-1].broke, 900),
            )
            response, content, validation_err, parsed, rung = await self._one_attempt(
                sent.model_copy(update={"body": body}), response_model, label, ceiling
            )
            booked = booked.plus(rung)
            if validation_err is None:
                break
            if attempt_no == len(ladder):
                failed = _ParsedReply(response, content, None, booked, earlier, repair_errors)
                err = ReplyParseError(
                    raw=content,
                    error=validation_err,
                    spent=_llm_response(failed, self._provider_name).step,
                    attempts=attempt_no + 1,
                    first_finish_reason=first_finish_reason,
                    first_content_chars=content_len,
                    first=first,
                    retry_kind=retry_kind,
                    reasoning_chars=_reasoning_chars(response),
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
            earlier = TokenAccount.sum((earlier, response.tokens))
        return _ParsedReply(response, content, parsed, booked, earlier, repair_errors)

    async def _one_attempt(
        self, sent: SentRequest, response_model: type[BaseModel] | None, label: CallLabel, ceiling: RateCeiling | None
    ) -> tuple[ChatReply, str, ValidationError | None, Any, Booked]:
        route, refuser = sent, None

        def rerouted() -> bool:
            nonlocal route
            onward = _past_host(route, refuser, ceiling)
            route = onward or route
            return onward is not None

        async def send() -> ChatReply:
            nonlocal refuser
            try:
                reply = await self._post(route)
            except httpx.HTTPStatusError as refused:
                refuser = refusing_host(refused.response.text)
                if (generated := self._refused_generation(refused, route)) is None:
                    raise
                return generated
            said = _REPLY.validate_json(reply.content)
            if not isinstance(said, ChatReply):
                # The envelope's status, not the 200 it rode: the close reads the fault by it.
                fault = replied(said["error"]["code"], headers=reply.headers, said=reply.text)
                raise FailedSendError(fault._replace(detail=provider_words(reply.text, self._key.secret)))
            if said.choices and said.finish_reason == "error":
                # What its host wrote before it broke off is no answer, and is billed all the same.
                broke = f"{said.served_by or 'the host'} broke off its reply"
                raise FailedSendError(
                    answered(said.bill())._replace(failure=ErrorCategory.SERVER, resendable=True, detail=broke)
                )
            return said

        model, bound = sent.body["model"], _sent_bound(self._spec, sent, ceiling)
        response, booked = await self._admitted_send(
            SendAsk(label, bound, self._key.paid_by, model, self._provider),
            self._backpressure.setdefault(model, Backpressure(f"{self._provider_name} {model}")),
            hosts=sent.hosts,
            send=send,
            rerouted=rerouted,
            billed=ChatReply.bill,
        )
        if not response.choices:
            raise ValueError(f"{self._provider_name} returned empty choices")
        content = response.choices[0].content or ""
        if response.choices[0].tool_calls:
            # The calls are the answer: no schema governs a turn that asks for tools.
            return response, content, None, None, booked
        if response.finish_reason == "length" and response_model is not None:
            # Cut at max_tokens: no repair may close it into a reply.
            cut = ValidationError.from_exception_data(
                response_model.__name__,
                [{"type": "json_invalid", "loc": (), "input": content, "ctx": {"error": "cut"}}],
            )
            return response, content, cut, None, booked
        try:
            parsed = parse_response_content(content, response_model, self._provider_name)
        except ValidationError as err:
            return response, content, err, None, booked
        return response, content, None, parsed, booked

    def _refused_generation(self, exc: httpx.HTTPStatusError, sent: SentRequest) -> ChatReply | None:
        """A refusal that carries its generation, read as the reply it would have been: no usage
        rides a 400, so it reports no bill."""
        raise_if_request_too_large(exc, self._provider_name)
        raise_if_context_overflow(exc, self._provider_name)
        if exc.response.status_code == 404:
            asked = f"{sent.body['model']!r}{sent.hosts}"
            raise ValueError(f"{self._provider_name} does not serve model {asked}: {exc}") from exc
        if (generated := failed_generation(exc)) is None:
            return None
        return ChatReply.model_validate({"model": sent.body["model"], "choices": [{"message": {"content": generated}}]})
