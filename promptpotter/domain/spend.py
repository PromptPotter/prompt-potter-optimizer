import math
import operator
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from functools import reduce
from typing import Annotated, Literal, NamedTuple, get_args, overload

from pydantic import (
    BeforeValidator,
    Field,
    GetJsonSchemaHandler,
    SerializerFunctionWrapHandler,
    computed_field,
    model_serializer,
    model_validator,
)
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.paired_reading import ArmKey, level_text
from promptpotter.domain.strict_model import FrozenModel, NonNegativeWireFloat, PositiveWireFloat, WireInt
from promptpotter.domain.wire_record import ALWAYS, FLAT, WireRecord
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded


def reported_sum(a: int | None, b: int | None) -> int | None:
    """THE sum of a part a provider may not report: one not reported adds nothing, and none reported is unknown."""
    return b if a is None else a if b is None else a + b


class TokenAccount(FrozenModel):
    """What ONE metered thing consumed: a provider round-trip, a measured row or a searchpoint.

    ``reasoning`` is a subset of ``output`` and both cache counts of ``input``, never further
    totals. A null part means no breakdown was reported; ``0`` means one was, and it was zero. A sum
    adds the parts reported and stays null only where neither side reported one.
    """

    input: int = 0
    output: int = 0
    reasoning: int | None = None
    cache_read: int | None = None
    cache_write: int | None = None

    @computed_field(description="SERVED: `input` in tokens.")  # type: ignore[prop-decorator]
    @property
    def input_text(self) -> str:
        return level_text(self.input, "tokens")

    @computed_field(description="SERVED: `output` in tokens.")  # type: ignore[prop-decorator]
    @property
    def output_text(self) -> str:
        return level_text(self.output, "tokens")

    @property
    def total(self) -> int:
        return self.input + self.output

    def __add__(self, other: TokenAccount) -> TokenAccount:
        return TokenAccount(
            input=self.input + other.input,
            output=self.output + other.output,
            reasoning=reported_sum(self.reasoning, other.reasoning),
            cache_read=reported_sum(self.cache_read, other.cache_read),
            cache_write=reported_sum(self.cache_write, other.cache_write),
        )

    @classmethod
    def from_step_tokens(cls, step_tokens: Mapping[str, StepUsage]) -> TokenAccount | None:
        """``None`` where the row carries no entries, or where a step reported no count (`StepUsage.counted`), mixed
        with counted steps or not: "reported nothing" is not "reported zero", and a sum with an unknown part is
        unknown, never the partial sum."""
        if not step_tokens or any(usage.counted is None for usage in step_tokens.values()):
            return None
        return reduce(operator.add, (usage.tokens for usage in step_tokens.values()))

    @classmethod
    def from_rows(cls, rows: Iterable[Mapping[str, StepUsage]]) -> TokenAccount | None:
        """Each row's step tokens summed; ``None`` where no row reported any."""
        accounts = [a for r in rows if (a := cls.from_step_tokens(r)) is not None]
        return reduce(operator.add, accounts) if accounts else None

    def cache_share(self, *, replayed: bool) -> float | None:
        """``None`` where unanswerable, a replay included (its counts are the banked row's); ``0.0`` is a MEASUREMENT."""
        if replayed or self.cache_read is None or self.input <= 0:
            return None
        return self.cache_read / self.input

    def prefix(self, *, replayed: bool) -> PrefixReading:
        return prefix_reading(self.cache_share(replayed=replayed), replayed=replayed)


