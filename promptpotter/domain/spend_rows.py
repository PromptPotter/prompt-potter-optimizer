"""A spend as every surface reads it, and the counts a stop banks."""

from pydantic import Field, computed_field

from promptpotter.domain.money_text import (
    CEILING_METER_LABELS,
    METERED_FIGURE_WORDS,
    bill_text,
    budget_text,
    count_text,
    counted_tokens_text,
    counted_usd_text,
    meter_text,
    metered_line,
    rate_priced_text,
    replay_text,
    usd_text,
)
from promptpotter.domain.phases import StopReason
from promptpotter.domain.spend import (
    NOTHING_METERED,
    SEARCH_KINDS,
    SPEND_KIND_LABELS,
    Budget,
    CeilingMeter,
    KindKey,
    LineKey,
    MeterAmount,
    MoneyAxis,
    PrefixReading,
    Spend,
    SpendCount,
    TokenAccount,
    TokenUsageKind,
)
from promptpotter.domain.strict_model import FrozenModel, StrictModel


class SpendRow(StrictModel):
    """One spend, a run's whole or a kind's of it: the bill providers reported, our rate's price of the calls none
    billed, and what both and the replays come to."""

    billed_usd: float = Field(description="The bill providers reported, a replay free: every surface leads with it.")
    rate_priced_usd: float = Field(
        description="Our rate's price of the calls none billed: never spent, always counted."
    )
    incurred_usd: float
    tokens: TokenAccount = Field(description="What was sent, a replay's left out.")
    unpriced_tokens: int
    unpriced_parts: int = Field(description="The parts billed at no price, which the bill leaves out.")
    incurred_unpriced_parts: int = Field(description="As `unpriced_parts`, a replay's included.")

    @classmethod
    def of[K: LineKey | KindKey](cls, spend: Spend[K]) -> SpendRow:
        sent, incurred = spend.sent, spend.incurred
        return cls(
            billed_usd=sent.reported_usd,
            rate_priced_usd=sent.rate_priced_usd,
            incurred_usd=incurred.usd,
            tokens=sent.account,
            unpriced_tokens=sent.unread_tokens,
            unpriced_parts=sent.unread_parts,
            incurred_unpriced_parts=incurred.unread_parts,
        )

    @computed_field(description="`false`: no provider was reached for it, so it has no prefix reading to show.")  # type: ignore[prop-decorator]
    @property
    def sent(self) -> bool:
        return self.billed_usd > 0 or self.rate_priced_usd > 0 or self.tokens.input > 0

    @computed_field  # type: ignore[prop-decorator]
    @property
    def prefix(self) -> PrefixReading:
        """Cache WRITES ride the badge: writes with no reads pay for a prefix nothing collects."""
        reading, written = self.tokens.prefix(replayed=False), self.tokens.cache_write
        return reading.model_copy(update={"badge": f"{reading.badge} ·w{written}"}) if written else reading

    @computed_field(description="SERVED: `billed_usd` in dollars, `≥` where a part nothing priced is left out.")  # type: ignore[prop-decorator]
    @property
    def billed_usd_text(self) -> str:
        return bill_text(self.billed_usd, floor=self.unpriced_parts > 0)

    @computed_field(description="SERVED: `rate_priced_usd` in dollars.")  # type: ignore[prop-decorator]
    @property
    def rate_priced_usd_text(self) -> str:
        return usd_text(self.rate_priced_usd)

    @computed_field(description="SERVED: `incurred_usd` in dollars, `≥` as `billed_usd_text` reads it.")  # type: ignore[prop-decorator]
    @property
    def incurred_usd_text(self) -> str:
        return bill_text(self.incurred_usd, floor=self.incurred_unpriced_parts > 0)

    @property
    def said(self) -> str:
        """Our rate's price only where it priced a call."""
        billed = f"{METERED_FIGURE_WORDS['billed']} {self.billed_usd_text}"
        incurred = f"{METERED_FIGURE_WORDS['incurred']} {self.incurred_usd_text}"
        return " · ".join(filter(None, (billed, rate_priced_text(self.rate_priced_usd), incurred)))


