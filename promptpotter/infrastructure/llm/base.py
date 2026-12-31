import asyncio
import functools
import json
import socket
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any, Literal, NamedTuple, NotRequired, Self, TypedDict, cast

import httpx
from pydantic import BaseModel, Field, SecretStr

from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import sent_effort
from promptpotter.domain.round_audit import RepairAttempt
from promptpotter.domain.spend import KeySource, StepUsage, TokenAccount
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.pricing import PriceListUnreachableError, PriceTier, RateCeiling, rate_ceiling
from promptpotter.infrastructure.llm.spend_book import FRAMING_TOKENS, BankedSend, Booked, SendBound, bound_book
from promptpotter.shared.tls import tls_context


class ToolCall(TypedDict):
    """One call a model asked for: ``arguments`` parsed, never the wire's JSON string."""

    id: str
    name: str
    arguments: dict[str, Any]


class ChatMessage(TypedDict):
    """One turn in the provider-neutral shape each client translates to its own wire."""

    role: Literal["system", "user", "assistant", "tool"]
    content: str
    # An assistant turn's calls, replayed so the tool turns after it answer them.
    tool_calls: NotRequired[list[ToolCall]]
    # A tool turn: the call it answers.
    tool_call_id: NotRequired[str]


# Each key under these is a name (a property, a definition), never a keyword.
_NAMED = frozenset({"properties", "patternProperties", "$defs", "definitions"})
# Each value under these is data, never a schema.
_DATA = frozenset({"default", "const", "enum", "examples"})


def strip_titles(schema: object) -> object:
    """A schema is serialized into the INPUT, so Pydantic's auto `title`s are prompt tokens."""
    if isinstance(schema, list):
        return [strip_titles(v) for v in schema]
    if not isinstance(schema, dict):
        return schema
    return {
        k: v if k in _DATA else {name: strip_titles(s) for name, s in v.items()} if k in _NAMED else strip_titles(v)
        for k, v in schema.items()
        if k != "title"
    }


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    # A JSON Schema object, and prompt text: the model reads every field of it.
    parameters: dict[str, Any]


@dataclass(frozen=True)
class ChatRequest:
    """``None`` = not asked for; a client refuses an asked field it cannot send (``OpenAICompatibleClient.SENDS``)."""

    messages: list[ChatMessage]
    model: str
    temperature: float | None = None
    max_tokens: int | None = None
    response_model: type[BaseModel] | None = None
    response_schema: dict[str, Any] | None = None
    reasoning_effort: str | None = None
    top_p: float | None = None
    seed: int | None = None
    route_order: list[str] | None = None
    tools: tuple[Tool, ...] | None = None
    # What a schemaless reply cut at `max_tokens` is asked once more, its own notes at `NOTES_SLOT`, thinking off.
    on_cut: str | None = None
    # The rows of one prompt share it: a gateway sends them to one host, which sells text it has just read cheap. Left
    # to itself it tells sessions apart by their first question too. Never in `hash_call`: it moves a bill, no reply.
    session: str | None = None

    def __post_init__(self) -> None:
        # An empty route pins nothing and the provider's default rung sends nothing: neither is
        # a request, so each is unset once, here, for the send and its `hash_call` key alike.
        if not self.route_order:
            object.__setattr__(self, "route_order", None)
        object.__setattr__(self, "reasoning_effort", sent_effort(self.reasoning_effort))
        # A schema is the model's narrowed wire form: alone, nothing would validate its reply.
        if self.response_schema is not None and self.response_model is None:
            raise ValueError("response_model is None: no model validates the schema's reply")

    @classmethod
    def of(
        cls,
        call: NodeCall,
        messages: list[ChatMessage],
        *,
        response_model: type[BaseModel] | None,
        response_schema: dict[str, Any] | None,
        on_cut: str | None = None,
        session: str | None = None,
    ) -> Self:
        """*messages* asked with every setting *call* lays."""
        return cls(
            messages,
            call.answered_by()[1],
            temperature=call.temperature,
            max_tokens=call.max_tokens,
            response_model=response_model,
            response_schema=response_schema,
            reasoning_effort=call.reasoning_effort,
            top_p=call.top_p,
            seed=call.seed,
            route_order=call.route_order,
            on_cut=on_cut,
            session=session,
        )

    @functools.cached_property
    def wire_schema(self) -> dict[str, Any] | None:
        """The schema SENT under the model's name, titles stripped: `hash_call` keys on it."""
        schema = self.response_schema or (self.response_model.model_json_schema() if self.response_model else None)
        return None if schema is None else cast("dict[str, Any]", strip_titles(schema))

    def asked(self) -> frozenset[str]:
        return frozenset(f.name for f in fields(self) if getattr(self, f.name) is not None)


