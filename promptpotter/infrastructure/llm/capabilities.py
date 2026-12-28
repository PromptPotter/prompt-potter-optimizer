import difflib
import logging
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import NamedTuple

from pydantic import AwareDatetime, TypeAdapter, ValidationError

from promptpotter.domain.pipeline_overlay import normalize_model_id
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import CapabilityMenu, LLMSpendBound, ModelCapability, PipelineSchema
from promptpotter.domain.strict_model import StrictModel, filed_json
from promptpotter.infrastructure.llm.model_catalogue import CATALOGUE_FILE, CatalogueRow, catalogue, model_row
from promptpotter.infrastructure.llm.openai_compat import PROVIDER_REQUEST_PARAMS
from promptpotter.infrastructure.llm.pricing import lookup_rate
from promptpotter.infrastructure.llm.registry import openai_compat_spec
from promptpotter.infrastructure.store.io import read_bytes_optional, write_bytes
from promptpotter.infrastructure.store.read_model import derived
from promptpotter.shared.tls import tls_context

logger = logging.getLogger(__name__)

MODELS_URL = "https://openrouter.ai/api/v1/models"
_FETCH_TIMEOUT_S = 15.0

# Beside `rates.json`: one public document, fetched once per install.
CAPABILITIES_CACHE = "model_capabilities.json"

_EFFORT_PARAM = "reasoning_effort"
_REASONING_PARAM = "reasoning"

STANDARD_EFFORT_LADDER: tuple[str, ...] = ("none", "default", "low", "medium", "high")
"""``assets/optimizers/potter/pipeline.yaml`` lists exactly these five by hand: change both."""


class TopProvider(StrictModel):
    max_completion_tokens: int | None = None


class Architecture(StrictModel):
    modality: str | None = None


class CatalogueEntry(StrictModel):
    """One model's OpenRouter listing, the fields the fetch keeps; an absent parameter list is UNKNOWN."""

    id: str
    supported_parameters: list[str] | None = None
    name: str | None = None
    context_length: int | None = None
    top_provider: TopProvider = TopProvider()
    architecture: Architecture = Architecture()


class _Catalogue(StrictModel):
    data: list[CatalogueEntry]


class CapabilitiesCache(StrictModel):
    fetched_at: AwareDatetime
    models: dict[str, CatalogueEntry]


CACHE_SHAPE = TypeAdapter(CapabilitiesCache)


def _per_mtok(per_token: float | None) -> float | None:
    return None if per_token is None else round(per_token * 1_000_000, 6)


def snapshot_path(home: Path) -> Path:
    return home / CAPABILITIES_CACHE


def _cached(home: Path) -> CapabilitiesCache | None:
    """Run data: one that does not load reads as none, and the next ensure fetches it again."""
    path = snapshot_path(home)

    def parse() -> CapabilitiesCache | None:
        raw = read_bytes_optional(path)
        try:
            return None if raw is None else CACHE_SHAPE.validate_json(raw)
        except ValidationError:
            return None

    return derived(("model_capabilities", path), of=[path], compute=parse)


