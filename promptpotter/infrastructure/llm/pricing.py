"""No LiteLLM dependency, by choice: the rate table is vendored from its price backup (MIT, BerriAI)."""

from __future__ import annotations

import asyncio
import contextlib
import dataclasses
import functools
import json
import logging
import time
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.config.paths import home_from_env
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.model_catalogue import catalogue, catalogue_sig
from promptpotter.infrastructure.store.io import (
    read_bytes_optional,
    unlink_robust,
    write_bytes,
    write_text,
)
from promptpotter.infrastructure.store.read_model import derived, file_sig
from promptpotter.shared.errors import ErrorCategory, SendRefusedError, fault_said
from promptpotter.shared.hashing import stable_hash

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Rate:
    input: float
    output: float
    cache_write: float | None = None
    cache_read: float | None = None
    max_output: int | None = None


@dataclass(frozen=True)
class RateTable:
    rates: Mapping[tuple[str, str], Rate]
    listed_by: Mapping[str, str] = field(default_factory=dict)

    @functools.cached_property
    def providers(self) -> frozenset[str]:
        return frozenset(provider for provider, _ in self.rates)


@dataclass(frozen=True)
class PriceTier:
    from_input_tokens: int
    input: float
    output: float


@dataclass(frozen=True)
class RateCeiling:
    tiers: tuple[PriceTier, ...]
    per_request: float = 0.0
    max_output: int | None = None

    def at(self, input_tokens: int) -> PriceTier:
        reached = [t for t in self.tiers if t.from_input_tokens <= input_tokens]
        return PriceTier(
            input_tokens, max(t.input for t in reached), max(t.output for t in reached)
        )

    def dearest(self) -> PriceTier:
        return self.at(max(t.from_input_tokens for t in self.tiers))


UPSTREAM_URL = (
    "https://raw.githubusercontent.com/BerriAI/litellm/main/"
    "litellm/model_prices_and_context_window_backup.json"
)
BUNDLED_PATH = Path(__file__).parent / "data" / "rates.json"
_FETCH_TIMEOUT_S = 30.0
_MAX_BODY_BYTES = 8 * 1024 * 1024
_TTL_SECONDS = 24 * 60 * 60


class RateBody(StrictModel):
    """One row of `rates.json`, USD per token; ``lister``, the provider listing a bare name."""

    input_cost_per_token: float
    output_cost_per_token: float
    cache_creation_input_token_cost: float | None = None
    cache_read_input_token_cost: float | None = None
    max_output_tokens: int | None = None
    lister: str | None = None


class RatesFile(StrictModel):
    """The bundled floor and the home's cache alike: a name to its one rate body. The cache also
    holds its last try (the once-a-day key), when upstream last answered, and the fault of a try
    since; a cache that does not load is dropped and fetched again, so its shape moves freely."""

    models: dict[str, RateBody]
    tried_at: float | None = None
    fetched_at: float | None = None
    fault: str | None = None

    def unfetched(self) -> str | None:
        """The fault this list stands under, with what it prices off; None for a fresh fetch."""
        if self.fault is None:
            return None
        if self.fetched_at is None:
            return f"{self.fault}; pricing off the bundled floor"
        age_h = (time.time() - self.fetched_at) / 3600
        return f"{self.fault}; pricing off the list fetched {age_h:.1f}h ago"


def _strip_upstream(raw: dict[str, Any]) -> dict[str, RateBody]:
    """The one door upstream's vocabulary reaches: its ``litellm_provider`` is our ``lister``, and a
    row no rate body types (a side unpriced) is no rate."""
    models: dict[str, RateBody] = {}
    for name, body in raw.items():
        if not isinstance(body, dict):
            continue
        kept = {k: body[k] for k in RateBody.model_fields if k in body}
        with contextlib.suppress(ValidationError):
            models[name] = RateBody.model_validate(kept | {"lister": body.get("litellm_provider")})
    return models


def cache_path() -> Path:
    """Resolved per call, as every data-root reader is: a home set after import reads its own rates."""
    return home_from_env() / "rates.json"


