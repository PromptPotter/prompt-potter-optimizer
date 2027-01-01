"""No LiteLLM dependency, by choice: the rate table is vendored from its price backup (MIT, BerriAI)."""

import asyncio
import contextlib
import dataclasses
import functools
import json
import logging
import time
import urllib.error
import urllib.request
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import Field, TypeAdapter, ValidationError

from promptpotter.domain.strict_model import FrozenModel, StrictModel, filed_json
from promptpotter.infrastructure.llm.model_catalogue import catalogue, catalogue_files
from promptpotter.infrastructure.store.io import read_bytes_optional, unlink_robust, write_bytes, write_text
from promptpotter.infrastructure.store.lines import derived
from promptpotter.shared.errors import ErrorCategory, SendRefusedError, fault_said
from promptpotter.shared.hashing import stable_hash

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RateTable:
    rates: Mapping[tuple[str, str], Rate]
    listed_by: Mapping[str, str] = field(default_factory=dict)

    @functools.cached_property
    def providers(self) -> frozenset[str]:
        return frozenset(provider for provider, _ in self.rates)


# Each side's listed price, which a gateway's `max_price` is laid against, and apart from it the surcharge listed beside
# it (a cache write, reasoning), which no cap lowers.
@dataclass(frozen=True)
class PriceTier:
    from_input_tokens: int
    input: float
    output: float
    cache_write: float
    reasoning: float

    def usd(self, input_tokens: int, output_tokens: int) -> float:
        """The most those tokens bill: each side at the dearer of its price and its surcharge."""
        read, written = max(self.input, self.cache_write), max(self.output, self.reasoning)
        return input_tokens * read + output_tokens * written

    @classmethod
    def dearest(cls, start: int, tiers: Iterable[PriceTier]) -> PriceTier:
        return cls(
            start, *map(max, zip(*((t.input, t.output, t.cache_write, t.reasoning) for t in tiers), strict=True))
        )


@dataclass(frozen=True)
class RateCeiling:
    tiers: tuple[PriceTier, ...]
    per_request: float = 0.0
    max_output: int | None = None
    # The hosts that may answer, as the gateway lists them.
    hosts: tuple[ListedHost, ...] = ()
    # What a send asks its gateway to refuse a host above; unset, the dearest of its hosts' prices.
    limit: PriceTier | None = None

    def at(self, input_tokens: int) -> PriceTier:
        return PriceTier.dearest(input_tokens, (t for t in self.tiers if t.from_input_tokens <= input_tokens))

    def max_price(self) -> PriceTier:
        return self.limit or self.at(max(t.from_input_tokens for t in self.tiers))

    def near_cheapest(self, asked: frozenset[str]) -> RateCeiling:
        """It at `LIMIT_OVER_CHEAPEST` the lowest price of each side among its hosts that take *asked*, and no lower than
        its two cheapest hosts charge: with one of them down the other answers."""
        hosts = [h for h in self.hosts if asked <= h.takes] or self.hosts
        listed = [(h, _host_at(h.tiers or (), 0)) for h in hosts]
        two = sorted((t for _, t in listed), key=lambda t: t.input + t.output)[:2]
        read = max(LIMIT_OVER_CHEAPEST * min(t.input for _, t in listed), *(t.input for t in two))
        written = max(LIMIT_OVER_CHEAPEST * min(t.output for _, t in listed), *(t.output for t in two))
        within = [h for h, t in listed if t.input <= read and t.output <= written]
        return _bounding(within, PriceTier(0, read, written, 0.0, 0.0))


UPSTREAM_URL = (
    "https://raw.githubusercontent.com/BerriAI/litellm/main/litellm/model_prices_and_context_window_backup.json"
)
BUNDLED_PATH = Path(__file__).parent / "data" / "rates.json"
_FETCH_TIMEOUT_S = 30.0
_MAX_BODY_BYTES = 8 * 1024 * 1024
_TTL_SECONDS = 24 * 60 * 60


