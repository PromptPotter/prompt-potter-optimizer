"""Rules of a provider's reply (`infrastructure/llm/send_failure.py`, `spend_book.py::replied`): the category
its refusal is charged to, and whether it may have billed."""

import httpx

from promptpotter.infrastructure.llm.send_failure import failed_send
from promptpotter.infrastructure.llm.spend_book import replied
from promptpotter.shared.errors import ErrorCategory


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
    # The relay's 422 on an answer that failed validation is a generation: it may have billed.
    for answered_on, billed in ((frozenset({422}), True), (frozenset(), False)):
        outcome = replied(422, headers=None, said="", answered_on=answered_on)
        assert outcome.may_have_billed is billed, (
            f"a 422 its relay answers on {set(answered_on)} read as billed, or not"
        )
