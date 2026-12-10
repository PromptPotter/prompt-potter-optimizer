"""Rules of spend's counts (`domain/spend.py`, `domain/fork.py`, `infrastructure/llm/`): a budget's
axes, an offshoot's rounds, a provider's refusal, a schema's models and a stall's give-back."""

import asyncio

import httpx
import pytest
from factories import pipeline_schema
from pydantic import ValidationError

from promptpotter.domain.fork import ConfigOverrides, ForkRemainder
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_schema import NodeKind, PipelineNode
from promptpotter.domain.records.llm_calls import LLMCallRecord
from promptpotter.domain.records.money import ReplayPart, TokenUsageRecord
from promptpotter.domain.spend import MONEY_AXES, Budget, StepUsage, TokenAccount
from promptpotter.infrastructure.llm.capabilities import resolve_schema_menu
from promptpotter.infrastructure.llm.openai_compat import ReportedUsage
from promptpotter.infrastructure.llm.send_failure import failed_send
from promptpotter.infrastructure.llm.send_pacing import SEND_ATTEMPTS, SendBudget, report_throttle_stall
from promptpotter.infrastructure.llm.spend_book import replied
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.shared.errors import ErrorCategory


def test_budget_equality_is_over_the_axes_each_names() -> None:
    # A lift is no bound, and an omitted axis no lift.
    for one, other, same in (
        (Budget(usd=1.0), Budget(usd=1.0), True),
        (Budget(usd=UNBOUNDED), Budget(), False),
        (Budget(usd=1.0, tokens=UNBOUNDED), Budget(usd=1.0), False),
        (Budget(usd=1.0), Budget(usd=2.0), False),
    ):
        assert (one == other) is same and (hash(one) == hash(other)) is same, (
            f"{one!r} and {other!r} read {'apart' if same else 'as one'}: equality saw another "
            "set of axes than the ones each names"
        )
    assert Budget(usd=1.0).only(MONEY_AXES).named == {"usd"}, "only() named an axis self did not"


def test_an_offshoot_takes_the_rounds_its_parent_left_and_names_no_money_of_its_own() -> None:
    # A cap the fork's seed names is the operator's.
    left = ForkRemainder.of(rounds_closed=3, rounds=5)
    for overrides, expected in (
        (ConfigOverrides(), Budget(rounds=2)),
        (ConfigOverrides(budget=Budget(rounds=9, wall_clock_s=60.0)), Budget(rounds=9, wall_clock_s=60.0)),
        (ConfigOverrides(budget=Budget(rounds=UNBOUNDED)), Budget(rounds=UNBOUNDED)),
    ):
        assert left.under(overrides).budget == expected, (
            f"{overrides}: an offshoot ran past the rounds its parent left, or over its operator's"
        )
    # A fork's money is its campaign's share, so no entry point's seed may name its own.
    for money in (Budget(usd=1.0), Budget(tokens=1_000)):
        with pytest.raises(ValidationError):
            ConfigOverrides(budget=money)
    for remainder, rounds_left in (
        (ForkRemainder.of(rounds_closed=7, rounds=5), 1),
        (ForkRemainder.of(rounds_closed=1, rounds=None), None),
    ):
        assert remainder.rounds == rounds_left, (
            "a parent run past its cap left its offshoot no round, or an uncapped one invented a cap"
        )


def test_a_credit_refusal_is_the_providers_on_any_4xx() -> None:
    # Anthropic refuses for credit with a 400, OpenRouter with a 402 or 403, OpenAI with a 429: never
    # the prompt's, and never a throttle a backoff ends.
    request = httpx.Request("POST", "https://provider.invalid/v1/chat/completions")
    for status, said in (
        (400, "Your credit balance is too low"),
        (402, "This request requires more credits"),
        (403, "Key limit exceeded"),
        (429, '{"error": {"code": "insufficient_quota"}}'),
    ):
        reply = httpx.Response(status, text=said, request=request)
        refused = httpx.HTTPStatusError(str(status), request=request, response=reply)
        assert failed_send(refused).failure is ErrorCategory.PROVIDER_CREDIT, (
            f"a {status} credit refusal was charged to the prompt"
        )
    # Gemini's per-minute limit says "quota" too, and a backoff ends it: a throttle, never a stop.
    limited = httpx.Response(
        429, text="You exceeded your current quota. Retry in 20s. RESOURCE_EXHAUSTED", request=request
    )
    throttled = httpx.HTTPStatusError("429", request=request, response=limited)
    assert failed_send(throttled).failure is ErrorCategory.PROVIDER_THROTTLED, (
        "a rate limit worded as quota stopped the run as a credit refusal"
    )