def refresh_rates(*, force: bool = False) -> RatesFile:
    """Every process that prices calls it, a launch and the API's sweep, and is answered the list it
    prices off: the home's rates file is the once-a-day key, a failed try is stamped in it too, so a
    dead upstream costs one timeout a day, and its fault stands there until a fetch succeeds."""
    path, now, held = cache_path(), time.time(), _cached()
    if not force and held.tried_at is not None and now - held.tried_at < _TTL_SECONDS:
        return held
    try:
        with urllib.request.urlopen(UPSTREAM_URL, timeout=_FETCH_TIMEOUT_S) as resp:
            payload = resp.read(_MAX_BODY_BYTES + 1)
        if len(payload) > _MAX_BODY_BYTES:
            raise ValueError(f"payload exceeded {_MAX_BODY_BYTES} bytes")
        listed = _strip_upstream(json.loads(payload.decode("utf-8")))
    except (OSError, ValueError) as exc:
        fault = f"rate refresh from upstream failed ({fault_said(exc)[0]})"
        logger.warning("spend: %s; prior or floor", fault)
        held = RatesFile(models=held.models, tried_at=now, fetched_at=held.fetched_at, fault=fault)
    else:
        logger.info("spend: refreshed %d model rates → %s", len(listed), path)
        held = RatesFile(models=listed, tried_at=now, fetched_at=now)
    write_text(path, held.model_dump_json(exclude_none=True))
    return held


def _cached() -> RatesFile:
    """The home's list; one that does not load is dropped, so the next refresh fetches it again,
    and the floor prices meanwhile."""
    path = cache_path()
    try:
        return RatesFile.model_validate_json(read_bytes_optional(path) or '{"models": {}}')
    except ValidationError as exc:
        logger.warning("spend: dropped %s, which does not load (%s)", path, exc)
        unlink_robust(path)
        return RatesFile(models={})


def _models_to_rates(models: Mapping[str, RateBody]) -> RateTable:
    prefixed: dict[tuple[str, str], Rate] = {}
    bare: dict[tuple[str, str], Rate] = {}
    listed_by: dict[str, str] = {}
    for name, body in models.items():
        rate = Rate(
            input=body.input_cost_per_token,
            output=body.output_cost_per_token,
            cache_write=body.cache_creation_input_token_cost,
            cache_read=body.cache_read_input_token_cost,
            max_output=body.max_output_tokens,
        )
        provider, _, model = name.lower().partition("/")
        if model:
            prefixed[provider, model] = rate
        elif lister := (body.lister or "").lower():
            bare[lister, provider] = rate
            listed_by[provider] = lister
    # `prefixed` last: where upstream lists a pair both ways, the row spelling its provider wins.
    return RateTable(bare | prefixed, listed_by)


def load_rates() -> RateTable:
    """Kept by where it reads and what the files hold: a rates file any process rewrites re-prices
    every reader's next send. The shipped floor refuses, the bug it is, and the fetch lies OVER
    it: a row upstream never listed keeps the price the bundle gave it. A home is held as the rows
    it prices apart from the floor, so a home listing nothing new prices off the floor's one table,
    and a process opening many homes holds that table once. A catalogue row's `rate` lies over
    both: the host typed it for a model no list prices as it is served."""
    home = cache_path()
    listed = derived(
        ("rates", home),
        sig=(file_sig(home), file_sig(BUNDLED_PATH), catalogue_sig()),
        compute=lambda: _apart_from(_floor(), _cached().models | _catalogued()),
    )
    return derived(
        ("rates", BUNDLED_PATH, home if listed else None),
        sig=(file_sig(BUNDLED_PATH), (file_sig(home), catalogue_sig()) if listed else None),
        compute=lambda: _models_to_rates(_floor() | listed),
    )


def _catalogued() -> dict[str, RateBody]:
    return {
        f"{provider}/{model}": RateBody(
            input_cost_per_token=rate.input_usd_per_mtok / 1_000_000,
            output_cost_per_token=rate.output_usd_per_mtok / 1_000_000,
        )
        for model, row in catalogue().items()
        for provider, rate in row.rate.items()
    }


def _floor() -> dict[str, RateBody]:
    return RatesFile.model_validate_json(BUNDLED_PATH.read_bytes()).models


