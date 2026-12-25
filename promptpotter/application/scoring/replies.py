"""A grader's send (J12): what a part that calls `model` asks, held as it is entered and kept in the reply store.

A grade never sends: it reads the store (`compiler.py::_grader_rows`). A walk's phase enters a row's asks here once
the turns would read it (`turns.py::_ScoringPhase.ask_ready`), so the book holds them in that order (J16)."""

import asyncio
import time
import uuid
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress

from promptpotter.domain.evaluator import GraderAsk
from promptpotter.domain.spend import NOTHING_METERED, KeySource, MeterAmount
from promptpotter.infrastructure.heartbeat import CallBeat, heartbeat
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.openai_compat import request_bound
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.llm.reuse_cache import recorded_reply
from promptpotter.infrastructure.llm.send_failure import FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import (
    Booked,
    CallLabel,
    HeldOut,
    SendBound,
    asked_of,
    bound_book,
    filed,
    room,
)
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.llm.wallet import account_stores, keyed_client, sending_key
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import ErrorCategory, SendRefusedError, UngeneratedRequestError


class _ProviderFailedError(Exception):
    """The provider's reply failed: the one failure an ask turns into an absent part."""

    def __init__(self, cause: Exception) -> None:
        super().__init__(str(cause))
        self.cause = cause


def request_of(model: str, prompt: str, *, temperature: float, max_tokens: int | None) -> ChatRequest:
    """The one request a grader's `model` call builds, which `hash_call` files its reply under."""
    return ChatRequest(
        messages=[{"role": "user", "content": prompt}], model=model, temperature=temperature, max_tokens=max_tokens
    )


async def answered(request: ChatRequest, *, provider: str, node: str) -> str | None:
    """``None`` once its reply is held, else its provider's words: a send that failed, a timeout or a 4xx, is asked
    once more. What every next ask would meet raises: a refused key, no credit, a route gone. The REPLY is kept, never
    a verdict, in the bound account's `evaluator_reuse`, which replays, meters and keeps it, both sends on it."""
    started = time.monotonic()
    cache = account_stores(f"grader {node}").evaluator_reuse

    async def send() -> LLMResponse:
        lost: Booked | None = None
        while True:
            # The catch covers the provider's reply alone: the cache's own keep raises.
            try:
                reply = await _sample(request, provider=provider, node=node, started=started)
                if lost is not None:
                    reply.sends = (*lost.sends, *reply.sends)
                return reply
            except (FailedSendError, UngeneratedRequestError, ValueError) as exc:
                failed = failed_send(exc)
                if failed.failure is ErrorCategory.CONNECTION and failed.resendable:
                    raise SendRefusedError(str(exc), category=failed.failure) from exc
                # Asked already on each of its attempts, or refused for what it asks: a next ask meets the same.
                if lost is not None or failed.resendable or not isinstance(exc, FailedSendError):
                    raise _ProviderFailedError(exc) from exc
                lost = exc.booked

    try:
        await cache.answer(send, node=node, kind="judge", provider=provider, request=request)
    except _ProviderFailedError as failed:
        return f"{type(failed.cause).__name__}: {failed.cause}"
    return None


async def _sample(request: ChatRequest, *, provider: str, node: str, started: float) -> LLMResponse:
    client = keyed_client(provider)
    async with heartbeat(
        CallBeat(uuid.uuid4().hex, node),
        round_num=current_round(),
        start_monotonic=started,
        detail_fn=lambda: client.silence_detail(request.model, role="grader"),
    ):
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS)):
            return await client.chat(request, label=CallLabel(node, "judge"))


