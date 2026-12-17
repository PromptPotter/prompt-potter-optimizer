import asyncio
import contextlib
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from promptpotter.domain.spend import TokenUsageKind
from promptpotter.domain.strict_model import filed_json
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.openai_compat import request_bound
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.llm.spend_book import bound_book, refuse_unbounded_replay
from promptpotter.infrastructure.llm.telemetry import (
    call_priced,
    claim_call_price,
    emit_replay_usage,
    replay_bound,
    replay_price,
)
from promptpotter.infrastructure.store.io import read_bytes_optional, write_text
from promptpotter.shared.hashing import ADDRESS_HEX, stable_hash

logger = logging.getLogger(__name__)


def hash_call(request: ChatRequest, *, provider: str) -> str:
    """The request as sent, by one rule: each set field, an unset lever absent; its
    `wire_schema`, never a class name."""
    payload: dict[str, Any] = {
        "messages": request.messages,
        "model": request.model,
        "provider": provider,
        "temperature": request.temperature,
        "json_schema": request.wire_schema,
        "seed": request.seed,
        "max_tokens": request.max_tokens,
        "reasoning_effort": request.reasoning_effort,
        "route_order": request.route_order,
        "top_p": request.top_p,
    }
    return stable_hash({k: v for k, v in payload.items() if v is not None}, length=ADDRESS_HEX)


_CLAIMS: dict[Path, tuple[asyncio.Lock, int]] = {}


@contextlib.asynccontextmanager
async def _claim(path: Path) -> AsyncIterator[None]:
    """A miss claims its key; a second asker of it waits on the claim, then reads the bank."""
    lock, askers = _CLAIMS.get(path, (asyncio.Lock(), 0))
    _CLAIMS[path] = (lock, askers + 1)
    try:
        async with lock:
            yield
    finally:
        lock, askers = _CLAIMS[path]
        if askers == 1:
            del _CLAIMS[path]
        else:
            _CLAIMS[path] = (lock, askers - 1)


@dataclass(frozen=True)
class Answered:
    response: LLMResponse
    # A banked reply, which no send made.
    replayed: bool
    duration_s: float


class LLMReuseCache:
    """A reply banked by its call's `hash_call` key: the cache wraps the send, so the reuse
    protocol — replay, meter, keep — is spelled here once."""

    def __init__(self, base_dir: Path, namespace: str):
        self._namespace = namespace
        self._dir = base_dir / namespace

    def _path(self, key: str) -> Path:
        return self._dir / f"{key}.json"

    def _load(self, key: str) -> LLMResponse | None:
        raw = read_bytes_optional(self._path(key))
        return None if raw is None else LLMResponse.model_validate_json(raw)

    def _replay(self, key: str) -> LLMResponse | None:
        """The banked reply, or none: an unreadable entry is a miss, so the call re-samples."""
        try:
            response = self._load(key)
        except (OSError, ValueError) as exc:
            logger.warning("LLMReuseCache[%s]: %s unusable, re-sampling — %s", self._namespace, key, exc)
            return None
        if response is not None:
            logger.debug("LLMReuseCache[%s]: hit %s", self._namespace, key)
        return response

    async def answer(
        self,
        key: str,
        send: Callable[[], Awaitable[LLMResponse]],
        *,
        node: str,
        kind: TokenUsageKind,
        provider: str,
        request: ChatRequest,
    ) -> Answered:
        """The banked reply, else *send*'s. A replay is metered once per campaign, so incurred
        cost stays invariant to cache history; a fresh reply is kept unless empty, or a transient
        failure replays tenant-wide. A send that raises keeps and meters nothing. A replay whose
        price is unread meters at *request*'s send bound, read keyless, and is refused before
        its claim where a dollar ceiling cannot count it."""
        started = time.monotonic()
        async with _claim(self._path(key)):
            if (banked := self._replay(key)) is None:
                response = await send()
                # The send metered itself: a later replay of its reply in this campaign meters nothing.
                claim_call_price(key)
                if response.content.strip() or response.parsed is not None:
                    self._save(key, response)
                return Answered(response, replayed=False, duration_s=round(time.monotonic() - started, 2))
        duration_s = round(time.monotonic() - started, 2)
        # A reply that reported no count replays none, as its send filed none.
        if (usage := banked.usage) is not None and not call_priced(key):
            price = replay_price(
                kind,
                usage,
                unread=banked.unread_sends > 0,
                model=banked.model or request.model,
                provider=provider,
                served_by=banked.served_by,
                cost_usd=banked.cost_usd,
                recorded=None,
            )
            bound = None
            if price.read == "unread" and bound_book() is not None:
                spec = openai_compat_spec(provider)
                each = None if spec is None else (await request_bound(spec, provider, request)).budget
                bound = replay_bound(each, banked.unread_sends)
                refuse_unbounded_replay(price.kind, bound, f"the replay of {node}'s call {key}, its bill never read")
            if claim_call_price(key):
                emit_replay_usage(
                    node=node, usage=usage, duration_s=duration_s, price=price, served_by=banked.served_by, bound=bound
                )
        else:
            claim_call_price(key)
        return Answered(banked, replayed=True, duration_s=duration_s)

    def _save(self, key: str, response: LLMResponse) -> None:
        write_text(self._path(key), filed_json(response, indent=2))
        logger.debug("LLMReuseCache[%s]: saved %s", self._namespace, key)
