"""A ledger's sends folded: by kind, by round and by meter, and the counts a stop banks."""

from collections.abc import Collection, Iterable, Mapping
from functools import reduce
from operator import add
from typing import Literal, NamedTuple, get_args

from pydantic import Field, PrivateAttr, computed_field, field_validator

from promptpotter.domain.money_text import (
    CEILING_METER_LABELS,
    bill_text,
    billed_beside_incurred_text,
    budget_text,
    count_text,
    counted_tokens_text,
    counted_usd_text,
    meter_text,
    metered_line,
    rate_priced_text,
    replay_text,
    usd_above,
    usd_text,
)
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.money import CallPrice, TokenUsageRecord
from promptpotter.domain.spend import (
    METER_KINDS,
    METER_PRICES_REPLAYS,
    NESTED_NODE_PREFIX,
    NOTHING,
    NOTHING_METERED,
    SEARCH_KINDS,
    SPEND_KIND_LABELS,
    Amount,
    Budget,
    CeilingMeter,
    MeterAmount,
    PrefixReading,
    SpendCount,
    TokenAccount,
    TokenUsageKind,
    UsdTally,
    bill_is_floor,
    meter_usd,
    prefix_reading,
    reported_sum,
    spend_slot,
    usd_sum,
)
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.measurement_context import MeasurementRole

type UsdFigure = Literal["used_usd", "rate_priced_usd", "incurred_usd"]
# What a ``bill`` ceiling counts, and one that prices replays (`meter_usd`).
_SENT: tuple[UsdFigure, ...] = ("used_usd", "rate_priced_usd")
_INCURRED: tuple[UsdFigure, ...] = ("incurred_usd",)
# The parts of a call's tokens a provider may leave unreported, by one name on a call and on a bucket.
_REPORTED = ("reasoning_tokens", "cache_read_tokens", "cache_write_tokens")