class Rate(FrozenModel):
    """One row of `rates.json`, USD per token; ``lister``, the provider listing a bare name."""

    input_cost_per_token: float
    output_cost_per_token: float
    cache_creation_input_token_cost: float | None = None
    cache_read_input_token_cost: float | None = None
    max_output_tokens: int | None = None
    lister: str | None = None


class RatesFile(StrictModel):
    """The bundled floor and the home's cache alike; the cache also holds its last try (the
    once-a-day key), when upstream last answered, and the fault of a try since."""

    models: dict[str, Rate]
    tried_at: float | None = None
    fetched_at: float | None = None
    fault: str | None = None

    def unfetched(self) -> str | None:
        if self.fault is None:
            return None
        if self.fetched_at is None:
            return f"{self.fault}; pricing off the bundled floor"
        age_h = (time.time() - self.fetched_at) / 3600
        return f"{self.fault}; pricing off the list fetched {age_h:.1f}h ago"


_RATES_FILE = TypeAdapter(RatesFile)


def _strip_upstream(raw: dict[str, Any]) -> dict[str, Rate]:
    """The one door upstream's vocabulary reaches: its ``litellm_provider`` is our ``lister``, and a
    row no rate body types (a side unpriced) is no rate."""
    models: dict[str, Rate] = {}
    for name, body in raw.items():
        if not isinstance(body, dict):
            continue
        kept = {k: body[k] for k in Rate.model_fields if k in body}
        with contextlib.suppress(ValidationError):
            models[name] = Rate.model_validate(kept | {"lister": body.get("litellm_provider")})
    return models


def cache_path(home: Path) -> Path:
    return home / "rates.json"


def refresh_rates(home: Path, *, force: bool = False) -> RatesFile:
    """The list a process prices off: the home's rates file is the once-a-day key, a failed try
    stamped in it too, so a dead upstream costs one timeout a day."""
    path, now, held = cache_path(home), time.time(), _cached(home)
    if not force and held.tried_at is not None and now - held.tried_at < _TTL_SECONDS:
        return held
    try:
        listed = _strip_upstream(_fetched(UPSTREAM_URL))
    except (OSError, ValueError) as exc:
        fault = f"rate refresh from upstream failed ({fault_said(exc)[0]})"
        logger.warning("spend: %s; prior or floor", fault)
        held = RatesFile(models=held.models, tried_at=now, fetched_at=held.fetched_at, fault=fault)
    else:
        logger.info("spend: refreshed %d model rates → %s", len(listed), path)
        held = RatesFile(models=listed, tried_at=now, fetched_at=now)
    write_text(path, filed_json(held, exclude_none=True))
    return held


def _fetched(url: str) -> Any:
    with urllib.request.urlopen(url, timeout=_FETCH_TIMEOUT_S) as resp:
        payload = resp.read(_MAX_BODY_BYTES + 1)
    if len(payload) > _MAX_BODY_BYTES:
        raise ValueError(f"payload exceeded {_MAX_BODY_BYTES} bytes")
    return json.loads(payload.decode("utf-8"))


def _kept[T](path: Path, adapter: TypeAdapter[T]) -> T | None:
    """A fetched list as the home keeps it; one that does not load is dropped, and refetched."""
    if (raw := read_bytes_optional(path)) is None:
        return None
    try:
        return adapter.validate_json(raw)
    except ValidationError as exc:
        logger.warning("spend: dropped %s, which does not load (%s)", path, exc)
        unlink_robust(path)
        return None


def _cached(home: Path) -> RatesFile:
    """The floor prices while the home holds no list."""
    return _kept(cache_path(home), _RATES_FILE) or RatesFile(models={})