class LLMResponse(StrictModel):
    content: str = Field(..., description="Response content")
    reasoning: str = Field(
        "",
        description=(
            "The model's own thinking channel (``message.reasoning`` on the "
            "OpenAI-compat wire); empty for non-reasoning models. A CORE field: a "
            "model with nowhere to put its internal process answers without one, so "
            "the slot is part of the ask and capturing it is part of the contract. "
            "Strictly ANALYTICAL — it rides the ledger to the audit trail and the "
            "operator's node detail, and must NEVER feed a gate, metric, validator, "
            "evaluator, or cache key. The same call's own continuation "
            "(``ChatRequest.on_cut``) may read it, nothing wider."
        ),
    )
    model: str = Field(..., description="Model used")
    usage: TokenAccount | None = Field(
        default_factory=TokenAccount,
        description=(
            "What this call consumed. A provider's own spelling stops at the client that "
            "parses it: every client normalizes to this account, and no consumer converts. "
            "``None``: the provider reported no count, never a 0 nor an estimate."
        ),
    )
    sends: tuple[BankedSend, ...] = Field(
        ...,
        description=(
            "What the call's admissions BOOKED, one entry for every send it made over every rung (a resend, a "
            "repair): a replay meters each at its own read price, or at its own bound where its bill was never read."
        ),
    )
    served_by: str | None = Field(
        None,
        description=(
            "WHICH upstream host answered, where the provider is a gateway that routes "
            "onward; ``None`` where it is its own host. Distinct from the provider, which "
            "names who we called and so reads the same for every route through it. "
            "Analytical like ``reasoning`` — never a gate, metric or cache key."
        ),
    )
    finish_reason: str | None = Field(
        None,
        description=(
            "Why the provider stopped the FINAL attempt, in the OpenAI spelling every client "
            "normalizes to — ``length`` is a ``max_tokens`` hit. An earlier attempt's own reason "
            "is its ``schema_repair_errors`` entry's. ``None`` where the provider reported none."
        ),
    )
    parsed: Any | None = Field(
        None,
        description=(
            "Parsed response: the typed Pydantic instance when ``chat`` was called with "
            "``response_model``; ``None`` for text-mode."
        ),
    )
    tool_calls: list[ToolCall] = Field(
        default_factory=list,
        description=(
            "The calls the model asked for, in its order; empty where it answered in text or was "
            "offered no tools. A tool call's ``content`` may be empty: the calls are the answer."
        ),
    )
    schema_repair_errors: list[RepairAttempt] = Field(
        default_factory=list,
        description=(
            "Each attempt retried past, one entry per paid retry before the parsed response "
            "landed — empty on a clean first parse. Its length is the retry count: bad templates "
            "produce schema-noncompliant JSON and silently double-up the LLM spend; an entry "
            "says which rule the prompt fails to teach, or that the budget ran out and on what."
        ),
    )

    @property
    def cost_usd(self) -> float | None:
        """What its sends booked, unknown where one's bill is, never a smaller price."""
        return Booked(self.sends).usd

    @property
    def unread_sends(self) -> int:
        return len(Booked(self.sends).unread.sends)

    @property
    def step(self) -> StepUsage:
        """What the call spent over its every send, as a cell files it on the node that made it."""
        read, lost = Booked(self.sends).read, Booked(self.sends).unread
        return StepUsage(
            self.usage or TokenAccount(),
            cost_usd=read.usd if read.sends else None,
            at_most_usd=lost.bound.usd if lost.sends and lost.bound is not None else None,
            model=self.model,
            served_by=self.served_by,
            finish_reason=self.finish_reason,
            reasked_stops=tuple(stop for tried in self.schema_repair_errors if (stop := tried.finish_reason)),
            unreported_attempts=len(lost.sends),
        )


