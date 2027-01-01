import math
import time
from datetime import UTC, datetime
from typing import Literal, NamedTuple

from pydantic import Field

from promptpotter.domain.money_text import sends_text
from promptpotter.domain.records.money import Bill
from promptpotter.domain.spend import Bills, key_said
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.account_spend import account_usage
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.worded import Worded

ActivityWindow = Literal["15m", "30m", "1h", "3h", "1d", "2d", "1w", "1mo", "1y"]
ActivityGroupBy = Literal["model", "api_key"]


class ActivityWindowInfo(NamedTuple):
    label: str
    seconds: int


_DAY_S = 24 * 60 * 60
#: Every window the activity read takes, in pick order.
ACTIVITY_WINDOW_INFO: Worded[ActivityWindow, ActivityWindowInfo] = Worded(
    {
        "15m": ActivityWindowInfo("Past 15 min", 15 * 60),
        "30m": ActivityWindowInfo("Past 30 min", 30 * 60),
        "1h": ActivityWindowInfo("Past hour", 60 * 60),
        "3h": ActivityWindowInfo("Past 3 hours", 3 * 60 * 60),
        "1d": ActivityWindowInfo("Past day", _DAY_S),
        "2d": ActivityWindowInfo("Past 2 days", 2 * _DAY_S),
        "1w": ActivityWindowInfo("Past week", 7 * _DAY_S),
        "1mo": ActivityWindowInfo("Past month", 30 * _DAY_S),
        "1y": ActivityWindowInfo("Past year", 365 * _DAY_S),
    }
)
_N_BUCKETS = 30


class ActivitySeries(StrictModel):
    """What one series sent in one time bucket."""

    spend: float = Field(description="Billed USD; an unbilled call adds 0.")
    requests: int
    tokens: int


class ActivityBucket(StrictModel):
    starts_at: str = Field(description="ISO time")
    series: dict[str, ActivitySeries]


class ActivityResponse(StrictModel):
    """Time-bucketed spend / requests / tokens over the requested window."""

    window: ActivityWindow
    buckets: list[ActivityBucket]
    bill: str = Field(description="What providers billed in the window, then our rate's price of the unbilled calls.")
    total_tokens: int
    total_requests: int


def _series_label(bill: Bill, group_by: ActivityGroupBy, tenant_id: str) -> str:
    price = bill.price
    if group_by == "model":
        base = price.model or "unknown"
    else:
        base = f"{price.provider or 'unknown'} · {key_said(bill.key_source, tenant_id)}"
    # A judge or backend usually shares model and biller with the optimizer: untagged, it sums into that series.
    return base if price.kind == "optimizer" else f"{base} ({price.kind})"


def account_activity(stores: Stores, *, window: ActivityWindow, group_by: ActivityGroupBy) -> ActivityResponse:
    span_s = ACTIVITY_WINDOW_INFO[window].seconds
    width = span_s / _N_BUCKETS
    # On whole buckets, so an answer stands still between two calls.
    until = math.ceil(time.time() / width) * width
    since = until - span_s
    sent: list[dict[str, list[Bills]]] = [{} for _ in range(_N_BUCKETS)]
    bills, prices = account_usage(stores.charges, since=since, until=until), stores.charges.folded.prices
    for bill in bills:
        at = datetime.fromisoformat(bill.timestamp).timestamp()
        part = bill.price.bills(bill.tokens, prices[bill.hold_id, bill.part].bound)
        bucket = sent[min(_N_BUCKETS - 1, int((at - since) / width))]
        bucket.setdefault(_series_label(bill, group_by, stores.identity.tenant_id), []).append(part)
    billed = Bills.sum(part for bucket in sent for parts in bucket.values() for part in parts)
    return ActivityResponse(
        window=window,
        buckets=[
            ActivityBucket(
                starts_at=datetime.fromtimestamp(since + i * width, UTC).isoformat(),
                series={
                    label: ActivitySeries(
                        spend=(paid := Bills.sum(parts)).reported_usd, requests=len(parts), tokens=paid.tokens
                    )
                    for label, parts in bucket.items()
                },
            )
            for i, bucket in enumerate(sent)
        ],
        bill=sends_text(billed),
        total_tokens=billed.tokens,
        total_requests=len(bills),
    )
