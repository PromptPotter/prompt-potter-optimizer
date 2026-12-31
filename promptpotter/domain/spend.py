import math
import operator
import re
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from functools import reduce
from typing import Annotated, Literal, NamedTuple, get_args, overload

from pydantic import (
    BaseModel,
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

from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.layer_fold import UNBOUNDED, Unbounded
from promptpotter.domain.strict_model import FrozenModel, NonNegativeWireFloat, PositiveWireFloat, WireInt
from promptpotter.domain.units import level_text
from promptpotter.domain.wire_record import FLAT, WireRecord
from promptpotter.shared.identity import TERMINAL_IDENTITY_ID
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
    def sum(cls, parts: Iterable[TokenAccount | None]) -> TokenAccount | None:
        """``None`` where there is no part or one is unknown: a sum with an unknown part is unknown."""
        each = list(parts)
        counts = [count for count in each if count is not None]
        return reduce(operator.add, counts) if counts and len(counts) == len(each) else None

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
    # What the provider REPORTED it billed; absent where it reported nothing, never our rate's price. On an L4 seat's
    # step, what its node's calls incurred, replays and our rate's prices included; absent where one held no price.
    cost_usd: float | None = None
    # The most what no one read of it may have cost; absent where nothing bounds that.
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
    # The counts above sum the requests that reported; these left and reported no usage (a 5xx).
    unreported_attempts: int = 0

    @property
    def closed_unread(self) -> bool:
        """An attempt of this step left and reported no usage, or said a cost no bill can be: its bill is short."""
        return self.unreported_attempts > 0 or self.said is not None

    @property
    def used(self) -> TokenAccount | None:
        """What was reported of it; ``None`` where an attempt left unreported and no other counted a token."""
        return None if self.unreported_attempts and not self.tokens.total else self.tokens

    @property
    def usd(self) -> float | None:
        """What *used* cost: its bill, else our rate's price, as `CallPrice.usd` reads one."""
        priced = self.rate_priced_usd if self.cost_usd is None else self.cost_usd
        return None if self.used is None else priced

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

# The key a send drew: `HOST`, the box's under the account's coupon, else the account's own as `CampaignConfig.keys`
# names it.
KeySource = str
HOST: KeySource = "host"


def draws_coupon(paid_by: KeySource | None) -> bool:
    """THE test of whether a send counts against the host's coupon; ``None`` is a replay no key paid."""
    return paid_by == HOST


def key_said(key: KeySource, tenant_id: str) -> str:
    """*key* as a surface names it to *tenant_id*: a payer's (`KeySource`), or as `CampaignConfig.keys` names it. Where
    nobody signed in, the box's key is its one person's."""
    host = "your key" if tenant_id == TERMINAL_IDENTITY_ID else "host key"
    return host if key.rpartition("/")[2] == HOST else f"own key {key}"


def keys_unnamed[M: BaseModel](row: M) -> M:
    """A served *row* as a follower of the account reads it: `key_said`'s own keys by no name."""
    texts = {at: text for at in ("label", "sub", "detail") if (text := getattr(row, at, None))}
    own = re.compile(r"\bown key [a-z]+(/[A-Za-z0-9._-]+)?")
    return row.model_copy(update={at: own.sub("an own key", text) for at, text in texts.items()})


def key_provider(key: str) -> str:
    """The provider of the key *key* names: `provider`, `provider/name`, or the box's own, `provider/host`."""
    return key.partition("/")[0]


def seat_keys(laid: Mapping[str, str]) -> dict[str, str]:
    """What an L4 cell's inner campaign pays on where it names none: its outer's providers, under the key the outer
    lays on the cells (`backend`), a node's on that optimizer node."""
    on_cells = {key_provider(key): key for place, key in laid.items() if place == "backend"}
    nodes = {place.replace("backend/", "optimizer/", 1): key for place, key in laid.items() if "backend/" in place}
    return {place: key for place, key in laid.items() if place == key_provider(key)} | on_cells | nodes


def seat_place_outside(place: str) -> str:
    """The place in an L4 outer's `CampaignConfig.keys` that pays its inner campaign's send at *place*, as `seat_keys`
    maps it back."""
    part, _, node = place.partition("/")
    return f"backend/{node}" if part == "optimizer" else "backend"


def key_named(laid: Mapping[str, str], place: str, provider: str) -> str | None:
    """THE key *laid* (`CampaignConfig.keys`) names for a call at *place* (`CallLabel.place`): its node's, its part's,
    then its provider's, each paying only its own provider's sends."""
    at = (laid.get(where, "") for where in (place, place.partition("/")[0], provider))
    return next((key for key in at if key_provider(key) == provider), None)


# Each counts every kind of call; `incurred` is a controlled arm's, which no sibling's cache moves.
CeilingMeter = Literal["bill", "incurred"]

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
        default=None, description="The campaign's USD, in its ceiling meter: one book its runs draw on."
    )
    tokens: Annotated[WireInt | None, LIFTED] = Field(
        default=None,
        ge=0,
        description="The campaign's billed tokens, drawn on like `usd`; the axis that still binds "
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

    @property
    def capping(self) -> Budget:
        """The axes it caps, a lift none."""
        return self.only(axis for axis in self.named if getattr(self, axis) is not None)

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


NOTHING = Amount(0.0, 0)
NOTHING_METERED = MeterAmount.of(NOTHING)


class SpendCount(FrozenModel):
    """A spend book's count by part, each an amount: the ceiling's stop reads `counted`, a send's room `out` too."""

    billed: MeterAmount = Field(description="Sent and billed, or priced off the rate table.")
    unreported: MeterAmount = Field(
        description="Parts at no known price or token count, and the calls out past their run's end, each at its hold's "
        "or replay's bound; null where nothing bounds one."
    )
    set_aside: MeterAmount = Field(description="Held back for the bench's passes.")
    out: MeterAmount = Field(description="What the calls and cells still out hold.")

    @classmethod
    def of(
        cls, spent: Bills, set_aside: MeterAmount = NOTHING_METERED, out: MeterAmount = NOTHING_METERED
    ) -> SpendCount:
        billed = MeterAmount(usd=spent.usd, tokens=spent.tokens)
        return cls(billed=billed, unreported=spent.unreported, set_aside=set_aside, out=out)

    @property
    def counted(self) -> MeterAmount:
        return self.billed.plus(self.unreported).plus(self.set_aside)

    def plus(self, other: SpendCount) -> SpendCount:
        return SpendCount(**{part: mine.plus(getattr(other, part)) for part, mine in self})

    def over(self, own: SpendCount, axes: Collection[str]) -> SpendCount:
        """Each part as this counts it, but on *axes* as *own* does."""
        parts = {part: dict(mine) | {a: getattr(getattr(own, part), a) for a in axes} for part, mine in self}
        return SpendCount.model_validate(parts)


#: The book a cap reads its used figure off: the campaign's ceiling its runs draw on, this
#: cycle's closed rounds, or this launch's clock, afresh at every launch.
CapBook = Literal["campaign", "cycle", "launch"]

CAP_BOOK_WORDS: Worded[CapBook, str] = Worded(
    {"campaign": "campaign book", "cycle": "this cycle", "launch": "this launch"}
)

#: Why a cap is armed below what was asked: the account's allowance (`money_admit.py::moved_cap`).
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
    """Integrality and floor are the axis's `Budget` field's, read off its schema."""
    number = Budget.model_json_schema()["properties"][axis]["anyOf"][0]
    whole, floor, above = number["type"] == "integer", number.get("minimum"), number.get("exclusiveMinimum")
    return CapAxisInfo(title, short, book, used, unit, scale, takes, whole, floor, above)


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


# The campaign's: one book its runs draw on. The rest bind one cycle (`rounds`) or launch.
MoneyAxis = Literal["usd", "tokens"]
MONEY_AXES = frozenset(get_args(MoneyAxis))
CYCLE_AXES = frozenset({"rounds", "wall_clock_s"})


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
    """A launch past admission: the account bounds a run through its job's reservation, never through a ceiling it
    writes."""

    admitted: Budget
    # The registry job holding its reservation.
    job_id: str
    # The campaign's ceiling as composed at its admission, which one filed on the book since lies over.
    ceiling: Budget


class Bills(NamedTuple):
    """THE sum of bills and metered replays, exact, so it reads the same however its parts were grouped. A part no price
    read adds no dollar: it is counted, and *held* is the most its hold or its bound lets it have cost, *held_tokens*
    the most it may have sent where it reported none."""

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
    held_tokens: int = 0
    # The unread parts nothing bounds, told apart in memory alone: no file says which of its parts were.
    unbounded: int = 0
    unbounded_tokens: int = 0
    # How a ledger's lines say their tokens split; ``None`` off the account's book, which files totals.
    split: TokenAccount | None = TokenAccount()

    def __bool__(self) -> bool:
        return any(self[:-3])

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
    def unreported(self) -> MeterAmount:
        """What its unread parts may have cost; ``None`` on an axis nothing bounds one of them on."""
        return MeterAmount(
            usd=None if self.unbounded else float(self.held), tokens=None if self.unbounded_tokens else self.held_tokens
        )

    @property
    def floor(self) -> bool:
        """A dollar figure of it leaves out a part no price read."""
        return self.unread_parts > 0

    @property
    def at_bound(self) -> Amount:
        """An unread part counted at its bound, one nothing bounds at none: what it may have cost is not anyone's to
        give again, and the run it admits refuses its send."""
        return Amount(float(self.reported + self.rate_priced + self.held), self.tokens + self.held_tokens)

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
            kind: Spend({KindKey(kind, replayed): NO_BILLS for replayed in (False, True)}) for kind in SPEND_KIND_LABELS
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
        return self.where(lambda key: key.payer == payer).incurred

    def metered(self, meter: CeilingMeter) -> Bills:
        """THE meter rule: a ceiling counts what was sent, or under a replay-pricing meter all incurred."""
        return self.incurred if METER_PRICES_REPLAYS[meter] else self.sent

    @property
    def searched(self) -> Bills:
        """What finding a result incurred, which a comparison holds its roots equal on."""
        return self.where(lambda key: key.kind in SEARCH_KINDS).incurred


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

METER_PRICES_REPLAYS: dict[CeilingMeter, bool] = {"bill": False, "incurred": True}