def _models_to_rates(models: Mapping[str, Rate]) -> RateTable:
    prefixed: dict[tuple[str, str], Rate] = {}
    bare: dict[tuple[str, str], Rate] = {}
    listed_by: dict[str, str] = {}
    for name, rate in models.items():
        provider, _, model = name.lower().partition("/")
        if model:
            prefixed[provider, model] = rate
        elif lister := (rate.lister or "").lower():
            bare[lister, provider] = rate
            listed_by[provider] = lister
    # `prefixed` last: where upstream lists a pair both ways, the row spelling its provider wins.
    return RateTable(bare | prefixed, listed_by)


def load_rates(home: Path) -> RateTable:
    """The fetch lies OVER the shipped floor, and a catalogue row's `rate` over both."""
    path = cache_path(home)

    def laid() -> RateTable:
        floor = RatesFile.model_validate_json(BUNDLED_PATH.read_bytes()).models
        return _models_to_rates(floor | _cached(home).models | _catalogued(home))

    return derived(("rates", path), laid, of=[path, BUNDLED_PATH, *catalogue_files(home)])


def _catalogued(home: Path) -> dict[str, Rate]:
    return {
        f"{provider}/{model}": Rate(
            input_cost_per_token=rate.input_usd_per_mtok / 1_000_000,
            output_cost_per_token=rate.output_usd_per_mtok / 1_000_000,
        )
        for model, row in catalogue(home).models.items()
        for provider, rate in row.rate.items()
    }


def lookup_rate(home: Path, model: str | None, provider: str | None) -> Rate | None:
    """A price belongs to the (provider, model) PAIR, so a call naming no provider has none."""
    if not model or not provider:
        return None
    return load_rates(home).rates.get((provider.lower().strip(), model.lower().strip()))


def priced_pair(
    home: Path, model: str | None, provider: str | None, *, names_provider: bool
) -> tuple[str | None, str | None]:
    """The ``(model, provider)`` a node's sends are priced as; a model string naming its provider
    is split here, off the rate table alone."""
    if model is None or not names_provider or provider is not None:
        return model, provider
    name = model.strip()
    table = load_rates(home)
    prefix, _, rest = name.partition("/")
    if rest and prefix.lower() in table.providers:
        return rest, prefix.lower()
    return name, table.listed_by.get(name.lower())


def compute_usd(
    home: Path,
    model: str | None,
    input_tokens: int,
    output_tokens: int,
    *,
    provider: str | None,
    cache_read_tokens: int = 0,
    cache_write_tokens: int = 0,
) -> float | None:
    """An estimate, never a bill; every client hands the cache counts as SUBSETS of *input_tokens*."""
    rate = lookup_rate(home, model, provider)
    if rate is None:
        return None
    # `cache_*`, never `cached_*`: `cached` names a replay of our own archive, no provider reached.
    cache_read = max(0, int(cache_read_tokens))
    cache_write = max(0, int(cache_write_tokens))
    full_rate_input = max(0, input_tokens - cache_read - cache_write)
    full, cached, written = (
        rate.input_cost_per_token,
        rate.cache_read_input_token_cost,
        rate.cache_creation_input_token_cost,
    )
    return (
        full_rate_input * full
        + cache_read * (cached if cached is not None else full)
        + cache_write * (written if written is not None else full)
        + output_tokens * rate.output_cost_per_token
    )


OPENROUTER_ENDPOINTS_URL = "https://openrouter.ai/api/v1/models/{model}/endpoints"

# OpenRouter's routing shortcuts: a different ORDER over the same hosts, so the same ceiling.
_ROUTE_SORTS = frozenset({"nitro", "floor"})
# A send that names no host asks OpenRouter for the cheapest one no slower than this (tokens a second), at no more than
# this many times the cheapest price: as right as with nothing said (85.8 in 100), at a seventh of the price, 0.94 s
# for 0.52 (DeepSeek V4.1 flash, 1,200 rows, 2026-12-31).
SLOW_BELOW_TPS = 20
LIMIT_OVER_CHEAPEST = 2
# Under the data root: one file per route a fetch answered, so every process reads what any
# process priced, a served menu what a run's child process did.
ROUTE_ANSWERS_DIR = "route_ceilings"


