import math
from typing import Literal

from pydantic import Field, computed_field

from promptpotter.domain.paired_reading import level_text, money_places
from promptpotter.domain.spend import (
    USD_RESOLUTION,
    Amount,
    Budget,
    CeilingMeter,
    MeterAmount,
    SpendCount,
    UserSpend,
    calls_rate_priced,
)
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.worded import Worded

# A spend figure's three readings, each headed by its word wherever it is printed or shown.
type MeteredFigure = Literal["billed", "rate_priced", "incurred"]
METERED_FIGURE_WORDS: Worded[MeteredFigure, str] = Worded(
    {"billed": "billed", "rate_priced": "priced at our rate", "incurred": "incurred"}
)

type SpendHeading = Literal["bucket", "total"]
SPEND_HEADING_WORDS: Worded[SpendHeading, str] = Worded({"bucket": "By bucket", "total": "Line total"})

CEILING_METER_LABELS: Worded[CeilingMeter, str] = Worded(
    {
        "bill": f"{METERED_FIGURE_WORDS['billed']} + {METERED_FIGURE_WORDS['rate_priced']}",
        "search_incurred": f"search {METERED_FIGURE_WORDS['incurred']}",
    }
)


def usd_text(usd: float) -> str:
    """A sum of money as a person reads it: the ``usd`` measurand's level (`money_places`)."""
    return level_text(usd, "usd")


def usd_above(usd: float) -> float:
    """The least figure `usd_text` prints that leaves room past *usd*, so the cap a person types off it does."""
    places = money_places(usd)
    scale = 10.0**places
    return round((math.floor((usd + USD_RESOLUTION) * scale) + 1) / scale, places)


def counted_usd_text(usd: float | None) -> str:
    """What a meter counted in dollars; an unknown figure is said, never `$0`."""
    return "an unknown dollar figure" if usd is None else usd_text(usd)


def counted_tokens_text(tokens: int | None) -> str:
    return "an unknown number" if tokens is None else f"{tokens:,}"


UNPRICED_WORD = "unpriced"


def bill_text(usd: float, *, floor: bool) -> str:
    """A bill as a person reads it: `≥` where it understates (`bill_is_floor`)."""
    return f"{'≥' if floor else ''}{usd_text(usd)}"


def unpriced_parts_text(parts: int) -> str:
    """THE wording of a count of parts at no known price."""
    return f"{parts} part{'' if parts == 1 else 's'} at no known price"


def rate_priced_text(usd: float) -> str | None:
    """What our rate prices, said beside a bill and never inside it; null where no call was."""
    return f"{usd_text(usd)} {METERED_FIGURE_WORDS['rate_priced']}" if calls_rate_priced(usd) else None


def metered_line(meter: CeilingMeter, *, count: SpendCount, cap: Budget, share: Budget) -> str:
    """THE cycle's spend in its campaign's meter, said on every run, capped or not, a replay
    included: *count* is this cycle's, by part, *share* its part of the caps; tokens where they bind."""
    counted = count.counted
    usd = "" if share.usd is None else f" of its {usd_text(share.usd)} share"
    said = f"this cycle {counted_usd_text(counted.usd)}{usd}"
    if cap.tokens is not None:
        tokens = "" if share.tokens is None else f" of its {share.tokens:,} share"
        said += f", {counted_tokens_text(counted.tokens)} tokens{tokens}"
    return f"{said} ({meter_text(meter, count)})"


def meter_text(meter: CeilingMeter, count: SpendCount | None, *, on: Budget | None = None) -> str:
    """What the figure beside it counts: the meter's name alone where its bills are all of it, else each part."""
    label = CEILING_METER_LABELS[meter]
    return label if count is None or count.counted == count.billed else count_text(count, label, on=on) or label