def _apart_from(
    floor: Mapping[str, RateBody], models: Mapping[str, RateBody]
) -> dict[str, RateBody]:
    """The rows of *models* the floor does not price as they stand."""
    return {name: body for name, body in models.items() if floor.get(name) != body}


def lookup_rate(model: str | None, provider: str | None) -> Rate | None:
    """A price belongs to the (provider, model) PAIR, so a call naming no provider has none."""
    if not model or not provider:
        return None
    return load_rates().rates.get((provider.lower().strip(), model.lower().strip()))


def priced_pair(
    model: str | None, provider: str | None, *, names_provider: bool
) -> tuple[str | None, str | None]:
    """The ``(model, provider)`` a node's sends are priced as; a connector whose model strings
    name their provider has one with no ``provider`` split here, off the rate table alone: no
    operator-typed string reaches a library's provider resolution."""
    if model is None or not names_provider or provider is not None:
        return model, provider
    name = model.strip()
    table = load_rates()
    prefix, _, rest = name.partition("/")
    if rest and prefix.lower() in table.providers:
        return rest, prefix.lower()
    return name, table.listed_by.get(name.lower())


def compute_usd(
    model: str | None,
    input_tokens: int,
    output_tokens: int,
    *,
    provider: str | None,
    cache_read_tokens: int = 0,
    cache_write_tokens: int = 0,
) -> float | None:
    """An estimate, never a bill; every client hands the cache counts as SUBSETS of *input_tokens*."""
    rate = lookup_rate(model, provider)
    if rate is None:
        return None
    # `cache_*`, never `cached_*`: `cached` names a replay of our own archive, no provider reached.
    cache_read = max(0, int(cache_read_tokens))
    cache_write = max(0, int(cache_write_tokens))
    full_rate_input = max(0, input_tokens - cache_read - cache_write)
    return (
        full_rate_input * rate.input
        + cache_read * (rate.cache_read if rate.cache_read is not None else rate.input)
        + cache_write * (rate.cache_write if rate.cache_write is not None else rate.input)
        + output_tokens * rate.output
    )


OPENROUTER_ENDPOINTS_URL = "https://openrouter.ai/api/v1/models/{model}/endpoints"

# OpenRouter's routing shortcuts: a different ORDER over the same hosts, so the same ceiling.
_ROUTE_SORTS = frozenset({"nitro", "floor"})
# Under the data root: one file per route a fetch answered, so every process reads what any
# process priced, a served menu what a run's child process did.
ROUTE_ANSWERS_DIR = "route_ceilings"


@dataclass(frozen=True)
class ListedHost:
    """One host's row on a route's listing: its tag, the name a reply gives the host that served
    it (`ChatReply.served_by`, the listing's ``provider_name``), and its price; ``tiers`` ``None``
    where the row's price bounds nothing (unlisted, or OpenRouter's "decided per request")."""

    tag: str
    name: str | None
    tiers: tuple[PriceTier, ...] | None
    per_request: float
    max_output: int | None

    def serves(self, pinned: tuple[str, ...]) -> bool:
        """OpenRouter's own matching: a bare slug admits each of its endpoints, a tagged one only
        itself."""
        return any(self.tag == host or self.tag.startswith(f"{host}/") for host in pinned)


@dataclass(frozen=True)
class RouteAnswer:
    """What a fetch of a route's listing answered, and when: every host it lists, whatever a send
    pins (``None`` where the gateway lists no such model, or no row a reader reads), an *outage*
    where none was fetched, keeping the last. It names its route, which the one refresher reads
    back (`refresh_route_answers`), and *since*, its route's first answer of that fate, which a
    re-fetch answering the same keeps."""

    route: str
    at: float
    since: float
    listed: tuple[ListedHost, ...] | None
    outage: str | None

    def ceiling(self, pinned: tuple[str, ...] | None) -> RateCeiling | None:
        return None if self.listed is None else _ceiling_of(self.listed, pinned)

    @property
    def priced(self) -> bool:
        """Whether a host on its listing prices a send left unpinned: its fate."""
        return self.ceiling(None) is not None


ROUTE_ANSWER = TypeAdapter(RouteAnswer)
_OUTAGE_MEMO_S = 60.0