class SpendBucket(StrictModel):
    """A spend kind's, or one node's: ``used_usd`` is the BILL providers reported,
    ``rate_priced_usd`` our rate's price of the calls none billed, ``incurred_usd`` both and cache
    hits too."""

    used_usd: float = 0.0
    rate_priced_usd: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    # A SUBSET of ``output_tokens``, never added into a total.
    # Each part ``None`` where no call reported one (`spend.py::reported_sum`).
    reasoning_tokens: int | None = None
    # SUBSETS of ``input_tokens``; a cached CALL reached no provider, these price part of one that did.
    cache_read_tokens: int | None = None
    cache_write_tokens: int | None = None
    # No wire cost AND no rate on file: the USD cap is blind to these, and the token cap backstops.
    unpriced_tokens: int = 0
    # The parts billed at no price, a token counted or not: >0 ⇒ the bill UNDERSTATES.
    unpriced_parts: int = 0

    incurred_usd: float = 0.0
    # As `unpriced_parts`, a replay's included: >0 ⇒ ``incurred_usd`` UNDERSTATES, so anything dividing by it reads
    # cheapness that never happened.
    incurred_unpriced_parts: int = 0

    # No filed document keeps these: each USD figure's exact sum, whose rounding the field is; the replays' tokens;
    # and what the book counts the parts at no price at, per meter, ``None`` once nothing bounds one it counts.
    _exact: dict[UsdFigure, UsdTally] = PrivateAttr(default={})
    _replayed: TokenAccount = PrivateAttr(default=TokenAccount())
    _unpriced: dict[CeilingMeter, UsdTally | None] = PrivateAttr(default=dict.fromkeys(METER_KINDS, UsdTally()))

    def tally(self, figure: UsdFigure) -> UsdTally:
        return self._exact.get(figure) or UsdTally().plus(getattr(self, figure))

    def _tallied(self, figure: UsdFigure, tally: UsdTally) -> None:
        self._exact[figure] = tally
        setattr(self, figure, tally.usd)

    @property
    def sent_usd(self) -> float:
        """What a ``bill`` ceiling counts; never a figure called spent."""
        return _usd_over([self], _SENT)

    def metered_usd(self, meter: CeilingMeter) -> float:
        return _usd_over([self], meter_usd(meter, sent=_SENT, incurred=_INCURRED))

    @property
    def incurred_tokens(self) -> TokenAccount:
        """What the calls read and wrote, a replay's included less its cache counts, as `incurred_usd` holds its price."""
        billed = TokenAccount(
            input=self.input_tokens,
            output=self.output_tokens,
            reasoning=self.reasoning_tokens,
            cache_read=self.cache_read_tokens,
            cache_write=self.cache_write_tokens,
        )
        return billed + self._replayed

    @property
    def incurred_at_most_usd(self) -> float | None:
        """`incurred_usd` and what the book counts the parts nothing priced at; ``None`` where nothing bounds one."""
        return usd_sum(self.incurred_usd, self.unreported_usd("search_incurred"))

    def unreported_usd(self, meter: CeilingMeter) -> float | None:
        """What the book counts the parts at no price that *meter* counts at; ``None`` where nothing bounds one."""
        return None if (unpriced := self._unpriced[meter]) is None else unpriced.usd

    @property
    def cache_share(self) -> float | None:
        return TokenAccount(input=self.input_tokens, cache_read=self.cache_read_tokens).cache_share(replayed=False)

    @property
    def sent(self) -> bool:
        return self.sent_usd > 0 or self.input_tokens > 0

    @property
    def prefix(self) -> PrefixReading:
        """Cache WRITES ride the badge: writes with no reads pay for a prefix nothing collects."""
        reading = prefix_reading(self.cache_share, replayed=False)
        if not self.cache_write_tokens:
            return reading
        return reading.model_copy(update={"badge": f"{reading.badge} ·w{self.cache_write_tokens}"})

    @property
    def bill_floor(self) -> bool:
        """The bill leaves out a part nothing priced."""
        return bill_is_floor(self.unpriced_parts)

    @property
    def incurred_floor(self) -> bool:
        """`incurred_usd` leaves out a part nothing priced."""
        return bill_is_floor(self.incurred_unpriced_parts)

    @property
    def billed_beside_incurred(self) -> str:
        return billed_beside_incurred_text(
            self.used_usd,
            self.rate_priced_usd,
            self.incurred_usd,
            billed_floor=self.bill_floor,
            incurred_floor=self.incurred_floor,
        )

    def bank(self, part: TokenUsageRecord, price: CallPrice, *, billed: bool, bound_usd: float | None) -> None:
        usd, in_tok, out_tok = price.usd, part.input_tokens, part.output_tokens
        if usd is not None:
            self._tallied("incurred_usd", self.tally("incurred_usd").plus(usd))
        else:
            self.incurred_unpriced_parts += 1
            for meter, held in self._unpriced.items():
                if billed or METER_PRICES_REPLAYS[meter]:
                    self._unpriced[meter] = None if held is None or bound_usd is None else held.plus(bound_usd)

        if billed:
            self.input_tokens += in_tok
            self.output_tokens += out_tok
            # Billed side only: a replay's cache tokens would report a prefix holding on calls never made.
            for name in _REPORTED:
                setattr(self, name, reported_sum(getattr(self, name), getattr(part, name)))
            if price.cost_usd is not None:
                self._tallied("used_usd", self.tally("used_usd").plus(price.cost_usd))
            elif price.rate_priced_usd is not None:
                self._tallied("rate_priced_usd", self.tally("rate_priced_usd").plus(price.rate_priced_usd))
            if usd is None:
                self.unpriced_parts += 1
                self.unpriced_tokens += in_tok + out_tok
        else:
            self._replayed += TokenAccount(input=in_tok, output=out_tok, reasoning=part.reasoning_tokens)

    def absorb(self, other: SpendBucket) -> None:
        for figure in (*_SENT, *_INCURRED):
            self._tallied(figure, self.tally(figure).absorb(other.tally(figure)))
        for name in SpendBucket.model_fields.keys() - {*_SENT, *_INCURRED}:
            total = reported_sum if name in _REPORTED else add
            setattr(self, name, total(getattr(self, name), getattr(other, name)))
        self._replayed += other._replayed
        for meter, theirs in other._unpriced.items():
            mine = self._unpriced[meter]
            self._unpriced[meter] = None if mine is None or theirs is None else mine.absorb(theirs)


