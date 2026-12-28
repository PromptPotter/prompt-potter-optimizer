import time
from datetime import datetime
from typing import Literal, NamedTuple

from pydantic import Field

from promptpotter.domain.money_text import sends_text
from promptpotter.domain.records.money import Bill
from promptpotter.domain.spend import KEY_SOURCE_LABELS, NO_BILLS, Bills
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


class ActivityBucket(StrictModel):
    """One time bucket of the Activity pane's three stacked bar charts."""

    series_spend: dict[str, float] = Field(description="Billed USD per `series_labels` entry; an unbilled call adds 0.")
    series_tokens: dict[str, int]
    series_requests: dict[str, int]


class ActivityResponse(StrictModel):
    """Time-bucketed spend / requests / tokens over the requested window."""

    window: ActivityWindow
    buckets: list[ActivityBucket]
    series_labels: list[str] = Field(description="Every series in the window, in first-seen order.")
    bill: str = Field(description="What providers billed in the window, then our rate's price of the unbilled calls.")
    total_tokens: int
    total_requests: int
    peak_spend_usd: float | None = Field(description="The tallest bucket's billed USD; null where none was billed.")
    peak_tokens: int | None = Field(description="`peak_spend_usd`'s twin over a bucket's tokens.")
    peak_requests: int | None = Field(description="`peak_spend_usd`'s twin over a bucket's requests.")


def _series_label(bill: Bill, group_by: ActivityGroupBy) -> str:
    price = bill.price
    if group_by == "model":
        base = price.model or "unknown"
    else:
        base = f"{price.provider or 'unknown'} · {KEY_SOURCE_LABELS[bill.key_source]}"
    # A judge or backend usually shares model and biller with the optimizer: untagged, it sums into that series.
    return base if price.kind == "optimizer" else f"{base} ({price.kind})"


def _peak[N: (int, float)](totals: list[N]) -> N | None:
    top = max(totals)
    return top if top > 0 else None


def account_activity(stores: Stores, *, window: ActivityWindow, group_by: ActivityGroupBy) -> ActivityResponse:
    span_s = ACTIVITY_WINDOW_INFO[window].seconds
    until = time.time()
    since = until - span_s
    width = span_s / _N_BUCKETS
    paid: list[dict[str, Bills]] = [{} for _ in range(_N_BUCKETS)]
    requests: list[dict[str, int]] = [{} for _ in range(_N_BUCKETS)]
    labels: dict[str, None] = {}
    bills, prices = account_usage(stores.charges, since=since, until=until), stores.charges.folded.prices
    for bill in bills:
        at = datetime.fromisoformat(bill.timestamp).timestamp()
        i = min(_N_BUCKETS - 1, int((at - since) / width))
        label = _series_label(bill, group_by)
        labels[label] = None
        part = bill.price.bills(bill.tokens, prices[bill.hold_id, bill.part].bound_usd)
        paid[i][label] = paid[i].get(label, NO_BILLS).plus(part)
        requests[i][label] = requests[i].get(label, 0) + 1
    totals = [Bills.sum(series.values()) for series in paid]
    return ActivityResponse(
        window=window,
        buckets=[
            ActivityBucket(
                series_spend={label: spent.reported_usd for label, spent in series.items()},
                series_tokens={label: spent.tokens for label, spent in series.items()},
                series_requests=sent,
            )
            for series, sent in zip(paid, requests, strict=True)
        ],
        series_labels=list(labels),
        bill=sends_text(billed := Bills.sum(totals)),
        total_tokens=billed.tokens,
        total_requests=len(bills),
        peak_spend_usd=_peak([total.reported_usd for total in totals]),
        peak_tokens=_peak([total.tokens for total in totals]),
        peak_requests=_peak([sum(sent.values()) for sent in requests]),
    )