@dataclass(frozen=True, slots=True)
class StepUsage:
    # THEIR cache parts; the `cached` flag beside a cell says WE replayed it.
    tokens: TokenAccount = field(default_factory=TokenAccount, metadata=FLAT)
    estimated: bool = field(default=False, metadata=ALWAYS)
    # What the provider REPORTED it billed; absent where it reported nothing, never our rate's price. On an L4 seat's
    # step, what its node's calls incurred, replays and our rate's prices included; absent where one held no price.
    cost_usd: float | None = None
    # Where an L4 seat's step has no `cost_usd`: the most its node's calls may have cost, as its run's book counted
    # them, each unread one at its hold's bound; absent where the book bounds one of them by nothing.
    at_most_usd: float | None = None
    rate_priced_usd: float | None = None
    # The cost its reply said that reads as none, as `CallPrice.said` keeps one: its bill is unread, its count is not.
    said: str | None = None
    model: str | None = None
    provider: str | None = None
    # The upstream host that answered, where `provider` names a gateway.
    served_by: str | None = None
    finish_reason: str | None = None
    # Why each attempt the node re-asked past stopped, in order (`finish_reason` is its last attempt's); empty
    # where its backend reports none, which is unknown, never "asked once".
    reasked_stops: tuple[str, ...] = ()
    # The counts above sum every request the node sent; these left and reported no usage (a 5xx).
    unreported_attempts: int = 0

    @property
    def closed_unread(self) -> bool:
        """An attempt of this step left and reported no usage, or said a cost no bill can be: its bill is short."""
        return self.unreported_attempts > 0 or self.said is not None

    @property
    def counted(self) -> TokenAccount | None:
        """``None`` where every attempt left unreported: its zero counts are no count, never a measured zero."""
        return None if self.unreported_attempts and self.said is None and not self.tokens.total else self.tokens

    @property
    def usd(self) -> float | None:
        """Its bill, else our rate's price, as `CallPrice.usd` reads one; ``None`` where unread or uncounted."""
        priced = self.rate_priced_usd if self.cost_usd is None else self.cost_usd
        return None if self.counted is None else priced

    @classmethod
    def from_wire(cls, entry: Mapping[str, object]) -> StepUsage:
        return _STEP_USAGE.read(entry)

    def wire(self) -> dict[str, object]:
        return _STEP_USAGE.write(self)


_STEP_USAGE = WireRecord.of(
    StepUsage,
    "StepTokenUsage",
    "Per-LLM-node ``step_tokens`` entry — the WIRE spelling of :class:`TokenAccount`, which\n"
    "deserializes one. A ``NotRequired`` key is absent where the provider surfaced nothing.",
)


PrefixState = Literal["discounted", "cold", "unreported", "replayed"]

PREFIX_STATE_TITLES: Worded[PrefixState, str] = Worded(
    {
        "discounted": "The provider served this share of the input off its own prompt-prefix cache, "
        "billed at a discount. Unrelated to 📖, which means no provider was reached at all.",
        "cold": "The provider reported its cache accounting and served none of this input from it — "
        "the prefix was cold. A measurement, not a missing one.",
        "unreported": "This provider reported no cache accounting, so whether it collected the prefix "
        "is unknown. Not the same as no hit.",
        "replayed": "Replayed from our own archive — no provider was reached, so the cell cost "
        "nothing and there is no discount to report.",
    }
)
if set(PREFIX_STATE_TITLES) != set(get_args(PrefixState)):
    raise RuntimeError("PREFIX_STATE_TITLES is out of step with PrefixState (domain/spend.py)")


class PrefixReading(FrozenModel):
    """A provider's prefix-cache discount as every surface reads it, served whole."""

    state: PrefixState
    share: float | None = Field(description="Null on `unreported` and `replayed`.")
    badge: str = Field(description="`c39%` / `c0%` / `c?`, and empty on a replay, whose line already carries 📖.")

    @computed_field(description="SERVED: `share` as a rate; null beside it.")  # type: ignore[prop-decorator]
    @property
    def share_text(self) -> str | None:
        return None if self.share is None else level_text(self.share, "rate")


def prefix_reading(share: float | None, *, replayed: bool) -> PrefixReading:
    """*replayed* is passed beside *share*: ``cache_share`` folds a replay into ``None``, the unreported value."""
    if replayed:
        return PrefixReading(state="replayed", share=None, badge="")
    if share is None:
        return PrefixReading(state="unreported", share=None, badge="c?")
    return PrefixReading(state="discounted" if share > 0 else "cold", share=share, badge=f"c{share:.0%}")