# Per send, its whole reply: a reasoning model may think for minutes before its first byte.
WIRE_TIMEOUT_S = 600.0

# A wait no read clock cuts short (a slow first byte, a remote cell) tells a dropped link from an
# answer still coming only by TCP keepalive: about 30s of unanswered probes and the read raises
# a broken connection, which `send_failure.py` resends. A platform lacking a knob keeps its own.
KEEPALIVE_OPTIONS = [(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)] + [
    (socket.IPPROTO_TCP, getattr(socket, knob), value)
    for knob, value in (("TCP_KEEPIDLE", 15), ("TCP_KEEPINTVL", 5), ("TCP_KEEPCNT", 3))
    if hasattr(socket, knob)
]


# Per running loop: a pooled connection is its opening loop's, and a teleprompter compile runs its
# sends under an `asyncio.run` of its own. A closed loop's pools are dropped.
_POOLS: dict[asyncio.AbstractEventLoop, dict[tuple[str, float], httpx.AsyncClient]] = {}


def wire_client(base_url: str, *, timeout_s: float) -> httpx.AsyncClient:
    """One pool per host on the running loop, holding no key: each send carries its own
    (`openai_compat.py::OpenAICompatibleClient._post`).

    Resends nothing: `OpenAICompatibleClient._admitted_send` is the one loop, and each resend a bill."""
    for closed in [loop for loop in _POOLS if loop.is_closed()]:
        del _POOLS[closed]
    pools = _POOLS.setdefault(asyncio.get_running_loop(), {})
    if (client := pools.get((base_url, timeout_s))) is None:
        client = pools[base_url, timeout_s] = httpx.AsyncClient(
            base_url=base_url,
            timeout=httpx.Timeout(timeout_s, connect=5.0),
            transport=httpx.AsyncHTTPTransport(
                verify=tls_context(),
                limits=httpx.Limits(max_connections=1000, max_keepalive_connections=100),
                socket_options=KEEPALIVE_OPTIONS,
            ),
        )
    return client


def send_bound(ceiling: RateCeiling | None, *, sent: object, max_tokens: int | None) -> SendBound:
    # In bytes: no token is shorter than one.
    input_tokens = len(json.dumps(sent, ensure_ascii=False, default=str).encode()) + FRAMING_TOKENS
    output = max_tokens
    if output is None and ceiling is not None:
        output = ceiling.max_output
    if ceiling is None or output is None:
        return SendBound(input_tokens=input_tokens, output_tokens=output, usd=None)
    usd = ceiling.per_request + ceiling.at(input_tokens).usd(input_tokens, output)
    return SendBound(input_tokens=input_tokens, output_tokens=output, usd=usd)


async def hold_ceiling(
    home: Path, model: str, provider: str, *, hosts: tuple[str, ...] | None = None, cap: PriceTier | None = None
) -> RateCeiling | None:
    try:
        return await rate_ceiling(home, model, provider, hosts=hosts, cap=cap)
    except PriceListUnreachableError:
        # Under a USD limit an unfetched price list is an OUTAGE, never "a call no rate bounds".
        book = bound_book()
        if book is not None and book.prices_sends():
            raise
        return None


class ProviderKey(NamedTuple):
    """The key a client sends on, never empty, and whose wallet each of its sends draws."""

    secret: SecretStr
    paid_by: KeySource