def budget_text(budget: Budget | Amount, *, on: Budget | None = None) -> str:
    """A budget's money axes in words, only those the face *on* bounds (its own by default)."""
    face = budget if on is None else on
    said = [
        *([usd_text(budget.usd)] if budget.usd is not None and face.usd is not None else []),
        *([f"{budget.tokens:,} tokens"] if budget.tokens is not None and face.tokens is not None else []),
    ]
    return " / ".join(said) or "unbounded"


def count_text(count: SpendCount, billed: str, *, on: Budget | None = None) -> str:
    """The parts of *count*'s `counted` that hold money or an unknown figure, *billed* naming what the first counts:
    in dollars, or on each axis the face *on* bounds."""
    face = Budget(usd=0.0) if on is None else on
    held = "counted at its hold" if count.unreported.usd is not None else "no bound on file"
    parts = (
        (count.billed, billed),
        (count.unreported, f"unreported — price unknown — {held}"),
        (count.set_aside, "set aside for the bench"),
    )

    def said(part: MeterAmount) -> str:
        usd = [counted_usd_text(part.usd)] if face.usd is not None else []
        return " / ".join([*usd, *([f"{counted_tokens_text(part.tokens)} tokens"] if face.tokens is not None else [])])

    return ", ".join(
        f"{said(part)} {name}"
        for part, name in parts
        if (face.usd is not None and part.usd != 0) or (face.tokens is not None and part.tokens != 0)
    )


def replay_text(share: float) -> str:
    return f"{level_text(share, 'rate')} of the search replayed"


def billed_beside_incurred_text(
    billed: float,
    rate_priced: float,
    incurred: float,
    *,
    billed_floor: bool,
    incurred_floor: bool,
    replay_share: float | None = None,
) -> str:
    """THE spend sentence every surface reads; our rate's price only where it priced a call, a replay's share where given."""
    said = (
        f"{METERED_FIGURE_WORDS['billed']} {bill_text(billed, floor=billed_floor)}",
        rate_priced_text(rate_priced),
        f"{METERED_FIGURE_WORDS['incurred']} {bill_text(incurred, floor=incurred_floor)}",
        None if replay_share is None else replay_text(replay_share),
    )
    return " · ".join(part for part in said if part is not None)


def sends_text(spent: UserSpend) -> str:
    """An account's sends: what providers billed, our rate's price of the rest beside it."""
    bill = f"{bill_text(spent.used_usd, floor=spent.bill_floor)} {METERED_FIGURE_WORDS['billed']}"
    return " + ".join(filter(None, [bill, rate_priced_text(spent.rate_priced_usd)]))


class LifetimeSpend(StrictModel):
    """What an account, or one campaign's share of it, was billed over its whole life."""

    bill: str = Field(description="What the providers REPORTED they billed, `≥` where it is a floor.")
    billed_tokens: int = Field(description="Every token the sends billed, priced or not.")
    caveats: list[str] = Field(description="What the allowance draws beyond the bill, a line each.")

    @computed_field(description="SERVED: `billed_tokens` in tokens.")  # type: ignore[prop-decorator]
    @property
    def billed_tokens_text(self) -> str:
        return level_text(self.billed_tokens, "tokens")

    @classmethod
    def of(cls, spent: UserSpend) -> LifetimeSpend:
        floor, rate_priced = spent.bill_floor, rate_priced_text(spent.rate_priced_usd)
        return cls(
            billed_tokens=spent.used_tokens,
            bill=bill_text(spent.used_usd, floor=floor),
            caveats=[
                said
                for shown, said in (
                    (floor, f"{unpriced_parts_text(spent.unpriced_parts)}: the dollar figure is a floor."),
                    (rate_priced, f"{rate_priced}: calls no provider reported a bill for, drawn at our rate."),
                    (
                        spent.sends_unreported,
                        f"Up to {usd_text(spent.unreported_usd)} unreported: calls billed with no price, "
                        "drawn at the most they may have cost.",
                    ),
                )
                if shown
            ],
        )