class PriceListUnreachableError(SendRefusedError):
    """An outage, never "no rate bounds this call": a send needing the price is refused unsent."""

    def __init__(self, message: str) -> None:
        super().__init__(message, category=ErrorCategory.PRICE_LIST_UNREACHABLE)


async def rate_ceiling(
    model: str, provider: str, *, hosts: tuple[str, ...] | None = None
) -> RateCeiling | None:
    """Off the event loop only where a gateway's price list must be FETCHED."""
    key = _route_model(model) if provider.lower() == "openrouter" else None
    if key is None:
        return route_ceiling(model, provider, hosts=hosts)
    if (standing := _remembered(key)) is not None:
        return standing.ceiling(hosts)
    return await asyncio.to_thread(route_ceiling, model, provider, hosts=hosts)


def route_ceiling(
    model: str, provider: str, *, hosts: tuple[str, ...] | None = None
) -> RateCeiling | None:
    """A gateway's ceiling is its DEAREST eligible host: whichever answers bills within the hold."""
    if provider.lower() == "openrouter":
        return _openrouter_ceiling(model, hosts)
    rate = lookup_rate(model, provider)
    if rate is None:
        return None
    return RateCeiling(
        tiers=(PriceTier(0, max(rate.input, rate.cache_write or 0.0), rate.output),),
        max_output=rate.max_output,
    )


def route_priced(model: str, provider: str, *, hosts: tuple[str, ...] | None = None) -> bool | None:
    """Whether a dollar ceiling can hold a send on this route: the spend book's own question, asked
    before anything is sent. ``None`` while the price list is unreachable — an outage, not a verdict."""
    try:
        return route_ceiling(model, provider, hosts=hosts) is not None
    except PriceListUnreachableError:
        return None


def remembered_priced(model: str, provider: str) -> bool | None:
    """`route_priced` off what is already known, never a fetch: the last answer any process's
    fetch gave, which the API's sweep keeps fresh (`refresh_route_answers`). ``None`` for a route
    no answer stands for, or whose last try met an outage, which the Start admits through."""
    if provider.lower() != "openrouter":
        return lookup_rate(model, provider) is not None
    key = _route_model(model)
    if key is None:
        return False
    answer = _route_answer(key)
    return None if answer is None or answer.outage else answer.priced


def refresh_route_answers() -> list[str]:
    """Blocking, the API sweep's alone, one rule for both fates: an answer a day past its *since*
    goes, which reads as no answer, offered, and fetched again by its route's next send; a younger
    unpriced or outage one past `_OUTAGE_MEMO_S` is fetched again, a host may price it since. No row
    outlives a day of its answer, and one row's failure ends that row alone: answered as each row
    it left, its route, what failed and the answer it keeps, with that answer's age."""
    answers, left = home_from_env() / ROUTE_ANSWERS_DIR, []
    for path in sorted(answers.glob("*.json")) if answers.is_dir() else ():
        answer = None
        try:
            if (answer := _read_answer(path)) is None:
                continue
            if time.time() - answer.since >= _TTL_SECONDS:
                unlink_robust(path)
            elif time.time() - answer.at >= _stands_for(answer):
                _openrouter_answer(answer.route)
        except (PriceListUnreachableError, OSError) as exc:
            said = fault_said(exc)[0]
            if answer is None:
                left.append(f"{path.stem}: {said}")
                continue
            fate = "a priced" if answer.priced else "an unpriced"
            age_h = (time.time() - answer.at) / 3600
            left.append(f"{answer.route}: {said}; keeping {fate} answer {age_h:.1f}h old")
    return left


def _route_answer_path(route: str) -> Path:
    # Named by its digest: a route may run past what a file name holds.
    return home_from_env() / ROUTE_ANSWERS_DIR / f"{stable_hash(route)}.json"


def _route_answer(route: str) -> RouteAnswer | None:
    return _read_answer(_route_answer_path(route))


def _read_answer(path: Path) -> RouteAnswer | None:
    """A row that does not load is the cache its row declares: dropped, and no answer."""
    raw = read_bytes_optional(path)
    if raw is None:
        return None
    try:
        return ROUTE_ANSWER.validate_json(raw)
    except ValidationError:
        unlink_robust(path)
        return None