def _usd_over(buckets: Iterable[SpendBucket], figures: Iterable[UsdFigure]) -> float:
    """*figures* over *buckets*, summed over the parts each banked, never over their rounded sums."""
    tallies = [bucket.tally(figure) for bucket in buckets for figure in figures]
    return reduce(UsdTally.absorb, tallies, UsdTally()).usd


def _bucket_per_kind() -> dict[TokenUsageKind, SpendBucket]:
    return {kind: SpendBucket() for kind in get_args(TokenUsageKind.__value__)}


def _absorb_into[K](buckets: dict[K, SpendBucket], other: Mapping[K, SpendBucket]) -> None:
    for key, theirs in other.items():
        spend_slot(buckets, key, SpendBucket).absorb(theirs)


class SpendRollup(StrictModel):
    """A cycle's spend: a bucket per spend kind, and the totals every consumer reads off them."""

    by_kind: dict[TokenUsageKind, SpendBucket] = Field(default_factory=_bucket_per_kind)
    total_used_usd: float = 0.0
    total_rate_priced_usd: float = 0.0
    total_incurred_usd: float = 0.0
    # BILLED tokens only: a cap bounds what the run spends, not what a replay would have.
    total_tokens_used: int = 0
    unpriced_tokens: int = 0
    # As `SpendBucket.unpriced_parts`, over every kind: the bill is a floor (`bill_floor`).
    unpriced_parts: int = 0

    # Outside every total and off the wire: only the readout's stop reads them. A `{}` default, never
    # `default_factory`: pydantic signature-inspects a private factory on every instance.
    _by_role: dict[MeasurementRole | None, SpendBucket] = PrivateAttr(default={})
    _by_node: dict[str, SpendBucket] = PrivateAttr(default={})
    _by_nested_node: dict[str, SpendBucket] = PrivateAttr(default={})
    _by_arm: dict[ArmKey | None, dict[TokenUsageKind, SpendBucket]] = PrivateAttr(default={})

    @field_validator("by_kind")
    @classmethod
    def _every_kind(cls, held: dict[TokenUsageKind, SpendBucket]) -> dict[TokenUsageKind, SpendBucket]:
        return _bucket_per_kind() | held

    def bank(
        self, part: TokenUsageRecord, kind: TokenUsageKind, price: CallPrice, *, billed: bool, bound_usd: float | None
    ) -> None:
        """*part* (a sent part, priced by its bill on the account's book, or a replay) at *price*, or where that is
        none at *bound_usd* (`BookedPrice.bound_usd`), filed as *kind*; *billed* where a bill closed it."""
        buckets = [self.by_kind[kind]]
        if part.node.startswith(NESTED_NODE_PREFIX):
            node = part.node.removeprefix(NESTED_NODE_PREFIX)
            buckets.append(spend_slot(self._by_nested_node, node, SpendBucket))
        else:
            buckets.append(spend_slot(self._by_node, part.node, SpendBucket))
            buckets.append(spend_slot(self._by_role, part.role, SpendBucket))
        buckets.append(spend_slot(self._by_arm, part.arm, _bucket_per_kind)[kind])
        for bucket in buckets:
            bucket.bank(part, price, billed=billed, bound_usd=bound_usd)
        self._retotal()

    def absorb(self, other: SpendRollup) -> None:
        _absorb_into(self.by_kind, other.by_kind)
        _absorb_into(self._by_role, other.by_role)
        _absorb_into(self._by_node, other.by_node)
        _absorb_into(self._by_nested_node, other.by_nested_node)
        for key, theirs in other._by_arm.items():
            _absorb_into(spend_slot(self._by_arm, key, _bucket_per_kind), theirs)
        self._retotal()

    def own_bill(self, arm: ArmKey) -> BilledSpend | None:
        """*arm*'s own calls' bill, a nested one by its host's; ``None`` where it filed none."""
        kinds = self._by_arm.get(arm)
        return None if kinds is None else BilledSpend.of(kinds)

    def bill_beyond(self, arms: Collection[ArmKey]) -> BilledSpend:
        """Every call on none of *arms*, a call no arm names included."""
        rest = _bucket_per_kind()
        for key, kinds in self._by_arm.items():
            if key not in arms:
                _absorb_into(rest, kinds)
        return BilledSpend.of(rest)

    def _retotal(self) -> None:
        buckets = self.by_kind.values()
        self.total_used_usd = _usd_over(buckets, ["used_usd"])
        self.total_rate_priced_usd = _usd_over(buckets, ["rate_priced_usd"])
        self.total_incurred_usd = _usd_over(buckets, _INCURRED)
        self.total_tokens_used = sum(b.input_tokens + b.output_tokens for b in buckets)
        self.unpriced_tokens = sum(b.unpriced_tokens for b in buckets)
        self.unpriced_parts = sum(b.unpriced_parts for b in buckets)

    @property
    def bill_floor(self) -> bool:
        return bill_is_floor(self.unpriced_parts)

    @property
    def incurred_floor(self) -> bool:
        return any(b.incurred_floor for b in self.by_kind.values())

    @property
    def by_role(self) -> Mapping[MeasurementRole | None, SpendBucket]:
        """This run's own calls by the scoring pass that paid them; ``None`` outside every pass."""
        return self._by_role

    @property
    def by_node(self) -> Mapping[str, SpendBucket]:
        """Per node: a pooled bucket hides the one whose scattering route reads a cold cache."""
        return self._by_node

    @property
    def by_nested_node(self) -> Mapping[str, SpendBucket]:
        """What nested runs billed onto this ledger, by THEIR node (``NESTED_NODE_PREFIX`` off)."""
        return self._by_nested_node

    def metered_usd(self, meter: CeilingMeter) -> float:
        """The dollar figure of what *meter* counts, a part nothing priced left out."""
        counted = (self.by_kind[k] for k in METER_KINDS[meter])
        return _usd_over(counted, meter_usd(meter, sent=_SENT, incurred=_INCURRED))

    def count(self, meter: CeilingMeter) -> SpendCount:
        """What *meter* counts of the lines folded, a part nothing priced at what the book counts it at."""
        counted = [self.by_kind[k] for k in METER_KINDS[meter]]
        unreported = usd_sum(*(b.unreported_usd(meter) for b in counted))
        tokens = sum(b.input_tokens + b.output_tokens for b in counted)
        return SpendCount(
            billed=MeterAmount(usd=self.metered_usd(meter), tokens=tokens),
            unreported=MeterAmount(usd=unreported, tokens=0),
            set_aside=NOTHING_METERED,
            out=NOTHING_METERED,
        )

    @property
    def search_replay_share(self) -> float | None:
        """``None`` where the search incurred nothing."""
        search = [self.by_kind[k] for k in SEARCH_KINDS]
        incurred = _usd_over(search, _INCURRED)
        return None if incurred <= 0.0 else 1.0 - _usd_over(search, _SENT) / incurred

    @property
    def billed_beside_incurred(self) -> str:
        return billed_beside_incurred_text(
            self.total_used_usd,
            self.total_rate_priced_usd,
            self.total_incurred_usd,
            billed_floor=self.bill_floor,
            incurred_floor=self.incurred_floor,
            replay_share=self.search_replay_share,
        )

    def search_incurred_usd(self, *nested: UsdTally | None) -> float | None:
        """With what the search of its *nested* runs incurred (`money_fold.py::Filed.nested`), rounded once; ``None`` on
        a search part nothing priced: an understated divisor reads as false cheapness."""
        search = [self.by_kind[k] for k in SEARCH_KINDS]
        if None in nested or any(b.incurred_floor for b in search):
            return None
        tallies = [*(b.tally("incurred_usd") for b in search), *(tally for tally in nested if tally is not None)]
        return reduce(UsdTally.absorb, tallies).usd


