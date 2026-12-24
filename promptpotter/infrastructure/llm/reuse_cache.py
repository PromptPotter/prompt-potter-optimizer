import asyncio
import contextlib
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from promptpotter.domain.failures import OptimizerPromptParseError
from promptpotter.domain.records.llm_calls import REPLY_KINDS, FiledReply, offered_paths
from promptpotter.domain.spend import TokenAccount, TokenUsageKind
from promptpotter.domain.strict_model import filed_dump, filed_json
from promptpotter.infrastructure.llm.base import ChatRequest, LLMResponse
from promptpotter.infrastructure.llm.json_parse import try_parse_json
from promptpotter.infrastructure.llm.spend_book import Booked, refuse_unbounded_replay
from promptpotter.infrastructure.llm.telemetry import (
    RecordedSpend,
    call_priced,
    claim_call_price,
    emit_replay_usage,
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
    # The reply bound to the request's model, and as filed under the kind that model files; both None
    # where the request names no model.
    reply: BaseModel | None
    filed: FiledReply | None
    # A banked reply, which no send made.
    replayed: bool
    duration_s: float


def _read(request: ChatRequest, response: LLMResponse) -> tuple[BaseModel | None, FiledReply | None]:
    """The reply bound to the request's model (the client's parsed model, else its content) and filed under the
    kind that model files: a refusal of either raises ``ValidationError``. A request naming no model reads nothing."""
    if (model := request.response_model) is None:
        return None, None
    landed = response.parsed
    if not isinstance(landed, model):
        landed = model.model_validate(try_parse_json(response.content, request.model) if landed is None else landed)
    filed = None
    if (kind := REPLY_KINDS.kind_filing(model)) is not None:
        offered = offered_paths(request.wire_schema or {}, model)
        filed = FiledReply.model_validate({"kind": kind, "offered": offered, "said": filed_dump(landed, mode="python")})
    return landed, filed


def _recorded(
    banked: LLMResponse, *, node: str, kind: TokenUsageKind, provider: str, model: str
) -> list[RecordedSpend]:
    """Its read sends at the price they were read at, its unread ones on one line more at the bounds they were sent
    under; where no read price stands, one unread line at every send's. None where it reported no count."""
    if (usage := banked.usage) is None:
        return []
    read = Booked(tuple(send for send in banked.sends if not send.closed_unread))
    unread = Booked(tuple(send for send in banked.sends if send.closed_unread))

    def line(usage: TokenAccount, sends: Booked, *, unread: bool, within: Booked) -> RecordedSpend:
        price = replay_price(
            kind,
            usage,
            unread=unread,
            model=banked.model or model,
            provider=provider,
            served_by=banked.served_by,
            cost_usd=sends.usd,
            recorded=None,
        )
        return RecordedSpend(node, usage, price, banked.served_by, within.bound if price.read == "unread" else None)

    lines = [line(usage, read, unread=not read.sends, within=Booked(banked.sends))]
    if unread.sends and lines[0].price.read != "unread":
        lines.append(line(TokenAccount(), unread, unread=True, within=unread))
    return lines


class LLMReuseCache:
    """A reply banked by its request's `hash_call` key, kept once its kind accepts it: the cache wraps
    the send, so the reuse protocol — read, replay, meter, keep — is spelled here once."""

    def __init__(self, base_dir: Path, namespace: str):
        self._namespace = namespace
        self._dir = base_dir / namespace

    def _path(self, key: str) -> Path:
        return self._dir / f"{key}.json"

    def _replay(self, key: str, request: ChatRequest) -> tuple[LLMResponse, BaseModel | None, FiledReply | None] | None:
        """The banked reply, read as a fresh one is, or none: an unreadable entry, or one its kind now
        refuses, is a miss, so the call re-samples."""
        try:
            if (raw := read_bytes_optional(self._path(key))) is None:
                return None
            banked = LLMResponse.model_validate_json(raw)
            reply, filed = _read(request, banked)
        except (OSError, ValueError) as exc:
            logger.warning("LLMReuseCache[%s]: %s unusable, re-sampling — %s", self._namespace, key, exc)
            return None
        logger.debug("LLMReuseCache[%s]: hit %s", self._namespace, key)
        return banked, reply, filed

    async def answer(
        self,
        send: Callable[[], Awaitable[LLMResponse]],
        *,
        node: str,
        kind: TokenUsageKind,
        provider: str,
        request: ChatRequest,
    ) -> Answered:
        """The banked reply, else *send*'s, each read before it is kept or replayed. A replay is metered
        once per campaign, so incurred cost stays invariant to cache history; a fresh reply is kept once
        its kind accepts it, unless empty, or a transient failure replays tenant-wide. A send that raises,
        or a reply its kind refuses (`OptimizerPromptParseError`), keeps nothing; the send metered itself.
        A replay meters what the reply recorded (`_recorded`); a bound a dollar ceiling cannot count is refused
        before the claim."""
        key = hash_call(request, provider=provider)
        started = time.monotonic()
        async with _claim(self._path(key)):
            if (replayed := self._replay(key, request)) is None:
                response = await send()
                # The send metered itself: a later replay of its reply in this campaign meters nothing.
                claim_call_price(key)
                try:
                    reply, filed = _read(request, response)
                except ValidationError as refused:
                    raise OptimizerPromptParseError(
                        response.content,
                        refused,
                        attempts=len(response.schema_repair_errors) + 1,
                        model=response.model,
                        finish_reason=response.finish_reason,
                        usage=response.usage,
                    ) from refused
                # A grader's blank reply was paid and is its answer: kept, so the grade reads no verdict.
                if response.content.strip() or response.parsed is not None or kind == "judge":
                    self._save(key, response)
                return Answered(response, reply, filed, replayed=False, duration_s=round(time.monotonic() - started, 2))
        banked, reply, filed = replayed
        duration_s = round(time.monotonic() - started, 2)
        # A reply that reported no count replays none, as its send filed none.
        if banked.usage is not None and not call_priced(key):
            replays = _recorded(banked, node=node, kind=kind, provider=provider, model=request.model)
            for one in replays:
                if one.price.read == "unread":
                    refuse_unbounded_replay(
                        one.price.kind, one.bound, f"the replay of {node}'s call {key}, its bill never read"
                    )
            if claim_call_price(key):
                for one in replays:
                    emit_replay_usage(one, duration_s=duration_s)
        else:
            claim_call_price(key)
        return Answered(banked, reply, filed, replayed=True, duration_s=duration_s)

    def held(self, key: str) -> str | None:
        """The banked reply's text under *key*, read unmetered, or none: what a grade reads, never sends."""
        return None if (banked := self._banked(key)) is None else banked.content

    def _banked(self, key: str) -> LLMResponse | None:
        try:
            raw = read_bytes_optional(self._path(key))
            return None if raw is None else LLMResponse.model_validate_json(raw)
        except OSError, ValueError:
            return None

    def recorded(
        self, key: str, *, node: str, kind: TokenUsageKind, provider: str, model: str
    ) -> list[RecordedSpend] | None:
        """What the banked reply under *key* recorded of its sends, metering nothing; ``None`` where none is banked."""
        if (banked := self._banked(key)) is None:
            return None
        return _recorded(banked, node=node, kind=kind, provider=provider, model=model)

    def signature(self) -> tuple[int, int]:
        """The store as it stands: its entry count and its directory's ``st_mtime_ns``, which a landed reply moves."""
        try:
            return sum(1 for _ in self._dir.iterdir()), self._dir.stat().st_mtime_ns
        except FileNotFoundError:
            return 0, 0

    def _save(self, key: str, response: LLMResponse) -> None:
        write_text(self._path(key), filed_json(response, indent=2))
        logger.debug("LLMReuseCache[%s]: saved %s", self._namespace, key)
