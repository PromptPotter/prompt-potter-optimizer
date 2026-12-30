"""Money on the account's book: a hold (a run's or a call's, a campaign's ceiling, a job's claim of
a cycle at the purse it joined with, which names the cycle's holder) and the book's other lines; on a
ledger, one answered send and a cycle's standing budget."""

import uuid
from fractions import Fraction
from typing import Annotated, ClassVar, Literal, Self, get_args

from pydantic import (
    Field,
    GetJsonSchemaHandler,
    SerializerFunctionWrapHandler,
    SkipValidation,
    field_validator,
    model_serializer,
    model_validator,
)
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from promptpotter.domain.cycle_paths import ArmKey
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.spend import (
    NESTED_NODE_PREFIX,
    Bills,
    Budget,
    KeySource,
    TokenAccount,
    TokenUsageKind,
    cycle_axes_only,
    money_axes_only,
)
from promptpotter.domain.strict_model import FrozenModel, NonNegativeWireFloat
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.measurement_context import MeasurementRole

# How a call's money was read: the BILL its provider reported, OUR price of a call no bill reports
# (it counts against ceilings, never spent), or neither, which its hold keeps at its bound.
PriceRead = Literal["reported", "rate_priced", "unread"]


class CallPrice(FrozenModel):
    """What one call cost, the one carrier of a call's price: on a send's charge, or a replay's own."""

    kind: TokenUsageKind
    # ``None`` where neither the send nor its reply named one, as on a backend cell.
    model: str | None
    # Who BILLED: a rate belongs to the (provider, model) pair; ``None`` ⇒ no rate prices the call.
    provider: str | None
    read: PriceRead
    # In USD, as *read* says, what a ceiling counts; ``None`` exactly where unread, which its hold
    # keeps at its bound. Stamped once, so a re-rate moves nothing.
    usd: NonNegativeWireFloat | None
    # Who rate-priced it: a rate table's ``provider/model`` pair, or the row of the host that served
    # it on OpenRouter's listing; ``None`` on a replay's stamp, which its row filed without one.
    priced_by: str | None = None
    # The cost a reply said that reads as none (below zero, not finite): kept, never counted.
    said: str | None = None

    @model_validator(mode="after")
    def _read_as_said(self) -> Self:
        if (self.usd is None) != (self.read == "unread"):
            raise ValueError(f"a {self.read} price names {self.usd!r} USD")
        if self.priced_by is not None and self.read != "rate_priced":
            raise ValueError(f"a {self.read} price names a pricer")
        if self.said is not None and self.read == "reported":
            raise ValueError("a reported price keeps no unread figure")
        return self

    @property
    def cost_usd(self) -> float | None:
        return self.usd if self.read == "reported" else None

    @property
    def rate_priced_usd(self) -> float | None:
        return self.usd if self.read == "rate_priced" else None

    def bills(self, tokens: int, bound: Budget) -> Bills:
        """THE reading of one part of a call, a bill's or a replay's: *bound* is the most an unread one may have cost,
        and have sent where it reported no tokens, ``None`` where nothing says."""
        if self.usd is not None:
            return Bills(Fraction(self.cost_usd or 0), Fraction(self.rate_priced_usd or 0), tokens, split=None)
        held, sent = Fraction(bound.usd or 0), 0 if tokens else bound.tokens
        unbounded = int(bound.usd is None), int(sent is None)
        return Bills(Fraction(), Fraction(), tokens, 1, tokens, held, sent or 0, *unbounded, split=None)


# What a hold is filed on: the account's money (a run's, a call's, a cell's), a campaign (its ceiling)
# or a cycle (a job's claim of it, which holds while that job's money does).
HeldOn = Literal["account", "campaign", "cycle"]


