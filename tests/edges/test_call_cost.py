"""What a call costs (`infrastructure/llm/spend_book.py`, `pricing.py`): a send priced, re-asked
and billed."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from factories import fact_root, fake_connector
from offline_world import Router
from world import World

from edges.factories import spend_book
from edges.spend_world import _priced, _token_bills
from promptpotter.application.scoring.sample_measurement import emit_replayed_step_tokens, measure_sample
from promptpotter.domain.bank import Sample
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.scoring import PipelineData
from promptpotter.domain.spend import StepUsage, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import pricing
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import CellUnscoreableError, ErrorCategory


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
async def test_an_ungraded_cell_bills_what_it_spent_and_a_replay_states_its_rows_price(
    tmp_path: Path, world: World
) -> None:
    async def ran_ungraded(*_args: Any) -> dict[str, Any]:
        spent = {"agent": {"input": 1200, "output": 300, "estimated": False, "cost_usd": 0.0076}}
        raise CellUnscoreableError("verifier timed out", spent=spent)

    cells = CycleEventLog(tmp_path / "cells.jsonl")
    unbounded = spend_book()
    in_process = fake_connector(
        "ungraded",
        execution="in_process",
        in_process_run=ran_ungraded,
        endpoint=None,
        pipeline_declaration=world.net.backend.declared,
    )
    async with world.opened(connector=in_process) as session:
        with scoped(ledger=cells), scoped(book=unbounded):
            row_ = await measure_sample(Sample(id=0, query="10452", ground_truth=None), session, PipelineParams())
        with scoped(ledger=cells), scoped(book=unbounded):
            emit_replayed_step_tokens(
                PipelineData(
                    step_tokens={"agent": StepUsage(TokenAccount(input=1200, output=300), rate_priced_usd=0.25)},
                    unread_sends=0,
                ),
                None,
                "replayed",
            )
    *ran, replayed = _token_bills(cells)
    assert row_.error_category == ErrorCategory.UNSCOREABLE, "an ungraded cell read as graded"
    assert [(r.price.cost_usd, r.input_tokens, r.replay) for r in ran] == [(0.0076, 1200, False)], (
        "a cell that ran without a grade billed nothing of what it spent"
    )
    assert (replayed.price.cost_usd, replayed.price.rate_priced_usd, replayed.replay) == (None, 0.25, True), (
        "a replay states the price its row recorded: re-priced, incurred cost moves with each refresh"
    )