class MeteredSpend(StrictModel):
    """What a run spent, by kind, and what its spend caps have counted of it, in the units they meter."""

    meter: CeilingMeter
    total: SpendRow
    kinds: dict[TokenUsageKind, SpendRow]
    metered_usd: dict[TokenUsageKind, float] = Field(description="Each kind in the meter's units.")
    counted_usd: float = Field(description="Every kind, summed in the meter's units: what the caps count.")
    searched_usd: float = Field(description="What the search incurred: what a comparison's roots are held equal on.")
    replay_line: str | None = Field(
        description="The share of the search a replay served free; null where it incurred nothing."
    )

    @classmethod
    def of(cls, spend: Spend[LineKey], meter: CeilingMeter) -> MeteredSpend:
        whole = Spend.sum((kinds := spend.by_kind).values())
        search = whole.where(lambda key: key.kind in SEARCH_KINDS)
        saved, incurred = search.where(lambda key: key.replayed).incurred.usd, search.incurred.usd
        return cls(
            meter=meter,
            total=SpendRow.of(whole),
            kinds={kind: SpendRow.of(own) for kind, own in kinds.items()},
            metered_usd={kind: own.metered(meter).usd for kind, own in kinds.items()},
            counted_usd=whole.metered(meter).usd,
            searched_usd=incurred,
            replay_line=replay_text(saved / incurred) if incurred else None,
        )

    @computed_field(description="SERVED: `metered_usd` in dollars.")  # type: ignore[prop-decorator]
    @property
    def metered_usd_text(self) -> dict[TokenUsageKind, str]:
        return {kind: usd_text(usd) for kind, usd in self.metered_usd.items()}

    @computed_field(description="THE spend sentence, as the terminal prints it.")  # type: ignore[prop-decorator]
    @property
    def billed_beside_incurred(self) -> str:
        return " · ".join(filter(None, (self.total.said, self.replay_line)))

    @computed_field(description="Each kind in the meter's units, a comparison's search summed beside them.")  # type: ignore[prop-decorator]
    @property
    def buckets_line(self) -> str:
        kinds = " · ".join(f"{word.lower()} {self.metered_usd_text[kind]}" for kind, word in SPEND_KIND_LABELS.items())
        said = f"{CEILING_METER_LABELS[self.meter]} {usd_text(self.counted_usd)}: {kinds}"
        searched = f"{METERED_FIGURE_WORDS['searched']} {usd_text(self.searched_usd)}"
        return f"{said} — {searched}" if self.meter == "incurred" else said


class BilledSpend(FrozenModel):
    """Calls' bill by kind, as `SpendByRound` reads a round's: what providers reported, a replay
    free; our rate's price of the calls none billed beside it, never in it."""

    billed_usd: list[float] = Field(description="The bill per kind, in `SPEND_KIND_LABELS` order.")
    rate_priced_usd: float = Field(description="What our rate priced of its calls no provider billed; never spent.")
    reading: str = Field(description="The bill in one line, `≥` where it is a floor, then each kind it sent to.")

    @classmethod
    def of(cls, spend: Spend[LineKey]) -> BilledSpend:
        by_kind = spend.by_kind
        whole = SpendRow.of(Spend.sum(by_kind.values()))
        kinds = {kind: SpendRow.of(own) for kind, own in by_kind.items()}
        sent = (f"{word.lower()} {kinds[k].billed_usd_text}" for k, word in SPEND_KIND_LABELS.items() if kinds[k].sent)
        return cls(
            billed_usd=[kinds[kind].billed_usd for kind in SPEND_KIND_LABELS],
            rate_priced_usd=whole.rate_priced_usd,
            reading=" · ".join(filter(None, (whole.billed_usd_text, *sent, rate_priced_text(whole.rate_priced_usd)))),
        )