class Hold(FrozenModel):
    """A hold, filed on the account's charge book (a later hold of the same id restates it): a run's or a call's money,
    open until a bill or a release closes it; a campaign's ceiling, which stands until its delete releases it; a job's
    claim of a cycle at its own purse, none where it draws on that ceiling, held while its job's money is
    (`Money.leased`), whose last filed names the cycle's holder while that job is in flight (`holders.py::holder_of`)."""

    record_type: Literal["hold"] = "hold"
    hold_id: str
    # Read by what the hold does (`_of_what_it_is_on`), closed for whatever files one.
    on: SkipValidation[HeldOn]
    # The hold it draws on: a call's its run's, an inner run's its enclosing run's; ``None`` draws
    # on the account alone, as a ceiling and a claim do.
    parent: str | None
    key_source: KeySource
    # The most it and every hold under it may draw; ``None`` on an axis nothing bounds.
    bound: Budget
    # The kind a call's or a cell's hold binds, and a spawned run's
    # job's the kind its spawning pass files the run's sends as; ``None`` on any other job's.
    resource: TokenUsageKind | None
    # The node a call or a cell sends for; ``None`` on a job's (a spawned run's too).
    node: str | None
    # Relative to the account: the ledger a call's sends land on, the one a spawned run's spawner files its sends on,
    # the cycle's a claim claims, the campaign's directory a ceiling bounds; ``None`` on any other job's or a cell's.
    ledger: str | None
    # A spawned run's job: every bill under it is filed on its `ledger` at its `resource` too.
    spawned: bool = False
    # The job claiming a cycle, on a hold on one alone.
    job: str | None = None
    # On a ceiling: what the operator asked of each money axis the account's allowance clamped
    # (`money_admit.py::moved_cap`).
    asked: Budget = Budget()
    # On a released book's claims, which are never rewritten; nothing files or reads it.
    part: Budget | None = None
    timestamp: str = Field(default_factory=utcnow_iso)

    _money_axes = field_validator("asked")(money_axes_only)

    @model_validator(mode="after")
    def _of_what_it_is_on(self) -> Self:
        if self.on not in get_args(HeldOn):
            # A job's hold that bounds nothing holds no money, whatever it is on; any other might.
            if self.job is None or self.bound.named or not isinstance(self.on, str):
                raise ValueError(f"a hold on {self.on!r}, which nothing reads, may hold money")
            return self
        if (self.job is not None) != (self.on == "cycle"):
            raise ValueError(f"a hold on a {self.on} names job {self.job!r}")
        if self.on == "cycle" and self.ledger is None:
            raise ValueError(f"job {self.job}'s claim names no cycle")
        if self.asked.named and self.on != "campaign":
            raise ValueError(f"a hold on a {self.on} asks {self.asked}")
        if self.spawned and None in (self.parent, self.ledger, self.resource):
            raise ValueError("a spawned job's hold names its spawner's hold, ledger and kind")
        return self

    @classmethod
    def account(
        cls,
        hold_id: str,
        bound: Budget,
        *,
        parent: str | None,
        key_source: KeySource = "host",
        resource: TokenUsageKind | None = None,
        node: str | None = None,
        ledger: str | None = None,
        spawned: bool = False,
    ) -> Hold:
        """A hold on the account's money: a job's, a call's, a cell's, the bench's set-aside."""
        return cls(
            hold_id=hold_id,
            on="account",
            parent=parent,
            key_source=key_source,
            bound=bound,
            resource=resource,
            node=node,
            ledger=ledger,
            spawned=spawned,
        )

    @classmethod
    def ceiling(cls, campaign: str, bound: Budget, asked: Budget) -> Hold:
        """The ceiling of the campaign whose directory is *campaign*, relative to the account."""
        return cls._drawing_none("campaign", bound, campaign, None, asked)

    @classmethod
    def claim(cls, job_id: str, ledger: str, bound: Budget) -> Hold:
        """*job_id*'s claim of the cycle whose ledger is *ledger*, at the purse it joined with, none naming none."""
        return cls._drawing_none("cycle", bound, ledger, job_id, Budget())

    @classmethod
    def _drawing_none(cls, on: HeldOn, bound: Budget, ledger: str, job: str | None, asked: Budget) -> Hold:
        """Its id minted once, naming nothing: the book finds it by its subject (`money_fold.py::Money.of_subject`)."""
        return cls(
            hold_id=uuid.uuid4().hex,
            on=on,
            parent=None,
            key_source="host",
            bound=bound,
            resource=None,
            node=None,
            ledger=ledger,
            job=job,
            asked=asked,
        )

    @property
    def of_call(self) -> bool:
        """A call's, never a cell's or a job's: past their end its provider may bill it all the same."""
        return self.node is not None and self.ledger is not None

    @property
    def over(self) -> str | None:
        """The hold whose draw it reads: the one it draws on; on a claim at a purse, its job's, for good."""
        return self.job if self.job is not None and self.bound.named else self.parent

    def restated(self, bound: Budget) -> Hold:
        """This hold at *bound*, every other field its own: a set-limits' move of it."""
        return self.model_copy(update={"bound": bound, "timestamp": utcnow_iso()})