async def _held(most: Sequence[GraderAsk]) -> dict[tuple[str, str], str]:
    """A row's holds on the book by part and request, one for each it may ask (*most*) at the key that pays it, admitted
    together and waited for as every send's is: none where no book binds or no rate bounds an ask, nor for a reply
    held (a replay is metered at its own door), unless all its part may ask are: it awaits one none of them states. A
    refusal raises."""
    if (book := bound_book()) is None:
        return {}
    bounds: dict[tuple[str, str], tuple[SendBound, KeySource]] = {}
    models: dict[str, None] = {}
    stores = account_stores("a row's graders")
    unkept = [one for one in most if stores.evaluator_reuse.held(one.key) is None]
    paying = {one.part for one in unkept}
    for one in (*unkept, *(one for one in most if one.part not in paying)):
        request = one.request
        assert isinstance(request, ChatRequest)
        if (spec := openai_compat_spec(one.provider)) is None:
            continue
        bound = await request_bound(stores.root.home, spec, one.provider, request)
        bounds[one.part, one.key] = bound, sending_key(one.provider).paid_by
        models[request.model] = None
    if not bounds:
        return {}
    label = filed(CallLabel(" + ".join(dict.fromkeys(part for part, _ in bounds)), "judge"))
    model, waited = " + ".join(models), None
    while True:
        each = [(asked_of(CallLabel(part, "judge"), bound), payer) for (part, _), (bound, payer) in bounds.items()]
        waited = await room(label, each, model=model, waited=waited)
        with suppress(HeldOut):
            held = book.holds(each, label, what=f"{label.node} on {model}", ledger=None, waited=waited)
            return dict(zip(bounds, held, strict=True))


def _drawn(
    asks: Sequence[GraderAsk], holds: Mapping[tuple[str, str], str], drawn: set[str]
) -> dict[tuple[str, str], str]:
    """The hold each of *asks* draws on: its own request's, else one its part took for another prompt a condition may
    pick, else any of the row's. One drawing on none of them would wait for a hold its own row lets go at its end."""
    on = {at: holds[at] for one in asks if (at := (one.part, one.key)) in holds}
    for one in asks:
        if holds and (one.part, one.key) not in on:
            free = [
                hold for (part, _), hold in holds.items() if part == one.part and hold not in {*drawn, *on.values()}
            ]
            on[one.part, one.key] = next(iter([*free, *holds.values()]))
    drawn |= {*on.values()}
    return on


async def ask_amount(one: GraderAsk) -> MeterAmount:
    """What sending *one* again is expected to cost, alike whether its reply was bought or replayed: what the kept
    reply recorded, or the request's bound where none is kept or it reported no count."""
    request, store = one.request, account_stores(f"grader {one.part}")
    assert isinstance(request, ChatRequest)
    kept = store.evaluator_reuse.banked(one.key)
    if kept is not None and kept.usage is not None:
        spent = recorded_reply(kept, node=one.part, kind="judge", provider=one.provider, model=request.model)
        return NOTHING_METERED.plus(*(spend.amount for spend in spent))
    if (spec := openai_compat_spec(one.provider)) is None:
        return MeterAmount()
    bound = await request_bound(store.root.home, spec, one.provider, request)
    return MeterAmount(usd=bound.usd, tokens=bound.tokens)


# What a row's graders ask on the replies held and what each request failed with; ``None`` where none was asked yet.
type Owed = Callable[[Mapping[str, str] | None], Sequence[GraderAsk]]


async def ask(owed: Owed, most: Sequence[GraderAsk], entry: asyncio.Lock) -> Mapping[str, str]:
    """What a row's graders ask, then what the replies let them ask, until nothing is *owed*, none waiting for a reply
    it does not read: each under its own hold of the *most* the row may ask, all taken at once under *entry* in the
    order its phase entered the row, so no order of replies decides which ask a cap refuses. Answers what each provider
    failed with, by request; a refusal raises."""

    async def sent(one: GraderAsk, on: str | None) -> str | None:
        assert isinstance(one.request, ChatRequest)
        with scoped(reservation=on):
            return await answered(one.request, provider=one.provider, node=one.part)

    failed: dict[str, str] = {}
    asked, drawn = set[str](), set[str]()
    async with entry:
        holds = await _held(most)
    try:
        asks = owed(None)
        while asks:
            # Each paid reply is kept: one refused leaves the others to land, then raises.
            on = _drawn(asks, holds, drawn)
            sends = (sent(one, on.get((one.part, one.key))) for one in asks)
            said = await asyncio.gather(*sends, return_exceptions=True)
            if fault := next((s for s in said if isinstance(s, BaseException)), None):
                raise fault
            asked |= {one.key for one in asks}
            failed |= {one.key: lost for one, lost in zip(asks, said, strict=True) if isinstance(lost, str)}
            asks = [one for one in owed(failed) if one.key not in asked]
    finally:
        if (book := bound_book()) is not None:
            for hold in holds.values():
                book.charges.release(hold)
    return failed