#: Each stop on a sum of money, by the axis it is counted on.
MONEY_STOPS: dict[StopReason, MoneyAxis] = {StopReason.SPEND_BUDGET: "usd", StopReason.TOKEN_BUDGET: "tokens"}


class StopSpend(FrozenModel):
    """A stop's spend: the caps bound the CAMPAIGN, so they pair with its count; the cycle's beside."""

    meter: CeilingMeter
    # The stopping cycle's book, and its campaign's: every cycle's (`spend_book.py::spend_counts`).
    cycle: SpendCount
    campaign: SpendCount
    cap: Budget
    # What its run joined its campaign with; on any other axis it drew on the caps.
    purse: Budget
    # What a resume holds before its first cell (`bench/cycle.py::Cycle.resume_holds`); null where that is not known.
    resume_holds: MeterAmount | None = None

    def limit_text(self, axis: MoneyAxis) -> str:
        """The limit a stop on *axis* stood before: its run's own budget, else its campaign's cap."""
        on = self.purse if axis in self.purse.named else self.cap
        return budget_text(Budget(**{axis: getattr(on, axis)}))

    def counted_words(self, axis: MoneyAxis, kept: MeterAmount) -> str:
        """The stop of a purse spent on *axis*, in the count it files, by part, on every axis it bounds, and what of it the
        bench *kept* from the search."""
        own, meter = axis in self.purse.named, CEILING_METER_LABELS[self.meter]
        on, count = (self.purse, self.cycle) if own else (self.cap, self.campaign)
        said = count_text(count, meter, on=on)
        aside = budget_text(Budget(**dict(kept)), on=on)
        kept_said = "" if kept == NOTHING_METERED else f"; the search left {aside} of it to the final test"
        whose = "budget its run brought" if own else "campaign cap"
        return f"the {whose} of {budget_text(on)} counted {said}{kept_said}"

    def raise_words(self) -> str:
        """The cap a resume runs another cell under, on each axis it bounds: past what the campaign counts and what a
        resume holds before a cell, its next call must fit whole. Where that hold is not known, the cap that leaves a
        resume what this one gave; where the count is not, none."""
        cap, holds = self.cap, self.resume_holds or NOTHING_METERED
        taken = self.campaign.billed.plus(self.campaign.unreported).plus(holds)
        if (left := cap.less(taken)) is None:
            return "no cap can be named for a resume: what the campaign has spent is not known"
        if self.purse.named and not left.run_out:
            return f"a resume draws on the {budget_text(left, on=cap)} the campaign's cap has left"
        if self.resume_holds is None:
            raised = budget_text(Budget(**dict(MeterAmount(usd=cap.usd, tokens=cap.tokens).plus(taken))), on=cap)
            least = "the least cap a resume needs to run another cell is not known"
            return f"{least}; a cap of {raised} leaves it {budget_text(cap)} again"
        aside = f", {budget_text(Budget(**dict(holds)), on=cap)} of it set aside for the final test again,"
        need, again = budget_text(Budget(**dict(taken)), on=cap), "" if holds == NOTHING_METERED else aside
        return f"a cap past {need}{again} by the most its next call may cost lets a resume run another cell"

    def meter_lines(self) -> list[str]:
        """The metered line, the cycle's count, then a line per cap the CAMPAIGN's count (every
        cycle's book) is set against."""
        meter, cap = self.meter, self.cap
        counted = self.campaign.counted
        lines = [metered_line(meter, count=self.cycle, cap=cap, purse=self.purse)]
        if cap.usd is not None:
            said = meter_text(meter, self.campaign)
            lines.append(f"campaign cap {counted_usd_text(counted.usd)} of {usd_text(cap.usd)} ({said})")
        if cap.tokens is not None:
            said = CEILING_METER_LABELS[meter]
            lines.append(f"campaign cap {counted_tokens_text(counted.tokens)} of {cap.tokens:,} tokens {said}")
        return lines