class Bill(FrozenModel):
    """One answered part of a call, which closes the call's hold."""

    record_type: Literal["bill"] = "bill"
    hold_id: str
    # Which of its call's parts it bills, as the call's ledger names it (`SentPart.part`).
    part: int
    key_source: KeySource
    # Unread: unpriced, and its hold stays counted at its bound.
    price: CallPrice
    tokens: int
    timestamp: str = Field(default_factory=utcnow_iso)


class Release(FrozenModel):
    """A hold closed with nothing more billed on it, at no cost: a send never made, or one that
    cannot have billed, a run ended, a deleted campaign's ceiling."""

    record_type: Literal["release"] = "release"
    hold_id: str
    # The key its provider turned away, where that is why nothing billed.
    refused: KeySource | None = None
    timestamp: str = Field(default_factory=utcnow_iso)


class BankedSpend(FrozenModel):
    """A sum of bills as the account's files keep one: what a coupon paid (`Money.coupon_spent`), or what a landing
    refunded, its parts at no price netted as its dollars and tokens are."""

    used_usd: NonNegativeWireFloat
    # What our rate table priced the calls no provider billed (`CallPrice.rate_priced_usd`).
    rate_priced_usd: NonNegativeWireFloat
    used_tokens: int = Field(ge=0)
    unpriced_tokens: int = Field(ge=0)
    unpriced_parts: int = Field(ge=0)
    # What its unpriced bills held of their bound, which a refund never gives back.
    unreported_usd: NonNegativeWireFloat = 0.0
    unreported_tokens: int = Field(default=0, ge=0)

    @classmethod
    def of(cls, spent: Bills) -> Self:
        return cls(
            used_usd=spent.reported_usd,
            rate_priced_usd=spent.rate_priced_usd,
            used_tokens=spent.tokens,
            unpriced_tokens=spent.unread_tokens,
            unpriced_parts=spent.unread_parts,
            unreported_usd=float(spent.held),
            unreported_tokens=spent.held_tokens,
        )

    @property
    def bills(self) -> Bills:
        return Bills(
            Fraction(self.used_usd),
            Fraction(self.rate_priced_usd),
            self.used_tokens,
            self.unpriced_parts,
            self.unpriced_tokens,
            Fraction(self.unreported_usd),
            self.unreported_tokens,
            split=None,
        )


class Refund(FrozenModel):
    """A credit a book holds, never a hold's close: what the host's key billed under a run a v0.9.2 landing dropped,
    given back to its account. Nothing files one now; the book is a survivor, so each filed still counts."""

    record_type: Literal["refund"] = "refund"
    # The dropped run's directory, relative to the account, as `Hold.ledger` is.
    unit: str
    refunded: BankedSpend
    timestamp: str = Field(default_factory=utcnow_iso)


class Granted(FrozenModel):
    """The coupon's face when the host grants it (`account_holdings.py::set_coupon`), drawing on the box's keys' bills
    from *since* on; `grant.json` restates it. A later one replaces it."""

    record_type: Literal["granted"] = "granted"
    face: Budget
    since: str
    timestamp: str = Field(default_factory=utcnow_iso)


class SpentBefore(FrozenModel):
    """What the coupon had paid when its sign-in's last account was deleted: the first line of the next one's book, which
    draws on its coupon as a bill does."""

    record_type: Literal["spent_before"] = "spent_before"
    spent: BankedSpend
    # The new account's opening.
    timestamp: str


class ReplayMetered(FrozenModel):
    """A replay's price, filed once: no wallet paid it, and a replay-pricing ceiling is charged it
    (`METER_PRICES_REPLAYS`), on its *ledger* at its kind and on each spawned job's spawner's above
    *hold_id* at that job's kind, as a bill is. Its ledger line names it (`ReplayPart`)."""

    record_type: Literal["replay_metered"] = "replay_metered"
    replay_id: str
    # The job's hold whose run replayed it.
    hold_id: str
    # Relative to the account, as `Hold.ledger` is.
    ledger: str
    price: CallPrice
    # Where *price* is unread, the most it may have cost, which a replay-pricing ceiling counts; ``None`` on a priced
    # replay, and on an unread one whose node holds no figure (filed under no dollar replay-pricing ceiling).
    bound: Budget | None = None
    timestamp: str = Field(default_factory=utcnow_iso)