@dataclass(frozen=True)
class ListedHost:
    """One host's row on a route's listing (*name* is `ChatReply.served_by`); ``tiers`` ``None``
    where the row's price bounds nothing (unlisted, or OpenRouter's "decided per request")."""

    tag: str
    name: str | None
    tiers: tuple[PriceTier, ...] | None
    per_request: float
    max_output: int | None
    takes: frozenset[str]

    def serves(self, pinned: Sequence[str]) -> bool:
        """OpenRouter's own matching: a bare slug admits each of its endpoints, a tagged one only
        itself."""
        return any(self.tag == host or self.tag.startswith(f"{host}/") for host in pinned)


@dataclass(frozen=True)
class RouteAnswer:
    """What a fetch of a route's listing answered, and when (``listed`` ``None`` where the gateway
    lists no such model), an *outage* where none was fetched, keeping the last; *since* is its
    route's first answer of that fate."""

    route: str
    at: float
    since: float
    listed: tuple[ListedHost, ...] | None
    outage: str | None

    def ceiling(self, pinned: tuple[str, ...] | None, cap: PriceTier | None = None) -> RateCeiling | None:
        return None if self.listed is None else _ceiling_of(self.listed, pinned, cap)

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
    home: Path, model: str, provider: str, *, hosts: tuple[str, ...] | None = None, cap: PriceTier | None = None
) -> RateCeiling | None:
    """Off the event loop only where a gateway's price list must be FETCHED."""
    key = _route_model(model) if provider.lower() == "openrouter" else None
    if key is None:
        return route_ceiling(home, model, provider, hosts=hosts)
    if (standing := _remembered(home, key)) is not None:
        return standing.ceiling(hosts, cap)
    return await asyncio.to_thread(route_ceiling, home, model, provider, hosts=hosts, cap=cap)


def route_ceiling(
    home: Path, model: str, provider: str, *, hosts: tuple[str, ...] | None = None, cap: PriceTier | None = None
) -> RateCeiling | None:
    """A gateway's ceiling is its DEAREST eligible host: whichever answers bills within the hold."""
    if provider.lower() == "openrouter":
        return None if (key := _route_model(model)) is None else _openrouter_answer(home, key).ceiling(hosts, cap)
    if (rate := lookup_rate(home, model, provider)) is None:
        return None
    written = rate.cache_creation_input_token_cost or 0.0
    tier = PriceTier(0, rate.input_cost_per_token, rate.output_cost_per_token, written, 0.0)
    return RateCeiling(tiers=(tier,), max_output=rate.max_output_tokens)


def remembered_ceiling(home: Path, model: str, provider: str, hosts: tuple[str, ...] | None) -> RateCeiling | None:
    """`route_ceiling` off the last answer any process's fetch gave, however old, never a fetch."""
    if provider.lower() != "openrouter":
        return route_ceiling(home, model, provider, hosts=hosts)
    answer = None if (key := _route_model(model)) is None else _route_answer(home, key)
    return None if answer is None else answer.ceiling(hosts)


def route_priced(home: Path, model: str, provider: str, *, hosts: tuple[str, ...] | None = None) -> bool | None:
    """Whether a dollar ceiling can hold a send on this route: the spend book's own question, asked
    before anything is sent. ``None`` while the price list is unreachable — an outage, not a verdict."""
    try:
        return route_ceiling(home, model, provider, hosts=hosts) is not None
    except PriceListUnreachableError:
        return None


