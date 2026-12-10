"""What a call costs (`infrastructure/llm/spend_book.py`, `pricing.py`): a send priced and paced."""

import asyncio
import inspect
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from factories import fake_connector
from offline_world import Router, Said, completion
from pydantic import BaseModel, Field
from world import World

from edges.factories import spend_book
from edges.spend_world import _MESSAGES, _billing_on, _Plan, _priced, _Sent, _token_bills
from promptpotter.application.scoring.judges.registry import build_evaluators
from promptpotter.application.scoring.sample_measurement import emit_replayed_step_tokens, measure_sample
from promptpotter.domain.bank import Sample
from promptpotter.domain.judges import JudgeSpec, JudgeStage
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.scoring import MeasuredCell
from promptpotter.domain.spend import StepUsage, TokenAccount
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm import base, pricing
from promptpotter.infrastructure.llm.base import ChatRequest
from promptpotter.infrastructure.llm.openai_compat import ChatReply
from promptpotter.infrastructure.llm.pricing import PriceTier, RateCeiling
from promptpotter.infrastructure.llm.send_pacing import SendBudget
from promptpotter.infrastructure.llm.spend_book import CallLabel, booked_sum
from promptpotter.infrastructure.llm.wallet import keyed_client
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import CellUnscoreableError, ErrorCategory


async def _grade_twice(
    tmp_path: Path, offline: Router, *, reply: str, query: str = "who?"
) -> tuple[int, list[_Sent], Any]:
    # A provider reporting no `cached_tokens` cannot catch the metering dropping the discount.
    usage = {
        "prompt_tokens": 11,
        "completion_tokens": 1,
        "total_tokens": 12,
        "prompt_tokens_details": {"cached_tokens": 8},
    }
    offline.llm.says = lambda body: completion(reply, model=body["model"], usage=usage)
    offline.llm.sent.clear()
    judge = JudgeStage(role="grade", temperature=0.0, model="grader-1", provider="openai")
    (ev,) = build_evaluators({"answer": JudgeSpec(name="sealqa", stages=[judge])}, beside=())
    graded = CycleEventLog(tmp_path / "graded.jsonl")
    # The grader's replies are the bound account's `judge_reuse`.
    with _billing_on(graded, spend_book()):
        for _ in range(2):
            row = MeasuredCell(sample_key="k0", query=query, predicted="Ada", ground_truth="Ada")
            computed = ev.compute(result=row, schema=None)
            assert inspect.isawaitable(computed)
            last = await computed
    return len(offline.llm.sent), _token_bills(graded), last


class _Reply(BaseModel):
    answer: str = Field(description="The answer.")


_MAX_PRICE = {"max_price": {"prompt": 500000.0, "completion": 250000.0}}


_EVERY_FIELD: dict[str, Any] = {
    "temperature": 0.3,
    "max_tokens": 64,
    "response_model": _Reply,
    "reasoning_effort": "low",
    "top_p": 0.9,
    "seed": 7,
    "route_order": ["Alibaba"],
}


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
    # A bare id whose own colon is part of the model, not a route selector.
    "anthropic.claude-haiku-4-5-v1:0": _listed(0.000001, 0.000005, "bedrock"),
    "openrouter/openrouter/auto": _listed(0.000002, 0.000004, "openrouter"),
    "orphan-model": {"input_cost_per_token": 0.000001},
    "openai/half-listed": {"input_cost_per_token": 0.000001},
}


@pytest.fixture
def listed_rates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, offline: Router) -> Iterator[None]:
    """The world's price list, fetched over an empty floor."""
    offline.rates = dict(_LISTED_RATES)
    (tmp_path / "floor.json").write_text('{"models": {}}', encoding="utf-8")
    with monkeypatch.context() as patched:
        patched.setattr(pricing, "BUNDLED_PATH", tmp_path / "floor.json")
        assert pricing.refresh_rates(force=True).fault is None, "the world's price list was not fetched"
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
        assert _priced(pricing.lookup_rate(model, provider)) == rate, (
            f"{provider}/{model}: a rate belongs to the provider-model pair, not the model alone"
        )