def resolve_model_capabilities(home: Path, model: str, provider: str) -> ModelCapability:
    """The fetched card, the catalogue row's `accepts` claim over it, its `profile` narrowing both."""
    key = normalize_model_id(model)
    # The table a bill is computed from, never the snapshot's `pricing` — that is one gateway's.
    rate = lookup_rate(home, model, provider or None)
    row = model_row(home, model) or CatalogueRow()
    profile, claimed = row.profile, row.accepts
    cached = _cached(home)
    record = cached.models.get(key) if cached is not None else None
    listed = record or CatalogueEntry(id=key)
    answer = partial(
        ModelCapability,
        model=model,
        provider=provider,
        input_usd_per_mtok=_per_mtok(rate.input_cost_per_token if rate else None),
        output_usd_per_mtok=_per_mtok(rate.output_cost_per_token if rate else None),
        # Measured, so it narrows every arm below: an unknown catalogue entry included.
        refused_efforts=sorted(profile.refuses_efforts) if profile else [],
        context_length=claimed.context_length or listed.context_length,
    )

    if claimed.reasoning_efforts is not None:
        offered, source = list(claimed.reasoning_efforts), "catalogue"
        note = row.note or f"Declared in the host's {CATALOGUE_FILE}."
    elif record is not None:
        offered, source = list(STANDARD_EFFORT_LADDER), "openrouter"
        note = (
            "Catalogue lists reasoning_effort."
            if _EFFORT_PARAM in (record.supported_parameters or [])
            else "Catalogue lists no reasoning_effort — which does not mean the rungs are inert here."
        )
    else:
        return answer(
            reasoning_efforts=None,
            reasoning_note=(
                "Not in the install's catalogue snapshot — every value the node declares is offered "
                f"but those measured to fail. Declare it in the host's {CATALOGUE_FILE} if that is wrong."
            ),
            source="unknown",
        )

    indistinct: list[str] | None = None
    if profile is not None:
        if refused := profile.refuses_efforts & set(offered):
            offered = [rung for rung in offered if rung not in refused]
            note += f" Measured to REFUSE {', '.join(sorted(refused))}, so not offered."
        # Not subtracted: an indistinct rung is legal. `None` stays `None` — `[]` claims "distinct".
        if profile.indistinct_efforts is not None:
            indistinct = sorted(profile.indistinct_efforts & set(offered))
            if indistinct:
                note += f" Measured INDISTINCT from each other: {', '.join(indistinct)}."

    # An absent list is UNKNOWN (`None`), never "supports none".
    unsupported: list[str] | None = None
    if (params := listed.supported_parameters) is not None:
        # Listed under `reasoning` alone, a model still honours `reasoning_effort` on the wire.
        accepted = set(params) | ({_EFFORT_PARAM} if _REASONING_PARAM in params else set())
        unsupported = sorted(PROVIDER_REQUEST_PARAMS - accepted)
    return answer(
        reasoning_efforts=offered,
        reasoning_note=note,
        indistinct_efforts=indistinct,
        source=source,
        unsupported_params=unsupported,
        display_name=listed.name or "",
        max_output_tokens=listed.top_provider.max_completion_tokens,
        modality=listed.architecture.modality or "",
        fetched_at=cached.fetched_at.isoformat() if record and cached else "",
    )


class CallRefusal(NamedTuple):
    key: str
    value: str
    allowed: list[str]
    why: str


def call_refusals(home: Path, call: NodeCall) -> Iterator[CallRefusal]:
    """THE question of a finished call, whichever seat makes it: each key its model does not take, a number outside the
    range its row states, a level it does not offer, an answer limit its thinking would spend whole. Unknown refuses
    nothing."""
    if not (model := call.model):
        return
    row = model_row(home, model) or CatalogueRow()
    for key, stated in row.accepts.ranges.items():
        if (value := getattr(call, key)) is not None and not stated.low <= value <= stated.high:
            said = f"{stated.low:g}..{stated.high:g}"
            yield CallRefusal(
                key, str(value), [said], f"{key} {value} lies outside {said}, which model {model!r} states"
            )
    if (level := call.reasoning_effort) is not None:
        able = resolve_model_capabilities(home, model, call.provider or "")
        offered = able.reasoning_efforts
        if level in able.refused_efforts or (offered is not None and level not in offered):
            why = f"model {model!r} does not offer reasoning_effort {level!r}"
            yield CallRefusal(_EFFORT_PARAM, level, offered or [], f"{why}, only {offered}" if offered else why)
    floor = row.profile.min_max_tokens if row.profile is not None else 0
    if (limit := call.max_tokens) is not None and limit < floor:
        why = f"max_tokens {limit} is under the {floor} model {model!r} needs, which would think it away and answer nothing"
        yield CallRefusal("max_tokens", str(limit), [f">= {floor}"], why)


