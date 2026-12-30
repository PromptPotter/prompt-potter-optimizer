"""A grader's send (J12): what a part that calls `model` asks, held as it is entered and kept in the reply store.

A grade never sends: it reads the store (`compiler.py::_grader_rows`). A walk's phase enters a row's asks here once
the turns would read it (`turns.py::_ScoringPhase.ask_ready`), so the book holds them in that order (J16)."""

import asyncio
import time
import uuid
from collections.abc import Callable, Mapping, Sequence
from contextlib import AbstractAsyncContextManager, suppress

from promptpotter.domain.evaluator import GraderAsk
from promptpotter.domain.spend import NOTHING_METERED, MeterAmount
from promptpotter.infrastructure.heartbeat import CallBeat, heartbeat
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.openai_compat import request_bound
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.llm.reuse_cache import recorded_reply
from promptpotter.infrastructure.llm.send_failure import FailedSendError, failed_send
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget
from promptpotter.infrastructure.llm.spend_book import CallLabel, HeldOut, SendAsk, bound_book, filed, room
from promptpotter.infrastructure.llm.telemetry import current_round
from promptpotter.infrastructure.llm.wallet import account_stores, keyed_client, sending_key
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.stores import Stores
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
    """``None`` once its reply is held, else its provider's words. A judge's call is small and a resume buys it again,
    so its ask allows one lost reply, a timeout's or a 4xx's. What every next ask would meet raises: a refused key, no
    credit, a route gone. The REPLY is kept, never a verdict, in the bound account's `evaluator_reuse`, which replays,
    meters and keeps it, every send on it."""
    cache = account_stores(f"grader {node}").evaluator_reuse

    async def send() -> LLMResponse:
        # The catch covers the provider's reply alone: the cache's own keep raises.
        try:
            return await _sample(request, provider=provider, node=node)
        except (FailedSendError, UngeneratedRequestError, ValueError) as exc:
            failed = failed_send(exc)
            if failed.failure is ErrorCategory.CONNECTION and failed.resendable:
                raise SendRefusedError(str(exc), category=failed.failure) from exc
            raise _ProviderFailedError(exc) from exc

    try:
        await cache.answer(send, node=node, kind="judge", provider=provider, request=request)
    except _ProviderFailedError as failed:
        return f"{type(failed.cause).__name__}: {failed.cause}"
    return None


async def _sample(request: ChatRequest, *, provider: str, node: str) -> LLMResponse:
    client = keyed_client(label := CallLabel(node, "judge"), provider)
    async with heartbeat(
        CallBeat(uuid.uuid4().hex, node),
        round_num=current_round(),
        start_monotonic=time.monotonic(),
        detail_fn=lambda: client.silence_detail(request.model, role="grader"),
    ):
        with scoped(send_budget=SendBudget(None, attempts=SEND_ATTEMPTS, lost_asks=1)):
            return await client.chat(request, label=label)


async def _held(one: GraderAsk) -> str | None:
    """*one*'s hold on the book, waited for as every send's is: none where no book binds, no rate bounds it, or its
    reply is held (a replay is metered at its own door). A refusal raises."""
    request = one.request
    assert isinstance(request, ChatRequest)
    book = bound_book()
    if book is None or account_stores(f"grader {one.part}").evaluator_reuse.held(one.key) is not None:
        return None
    bound = await request_bound(
        account_stores(one.part).root.home, openai_compat_spec(one.provider), one.provider, request
    )
    label = CallLabel(one.part, "judge")
    send = filed(SendAsk(label, bound, sending_key(label, one.provider).paid_by, request.model))
    waited = None
    while True:
        waited = await room(send, waited)
        with suppress(HeldOut):
            return book.hold(book.expected(send), ledger=None, waited=waited)


def recorded_ask(stores: Stores, one: GraderAsk) -> MeterAmount | None:
    """What *one*'s kept reply recorded, bought or replayed alike; ``None`` where none is kept or it reported no count."""
    request, kept = one.request, stores.evaluator_reuse.banked(one.key)
    assert isinstance(request, ChatRequest)
    if kept is None or kept.usage is None:
        return None
    spent = recorded_reply(kept, node=one.part, kind="judge", provider=one.provider, model=request.model)
    return NOTHING_METERED.plus(*(spend.amount for spend in spent))


async def ask_amount(one: GraderAsk) -> MeterAmount:
    """What sending *one* again is expected to cost: `recorded_ask`, or the request's bound where that knows none."""
    request, store = one.request, account_stores(f"grader {one.part}")
    assert isinstance(request, ChatRequest)
    if (recorded := recorded_ask(store, one)) is not None:
        return recorded
    bound = await request_bound(store.root.home, openai_compat_spec(one.provider), one.provider, request)
    return MeterAmount(usd=bound.usd, tokens=bound.tokens)


async def _asked(one: GraderAsk, entry: Callable[[], AbstractAsyncContextManager[None]]) -> str | None:
    """*one* sent or replayed as soon as its hold is taken under *entry*, and the hold released as it ends: its
    provider's failure, else none. Nothing waits for room on a hold whose send is not out."""
    request, hold = one.request, None
    assert isinstance(request, ChatRequest)
    try:
        async with entry():
            hold = await _held(one)
        with scoped(reservation=hold):
            return await answered(request, provider=one.provider, node=one.part)
    finally:
        if hold is not None and (book := bound_book()) is not None:
            book.charges.release(hold)


# What a row's graders ask on the replies held and what each request failed with; ``None`` where none was asked yet.
type Owed = Callable[[Mapping[str, str] | None], Sequence[GraderAsk]]


async def ask(owed: Owed, entry: Callable[[], AbstractAsyncContextManager[None]]) -> Mapping[str, str]:
    """What a row's graders ask, then what the replies let them ask, until nothing is *owed*: each held under *entry*
    in the order its phase entered the row, and sent then. Answers what each provider failed with, by request; a
    refusal raises."""
    failed: dict[str, str] = {}
    asked: set[str] = set()
    asks = owed(None)
    while asks:
        # Eager, so a row's first hold is taken as its phase enters the row, before a cell the phase sends after it.
        sent = [asyncio.create_task(_asked(one, entry), eager_start=True) for one in asks]
        # Each paid reply is kept: one refused leaves the others to land, then raises.
        said = await asyncio.gather(*sent, return_exceptions=True)
        if fault := next((s for s in said if isinstance(s, BaseException)), None):
            raise fault
        asked |= {one.key for one in asks}
        failed |= {one.key: lost for one, lost in zip(asks, said, strict=True) if isinstance(lost, str)}
        asks = [one for one in owed(failed) if one.key not in asked]
    return failed