@pytest.mark.usefixtures("run_bound", "listed_rates")
def test_a_key_prices_on_the_route_it_names_inline_and_a_call_no_row_prices_stays_unpriced() -> None:
    usd = pricing.compute_usd
    for key, expected in (
        ("anthropic.claude-haiku-4-5-v1:0", 10 * 0.000001 + 10 * 0.000005),
        ("openrouter/openrouter/auto", 10 * 0.000002 + 10 * 0.000004),
        ("deepseek/deepseek-v4-flash", 10 * 0.00000014 + 10 * 0.00000028),
        ("gpt-4o", 10 * 0.0000025 + 10 * 0.00001),
    ):
        routed = pricing.priced_pair(key, None, names_provider=True)
        assert usd(routed[0], 10, 10, provider=routed[1]) == pytest.approx(expected), (
            f"{key}: a key prices on the route it names inline"
        )
    assert pricing.priced_pair("orphan-model", None, names_provider=True) == ("orphan-model", None), (
        "a row naming no lister invented a provider"
    )
    assert usd("deepseek/deepseek-v4-flash", 10, 10, provider="openrouter") is None, (
        "a call no row prices read as priced"
    )


@pytest.mark.usefixtures("run_bound", "listed_rates")
def test_a_cache_read_reprices_inside_input_and_a_row_with_no_cache_tier_bills_it_at_input() -> None:
    usd = pricing.compute_usd
    cold = usd("gpt-4o", 1000, 0, provider="openai")
    hit = usd("gpt-4o", 1000, 0, provider="openai", cache_read_tokens=800)
    assert (cold, hit) == pytest.approx((1000 * 0.0000025, 200 * 0.0000025 + 800 * 0.00000025)), (
        "a cache read is a SUBSET of the input count: re-priced out of it, never added on top"
    )
    assert usd("openai/gpt-oss-20b", 1000, 0, provider="openrouter", cache_read_tokens=800) == pytest.approx(
        usd("openai/gpt-oss-20b", 1000, 0, provider="openrouter")
    ), "no cache tier on the row: the read bills at the INPUT price, never a rate nobody sourced"


@pytest.mark.usefixtures("run_bound")
def test_a_wire_cost_reaches_the_reply_and_a_bill_sums_the_parts_that_named_one() -> None:
    # OpenRouter's real shape: `cost` rides as an EXTRA on the usage object.
    def wired(usage: dict[str, Any] | None, usd: float | None = None) -> ChatReply:
        return ChatReply.model_validate(completion("{}", model="m", usage=usage, usd=usd))

    assert wired(None, usd=7.938e-05).cost == 7.938e-05, (
        "wire cost never reached the response, so nothing prices the optimizer"
    )
    for usage in ({"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}, None):
        assert wired(usage).cost is None, (
            f"{usage}: None, not 0.0 — 0.0 is a measurement, and satisfies the cap that should escalate to the table"
        )
    for reported, billed in (
        ((1e-05, 2e-05), 3e-05),
        ((None, 2e-05), 2e-05),
        ((1e-05, None), 1e-05),
        ((None, None), None),
    ):
        assert booked_sum(*reported) == (None if billed is None else pytest.approx(billed)), (
            f"{reported}: a bill is the sum of the parts that named one, absent only when none did"
        )


@pytest.mark.usefixtures("run_bound")
async def test_a_send_carries_only_what_its_client_sends_under_the_gateways_price_cap(
    monkeypatch: pytest.MonkeyPatch, offline: Router
) -> None:
    async def ceiling(*_: Any, **__: Any) -> RateCeiling:
        return RateCeiling(tiers=(PriceTier(0, 0.5, 0.25),))

    async def send(host: str, asked: dict[str, Any]) -> None:
        with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=1)):
            await keyed_client(host).chat(ChatRequest(_MESSAGES, "m", **asked), label=CallLabel("l1", "optimizer"))

    offline.llm.says = lambda _body: '{"answer": "a"}'
    with monkeypatch.context() as patched:
        patched.setattr(base, "rate_ceiling", ceiling)
        for host, asked, sent in (
            ("groq", {"route_order": ["Alibaba"]}, False),
            ("openrouter", {}, True),
            ("openrouter", _EVERY_FIELD, True),
        ):
            offline.llm.sent.clear()
            sending = asyncio.create_task(send(host, asked))
            if sent:
                await sending
            else:
                with pytest.raises(ValueError):
                    await sending
            assert [body["provider"]["max_price"] for body in offline.llm.sent] == (
                [_MAX_PRICE["max_price"]] if sent else []
            ), (
                f"{host} {sorted(asked)}: a field its client cannot send reached the provider, "
                "or the gateway sent no price ceiling"
            )


