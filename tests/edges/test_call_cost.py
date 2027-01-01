"""What a call costs (`infrastructure/llm/spend_book.py`, `pricing.py`): a send priced, re-asked
and billed."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root
from offline_world import Router, completion

from edges.factories import jumping_clock, spend_book
from edges.spend_world import _billing_on, _owned_chat, _priced, _priced_wire, _token_bills
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import pricing


def _listed(input_usd: float, output_usd: float, lister: str, **tiers: float) -> dict[str, Any]:
    return {"input_cost_per_token": input_usd, "output_cost_per_token": output_usd, "litellm_provider": lister, **tiers}


# Upstream's rows, as its fetch strips them.
_LISTED_RATES: dict[str, dict[str, Any]] = {
    # DeepSeek's first-party key, character-for-character OpenRouter's model id.
    "deepseek/deepseek-v4-flash": _listed(0.00000014, 0.00000028, "deepseek"),
    "openrouter/openai/gpt-oss-20b": _listed(0.00000004, 0.00000015, "openrouter"),
    "groq/openai/gpt-oss-120b": _listed(0.00000015, 0.0000006, "groq"),
    "gpt-4o": _listed(
        0.0000025,
        0.00001,
        "openai",
        cache_creation_input_token_cost=0.000003125,
        cache_read_input_token_cost=0.00000025,
    ),
    "openai/half-listed": {"input_cost_per_token": 0.000001},
}


@pytest.fixture
def listed_rates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offline: Router) -> Iterator[None]:
    """The world's price list, fetched over an empty floor."""
    offline.rates = dict(_LISTED_RATES)
    (tmp_path / "floor.json").write_text('{"models": {}}', encoding="utf-8")
    with monkeypatch.context() as patched:
        patched.setattr(pricing, "BUNDLED_PATH", tmp_path / "floor.json")
        assert pricing.refresh_rates(fact_root().home, force=True).fault is None, (
            "the world's price list was not fetched"
        )
        yield


@pytest.mark.usefixtures("run_bound", "listed_rates")
def test_a_rate_belongs_to_its_provider_model_pair_never_the_model_alone() -> None:
    for model, provider, rate in (
        ("deepseek-v4-flash", "deepseek", (0.00000014, 0.00000028, None, None)),
        ("deepseek/deepseek-v4-flash", "openrouter", None),
        ("deepseek-v4-flash", None, None),
        # A routing suffix selects another upstream host with its own rate.
        ("openai/gpt-oss-20b:nitro", "openrouter", None),
        ("openai/gpt-oss-20b", "openrouter", (0.00000004, 0.00000015, None, None)),
        ("openai/gpt-oss-120b", "groq", (0.00000015, 0.0000006, None, None)),
        ("gpt-4o", "openai", (0.0000025, 0.00001, 0.000003125, 0.00000025)),
        # A row listing one side is unpriced, never zero on the other.
        ("half-listed", "openai", None),
    ):
        assert _priced(pricing.lookup_rate(fact_root().home, model, provider)) == rate, (
            f"{provider}/{model}: a rate belongs to the provider-model pair, not the model alone"
        )
    # A send's dollars: a key prices on the route it names inline, and a cache read on a row with no
    # cache tier bills at the input price, never under it.
    for key, route, (sent, out, cache_read), usd in (
        ("deepseek/deepseek-v4-flash", None, (10, 10, 0), 10 * 0.00000014 + 10 * 0.00000028),
        ("openai/gpt-oss-20b", "openrouter", (1000, 0, 800), 1000 * 0.00000004),
    ):
        sent_model, host = pricing.priced_pair(fact_root().home, key, route, names_provider=True)
        priced = pricing.compute_usd(
            fact_root().home, sent_model, sent, out, provider=host, cache_read_tokens=cache_read
        )
        assert priced == pytest.approx(usd), f"{route}/{key}: a send priced off another route or cache rate"


@pytest.mark.usefixtures("run_bound")
def test_a_reply_its_host_broke_off_is_asked_again_and_billed(tmp_path: Path, offline: Router) -> None:
    _priced_wire(offline)
    stops = iter(("error", "stop"))

    def says(body: dict[str, Any]) -> dict[str, Any]:
        stop = next(stops)
        return completion(stop, model=body["model"], finish_reason=stop)

    offline.llm.says = says
    ledger = CycleEventLog(tmp_path / "sends.jsonl")
    with _billing_on(ledger, spend_book()):
        reply = jumping_clock(_owned_chat("n"))
    assert reply.content == "stop", "what a host wrote before it broke off was taken for the answer"
    assert len(_token_bills(ledger)) == 2, "the broken-off send left no bill"