def test_a_schema_serves_each_model_once_per_provider_its_nodes_send_on() -> None:
    # An optimizer's pool or election node names no provider: it sends on none.
    sends, pools = (
        PipelineNode(name=name, kind=kind, current_config=NodeCall(model=model, provider=provider), tunes_llm=False)
        for name, kind, model, provider in (
            ("generate", NodeKind.LLM, "gpt-x", "openrouter"),
            ("pool", NodeKind.TOOL, None, None),
        )
    )
    menu = resolve_schema_menu(pipeline_schema([sends, pools]))
    assert {p: sorted(models) for p, models in menu.items()} == {"openrouter": ["gpt-x"]}, (
        f"{sorted(menu)}: a model is served under a provider no node sends on"
    )


def test_a_reply_names_its_category_the_parameter_it_refused_and_whether_it_may_have_billed() -> None:
    # The relay's 422 on an answer that failed validation is a generation: it may have billed.
    refused_effort = '{"error": "reasoning_effort: unsupported value"}'
    for status, said, answered_on, read in (
        (422, "", frozenset({422}), (True, None)),
        (422, "", frozenset(), (False, None)),
        (400, refused_effort, frozenset(), (False, (ErrorCategory.PARAMETER_REFUSED, "reasoning_effort"))),
        (400, "bad request", frozenset(), (False, (ErrorCategory.CLIENT, None))),
    ):
        outcome = replied(status, headers=None, said=said, answered_on=answered_on)
        billed, named = read
        assert outcome.may_have_billed is billed, f"{status} {said!r}: read as billed, or not"
        if named is not None:
            assert (outcome.failure, outcome.refused_parameter) == named, (
                f"{said!r}: a refusal lost its category or the parameter it names"
            )


def test_a_throttle_stall_gives_back_only_to_the_unit_of_work_that_waited() -> None:
    async def stalled() -> tuple[float, float, float]:
        cell = SendBudget(60.0, attempts=SEND_ATTEMPTS)
        call = SendBudget(60.0, attempts=SEND_ATTEMPTS)
        unbounded = SendBudget(None, attempts=SEND_ATTEMPTS)
        async with cell.clock, call.clock, unbounded.clock:
            with scoped(send_budget=cell):
                with scoped(send_budget=call):
                    report_throttle_stall(5.0)
                report_throttle_stall(2.0)
            with scoped(send_budget=unbounded):
                report_throttle_stall(3.0)
        return cell.given_back, call.given_back, unbounded.given_back

    # A stall extends the clock it held, once; one with no deadline has nothing to extend.
    assert asyncio.run(stalled()) == (2.0, 5.0, 0.0)


def test_a_reported_zero_of_reasoning_reaches_a_step_as_zero_and_none_as_unreported() -> None:
    said = {"prompt_tokens": 9, "completion_tokens": 4}
    zero = ReportedUsage.model_validate(
        {
            **said,
            "completion_tokens_details": {"reasoning_tokens": 0},
            "prompt_tokens_details": {"cache_write_tokens": 0},
        }
    ).tokens
    silent = ReportedUsage.model_validate(said).tokens
    wrote = ReportedUsage.model_validate({**said, "prompt_tokens_details": {"cache_write_tokens": 5}}).tokens
    assert zero.reasoning == 0, "a reported zero read as unreported"
    assert silent.reasoning is None, "an unreported part read as 0"
    # A row's step entry rides the wire, and the fold reads its account off it.
    folds = {
        name: TokenAccount.from_step_tokens({"n": StepUsage.from_wire(StepUsage(tokens).wire())})
        for name, tokens in (("wrote", wrote), ("zero", zero), ("silent", silent))
    }
    assert [(f.cache_write, f.reasoning) for f in folds.values() if f is not None] == [
        (5, None),
        (0, 0),
        (None, None),
    ], "a step's usage dropped a reported part, or reported one never sent"
    assert (silent + silent).reasoning is None and (silent + zero).reasoning == 0, (
        "a sum turned an unreported part into a count, or a reported one into nothing"
    )
    # Banked `llm_call` and `token_usage` lines, written when the parts were ints, still load.
    banked = {"node": "n", "usage": {"input": 9, "output": 4, "reasoning": 0, "cache_write": 0}}
    usage = LLMCallRecord.model_validate(banked).usage
    assert usage is not None and (usage.reasoning, usage.cache_write) == (0, 0)
    replayed = ReplayPart(replay_id="r", kind="backend")
    parts = {"reasoning_tokens": 0, "cache_read_tokens": 0, "cache_write_tokens": 0}
    line = TokenUsageRecord.model_validate(
        {"node": "n", "input_tokens": 9, "output_tokens": 4, "money": replayed.model_dump(), "arm": None, **parts}
    )
    assert (line.reasoning_tokens, line.cache_write_tokens) == (0, 0)