@pytest.mark.usefixtures("run_bound")
async def test_a_truncated_attempt_keeps_its_token_split_past_the_reask_that_heals_it(offline: Router) -> None:
    # The healed answer is all the call returns: only the attempt's entry tells reasoning that
    # spent `max_tokens` from a runaway answer, and that evidence was paid for.
    spent = {"prompt_tokens": 9, "completion_tokens": 16000, "total_tokens": 16009}
    cut = completion('{"plan": "so the', model="m", usage=spent)
    cut["usage"]["completion_tokens_details"] = {"reasoning_tokens": 15000}
    cut["choices"][0]["finish_reason"] = "length"
    replies: Iterator[Said] = iter([cut, '{"answer": "a"}'])
    offline.llm.says = lambda _body: next(replies)
    with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)):
        response = await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_model=_Reply), label=CallLabel("l1", "optimizer")
        )
    assert [
        (a.finish_reason, a.usage and (a.usage.output, a.usage.reasoning), a.chars)
        for a in response.schema_repair_errors
    ] == [("length", (16000, 15000), 16)], "a truncated attempt's split was lost to its re-ask"


@pytest.mark.usefixtures("run_bound")
async def test_a_reply_cut_at_its_ceiling_is_reasked_though_its_repair_would_validate(offline: Router) -> None:
    # Repaired, the prefix validates with `decision` defaulted: acted on, the line forks on an
    # empty decision the model never wrote.
    cut = completion('{"plan": "abc', model="m")
    cut["choices"][0]["finish_reason"] = "length"
    replies: Iterator[Said] = iter([cut, '{"plan": "abc", "decision": "keep"}'])
    offline.llm.says = lambda _body: next(replies)
    with scoped(book=spend_book(), send_budget=SendBudget(None, attempts=2)):
        response = await keyed_client("groq").chat(
            ChatRequest(_MESSAGES, "m", response_model=_Plan), label=CallLabel("l1", "optimizer")
        )
    assert (
        _Plan.model_validate(response.parsed).decision,
        [a.finish_reason for a in response.schema_repair_errors],
    ) == ("keep", ["length"]), "a reply cut at max_tokens was repaired and acted on"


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
                {"agent": StepUsage(TokenAccount(input=1200, output=300), rate_priced_usd=0.25)}, {}
            )
    *ran, replayed = _token_bills(cells)
    assert row_.error_category == ErrorCategory.UNSCOREABLE, "an ungraded cell read as graded"
    assert [(r.price.cost_usd, r.input_tokens, r.replay) for r in ran] == [(0.0076, 1200, False)], (
        "a cell that ran without a grade billed nothing of what it spent"
    )
    assert (replayed.price.cost_usd, replayed.price.rate_priced_usd, replayed.replay) == (None, 0.25, True), (
        "a replay states the price its row recorded: re-priced, incurred cost moves with each refresh"
    )


@pytest.mark.usefixtures("run_bound")
async def test_a_replayed_grading_is_metered_uncharged_and_an_empty_reply_never_cached(
    tmp_path: Path, offline: Router
) -> None:
    calls, metered, score = await _grade_twice(tmp_path / "judge", offline, reply="A")
    # Its own question, so the account's cache holds no reply for it.
    blank_calls, _, blank = await _grade_twice(tmp_path / "blank", offline, reply="   ", query="why?")
    assert score.score == 1.0, "the replayed reply must grade identically, not merely cheaply"
    assert calls == 1, f"an identical comparison re-billed the provider: {calls}x"
    assert [m.replay for m in metered] == [False, True], "a served grading went unmetered"
    assert {m.price.kind for m in metered} == {"judge"}, "grading spend landed outside its bucket"
    # No charge: OUR cache served the reply. `cache_read`: the PROVIDER discounted a sent call.
    assert (metered[0].cache_read_tokens, metered[0].input_tokens) == (8, 11), (
        "cache_read is a SUBSET of input, never a deduction from it"
    )
    assert blank.score is None, "an unreadable grading is an absent verdict, never a zero"
    assert blank_calls == 2, "an empty reply was cached and replayed as if it were a verdict"