class BillsLanded(FrozenModel):
    """A mint adopted the draft whose ledger is *ledger*: what the draft billed is filed on *onto*, its cycle's, as what
    was commanded on it reads (`CommandLanded`). Both are relative to the account, as `Hold.ledger` is."""

    record_type: Literal["bills_landed"] = "bills_landed"
    ledger: str
    onto: str
    timestamp: str = Field(default_factory=utcnow_iso)


# One line of the account's charge book (`store/wallet_store.py::ChargeBook`).
ChargeLine = Annotated[
    Hold | Bill | Release | Refund | Granted | SpentBefore | ReplayMetered | BillsLanded,
    Field(discriminator="record_type"),
]


class RootFiling(FrozenModel):
    """How an L4 outer files a send its inner run filed: in the outer's round, in the pass whose cell
    the run measures, at the kind its spawned hold names on the book (`Hold.spawned`)."""

    round: int | None
    role: MeasurementRole
    arm: ArmKey


class SentPart(FrozenModel):
    """One part of a sent call, whose bill is the account's book's alone (`Bill.part`)."""

    record_type: Literal["sent"] = "sent"
    hold_id: str
    part: int
    # As its run filed it, the call's hold's `resource`: what its cycle's clock buckets it by.
    kind: TokenUsageKind

    @property
    def at(self) -> tuple[str, int]:
        """Where the book files its price (`Money.prices`)."""
        return self.hold_id, self.part


class ReplayPart(FrozenModel):
    """A replay, whose price is the account's book's alone (`ReplayMetered.replay_id`)."""

    record_type: Literal["replayed"] = "replayed"
    replay_id: str
    # As its run filed it: what its cycle's clock buckets it by.
    kind: TokenUsageKind

    @property
    def at(self) -> tuple[str, int]:
        return self.replay_id, 0


class TokenUsageRecord(CycleRecord):
    """ONE answered send's part, or a replay; a send that reported no usage writes none."""

    record_type: Literal["token_usage"] = "token_usage"
    # The call it bills: an optimizer call's `LLMCallRecord.call_id`, or its cell's (`passes.py::cell_call_id`), a
    # grader's send for the cell included; ``None`` on a send neither made.
    call_id: str | None
    node: str
    # WHICH upstream host answered, where the price's provider is a gateway; ``None`` where it is.
    served_by: str | None = None
    input_tokens: int
    output_tokens: int
    # `TokenAccount`'s parts: ``None`` is no breakdown reported. A SUBSET of ``output_tokens``.
    reasoning_tokens: int | None = None
    # A SUBSET of ``input_tokens`` the PROVIDER cached. Not a replay.
    cache_read_tokens: int | None = None
    # The part of ``input_tokens`` billed at a premium to POPULATE that cache.
    cache_write_tokens: int | None = None
    duration_s: float = 0.0
    # When a send was admitted, the span's start; ``None`` on a replay, which sent nothing.
    sent_at: str | None = None
    # Which book line prices it: a sent call's bill, or a replay's meter.
    money: SentPart | ReplayPart = Field(discriminator="record_type")
    # A nested run's send, filed once on its own ledger: how its root's folds file it.
    root_filing: RootFiling | None = None
    round: int | None = None
    # ``None`` outside a candidate's pass; a nested run's copy reads its host's: `by_role` skips it.
    role: MeasurementRole | None = None
    # The individual its pass measured (`ArmReading.arm.key`); ``None`` exactly where `role` is.
    arm: ArmKey | None
    timestamp: str = Field(default_factory=utcnow_iso)

    @model_validator(mode="after")
    def _a_pass_names_its_arm(self) -> Self:
        if (self.arm is None) != (self.role is None):
            raise ValueError(f"{self.node}: a send names role {self.role} and arm {self.arm}")
        return self

    @property
    def sent(self) -> SentPart | None:
        """``None`` exactly on a replay."""
        return self.money if isinstance(self.money, SentPart) else None

    @property
    def tokens(self) -> TokenAccount:
        return TokenAccount(
            input=self.input_tokens,
            output=self.output_tokens,
            reasoning=self.reasoning_tokens,
            cache_read=self.cache_read_tokens,
            cache_write=self.cache_write_tokens,
        )

    def filed_by_root(self) -> TokenUsageRecord:
        """This nested send as its root's folds read it: in its round and its host's pass, whatever
        pass its own run filed it in, its node marked, at the kind its spawned hold names on the book."""
        if (filing := self.root_filing) is None:
            raise ValueError(f"{self.node}: a send its own run filed has no root filing")
        return self.model_copy(
            update={
                "node": f"{NESTED_NODE_PREFIX}{self.node}",
                "round": filing.round,
                "role": filing.role,
                "arm": filing.arm,
                "root_filing": None,
            }
        )

    @property
    def spend_round(self) -> int:
        """A call carrying no round ran before any closed (init, the origin score): banks at 0."""
        return 0 if self.round is None else self.round