class KindSpend(StrictModel):
    """One spend kind as every surface reads it: metered, billed, rate-priced and incurred."""

    # `False` ⇒ metered beside the cap, never inside it.
    counted: bool
    # `False` ⇒ no provider was reached for this kind, so it has no prefix reading to show.
    sent: bool
    metered_usd: float
    billed_usd: float
    rate_priced_usd: float
    incurred_usd: float
    tokens: int
    reasoning_tokens: int | None = Field(description="The part of `tokens` spent reasoning; null if none was reported.")
    cache_write_tokens: int | None = Field(description="Input written to the prefix cache; null if none was reported.")
    prefix: PrefixReading
    billed_usd_text: str = Field(description="`billed_usd` in dollars, `≥` where a part nothing priced is left out.")
    incurred_usd_text: str = Field(description="`incurred_usd` in dollars, `≥` as `billed_usd_text` reads it.")

    @computed_field(description="SERVED: `metered_usd` in dollars.")  # type: ignore[prop-decorator]
    @property
    def metered_usd_text(self) -> str:
        return usd_text(self.metered_usd)

    @computed_field(description="SERVED: `rate_priced_usd` in dollars.")  # type: ignore[prop-decorator]
    @property
    def rate_priced_usd_text(self) -> str:
        return usd_text(self.rate_priced_usd)

    @classmethod
    def of(cls, bucket: SpendBucket, meter: CeilingMeter, *, counted: bool) -> KindSpend:
        return cls(
            counted=counted,
            sent=bucket.sent,
            metered_usd=bucket.metered_usd(meter),
            billed_usd=bucket.used_usd,
            rate_priced_usd=bucket.rate_priced_usd,
            incurred_usd=bucket.incurred_usd,
            tokens=bucket.input_tokens + bucket.output_tokens,
            reasoning_tokens=bucket.reasoning_tokens,
            cache_write_tokens=bucket.cache_write_tokens,
            prefix=bucket.prefix,
            billed_usd_text=bill_text(bucket.used_usd, floor=bucket.bill_floor),
            incurred_usd_text=bill_text(bucket.incurred_usd, floor=bucket.incurred_floor),
        )