def unlisted_model(home: Path, model: str, provider: str) -> str | None:
    """*model*'s nearest listed id where neither the catalogue nor the gateway's fetched list holds
    it (``""`` where none is near); ``None`` where one does, or where it is unobserved: no snapshot
    on this host, or a direct provider, whose ids that list does not name."""
    spec = openai_compat_spec(provider)
    if spec is None or not spec.gateway or (cached := _cached(home)) is None:
        return None
    listed = {*cached.models, *catalogue(home).models}
    if (key := normalize_model_id(model)) in listed:
        return None
    return next(iter(difflib.get_close_matches(key, sorted(listed), n=1, cutoff=0.0)), "")


def context_window(home: Path, model: str | None, provider: str | None) -> int | None:
    """The model's input window, off its card; ``None`` where no card holds one."""
    if not (model and provider):
        return None
    return resolve_model_capabilities(home, model, provider).context_length


def sent_llm_bound(
    home: Path,
    where: str,
    route: tuple[str | None, str | None],
    max_tokens: int | None,
    *,
    attempts: int,
    hosts: tuple[str, ...] | None = None,
    context_limit: int | None = None,
) -> LLMSpendBound:
    """What a node's sends bill at most: *attempts*, each reading ``context_limit`` (else *route*'s
    whole window off its card) and answering ``max_tokens``. An unknown of either, or a
    ``context_limit`` past the window, refuses, before a cell is bought."""
    model, provider = route
    window = context_window(home, model, provider)
    if max_tokens is None or window is None:
        raise ValueError(
            f"{where} declares no `max_tokens`"
            if max_tokens is None
            else f"{where}: no catalogue card gives {model!r} on {provider!r} a context window, "
            "so its sends have no bound"
        )
    if context_limit is not None and not 0 < context_limit <= window:
        raise ValueError(
            f"{where} declares `context_limit: {context_limit}`, outside the {window}-token window "
            f"{model!r}'s card gives it on {provider!r}"
        )
    return LLMSpendBound(
        kind="llm",
        attempts=attempts,
        input_tokens=window if context_limit is None else context_limit,
        max_tokens=max_tokens,
        hosts=hosts,
    )


def resolve_menu(home: Path, routes: Iterable[tuple[str, str]]) -> CapabilityMenu:
    """One entry per (provider, model): a node naming no provider sends on none, so it has no route."""
    menu: CapabilityMenu = {}
    for provider, model in routes:
        if provider:
            menu.setdefault(provider, {})[model] = resolve_model_capabilities(home, model, provider)
    return menu


def resolve_schema_menu(home: Path, schema: PipelineSchema) -> CapabilityMenu:
    providers = {node.provider for node in schema.declared_nodes}
    return resolve_menu(home, ((p, m) for p in sorted(providers) for m in schema.selectable_models()))


async def ensure_model_capabilities(home: Path, *, max_age_days: float = 7.0) -> int:
    """0 is "nothing written" — an already-fresh snapshot as much as a failed fetch."""
    cached = _cached(home)
    if cached is not None and datetime.now(UTC) - cached.fetched_at < timedelta(days=max_age_days):
        return 0
    return await refresh_model_capabilities(home)


async def refresh_model_capabilities(home: Path) -> int:
    import httpx

    try:
        async with httpx.AsyncClient(timeout=_FETCH_TIMEOUT_S, verify=tls_context()) as client:
            resp = await client.get(MODELS_URL)
            resp.raise_for_status()
            # Upstream's other fields are dropped; a ValidationError is a ValueError, a failed fetch.
            catalogue = _Catalogue.model_validate_json(resp.content, extra="ignore")
    except (httpx.HTTPError, ValueError) as exc:
        logger.info("model capability refresh failed, keeping any cached snapshot: %s", exc)
        return 0

    if not catalogue.data:
        return 0
    cache = CapabilitiesCache(
        fetched_at=datetime.now(UTC), models={normalize_model_id(entry.id): entry for entry in catalogue.data}
    )
    write_bytes(snapshot_path(home), filed_json(cache).encode())
    return len(cache.models)