def misnamed_hosts(home: Path, model: str, provider: str, hosts: tuple[str, ...]) -> dict[str, str]:
    """Each pinned host the route's listing spells another way, by the spelling it lists, and every one where it lists
    none of them, by what it lists instead. Empty where nothing is listed or the list is unreachable."""
    key = _route_model(model) if provider.lower() == "openrouter" else None
    try:
        listed = () if key is None else _openrouter_answer(home, key).listed or ()
    except PriceListUnreachableError:
        return {}
    absent = [host for host in hosts if not any(row.serves((host,)) for row in listed)]
    slugs = {(row.name or "").lower(): row.tag.partition("/")[0] for row in listed}
    slugs |= {slug: slug for slug in slugs.values()}
    # A pin beside a served one may be a host gone from the list, which the route does without.
    instead = " or ".join(sorted(set(slugs.values()))) if len(absent) == len(hosts) else ""
    return {host: said for host in absent if (said := slugs.get(host.lower().partition("/")[0], instead))}


def remembered_priced(home: Path, model: str, provider: str) -> bool | None:
    """`route_priced` off the last answer any process's fetch gave, never a fetch; ``None`` for a
    route no answer stands for, or whose last try met an outage."""
    if provider.lower() != "openrouter":
        return lookup_rate(home, model, provider) is not None
    if (key := _route_model(model)) is None:
        return False
    answer = _route_answer(home, key)
    return None if answer is None or answer.outage else answer.priced


def refresh_route_answers(home: Path) -> list[str]:
    """Blocking, the API sweep's alone: an answer a day past its *since* goes; a younger unpriced
    or outage one past `_OUTAGE_MEMO_S` is fetched again. Answered as each row a failure left."""
    answers, left = home / ROUTE_ANSWERS_DIR, []
    for path in sorted(answers.glob("*.json")) if answers.is_dir() else ():
        answer = None
        try:
            if (answer := _kept(path, ROUTE_ANSWER)) is None:
                continue
            if time.time() - answer.since >= _TTL_SECONDS:
                unlink_robust(path)
            elif time.time() - answer.at >= _stands_for(answer):
                _openrouter_answer(home, answer.route)
        except (PriceListUnreachableError, OSError) as exc:
            said = fault_said(exc)[0]
            if answer is None:
                left.append(f"{path.stem}: {said}")
                continue
            fate = "a priced" if answer.priced else "an unpriced"
            age_h = (time.time() - answer.at) / 3600
            left.append(f"{answer.route}: {said}; keeping {fate} answer {age_h:.1f}h old")
    return left


def _route_answer_path(home: Path, route: str) -> Path:
    # Named by its digest: a route may run past what a file name holds.
    return home / ROUTE_ANSWERS_DIR / f"{stable_hash(route)}.json"


def _route_answer(home: Path, route: str) -> RouteAnswer | None:
    path = _route_answer_path(home, route)
    return derived(("route answer", path), of=[path], compute=lambda: _kept(path, ROUTE_ANSWER))


def _route_model(model: str) -> str | None:
    """``None`` for a suffix that changes what the call BUYS (``:online`` adds priced search)."""
    base, _, suffix = model.strip().lower().partition(":")
    return base if not suffix or suffix in _ROUTE_SORTS else None


def _remembered(home: Path, route: str) -> RouteAnswer | None:
    """The route's standing answer, ``None`` where only a fetch answers; an outage raises."""
    answer = _route_answer(home, route)
    if answer is None or time.time() - answer.at >= _stands_for(answer):
        return None
    if answer.outage is not None:
        raise PriceListUnreachableError(answer.outage)
    return answer


def _stands_for(answer: RouteAnswer) -> float:
    # An unpriced answer or an outage is re-asked sooner: a host may price the route since.
    return _TTL_SECONDS if answer.priced and answer.outage is None else _OUTAGE_MEMO_S


def _openrouter_answer(home: Path, route: str) -> RouteAnswer:
    if (standing := _remembered(home, route)) is not None:
        return standing
    held, outage = _route_answer(home, route), None
    try:
        listed = _fetch_listing(route)
    except PriceListUnreachableError as exc:
        listed, outage = (None if held is None else held.listed), exc
    now = time.time()
    answer = RouteAnswer(route, now, now, listed, None if outage is None else str(outage))
    if held is not None and held.priced == answer.priced:
        answer = dataclasses.replace(answer, since=held.since)
    write_bytes(_route_answer_path(home, route), ROUTE_ANSWER.dump_json(answer))
    if outage is not None:
        raise outage
    return answer