class MeteredSpend(StrictModel):
    """What a run's spend caps have counted, in the units they meter, by kind, and its words."""

    meter: CeilingMeter
    metered_usd: float
    # The bill providers REPORTED, a replay free: the figure every surface leads with.
    billed_usd: float
    # Never spent, and counted by every cap.
    rate_priced_usd: float
    incurred_usd: float
    billed_tokens: int
    kinds: dict[TokenUsageKind, KindSpend]
    billed_beside_incurred: str = Field(description="THE spend sentence, as `SpendRollup` words it.")
    replay_line: str | None = Field(
        description="What share of the search a replay served free, as `billed_beside_incurred` says it; null where the "
        "search incurred nothing."
    )
    buckets_line: str = Field(description="Each kind in the meter's units: those inside the caps, then those beside.")

    @computed_field(description="SERVED: `metered_usd` in dollars.")  # type: ignore[prop-decorator]
    @property
    def metered_usd_text(self) -> str:
        return usd_text(self.metered_usd)

    billed_usd_text: str = Field(description="`billed_usd` in dollars, `≥` where a part nothing priced is left out.")
    incurred_usd_text: str = Field(description="`incurred_usd` in dollars, `≥` as `billed_usd_text` reads it.")

    @computed_field(description="SERVED: `rate_priced_usd` in dollars.")  # type: ignore[prop-decorator]
    @property
    def rate_priced_usd_text(self) -> str:
        return usd_text(self.rate_priced_usd)

    @classmethod
    def of(cls, spend: SpendRollup, meter: CeilingMeter) -> MeteredSpend:
        counted = METER_KINDS[meter]
        kinds = {kind: KindSpend.of(b, meter, counted=kind in counted) for kind, b in spend.by_kind.items()}
        share, metered_usd = spend.search_replay_share, spend.metered_usd(meter)
        return cls(
            meter=meter,
            metered_usd=metered_usd,
            billed_usd=spend.total_used_usd,
            rate_priced_usd=spend.total_rate_priced_usd,
            incurred_usd=spend.total_incurred_usd,
            billed_tokens=spend.total_tokens_used,
            kinds=kinds,
            billed_beside_incurred=spend.billed_beside_incurred,
            billed_usd_text=bill_text(spend.total_used_usd, floor=spend.bill_floor),
            incurred_usd_text=bill_text(spend.total_incurred_usd, floor=spend.incurred_floor),
            replay_line=None if share is None else replay_text(share),
            buckets_line=_buckets_line(meter, metered_usd, kinds),
        )


