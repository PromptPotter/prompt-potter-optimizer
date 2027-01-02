import re
from typing import Literal

from pydantic import Field, computed_field

from promptpotter.domain.spend import Amount, Bills, Budget, CeilingMeter, MeterAmount, SpendCount
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.units import level_text
from promptpotter.shared.worded import Worded

# A spend figure's readings, each headed by its word wherever it is printed or shown.
type MeteredFigure = Literal["billed", "rate_priced", "incurred", "searched"]
METERED_FIGURE_WORDS: Worded[MeteredFigure, str] = Worded(
    {"billed": "billed", "rate_priced": "priced at our rate", "incurred": "incurred", "searched": "search incurred"}
)

type SpendHeading = Literal["bucket", "total"]
SPEND_HEADING_WORDS: Worded[SpendHeading, str] = Worded({"bucket": "By bucket", "total": "Line total"})

CEILING_METER_LABELS: Worded[CeilingMeter, str] = Worded(
    {
        "bill": f"{METERED_FIGURE_WORDS['billed']} + {METERED_FIGURE_WORDS['rate_priced']}",
        "incurred": METERED_FIGURE_WORDS["incurred"],
    }
)


def usd_text(usd: float) -> str:
    """A sum of money as a person reads it: the ``usd`` measurand's level (`money_places`)."""
    return level_text(usd, "usd")


def usd_said(usd: float) -> str:
    """`usd_text` as a person writes it: no zero past the cents ends it."""
    return re.sub(r"(\.\d\d\d*?)0+$", r"\1", usd_text(usd))


def counted_usd_text(usd: float | None) -> str:
    """What a meter counted in dollars; an unknown figure is said, never `$0`."""
    return "an unknown dollar figure" if usd is None else usd_text(usd)


def counted_tokens_text(tokens: int | None) -> str:
    return "an unknown number" if tokens is None else f"{tokens:,}"


UNPRICED_WORD = "unpriced"


def bill_text(usd: float, *, floor: bool) -> str:
    """A bill as a person reads it: `≥` where it understates (`Bills.floor`)."""
    return f"{'≥' if floor else ''}{usd_text(usd)}"


def unpriced_parts_text(parts: int) -> str:
    """THE wording of a count of parts at no known price."""
    return f"{parts} part{'' if parts == 1 else 's'} at no known price"


def rate_priced_text(usd: float) -> str | None:
    """What our rate prices, said beside a bill and never inside it; null where no call was."""
    return f"{usd_text(usd)} {METERED_FIGURE_WORDS['rate_priced']}" if usd > 0 else None


def metered_line(meter: CeilingMeter, *, count: SpendCount, cap: Budget, purse: Budget) -> str:
    """THE cycle's spend in its campaign's meter, said on every run, capped or not, a replay
    included: *count* is this cycle's, by part, *purse* what its run joined the campaign with; tokens where they bind."""
    counted = count.counted
    usd = "" if purse.usd is None else f" of the {usd_text(purse.usd)} its run brought"
    said = f"this cycle {counted_usd_text(counted.usd)}{usd}"
    if cap.tokens is not None:
        tokens = "" if purse.tokens is None else f" of the {purse.tokens:,} its run brought"
        said += f", {counted_tokens_text(counted.tokens)} tokens{tokens}"
    return f"{said} ({meter_text(meter, count)})"


def meter_text(meter: CeilingMeter, count: SpendCount | None, *, on: Budget | None = None) -> str:
    """What the figure beside it counts: the meter's name alone where its bills are all of it, else each part."""
    label = CEILING_METER_LABELS[meter]
    return label if count is None or count.counted == count.billed else count_text(count, label, on=on) or label


def budget_text(budget: Budget | Amount, *, on: Budget | None = None) -> str:
    """A budget's money axes in words, only those the face *on* bounds (its own by default)."""
    face, said = budget if on is None else on, list[str]()
    if budget.usd is not None and face.usd is not None:
        said.append(usd_said(budget.usd))
    if budget.tokens is not None and face.tokens is not None:
        said.append(f"{budget.tokens:,} tokens")
    return " / ".join(said) or "unbounded"


def count_text(count: SpendCount, billed: str, *, on: Budget | None = None) -> str:
    """The parts of *count*'s `counted` that hold money or an unknown figure, *billed* naming what the first counts:
    in dollars, or on each axis the face *on* bounds."""
    face = Budget(usd=0.0) if on is None else on
    held = "counted at its hold" if count.unreported.usd is not None else "no bound on file"
    parts = (
        (count.billed, billed),
        (count.unreported, f"unreported — price unknown — {held}"),
        (count.set_aside, "set aside for the final test"),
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
    return f"{level_text(share, 'rate')} of the search replayed from the archive, free"


def sends_text(spent: Bills) -> str:
    """An account's sends: what providers billed, our rate's price of the rest beside it."""
    bill = f"{bill_text(spent.reported_usd, floor=spent.floor)} {METERED_FIGURE_WORDS['billed']}"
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
    def of(cls, spent: Bills) -> LifetimeSpend:
        rate_priced = rate_priced_text(spent.rate_priced_usd)
        return cls(
            billed_tokens=spent.tokens,
            bill=bill_text(spent.reported_usd, floor=spent.floor),
            caveats=[
                said
                for shown, said in (
                    (spent.floor, f"{unpriced_parts_text(spent.unread_parts)}: the dollar figure is a floor."),
                    (rate_priced, f"{rate_priced}: calls no provider reported a bill for, drawn at our rate."),
                    (
                        spent.held > 0,
                        f"Up to {usd_text(float(spent.held))} unreported: calls billed with no price, "
                        "drawn at the most they may have cost.",
                    ),
                )
                if shown
            ],
        )