def listed_price(
    home: Path, model: str, served_by: str, *, input_tokens: int, output_tokens: int
) -> tuple[float, str] | None:
    """What *served_by*'s dearest row on *model*'s last fetched OpenRouter listing prices a send
    at, and its tag, never a fetch: an estimate, no cache discount read."""
    answer = None if (key := _route_model(model)) is None else _route_answer(home, key)
    rows = [h for h in (answer.listed or ()) if h.name == served_by] if answer is not None else []
    if not rows or any(h.tiers is None for h in rows):
        return None
    tiers = [(h, _host_at(h.tiers or (), input_tokens)) for h in rows]
    return max((h.per_request + tier.usd(input_tokens, output_tokens), h.tag) for h, tier in tiers)


def cheapest_usd(
    home: Path, model: str | None, provider: str | None, hosts: Sequence[str], sent: int, reply: int
) -> float | None:
    """What a send should cost at the cheapest of *hosts* (empty: any) on its route's last fetched listing, else by the
    rate table; *sent* and *reply* in tokens. Never a hold, never a fetch."""
    if model is None or (provider or "").lower() != "openrouter":
        return compute_usd(home, model, sent, reply, provider=provider)
    answer = None if (key := _route_model(model)) is None else _route_answer(home, key)
    listed = [h for h in (answer and answer.listed) or () if not hosts or h.serves(hosts)]
    return min((h.per_request + _host_at(h.tiers, sent).usd(sent, reply) for h in listed if h.tiers), default=None)


def _either(own: float | None, base: float | None) -> float | None:
    return base if own is None else own


class _Price(StrictModel):
    """A price row as OpenRouter lists it, USD per token; ``None`` is unlisted."""

    prompt: float | None = None
    completion: float | None = None
    input_cache_write: float | None = None
    internal_reasoning: float | None = None
    # An override's: listed, it prices prompts from this length on; unlisted, a time-of-day row from token 0.
    min_prompt_tokens: int | None = None

    def tier(self, base: _Price) -> PriceTier:
        """A price it leaves unlisted is *base*'s."""
        prompt, completion = _either(self.prompt, base.prompt), _either(self.completion, base.completion)
        # An unlisted surcharge is none; an unlisted price leaves the host unpriced.
        if prompt is None or completion is None:
            raise ValueError("no price is listed")
        written = _either(self.input_cache_write, base.input_cache_write) or 0.0
        reasoned = _either(self.internal_reasoning, base.internal_reasoning) or 0.0
        return PriceTier(self.min_prompt_tokens or 0, prompt, completion, written, reasoned)


class _Pricing(_Price):
    request: float = 0.0
    overrides: list[_Price] = Field(default_factory=list)


class _Endpoint(StrictModel):
    tag: str = ""
    provider_name: str | None = None
    pricing: _Pricing = _Pricing()
    max_completion_tokens: int | None = None
    context_length: int | None = None
    supported_parameters: frozenset[str] = frozenset()

    def row(self) -> ListedHost:
        reply, fee = self.max_completion_tokens or self.context_length, self.pricing.request
        row = functools.partial(
            ListedHost, self.tag, self.provider_name, max_output=reply, takes=self.supported_parameters
        )
        try:
            tiers = tuple(row.tier(self.pricing) for row in (self.pricing, *self.pricing.overrides))
        except ValueError:
            return row(tiers=None, per_request=0.0)
        # A negative figure is OpenRouter's "decided per request" — a router, which no list bounds.
        listed = [fee, *(v for t in tiers for v in (t.input, t.output, t.cache_write, t.reasoning))]
        return row(tiers=tiers if min(listed) >= 0 else None, per_request=fee)


