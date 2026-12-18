import math
import uuid

from promptpotter.domain.cycle_state import PRICED_KEYS
from promptpotter.domain.records.money import (
    CallPrice,
    PricedKeyRecord,
    PriceRead,
    ReplayPart,
    SentPart,
    TokenUsageRecord,
)
from promptpotter.domain.spend import Budget, TokenAccount, TokenUsageKind
from promptpotter.infrastructure.ledger import append_record, bound_ledger
from promptpotter.infrastructure.llm.pricing import compute_usd, listed_price
from promptpotter.infrastructure.run_scope import bound_account, run_scope
from promptpotter.infrastructure.store.io import write_lock
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.read_model import read_line


def filed_kind(kind: TokenUsageKind) -> TokenUsageKind:
    return run_scope().filed_as or kind


def current_round() -> int | None:
    """``None`` outside any round, which only a record whose ``round`` is optional may carry."""
    return run_scope().round


def bound_round() -> int:
    if (round_num := run_scope().round) is None:
        raise RuntimeError(
            "a record names the round it was measured in and none is bound: "
            "the entry driving this walk scopes one first (`scoped(round=…)`)"
        )
    return round_num


def _at_our_rate(
    usage: TokenAccount, *, model: str | None, provider: str | None, served_by: str | None
) -> tuple[float, str] | None:
    """OUR price of a send no bill reports, and who priced it: its (provider, model) pair's rate,
    else on OpenRouter the row of the host that served it on the route's listing. Priced off the bound
    account's home: every scope that prices (a book's close, a replay, a step's stamp) binds one."""
    if model is None or provider is None:
        return None
    home = bound_account("a send priced at our rate").root.home
    usd = compute_usd(
        home,
        model,
        usage.input,
        usage.output,
        provider=provider,
        cache_read_tokens=usage.cache_read or 0,
        cache_write_tokens=usage.cache_write or 0,
    )
    if usd is not None:
        return usd, f"{provider}/{model}"
    if served_by is None or provider.lower() != "openrouter":
        return None
    listed = listed_price(home, model, served_by, input_tokens=usage.input, output_tokens=usage.output)
    return None if listed is None else (listed[0], f"{listed[1]} on OpenRouter's listing")


def _measured(usd: float | None) -> bool:
    return usd is not None and math.isfinite(usd) and usd >= 0


def call_price(
    kind: TokenUsageKind,
    usage: TokenAccount,
    *,
    model: str | None,
    provider: str | None,
    served_by: str | None,
    cost_usd: float | None,
    recorded: float | None,
) -> CallPrice:
    """Priced once, here: readers sum the stamp, so a rate refresh rewrites nothing. *cost_usd* is
    what the reply said it billed, *recorded* the rate a replayed row filed; a said cost that reads
    as none (below zero, not finite) is kept as said and the call priced as one that reported none."""
    said = None if cost_usd is None or _measured(cost_usd) else repr(cost_usd)

    def priced(read: PriceRead, usd: float | None, priced_by: str | None = None) -> CallPrice:
        return CallPrice(
            kind=filed_kind(kind), model=model, provider=provider, read=read, usd=usd, priced_by=priced_by, said=said
        )

    if _measured(cost_usd):
        return priced("reported", cost_usd)
    if _measured(recorded):
        return priced("rate_priced", recorded)
    rated = _at_our_rate(usage, model=model, provider=provider, served_by=served_by)
    return priced("unread", None) if rated is None else priced("rate_priced", *rated)


def replay_price(
    kind: TokenUsageKind,
    usage: TokenAccount,
    *,
    unread: bool,
    model: str | None,
    provider: str | None,
    served_by: str | None,
    cost_usd: float | None,
    recorded: float | None,
) -> CallPrice:
    """THE price of a replay of a banked answer, reply or row: unread where one of its sends closed unread, which no
    price it recorded can say; else as `call_price` reads what it recorded."""
    if unread:
        return CallPrice(kind=filed_kind(kind), model=model, provider=provider, read="unread", usd=None)
    return call_price(
        kind, usage, model=model, provider=provider, served_by=served_by, cost_usd=cost_usd, recorded=recorded
    )


def replay_bound(send: Budget | None, unread_sends: int | None) -> Budget | None:
    """THE bound an unread replay meters at: each of its answer's unread sends and the one that answered at *send*,
    one send's bound; ``None`` where either is unknown, which nothing multiplies."""
    if send is None or unread_sends is None:
        return None
    sends = unread_sends + 1
    return Budget(
        usd=None if send.usd is None else sends * send.usd, tokens=None if send.tokens is None else sends * send.tokens
    )


def rate_priced_usd(
    usage: TokenAccount, *, model: str | None, provider: str | None, served_by: str | None, cost_usd: float | None
) -> float | None:
    """What a backend's step stamps on its row: the price `call_price` reads the step at, where
    our rate prices it."""
    return call_price(
        "backend", usage, model=model, provider=provider, served_by=served_by, cost_usd=cost_usd, recorded=None
    ).rate_priced_usd


def emit_replay_usage(
    *, node: str, usage: TokenAccount, duration_s: float, price: CallPrice, served_by: str | None, bound: Budget | None
) -> None:
    """On the ledger its run bound, naming its price and, where that is unread, the bound it meters at, which its
    run's book files (`ReplayMetered`); a replay no book admits meters no ceiling and reads unpriced."""
    ledger = bound_ledger("a replay")
    part = ReplayPart(replay_id=uuid.uuid4().hex, kind=price.kind)
    append_record(token_usage_record(node=node, usage=usage, duration_s=duration_s, money=part, served_by=served_by))
    if (book := run_scope().book) is not None:
        book.file_replay(ledger.path, part, price, bound)


def token_usage_record(
    *,
    node: str,
    usage: TokenAccount,
    duration_s: float,
    money: SentPart | ReplayPart,
    served_by: str | None,
    sent_at: str | None = None,
) -> TokenUsageRecord:
    """Filed once, on the ledger its run bound; a nested run's names how its root files it."""
    book, measured = run_scope().book, run_scope().measured
    return TokenUsageRecord(
        node=node,
        served_by=served_by,
        # Flat on purpose: every lifetime-spend read sums these counts off raw JSON.
        input_tokens=usage.input,
        output_tokens=usage.output,
        reasoning_tokens=usage.reasoning,
        cache_read_tokens=usage.cache_read,
        cache_write_tokens=usage.cache_write,
        duration_s=float(duration_s),
        sent_at=sent_at,
        money=money,
        root_filing=None if book is None else book.root_filing(),
        round=current_round(),
        role=None if measured is None else measured.role,
        arm=None if measured is None else measured.arm.key,
    )


def campaign_priced(key: str) -> bool:
    campaign = run_scope().priced
    return campaign is not None and key in read_line(campaign, PRICED_KEYS)


def claim_campaign_price(key: str) -> bool:
    """Whether this reading of *key* is its campaign's first, which this call claims under the
    campaign's write lock, so two processes holding its cycles price it once; outside a campaign's
    run every reading is."""
    campaign = run_scope().priced
    if campaign is None:
        return True
    with write_lock(CampaignLayout(campaign).manifest):
        if key in read_line(campaign, PRICED_KEYS):
            return False
        append_record(PricedKeyRecord(priced_key=key))
    return True


def call_priced(reuse_key: str) -> bool:
    return campaign_priced(_call_key(reuse_key))


def claim_call_price(reuse_key: str) -> bool:
    return claim_campaign_price(_call_key(reuse_key))


def _call_key(reuse_key: str) -> str:
    return f"call:{reuse_key}"