def _route_model(model: str) -> str | None:
    """``None`` for a suffix that changes what the call BUYS (``:online`` adds priced search)."""
    base, _, suffix = model.strip().lower().partition(":")
    return base if not suffix or suffix in _ROUTE_SORTS else None


def _remembered(route: str) -> RouteAnswer | None:
    """The route's standing answer, ``None`` where only a fetch answers; an outage inside its
    window raises, in any process."""
    answer = _route_answer(route)
    if answer is None or time.time() - answer.at >= _stands_for(answer):
        return None
    if answer.outage is not None:
        raise PriceListUnreachableError(answer.outage)
    return answer


def _stands_for(answer: RouteAnswer) -> float:
    # An unpriced answer or an outage is re-asked sooner: a host may price the route since.
    return _TTL_SECONDS if answer.priced and answer.outage is None else _OUTAGE_MEMO_S


def _openrouter_ceiling(model: str, pinned: tuple[str, ...] | None) -> RateCeiling | None:
    key = _route_model(model)
    return None if key is None else _openrouter_answer(key).ceiling(pinned)


def _openrouter_answer(route: str) -> RouteAnswer:
    if (standing := _remembered(route)) is not None:
        return standing
    held, outage = _route_answer(route), None
    try:
        listed = _fetch_listing(route)
    except PriceListUnreachableError as exc:
        listed, outage = (None if held is None else held.listed), exc
    now = time.time()
    answer = RouteAnswer(route, now, now, listed, None if outage is None else str(outage))
    if held is not None and held.priced == answer.priced:
        answer = dataclasses.replace(answer, since=held.since)
    write_bytes(_route_answer_path(route), ROUTE_ANSWER.dump_json(answer))
    if outage is not None:
        raise outage
    return answer


def listed_price(
    model: str, served_by: str, *, input_tokens: int, output_tokens: int
) -> tuple[float, str] | None:
    """What *served_by*'s row on *model*'s last fetched OpenRouter listing prices a send at, and
    the row's tag, never a fetch; a host listing several rows reads its dearest. ``None`` where no
    listing stands, it names no such host, or one of the host's rows prices nothing. An estimate:
    every input token at its tier's input price, no cache discount read."""
    key = _route_model(model)
    answer = None if key is None else _route_answer(key)
    rows = [h for h in (answer.listed or ()) if h.name == served_by] if answer is not None else []
    if not rows or any(h.tiers is None for h in rows):
        return None
    tiers = [(h, _host_at(h.tiers or (), input_tokens)) for h in rows]
    return max(
        (h.per_request + input_tokens * tier.input + output_tokens * tier.output, h.tag)
        for h, tier in tiers
    )


def _either(own: float | None, base: float | None) -> float | None:
    return base if own is None else own


def _rate(price: float | None, surcharge: float | None) -> float:
    # An unlisted surcharge is none; an unlisted price leaves the host unpriced.
    if price is None:
        raise ValueError("no price is listed")
    return price if surcharge is None else max(price, surcharge)


class _Price(StrictModel):
    """A price row as OpenRouter lists it, USD per token; ``None`` is unlisted."""

    prompt: float | None = None
    completion: float | None = None
    input_cache_write: float | None = None
    internal_reasoning: float | None = None

    def tier(self, start: int, base: _Price) -> PriceTier:
        """Its prices from *start* input tokens on; a price it leaves unlisted is *base*'s."""
        return PriceTier(
            start,
            _rate(
                _either(self.prompt, base.prompt),
                _either(self.input_cache_write, base.input_cache_write),
            ),
            _rate(
                _either(self.completion, base.completion),
                _either(self.internal_reasoning, base.internal_reasoning),
            ),
        )


class _PriceOverride(_Price):
    # Listed: it prices prompts from this length on. Unlisted: a time-of-day row, from token 0.
    min_prompt_tokens: int | None = None


class _Pricing(_Price):
    request: float = 0.0
    overrides: list[_PriceOverride] = Field(default_factory=list)