def _buckets_line(meter: CeilingMeter, total_usd: float, kinds: Mapping[TokenUsageKind, KindSpend]) -> str:
    def said(inside: bool) -> str:
        return " · ".join(
            f"{label.lower()} {kinds[key].metered_usd_text}"
            for key, label in SPEND_KIND_LABELS.items()
            if kinds[key].counted is inside
        )

    inside, beside = said(True), said(False)
    return f"{CEILING_METER_LABELS[meter]} {usd_text(total_usd)}: {inside}" + (f" — beside: {beside}" if beside else "")


class BilledSpend(FrozenModel):
    """Calls' bill by kind, as `SpendByRound` reads a round's: what providers reported, a replay
    free; our rate's price of the calls none billed beside it, never in it."""

    billed_usd: list[float] = Field(description="The bill per kind, in `SPEND_KIND_LABELS` order.")
    rate_priced_usd: float = Field(description="What our rate priced of its calls no provider billed; never spent.")
    reading: str = Field(description="The bill in one line, `≥` where it is a floor, then each kind it sent to.")

    @classmethod
    def of(cls, by_kind: Mapping[TokenUsageKind, SpendBucket]) -> BilledSpend:
        kinds = {kind: by_kind[kind] for kind in SPEND_KIND_LABELS}
        used = _usd_over(kinds.values(), ["used_usd"])
        rate_priced = _usd_over(kinds.values(), ["rate_priced_usd"])
        rated = rate_priced_text(rate_priced)
        said = [
            bill_text(used, floor=any(b.bill_floor for b in kinds.values())),
            *(
                f"{SPEND_KIND_LABELS[kind].lower()} {bill_text(b.used_usd, floor=b.bill_floor)}"
                for kind, b in kinds.items()
                if b.sent
            ),
            *([] if rated is None else [rated]),
        ]
        billed = [b.used_usd for b in kinds.values()]
        return cls(billed_usd=billed, rate_priced_usd=rate_priced, reading=" · ".join(said))

    @classmethod
    def empty(cls) -> BilledSpend:
        """The bill of calls never sent."""
        return cls.of(_bucket_per_kind())