class _Hosts(StrictModel):
    endpoints: list[_Endpoint] = Field(default_factory=list)


class _EndpointsPayload(StrictModel):
    """OpenRouter's `/models/{model}/endpoints`, the fields a listing's row reads."""

    data: _Hosts


def _fetch_listing(model: str) -> tuple[ListedHost, ...] | None:
    url = OPENROUTER_ENDPOINTS_URL.format(model=model)
    try:
        payload = _fetched(url)
    except (OSError, ValueError) as exc:
        code = exc.code if isinstance(exc, urllib.error.HTTPError) else None
        # The gateway ANSWERED, and a 4xx says it lists no such model: unpriceable, not an outage.
        if code is not None and 400 <= code < 500 and code not in (408, 429):
            logger.warning("spend: OpenRouter lists no model %s (HTTP %d)", model, code)
            return None
        said = exc if code is None else f"HTTP {code}"
        raise PriceListUnreachableError(
            f"the host price list for {model} could not be fetched from {url}: {said}"
        ) from exc
    try:
        listed = _EndpointsPayload.model_validate(payload, extra="ignore").data.endpoints
    except ValidationError:
        logger.warning("spend: %s lists hosts no reader can read", model)
        return None
    rows = tuple(e.row() for e in listed)
    if _ceiling_of(rows, None, None) is None:
        logger.warning("spend: OpenRouter lists no host whose price bounds a send of %s", model)
    return rows


def _ceiling_of(
    listed: tuple[ListedHost, ...], pinned: tuple[str, ...] | None, cap: PriceTier | None
) -> RateCeiling | None:
    """A gateway's ceiling is its DEAREST eligible host: whichever answers bills within the hold; none where no host is
    eligible, or one's price bounds nothing. A *cap* on the listed price admits a host it does not price out, whatever
    surcharge that host lists."""
    hosts = [h for h in listed if not pinned or h.serves(pinned)]
    if not hosts or any(h.tiers is None for h in hosts):
        return None
    if cap is not None:
        # A list may be a day old: where the cap prices every host out, one fallen to it since may answer, at the cap.
        # The slack is a cap's laid by the million tokens: its division may miss the listed figure by a last bit.
        read, written = cap.input * (1 + 1e-9), cap.output * (1 + 1e-9)
        within = [h for h in hosts if any(t.input <= read and t.output <= written for t in h.tiers or ())] or hosts
        held = dataclasses.replace
        hosts = [
            held(
                h,
                tiers=tuple(
                    held(t, input=min(t.input, cap.input), output=min(t.output, cap.output)) for t in h.tiers or ()
                ),
            )
            for h in within
        ]
    return _bounding(hosts)


def _bounding(hosts: Sequence[ListedHost], limit: PriceTier | None = None) -> RateCeiling:
    """The most any of *hosts* bills, at least *limit*: a price risen since the list is answered up to it."""
    priced = [h.tiers or () for h in hosts]
    starts = sorted({tier.from_input_tokens for tiers in priced for tier in tiers})
    floor = [] if limit is None else [limit]
    replies = [h.max_output for h in hosts]
    return RateCeiling(
        tiers=tuple(PriceTier.dearest(at, [*floor, *(_host_at(tiers, at) for tiers in priced)]) for at in starts),
        per_request=max(h.per_request for h in hosts),
        max_output=None if None in replies else max(r for r in replies if r is not None),
        hosts=tuple(hosts),
        limit=limit,
    )


def _host_at(tiers: Sequence[PriceTier], input_tokens: int) -> PriceTier:
    """The row pricing a send that long, the dearest of its hours where a host lists several."""
    start = max(t.from_input_tokens for t in tiers if t.from_input_tokens <= input_tokens)
    return PriceTier.dearest(start, (t for t in tiers if t.from_input_tokens == start))