# A bucket each, never an exemption: folded into a neighbour, a kind's cost reads as that one's.
type TokenUsageKind = Literal["optimizer", "backend", "judge", "diagnostic", "bench"]

#: In DISPLAY ORDER.
SPEND_KIND_LABELS: Worded[TokenUsageKind, str] = Worded(
    {"backend": "Connector", "optimizer": "Optimizer", "judge": "Judge", "diagnostic": "Diagnostic", "bench": "Bench"}
)
if set(SPEND_KIND_LABELS) != set(get_args(TokenUsageKind.__value__)):
    raise RuntimeError("SPEND_KIND_LABELS is out of step with TokenUsageKind (domain/spend.py)")

# Whose wallet a send drew: the box's key under the account's coupon, or the account's own key.
KeySource = Literal["host", "user"]
KEY_SOURCE_LABELS: Worded[KeySource, str] = Worded({"host": "host key", "user": "own key"})


def draws_coupon(paid_by: KeySource | None) -> bool:
    """THE test of whether a send counts against the host's coupon; ``None`` is a replay no key paid."""
    return paid_by == "host"


# `search_incurred` is a controlled arm's budget: no sibling's cache or bench pass moves it.
CeilingMeter = Literal["bill", "search_incurred"]

# Prefixes a nested run's node on its outer ledger, so the outer spend keeps those nodes apart.
NESTED_NODE_PREFIX = "inner:"


