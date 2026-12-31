import hashlib
import threading
from functools import lru_cache
from pathlib import Path

from promptpotter.config.settings import settings
from promptpotter.domain.spend import HOST, KeySource
from promptpotter.infrastructure.llm.base import ProviderKey
from promptpotter.infrastructure.llm.model_catalogue import MenuSeat, catalogue
from promptpotter.infrastructure.llm.openai_compat import OpenAICompatibleClient, ProviderSpec
from promptpotter.infrastructure.llm.send_pacing import Backpressure
from promptpotter.infrastructure.store.root import Root

_OPENAI_COMPAT_SPECS: dict[str, ProviderSpec] = {
    "groq": ProviderSpec("Groq", "GROQ_API_KEY", base_url="https://api.groq.com/openai/v1", timeout=60.0),
    "openai": ProviderSpec(
        "OpenAI", "OPENAI_API_KEY", base_url="https://api.openai.com/v1", max_tokens_key="max_completion_tokens"
    ),
    # A `:nitro` host may silently drop `response_format`: re-run the schema probe on a new route.
    "openrouter": ProviderSpec(
        "OpenRouter",
        "OPENROUTER_API_KEY",
        base_url="https://openrouter.ai/api/v1",
        gateway=True,
        # Its `/models` answers without a key.
        key_check="/key",
    ),
}


def client_providers() -> frozenset[str]:
    """Every provider a send of this process may go out on."""
    return frozenset(_OPENAI_COMPAT_SPECS)


def is_gateway(provider: str | None) -> bool:
    return provider in _OPENAI_COMPAT_SPECS and _OPENAI_COMPAT_SPECS[provider].gateway


def openai_compat_spec(provider: str) -> ProviderSpec:
    """Of a `client_providers` name alone: `preflight.py::route_refusal` lets no other reach a send."""
    return _OPENAI_COMPAT_SPECS[provider]


# Every provider a node may name, by the `.env` name of its HOST key: the box's wallet, which the
# coupon meters. Anthropic is sent by a connector's own harness, never an OpenAI-compatible client.
_HOST_KEY_ATTRS = {
    **{name: spec.api_key_attr for name, spec in _OPENAI_COMPAT_SPECS.items()},
    "anthropic": "ANTHROPIC_API_KEY",
}


def providers() -> frozenset[str]:
    """Every provider a node may name, and so every one an account may hold a key for."""
    return frozenset(_HOST_KEY_ATTRS)


def host_key_attr(provider: str) -> str:
    return _HOST_KEY_ATTRS.get(provider, provider)


def host_key(provider: str) -> ProviderKey | None:
    """``None`` where the box holds no key for *provider*, a name no provider has included."""
    if provider not in _HOST_KEY_ATTRS:
        return None
    secret = getattr(settings, host_key_attr(provider))
    return ProviderKey(secret, HOST) if secret.get_secret_value().strip() else None


def keyed_specs() -> dict[str, tuple[ProviderSpec, str]]:
    """Each OpenAI-compatible provider this box holds a key for, with that key."""
    return {
        name: (spec, key.secret.get_secret_value().strip())
        for name, spec in _OPENAI_COMPAT_SPECS.items()
        if (key := host_key(name)) is not None
    }


def menu(home: Path, seat: MenuSeat) -> dict[str, tuple[str, ...]]:
    """Each model offered at *seat*, in the file's order, with the levels a free account may run it at there."""
    return {m: free for m, seats in catalogue(home).menu.items() if (free := seats.get(seat)) is not None}


def default_routes(home: Path, seat: MenuSeat) -> dict[str, dict[str, list[str]]]:
    """Per gateway: a route names a gateway's hosts, so a direct provider takes none."""
    pins = {m: list(route) for m, r in catalogue(home).models.items() if (route := r.measured.default_route.get(seat))}
    return {name: pins for name, spec in _OPENAI_COMPAT_SPECS.items() if spec.gateway and pins}


_BRAKING = threading.Lock()


# Bounded: under open signup each account's own key is one more account paced.
@lru_cache(maxsize=256)
def _brakes(_account: tuple[Path, str, str, KeySource]) -> dict[str, Backpressure]:
    """What one process's sends share per provider ACCOUNT, `(home, provider, key digest, payer)`, by model: the
    digest only keys what is held, so no secret outlives a send."""
    return {}


def get_llm_client(provider: str, key: ProviderKey, root: Root) -> OpenAICompatibleClient:
    """A client for one resolution, sharing its ACCOUNT's brakes across clients and cycles, and pricing off its
    home's lists.

    The key is the caller's resolution (`wallet.py::paying_key`), never
    read here: which wallet a send draws is an account's question, not a provider's."""
    digest = hashlib.sha256(key.secret.get_secret_value().encode()).hexdigest()
    # One at a time, or two first resolutions would each brake alone.
    with _BRAKING:
        brakes = _brakes((root.home, provider, digest, key.paid_by))
    return OpenAICompatibleClient(key, brakes, provider=provider, spec=openai_compat_spec(provider), home=root.home)