class StopSpend(FrozenModel):
    """A stop's spend: the caps bound the CAMPAIGN, so they pair with its count; the cycle's beside."""

    meter: CeilingMeter
    # The stopping cycle's book, and its campaign's: every cycle's (`spend_book.py::spend_counts`).
    cycle: SpendCount
    campaign: SpendCount
    cap: Budget
    # This cycle's part of the caps, what its run's book bound at the stop.
    share: Budget
    # What a resume holds before its first cell (`bench/cycle.py::Cycle.resume_holds`); null where that is not known.
    resume_holds: MeterAmount | None = None

    def counted_words(self) -> str:
        """A spent share's stop, in the count it files, by part, on every axis the share bounds."""
        said = count_text(self.cycle, CEILING_METER_LABELS[self.meter], on=self.share)
        return f"the cycle's {budget_text(self.share)} share counted {said}"

    def raise_words(self) -> str:
        """The cap a resume runs another cell under, on each axis used up once it holds what it holds before one: the
        share admits a send of any bound while any of it is left. Not known where a count is, or where no cap is
        used up, so another bound stopped it."""
        cap, holds = self.cap, self.resume_holds or MeterAmount()
        taken = self.campaign.billed.plus(self.campaign.unreported).plus(holds)
        if (left := cap.less(taken)) is None or not left.run_out:
            return "the cap a resume needs to run another cell is not known"
        named = Budget(
            usd=usd_above(taken.usd_amount) if "usd" in left.run_out else None,
            tokens=taken.token_amount + 1 if "tokens" in left.run_out else None,
        )
        again = (
            ""
            if holds == NOTHING_METERED
            else f", {budget_text(Budget(**dict(holds)), on=named)} of it set aside for the bench again,"
        )
        return f"a cap of {budget_text(named)} or more{again} lets a resume run another cell"

    def meter_lines(self) -> list[str]:
        """The metered line, the cycle's count, then a line per cap the CAMPAIGN's count (every
        cycle's book) is set against."""
        meter, cap = self.meter, self.cap
        counted = self.campaign.counted
        lines = [metered_line(meter, count=self.cycle, cap=cap, share=self.share)]
        if cap.usd is not None:
            said = meter_text(meter, self.campaign)
            lines.append(f"campaign cap {counted_usd_text(counted.usd)} of {usd_text(cap.usd)} ({said})")
        if cap.tokens is not None:
            said = CEILING_METER_LABELS[meter]
            lines.append(f"campaign cap {counted_tokens_text(counted.tokens)} of {cap.tokens:,} tokens {said}")
        return lines


class FiledMeter(NamedTuple):
    """What a ceiling's meter counts of the bills and replays filed on a ledger."""

    billed: Amount = NOTHING
    # The replays whose price is unread and the calls a bill closed unpriced, each at its bound; whether one has none.
    bounded_usd: float = 0.0
    unbounded: bool = False

    @property
    def unreported_usd(self) -> float | None:
        return None if self.unbounded else self.bounded_usd

    @property
    def admitted(self) -> Amount:
        """What an admission reads: what nothing bounds adds nothing, and the run it admits refuses its send."""
        return self.billed.plus(Amount(self.bounded_usd, 0))

    def beside(self, set_aside: MeterAmount = NOTHING_METERED, out: MeterAmount = NOTHING_METERED) -> SpendCount:
        unreported = MeterAmount(usd=self.unreported_usd, tokens=0)
        return SpendCount(billed=MeterAmount.of(self.billed), unreported=unreported, set_aside=set_aside, out=out)

    def plus(self, other: FiledMeter) -> FiledMeter:
        return FiledMeter(
            self.billed.plus(other.billed),
            usd_sum(self.bounded_usd, other.bounded_usd),
            self.unbounded or other.unbounded,
        )


def metered(
    kind: TokenUsageKind, price: CallPrice, tokens: int, meter: CeilingMeter, *, billed: bool, bound: Budget | None
) -> FiledMeter:
    """ONE call's part (*billed*) or replay, filed as *kind*, as a ceiling of *meter* counts it: one it prices whose
    price is unread at its *bound*, and a replay's tokens none, which no wallet paid."""
    if kind not in METER_KINDS[meter]:
        return FiledMeter()
    counted = tokens if billed else 0
    if (usd := meter_usd(meter, sent=price.usd if billed else 0.0, incurred=price.usd)) is not None:
        return FiledMeter(Amount(usd, counted))
    held = None if bound is None else bound.usd
    return FiledMeter(Amount(0.0, counted), held or 0.0, held is None)