class _Endpoint(StrictModel):
    tag: str = ""
    provider_name: str | None = None
    pricing: _Pricing = _Pricing()
    max_completion_tokens: int | None = None
    context_length: int | None = None

    def row(self) -> ListedHost:
        reply = self.max_completion_tokens or self.context_length
        try:
            tiers, request = _host_tiers(self.pricing)
        except ValueError:
            return ListedHost(self.tag, self.provider_name, None, 0.0, reply)
        # A negative price is OpenRouter's "decided per request" — a router, which no list bounds.
        bounded = all(v >= 0 for tier in tiers for v in (tier.input, tier.output))
        return ListedHost(
            self.tag, self.provider_name, tuple(tiers) if bounded else None, request, reply
        )


class _Hosts(StrictModel):
    endpoints: list[_Endpoint] = Field(default_factory=list)


class _EndpointsPayload(StrictModel):
    """OpenRouter's `/models/{model}/endpoints`, the fields a listing's row reads."""

    data: _Hosts


def _fetch_listing(model: str) -> tuple[ListedHost, ...] | None:
    url = OPENROUTER_ENDPOINTS_URL.format(model=model)
    try:
        with urllib.request.urlopen(url, timeout=_FETCH_TIMEOUT_S) as resp:
            payload = json.loads(resp.read(_MAX_BODY_BYTES).decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # The gateway ANSWERED, and a 4xx says it lists no such model: unpriceable, not an outage.
        if 400 <= exc.code < 500 and exc.code not in (408, 429):
            logger.warning("spend: OpenRouter lists no model %s (HTTP %d)", model, exc.code)
            return None
        raise PriceListUnreachableError(
            f"the host price list for {model} could not be fetched from {url}: HTTP {exc.code}"
        ) from exc
    except (urllib.error.URLError, OSError, TimeoutError, json.JSONDecodeError) as exc:
        raise PriceListUnreachableError(
            f"the host price list for {model} could not be fetched from {url}: {exc}"
        ) from exc
    try:
        listed = _EndpointsPayload.model_validate(payload, extra="ignore").data.endpoints
    except ValidationError:
        logger.warning("spend: %s lists hosts no reader can read", model)
        return None
    rows = tuple(e.row() for e in listed)
    if _ceiling_of(rows, None) is None:
        logger.warning("spend: OpenRouter lists no host whose price bounds a send of %s", model)
    return rows


def _ceiling_of(
    listed: tuple[ListedHost, ...], pinned: tuple[str, ...] | None
) -> RateCeiling | None:
    """A gateway's ceiling is its DEAREST eligible host: whichever answers bills within the hold;
    none where no host is eligible, or one's price bounds nothing."""
    eligible = [h for h in listed if not pinned or h.serves(pinned)]
    hosts = [(tiers, h) for h in eligible if (tiers := h.tiers) is not None]
    if not hosts or len(hosts) < len(eligible):
        return None
    starts = sorted({tier.from_input_tokens for tiers, _ in hosts for tier in tiers})
    replies = [h.max_output for _, h in hosts]
    return RateCeiling(
        tiers=tuple(
            PriceTier(
                start,
                max(_host_at(tiers, start).input for tiers, _ in hosts),
                max(_host_at(tiers, start).output for tiers, _ in hosts),
            )
            for start in starts
        ),
        per_request=max(h.per_request for _, h in hosts),
        max_output=None if None in replies else max(r for r in replies if r is not None),
    )


def _host_tiers(pricing: _Pricing) -> tuple[list[PriceTier], float]:
    by_time = [o for o in pricing.overrides if o.min_prompt_tokens is None]
    # A time-of-day override (`utc_start`/`utc_end`) prices from token 0, so the dearest is the base.
    base = [p.tier(0, pricing) for p in (pricing, *by_time)]
    tiers = [PriceTier(0, max(t.input for t in base), max(t.output for t in base))]
    tiers += [
        o.tier(o.min_prompt_tokens, pricing)
        for o in pricing.overrides
        if o.min_prompt_tokens is not None
    ]
    return tiers, pricing.request


def _host_at(tiers: Sequence[PriceTier], input_tokens: int) -> PriceTier:
    return max(
        (t for t in tiers if t.from_input_tokens <= input_tokens),
        key=lambda t: t.from_input_tokens,
    )