class WaitedOn(FrozenModel):
    """A hold out that fills a waiting send's room: whose it is and the most it holds."""

    hold_id: str
    node: str | None
    holds: Budget


class SendWaiting(CycleRecord):
    """A send its book's settled spend has room for, held out by other sends' holds: it waits, holding no ticket,
    slot or hold, for the account's book's next write (`spend_book.py::room`). Filed once per wait, naming the hold
    it waits to take, which its `SendAdmitted` closes it by."""

    record_type: Literal["send_waiting"] = "send_waiting"
    hold_id: str
    node: str
    kind: TokenUsageKind
    waits_on: tuple[WaitedOn, ...]


class SendAdmitted(CycleRecord):
    """A send that waited took the hold its `SendWaiting` named (`spend_book.py::SpendBook.hold`)."""

    record_type: Literal["send_admitted"] = "send_admitted"
    hold_id: str


class PricedKeyRecord(CycleRecord):
    """A key the search has PRICED, so a later read of it, resumed or not, prices nothing again."""

    record_type: Literal["priced_key"] = "priced_key"
    priced_key: str
    timestamp: str = Field(default_factory=utcnow_iso)


class StandingBudgetRecord(CycleRecord):
    """A patch of a cycle's standing budget: it names the fields it changes and the rest stand, a lift spelled
    ``unbounded`` (`Budget`'s rule). Folded in order of arrival, PHYSICALLY, so a fork never inherits one."""

    forks_inherit: ClassVar[bool] = False
    record_type: Literal["standing_budget"] = "standing_budget"
    # The cycle axes an operator named; the money axes are the campaign's ceiling (`Hold`).
    budget: Budget = Budget()
    # RUN-scoped: the closed-round count at which the launch in flight pauses (``start-run {step_rounds}``).
    pause_at_round: int | None = None
    # On: a call holds its node's mean billed cost in the run, never its worst case (`SpendBook.expected`).
    overshoot: bool = False
    timestamp: str = Field(default_factory=utcnow_iso)

    _cycle_axes = field_validator("budget")(cycle_axes_only)

    @model_serializer(mode="wrap")
    def _named_only(self, handler: SerializerFunctionWrapHandler) -> dict[str, object]:
        """An unnamed field written out would read back as a change nobody asked for."""
        data: dict[str, object] = handler(self)
        return {k: v for k, v in data.items() if k not in _PATCHED or k in self.model_fields_set}

    @classmethod
    def __get_pydantic_json_schema__(cls, core: CoreSchema, handler: GetJsonSchemaHandler) -> JsonSchemaValue:
        """The wire omits what the input omits, so both directions are the fields' one schema."""
        return handler({key: value for key, value in core.items() if key != "serialization"})

    def over(self, patch: StandingBudgetRecord) -> StandingBudgetRecord:
        """*patch* laid on this fold: its named fields win, its budget's named axes over this one's."""
        named = {field: getattr(layer, field) for layer in (self, patch) for field in _PATCHED & layer.model_fields_set}
        return StandingBudgetRecord(budget=self.budget.over(patch.budget), **named)


_PATCHED = frozenset({"pause_at_round", "overshoot"})