@dataclass(frozen=True, slots=True)
class LiftWord:
    """A budget axis's lift: ``None`` in memory, :data:`UNBOUNDED` on the wire (``Budget``'s
    validator and serializer translate), so its schema and TS type spell a lift by it, never null."""

    def __get_pydantic_json_schema__(self, core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        schema = handler(core)
        named = [arm for arm in schema["anyOf"] if arm != {"type": "null"}]
        return {**schema, "anyOf": [*named, {"const": UNBOUNDED, "type": "string"}]}


LIFTED = LiftWord()
# On a knob whose ``None`` is no bound: read whole, a layer's lift is that ``None``; its partial keeps the word.
LIFTABLE = BeforeValidator(lambda value: None if value == UNBOUNDED else value)


class Budget(FrozenModel):
    """What bounds a run per axis: a named axis binds, ``unbounded`` lifts (read back as ``None``,
    no bound), and an omitted or null one inherits, as a null clears on every layer.
    ``usd`` is the ONE axis a comparison holds equal across its roots: cells, tokens, rounds and
    seconds are what each root's money bought, and differ by root."""

    usd: Annotated[NonNegativeWireFloat | None, LIFTED] = Field(
        default=None, description="The campaign's USD, in its ceiling meter: one book its live cycles share."
    )
    tokens: Annotated[WireInt | None, LIFTED] = Field(
        default=None,
        ge=0,
        description="The campaign's billed tokens, shared like `usd`; the axis that still binds "
        "where a model has no rate on file.",
    )
    rounds: Annotated[WireInt | None, LIFTED] = Field(
        default=None,
        ge=0,
        description="Closed rounds after the origin, per cycle, read at each round boundary; "
        "0 measures the origin only.",
    )
    wall_clock_s: Annotated[PositiveWireFloat | None, LIFTED] = Field(
        default=None,
        description="Seconds ONE launch runs, its clock afresh at every launch; a remote cell "
        "still open at the edge is cut and the run stops `wall_clock`.",
    )

    def __init__(self, **axes: float | Unbounded | None) -> None:
        super().__init__(**axes)

    @model_validator(mode="before")
    @classmethod
    def _lifted(cls, data: object) -> object:
        if not isinstance(data, Mapping):
            return data
        return {a: None if v == UNBOUNDED else v for a, v in data.items() if v is not None}

    @model_serializer(mode="wrap")
    def _named_only(self, handler: SerializerFunctionWrapHandler) -> dict[str, object]:
        """Named axes only, a lift spelled ``unbounded``: an unnamed one inherits on read back."""
        data: dict[str, object] = handler(self)
        return {
            axis: UNBOUNDED if value is None else value for axis, value in data.items() if axis in self.model_fields_set
        }

    @classmethod
    def __get_pydantic_json_schema__(cls, core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        """The wire omits what the input omits, so both directions are the fields' one schema."""
        return handler({key: value for key, value in core.items() if key != "serialization"})

    @property
    def named(self) -> frozenset[str]:
        return frozenset(self.model_fields_set)

    def _axes(self) -> frozenset[tuple[str, object]]:
        return frozenset((axis, getattr(self, axis)) for axis in self.model_fields_set)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Budget):
            return NotImplemented
        return self._axes() == other._axes()

    def __hash__(self) -> int:
        return hash(self._axes())

    def over(self, *layers: Budget) -> Budget:
        return Budget.model_validate(reduce(operator.or_, (b.model_dump() for b in (self, *layers))))

    def only(self, axes: Iterable[str]) -> Budget:
        kept = frozenset(axes)
        return Budget.model_validate({a: v for a, v in self.model_dump().items() if a in kept})

    # The two reads of a Budget carrying an amount (a reserve, a face), which names both money axes.
    @property
    def usd_amount(self) -> float:
        if self.usd is None:
            raise ValueError(f"{self!r} carries no USD amount")
        return self.usd

    @property
    def token_amount(self) -> int:
        if self.tokens is None:
            raise ValueError(f"{self!r} carries no token amount")
        return self.tokens

    @property
    def as_amount(self) -> Amount:
        return Amount(math.inf if self.usd is None else self.usd, math.inf if self.tokens is None else self.tokens)

    def times(self, n: int) -> Budget:
        usd = None if self.usd is None else n * self.usd
        return Budget(usd=usd, tokens=None if self.tokens is None else n * self.tokens)

    def less(self, *taken: MeterAmount) -> Amount | None:
        """What is LEFT once *taken* is out; ``None`` where a count on an axis this bounds is unknown."""
        out = reduce(MeterAmount.plus, taken)
        usd = math.inf if self.usd is None else usd_sum(self.usd, None if out.usd is None else -out.usd)
        tokens = math.inf if self.tokens is None else None if out.tokens is None else self.tokens - out.tokens
        return None if usd is None or tokens is None else Amount(usd, tokens)

    @classmethod
    def amount(cls, usd: float | None, tokens: int | None) -> Budget:
        """An axis never learnt stays unnamed, so a read of it raises rather than reading 0."""
        return cls(usd=usd, tokens=tokens)


@overload
def usd_sum(*parts: float) -> float: ...
@overload
def usd_sum(*parts: float | None) -> float | None: ...
def usd_sum(*parts: float | None) -> float | None:
    """THE sum of USD parts, never rounded: a part is filed as billed, and a figure rounds only where
    a person reads it (`money_text.py::usd_text`). An unknown part makes the sum unknown, never a smaller figure."""
    known = [part for part in parts if part is not None]
    return math.fsum(known) if len(known) == len(parts) else None


def tokens_sum(*parts: int | None) -> int | None:
    """THE sum of token parts, a bound's or a meter's: an unknown part makes the sum unknown, never a smaller figure."""
    return None if None in parts else sum(p for p in parts if p is not None)


# A float sum of billed parts leaves a residue under 1e-13, and the finest billed part is about 5e-7.
USD_RESOLUTION = 1e-9


def usd_room(left: float) -> float:
    """The room a compare reads: within `USD_RESOLUTION` of zero is zero, so float noise never decides."""
    return 0.0 if abs(left) <= USD_RESOLUTION else left


class Amount(NamedTuple):
    """Known money on both axes, infinite on one it leaves unbounded; a count that may be unknown is a `MeterAmount`. As
    what a bound still admits it falls below nothing once overdrawn: a provider bills after the send is admitted."""

    usd: float = math.inf
    tokens: float = math.inf

    def plus(self, other: Amount) -> Amount:
        return Amount(usd_sum(self.usd, other.usd), self.tokens + other.tokens)

    def less(self, other: Amount) -> Amount:
        return Amount(usd_sum(self.usd, -other.usd), self.tokens - other.tokens)

    def floored(self, below: Amount) -> Amount:
        """What a hold with this left keeps: never under what those *below* it hold, and that alone where unbounded."""
        return Amount(*(b if left == math.inf else max(left, b) for left, b in zip(self, below, strict=True)))

    @property
    def run_out(self) -> tuple[MoneyAxis, ...]:
        """THE reading of an exhausted bound: each axis with nothing left, the dollars first."""
        return (*(("usd",) if usd_room(self.usd) <= 0 else ()), *(("tokens",) if self.tokens <= 0 else ()))

    @property
    def budget(self) -> Budget:
        """What is left as a bound: an overdraft bounds at nothing."""
        return Budget(**{axis: UNBOUNDED if v == math.inf else max(0, v) for axis, v in self._asdict().items()})

    def bound_over(self, spent: Amount) -> Budget:
        """The bound that leaves this past *spent*."""
        return self.budget.as_amount.plus(spent).budget


class MeterAmount(FrozenModel):
    """What a meter counted on both money axes, filed as counted; ``None`` where the count is unknown, through every
    sum: never the lift a `Budget`'s ``None`` is."""

    usd: float | None = None
    tokens: int | None = None

    # For a reader that holds the count known: an unknown one raises.
    @property
    def usd_amount(self) -> float:
        return Budget(usd=self.usd).usd_amount

    @property
    def token_amount(self) -> int:
        return Budget(tokens=self.tokens).token_amount

    def plus(self, *others: MeterAmount) -> MeterAmount:
        parts = (self, *others)
        return MeterAmount(usd=usd_sum(*(p.usd for p in parts)), tokens=tokens_sum(*(p.tokens for p in parts)))

    @classmethod
    def of(cls, amount: Amount) -> MeterAmount:
        return cls(usd=amount.usd, tokens=int(amount.tokens))


def replay_bound(send: Budget | None, unread_sends: int | None) -> Budget | None:
    """THE bound an unread replay meters at: each of its answer's unread sends and the one that answered at *send*,
    one send's bound; ``None`` where either is unknown, which nothing multiplies."""
    return None if send is None or unread_sends is None else send.times(unread_sends + 1)


NOTHING = Amount(0.0, 0)
NOTHING_METERED = MeterAmount.of(NOTHING)


class SpendCount(FrozenModel):
    """A spend book's count by part, each an amount: the ceiling's stop reads `counted`, a send's room `out` too."""

    billed: MeterAmount = Field(description="Sent and billed, or priced off the rate table.")
    unreported: MeterAmount = Field(
        description="Parts at no known price, each at its hold's or replay's bound; null where nothing bounds one."
    )
    set_aside: MeterAmount = Field(description="Held back for the bench's passes.")
    out: MeterAmount = Field(description="What the calls and cells still out hold.")

    @classmethod
    def of(
        cls, spent: Bills, set_aside: MeterAmount = NOTHING_METERED, out: MeterAmount = NOTHING_METERED
    ) -> SpendCount:
        billed = MeterAmount(usd=spent.usd, tokens=spent.tokens)
        return cls(billed=billed, unreported=MeterAmount(usd=spent.held_usd, tokens=0), set_aside=set_aside, out=out)

    @property
    def counted(self) -> MeterAmount:
        return self.billed.plus(self.unreported).plus(self.set_aside)

    def plus(self, other: SpendCount) -> SpendCount:
        return SpendCount(**{part: mine.plus(getattr(other, part)) for part, mine in self})


#: The book a cap reads its used figure off: the campaign's ceiling its live cycles share, this
#: cycle's closed rounds, or this launch's clock, afresh at every launch.
CapBook = Literal["campaign", "cycle", "launch"]

CAP_BOOK_WORDS: Worded[CapBook, str] = Worded(
    {"campaign": "campaign book", "cycle": "this cycle", "launch": "this launch"}
)

#: Why a cap is armed below what was asked: the account's allowance (`money_admit.py::clamped`).
CapClamp = Literal["allowance"]

CAP_CLAMP_WORDS: Worded[CapClamp, str] = Worded({"allowance": "allowance"})


class CapAxisInfo(NamedTuple):
    title: str
    # The axis's name on a row that the section already heads as caps.
    short: str
    book: CapBook
    # What its book's figure is called beside the cap: spent, done, elapsed.
    used: str
    # What an operator types the axis in; the wire carries `scale` times it.
    unit: str
    scale: float
    # Where a changed cap is first asked, and where a cap of 0 halts the run.
    takes: str
    integer: bool
    # Where 0 is legal, a cap of 0 admits nothing more.
    minimum: float | None
    exclusive_minimum: float | None


def _cap_axis(
    axis: str, title: str, short: str, book: CapBook, used: str, unit: str, scale: float, takes: str
) -> CapAxisInfo:
    """Integrality and floor are the axis's `Budget` field's, read off it."""
    field = Budget.model_fields[axis]
    floor = {key: float(getattr(m, key)) for m in field.metadata for key in ("ge", "gt") if hasattr(m, key)}
    number = get_args(get_args(field.annotation)[0])[0]
    return CapAxisInfo(title, short, book, used, unit, scale, takes, number is int, floor.get("ge"), floor.get("gt"))


type CapAxis = Literal["usd", "tokens", "rounds", "wall_clock_s"]

#: THE run cap axes, on every surface that sets or shows one.
CAP_AXIS_INFO: Worded[CapAxis, CapAxisInfo] = Worded(
    {
        "usd": _cap_axis("usd", "Spend cap", "Spend", "campaign", "spent", "USD", 1, "the next call"),
        "tokens": _cap_axis("tokens", "Token cap", "Tokens", "campaign", "spent", "tokens", 1, "the next call"),
        "rounds": _cap_axis("rounds", "Round cap", "Rounds", "cycle", "done", "rounds", 1, "the next round"),
        "wall_clock_s": _cap_axis(
            "wall_clock_s", "Wall-clock cap", "Clock", "launch", "elapsed", "minutes", 60, "the next row"
        ),
    }
)
assert list(CAP_AXIS_INFO) == list(Budget.model_fields) == list(get_args(CapAxis.__value__))


class CellPrice(FrozenModel):
    """What one cell of a bank cost on its models, as the archive measured it."""

    usd: float = Field(description="Mean USD over the archive's newest rows of this bank and models.")
    seconds: float | None = Field(description="Mean seconds per cell (`MeasuredCell.cost_s`); null if none was timed.")
    cells: int = Field(description="Archive rows the means are over.")


# The campaign's: one book its live cycles share. The rest bind one cycle (`rounds`) or launch.
MoneyAxis = Literal["usd", "tokens"]
MONEY_AXES = frozenset(get_args(MoneyAxis))
CYCLE_AXES = frozenset({"rounds", "wall_clock_s"})
# What the coupon reserves of a run per axis its ceiling caps, at most the coupon's room: a run past
# a reserve this sized is past its own ceiling (`SpendBook.reserve_is_own`), not the allowance.
RESERVE_PER_CEILING = 2


def cycle_axes_only(budget: Budget) -> Budget:
    if money := budget.named & MONEY_AXES:
        raise ValueError(
            f"{', '.join(sorted(money))} bound the whole campaign, never one cycle: set it in the "
            "campaign's limits, or a launch's `budget`"
        )
    return budget


def money_axes_only(budget: Budget) -> Budget:
    if cycle := budget.named & CYCLE_AXES:
        raise ValueError(f"{', '.join(sorted(cycle))} bound one cycle, never the campaign")
    return budget


class HeldBudget(FrozenModel):
    """A launch past admission; ``standing`` is the axes an operator named, as asked: the account
    bounds a run through its job's reservation, never through a ceiling it writes."""

    admitted: Budget
    standing: Budget
    # The registry job holding its reservation.
    job_id: str
    step_rounds: int | None
    # Its share of the campaign's ceiling as admitted: lands on its cycle once that cycle is known.
    share: Budget


class Bills(NamedTuple):
    """THE sum of bills and metered replays, exact, so it reads the same however its parts were grouped. A part no price
    read adds no dollar: it is counted, and *held* is the most its hold or its bound lets it have cost."""

    # What providers reported, a replay's at what its first answer was billed.
    reported: Fraction = Fraction()
    # Our rate's price of the calls no provider billed: counted by every cap, never spent.
    rate_priced: Fraction = Fraction()
    # What was sent; a replay's stand in its `split` alone, which no cap counts.
    tokens: int = 0
    unread_parts: int = 0
    # The coupon's grace reads these, never the parts (`money_admit.py::Coupon.drew_unpriced_tokens`).
    unread_tokens: int = 0
    held: Fraction = Fraction()
    # The unread parts nothing bounds, told apart in memory alone: no file says which of its parts were.
    unbounded: int = 0
    # How a ledger's lines say their tokens split; ``None`` off the account's book, which files totals.
    split: TokenAccount | None = TokenAccount()

    def __bool__(self) -> bool:
        return any(self[:-2])

    @property
    def usd(self) -> float:
        """Never a figure called spent: what our rate priced is in it."""
        return float(self.reported + self.rate_priced)

    @property
    def reported_usd(self) -> float:
        return float(self.reported)

    @property
    def rate_priced_usd(self) -> float:
        return float(self.rate_priced)

    @property
    def held_usd(self) -> float | None:
        """``None`` where nothing bounds an unread part."""
        return None if self.unbounded else float(self.held)

    @property
    def floor(self) -> bool:
        """A dollar figure of it leaves out a part no price read."""
        return self.unread_parts > 0

    @property
    def at_bound(self) -> Amount:
        """An unread part counted at its bound, one nothing bounds at none: what it may have cost is not anyone's to
        give again, and the run it admits refuses its send."""
        return Amount(float(self.reported + self.rate_priced + self.held), self.tokens)

    @property
    def account(self) -> TokenAccount:
        if self.split is None:
            raise ValueError("the account's book files no split of its tokens")
        return self.split

    def plus(self, other: Bills) -> Bills:
        split = None if self.split is None or other.split is None else self.split + other.split
        return Bills._make((*map(operator.add, self[:-1], other[:-1], strict=True), split))

    @classmethod
    def sum(cls, parts: Iterable[Bills]) -> Bills:
        each = iter(parts)
        return reduce(cls.plus, each, next(each, cls()))

    def less(self, other: Bills) -> Bills:
        """Each figure netted, float noise none (`usd_room`): *other* may be filed in floats."""
        netted = self.plus(Bills._make((*(-part for part in other[:-1]), None)))
        return Bills._make((*(part if usd_room(float(part)) else type(part)() for part in netted[:-1]), None))


NO_BILLS = Bills()


class BookKey(NamedTuple):
    """What the account's book says of one part of a spend."""

    # ``None`` on what a coupon paid before its book's first line and on a refund: their kinds went with their runs.
    kind: TokenUsageKind | None
    # Whose key paid; ``None`` on a replay, which none did.
    payer: KeySource | None
    replayed: bool = False
    # Of a run spawned off the ledger it is filed on, at its spawner's kind.
    nested: bool = False


class LineKey(NamedTuple):
    """What a ledger's line says of one, never whose key paid."""

    kind: TokenUsageKind
    replayed: bool
    nested: bool
    node: str
    # Both ``None`` outside every pass.
    role: MeasurementRole | None
    arm: ArmKey | None


class KindKey(NamedTuple):
    """What a table's row tells apart."""

    kind: TokenUsageKind
    replayed: bool


class Spend[K: BookKey | LineKey | KindKey](dict[K, Bills]):
    """A spend as its parts are grouped: each total, meter, payer's side and table row is a selection of it."""

    def add(self, key: K, bills: Bills) -> None:
        held = self.get(key)
        self[key] = bills if held is None else held.plus(bills)

    def adding(self, key: K, bills: Bills) -> Spend[K]:
        """For a fold whose views are out: a new one, the served one untouched."""
        grown = Spend(self)
        grown.add(key, bills)
        return grown

    @classmethod
    def sum(cls, spends: Iterable[Mapping[K, Bills]]) -> Spend[K]:
        total: Spend[K] = Spend()
        for spend in spends:
            for key, bills in spend.items():
                total.add(key, bills)
        return total

    def where(self, counts: Callable[[K], bool]) -> Spend[K]:
        return Spend({key: bills for key, bills in self.items() if counts(key)})

    def by[G](self, group: Callable[[K], G]) -> dict[G, Spend[K]]:
        out: dict[G, Spend[K]] = {}
        for key, bills in self.items():
            spend_slot(out, group(key), Spend)[key] = bills
        return out

    @property
    def by_kind(self: Spend[LineKey]) -> dict[TokenUsageKind, Spend[KindKey]]:
        """Every kind, one nothing was spent on too, each summed once however many keys it has, whatever their order."""
        kinds: dict[TokenUsageKind, Spend[KindKey]] = {
            kind: Spend({KindKey(kind, replayed): NO_BILLS for replayed in (False, True)})
            for kind in METER_KINDS["bill"]
        }
        for key, bills in self.items():
            kinds[key.kind].add(KindKey(key.kind, key.replayed), bills)
        return kinds

    @property
    def incurred(self) -> Bills:
        """Every part, a replay's at what it saved."""
        return Bills.sum(self.values())

    @property
    def sent(self) -> Bills:
        return self.where(lambda key: not key.replayed).incurred

    @property
    def own(self: Spend[LineKey]) -> Spend[LineKey]:
        """Without what the runs spawned off it spent."""
        return self.where(lambda key: not key.nested)

    def of(self: Spend[BookKey], payer: KeySource) -> Bills:
        """The host's key draws the coupon, the account's own never."""
        return self.where(lambda key: key.payer == payer).incurred

    def priced(self, meter: CeilingMeter) -> Bills:
        """THE meter rule: a ceiling counts what was sent, or under a replay-pricing meter all incurred."""
        return self.incurred if METER_PRICES_REPLAYS[meter] else self.sent

    def metered(self, meter: CeilingMeter) -> Bills:
        return self.where(lambda key: key.kind in METER_KINDS[meter]).priced(meter)


class Overshoot(FrozenModel):
    """The calls whose bills passed what their hold held, each drawn on every hold above it."""

    calls: int = Field(description="Calls billed past their hold.")
    usd: float = Field(description="What they billed past it, in USD.")

    def past(self, before: float, after: float) -> Overshoot:
        """A call's excess moved from *before* to *after*."""
        return Overshoot(calls=self.calls + (before == 0 < after), usd=usd_sum(self.usd, after, -before))


NO_OVERSHOOT = Overshoot(calls=0, usd=0.0)


def spend_slot[K, M](held: dict[K, M], key: K, make: Callable[[], M]) -> M:
    """``held[key]``, made on first use. Never ``setdefault(key, M())``: that builds a model per
    record on a ledger fold's hot path."""
    slot = held.get(key)
    if slot is None:
        slot = held[key] = make()
    return slot


# The spend that FINDS a result, which a lift is priced in; a bench pass and a diagnostic grade it.
SEARCH_KINDS: tuple[TokenUsageKind, ...] = ("optimizer", "backend", "judge")

METER_KINDS: dict[CeilingMeter, tuple[TokenUsageKind, ...]] = {
    "bill": get_args(TokenUsageKind.__value__),
    "search_incurred": SEARCH_KINDS,
}

METER_PRICES_REPLAYS: dict[CeilingMeter, bool] = {"bill": False, "search_incurred": True}
