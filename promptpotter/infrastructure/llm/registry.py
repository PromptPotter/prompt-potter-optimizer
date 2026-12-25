import hashlib
from pathlib import Path

from promptpotter.config.settings import settings
from promptpotter.domain.spend import draws_coupon
from promptpotter.infrastructure.llm.base import ProviderKey, SendPacing
from promptpotter.infrastructure.llm.model_catalogue import catalogue
from promptpotter.infrastructure.llm.openai_compat import OpenAICompatibleClient, ProviderSpec
from promptpotter.infrastructure.llm.send_pacing import build_rate_limiter
from promptpotter.infrastructure.store.root import Root, SendPacings

_OPENAI_COMPAT_SPECS: dict[str, ProviderSpec] = {
    "groq": ProviderSpec(
        "Groq",
        "GROQ_API_KEY",
        base_url="https://api.groq.com/openai/v1",
        timeout=60.0,
        # Its `x-ratelimit-limit-requests` is the per-DAY cap.
        rpm_header=None,
    ),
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

COMPAT_PROVIDERS = frozenset(_OPENAI_COMPAT_SPECS)
# A route names a gateway's hosts, so a direct provider takes none.
GATEWAYS = frozenset(name for name, spec in _OPENAI_COMPAT_SPECS.items() if spec.gateway)


def openai_compat_spec(provider: str) -> ProviderSpec | None:
    return _OPENAI_COMPAT_SPECS.get(provider)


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
    return _HOST_KEY_ATTRS[provider]


def host_key(provider: str) -> ProviderKey | None:
    """``None`` where the box holds no key for *provider*."""
    secret = getattr(settings, host_key_attr(provider))
    return ProviderKey(secret, "host") if secret.get_secret_value().strip() else None


def keyed_specs() -> dict[str, tuple[ProviderSpec, str]]:
    """Each OpenAI-compatible provider this box holds a key for, with that key."""
    return {
        name: (spec, key.secret.get_secret_value().strip())
        for name, spec in _OPENAI_COMPAT_SPECS.items()
        if (key := host_key(name)) is not None
    }


def default_routes(home: Path) -> dict[str, dict[str, list[str]]]:
    """Per gateway, each model's own."""
    pins = {
        m: list(route)
        for m, r in catalogue(home).items()
        if r.profile is not None and (route := r.profile.default_route)
    }
    return dict.fromkeys(GATEWAYS, pins) if pins else {}


def _send_pacing(pacings: SendPacings, provider: str, key: ProviderKey) -> SendPacing:
    """The caps are the box's provider accounts': an account's own key learns its own."""
    account = hashlib.sha256(key.secret.get_secret_value().encode()).hexdigest()
    caps = (pacings.rate_limits.get(provider) or []) if draws_coupon(key.paid_by) else []
    rpm, tpm = (caps[0] if len(caps) > 0 else None, caps[1] if len(caps) > 1 else None)
    return pacings.of((provider, account, key.paid_by), lambda: SendPacing(build_rate_limiter(rpm, tpm)))


def get_llm_client(provider: str, key: ProviderKey, root: Root) -> OpenAICompatibleClient:
    """A client for one resolution, sharing its ACCOUNT's pacing across clients and cycles, in the
    book *root* holds, and pricing off its home's lists.

    The key is the caller's resolution (`wallet.py::paying_key`), never
    read here: which wallet a send draws is an account's question, not a provider's."""
    spec = _OPENAI_COMPAT_SPECS.get(provider)
    if spec is None:
        valid = ", ".join(sorted(_OPENAI_COMPAT_SPECS))
        raise ValueError(f"Unknown LLM provider: {provider!r}. Valid: {valid}.")
    return OpenAICompatibleClient(
        key, _send_pacing(root.pacings, provider, key), provider=provider, spec=spec, home=root.home
    )
