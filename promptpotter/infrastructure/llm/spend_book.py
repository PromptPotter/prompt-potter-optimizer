import asyncio
import math
import re
import sys
import time
import uuid
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace
from functools import reduce
from pathlib import Path
from typing import NamedTuple, NoReturn

from pydantic import Field

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.money_admit import OnCampaign, whole_run
from promptpotter.domain.money_fold import NO_MONEY, Money
from promptpotter.domain.money_text import CEILING_METER_LABELS, budget_text, count_text, counted_tokens_text, usd_text
from promptpotter.domain.paired_reading import MeasuredPass
from promptpotter.domain.pipeline_params import PARAM_SCOPE_KEYS
from promptpotter.domain.records.money import (
    CallPrice,
    Hold,
    ReplayMetered,
    ReplayPart,
    RootFiling,
    SendAdmitted,
    SendWaiting,
    SentPart,
    StandingBudgetRecord,
    WaitedOn,
)
from promptpotter.domain.spend import (
    CYCLE_AXES,
    METER_KINDS,
    METER_PRICES_REPLAYS,
    MONEY_AXES,
    NOTHING,
    NOTHING_METERED,
    USD_RESOLUTION,
    Amount,
    Bills,
    Budget,
    CeilingMeter,
    KeySource,
    MeterAmount,
    MoneyAxis,
    Spend,
    SpendCount,
    TokenAccount,
    TokenUsageKind,
    draws_coupon,
    tokens_sum,
    usd_room,
    usd_sum,
)
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.ledger import CycleEventLog, append_record, bound_ledger
from promptpotter.infrastructure.llm.send_pacing import _held
from promptpotter.infrastructure.llm.telemetry import (
    RecordedSpend,
    call_price,
    campaign_priced,
    claim_replay,
    filed_kind,
    token_usage_record,
)
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.io import Listening
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import (
    ErrorCategory,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    SendRefusedError,
    is_provider_credit_refusal,
)


@dataclass(frozen=True)
class CallLabel:
    node: str
    kind: TokenUsageKind

    @property
    def place(self) -> str:
        return f"{self.kind}/{self.node}"


@dataclass(frozen=True)
class SendBound:
    """``output_tokens`` / ``usd`` are ``None`` where nothing caps the reply / no rate prices it."""

    input_tokens: int
    output_tokens: int | None
    usd: float | None
    unpriced: tuple[str, ...] = ()

    @property
    def tokens(self) -> int | None:
        return None if self.output_tokens is None else self.input_tokens + self.output_tokens

    @property
    def budget(self) -> Budget:
        return Budget(usd=self.usd, tokens=self.tokens)

    def times(self, n: int) -> SendBound:
        output = None if self.output_tokens is None else n * self.output_tokens
        return SendBound(n * self.input_tokens, output, self.budget.times(n).usd, self.unpriced)

    @classmethod
    def dearest(cls, bounds: Iterable[SendBound | None]) -> SendBound | None:
        """The most any of *bounds* may cost, an unknown among them unknown; ``None`` where there is none."""
        if not (held := [b for b in bounds if b is not None]):
            return None
        outputs = [b.output_tokens for b in held]
        costs = [b.usd for b in held]
        return cls(
            input_tokens=max(b.input_tokens for b in held),
            output_tokens=None if None in outputs else max(o for o in outputs if o is not None),
            usd=None if None in costs else max(c for c in costs if c is not None),
            unpriced=tuple(dict.fromkeys(name for b in held for name in b.unpriced)),
        )


@dataclass(frozen=True)
class SendAsk:
    """One send as its door asks it of the book: never what the book reads for it."""

    label: CallLabel
    bound: SendBound
    paid_by: KeySource
    model: str | None = None
    provider: str | None = None

    @property
    def what(self) -> str:
        return f"{self.label.node} on {self.model}" if self.model else self.label.node


# Tokens a provider may add around a request's own text: chat-template markers, a rendered schema.
FRAMING_TOKENS = 512


class ReportedSpend(NamedTuple):
    """The parts a send's reply billed; *unread* where an attempt inside it reported nothing."""

    parts: tuple[Billed, ...]
    unread: bool = False


class SendOutcome(NamedTuple):
    sent: bool
    may_have_billed: bool
    reported: ReportedSpend | None = None
    failure: ErrorCategory | None = None
    # Never a timeout: the provider may still be generating, and a resend is a second bill, made only where its ask
    # allows a lost reply (`send_pacing.py::SendBudget`).
    resendable: bool = False
    detail: str = ""
    headers: object | None = None
    # Said with ``PARAMETER_REFUSED`` alone: the request parameter whose value the endpoint refused.
    refused_parameter: str | None = None
    status: int | None = None

    @property
    def closed_unread(self) -> bool:
        """THE reading of a send that may have billed with its bill unread: it left and reported nothing, or its
        reply says an attempt inside it did (a refused send's included: its status is not its body's word)."""
        return self.may_have_billed if self.reported is None else self.reported.unread


class BankedSend(FrozenModel):
    """One send of a banked reply, as its admission closed."""

    usd: float | None = Field(description="The bill its provider reported, 0 where it could not have billed.")
    closed_unread: bool = Field(description="It may have billed with its bill unread (`SendOutcome.closed_unread`).")
    bound: Budget | None = Field(description="The most it may have cost, as its door was handed it.")


class Booked(NamedTuple):
    """What a call's sends booked, one entry a send."""

    sends: tuple[BankedSend, ...] = ()

    @property
    def usd(self) -> float | None:
        """Their sum, unknown where one send's is."""
        return usd_sum(*(send.usd for send in self.sends))

    @property
    def read(self) -> Booked:
        return Booked(tuple(send for send in self.sends if not send.closed_unread))

    @property
    def unread(self) -> Booked:
        return Booked(tuple(send for send in self.sends if send.closed_unread))

    @property
    def bound(self) -> Budget | None:
        """The most they may have cost, per axis: unknown where one send's is."""
        held = [send.bound for send in self.sends if send.bound is not None]
        if len(held) < len(self.sends):
            return None
        return Budget(usd=usd_sum(*(b.usd for b in held)), tokens=tokens_sum(*(b.tokens for b in held)))

    def plus(self, other: Booked) -> Booked:
        return Booked((*self.sends, *other.sends))


# A send that left and whose bill no one read: its close books it at unknown.
UNREAD_SEND = SendOutcome(sent=True, may_have_billed=True, reported=ReportedSpend((), unread=True))


_NAMED_PARAMETER = {key: re.compile(rf"\b{key}\b") for key in sorted(PARAM_SCOPE_KEYS)}


def _status_failure(status: int, said: str) -> tuple[ErrorCategory | None, str | None]:
    """The failure a reply's status and words say, and the parameter a refusal of one names. Credit
    words read on any 4xx, a 429 included: OpenRouter refuses with a 402 or 403, Anthropic with a
    400, OpenAI with a 429 that no backoff ends."""
    if 200 <= status < 300:
        return None, None
    if 400 <= status < 500 and status != 408 and is_provider_credit_refusal(said):
        return ErrorCategory.PROVIDER_CREDIT, None
    if status == 429:
        return ErrorCategory.PROVIDER_THROTTLED, None
    # Never a 403, which OpenRouter answers a prompt its moderation flags with.
    if status == 401:
        return ErrorCategory.KEY_REJECTED, None
    if 400 <= status < 500 and status != 408:
        named = (key for key, pattern in _NAMED_PARAMETER.items() if pattern.search(said))
        if (parameter := next(named, None)) is not None:
            return ErrorCategory.PARAMETER_REFUSED, parameter
        return ErrorCategory.CLIENT, None
    return ErrorCategory.SERVER, None


def answered(bill: Billed | None) -> SendOutcome:
    return SendOutcome(sent=True, may_have_billed=True, reported=None if bill is None else ReportedSpend((bill,)))


def replied(
    status: int,
    *,
    headers: object | None,
    said: str,
    reported: ReportedSpend | None = None,
    answered_on: frozenset[int] = frozenset(),
) -> SendOutcome:
    failure, parameter = _status_failure(status, said)
    # ``answered_on``: the statuses a relay answers a model that DID generate with, so may bill.
    refused = 400 <= status < 500 and status != 408 and status not in answered_on
    return SendOutcome(
        sent=True,
        may_have_billed=not refused,
        reported=reported,
        failure=failure,
        resendable=status >= 500,
        detail=said,
        headers=headers,
        refused_parameter=parameter,
        status=status,
    )


def _past(bound: SendBound, left: Amount) -> SendBound:
    usd, tokens, room = bound.usd, bound.tokens, left.budget
    if usd is not None and room.usd is not None:
        usd = max(0.0, usd - room.usd)
    if tokens is not None and room.tokens is not None:
        tokens = max(0, tokens - room.tokens)
    return SendBound(input_tokens=0, output_tokens=tokens, usd=usd, unpriced=bound.unpriced)


# Each axis's refusal, the dollars first.
_CEILINGS = ((ErrorCategory.SPEND_CEILING, "usd"), (ErrorCategory.TOKEN_CEILING, "tokens"))


class _Side(NamedTuple):
    """One bounded axis of a run's purse or of what it took of the coupon, as a door reads it for one send."""

    category: ErrorCategory
    reserve: bool
    # Whether settled spend leaves nothing, as the stop read (`SpendBook.exhausted`) reads it; what it leaves past the
    # holds out too.
    gone: bool
    left: float
    each: float | None

    @property
    def admits(self) -> int:
        """How many fit whole: none where settled room is gone, any where the send asks nothing past the hold it draws
        on. Read at `USD_RESOLUTION`, so a run stops AT its cap."""
        if self.each is None or self.gone:
            return 0
        return sys.maxsize if self.each <= 0 else max(0, int((usd_room(self.left) + USD_RESOLUTION) / self.each))


class HeldOut(Exception):  # noqa: N818 - a signal, never an error: no refusal and no `ErrorCategory`
    """Other sends' holds took the room a send's wait read: its site gives back its ticket and
    slots, and waits again where its wait lives (`room` for a node's send or a cell's resend; a
    cell's first send is handed back to its scoring phase, read by `scoring/walk.py::held_out`)."""


_NO_BOUND = Budget()


class SpendBook:
    """A job's sends counted on the ledger it meters, off the one fold of money, and its admission
    read at each send: on each axis the nearest amount above it, its run's own purse else its campaign's ceiling, and
    what its job took of the coupon, each on the account's book."""

    def __init__(
        self,
        *,
        charges: ChargeBook,
        hold_id: str,
        metered_on: Path | None,
        meters: CeilingMeter,
        declared: Budget = _NO_BOUND,
        ceiling: Budget = _NO_BOUND,
        campaign: str | None = None,
        opened: float = 0.0,
        standing: Callable[[], StandingBudgetRecord] | None = None,
        tier: float | None = None,
    ) -> None:
        self.charges = charges
        # The most USD one launch may draw on the free tier: a reserve of that much is this run's own ceiling.
        self.tier = tier
        # The job's hold every call and cell of this book draws on.
        self.hold_id = hold_id
        # Off a campaign, the cycle's ledger it counts, with its L4 inner cycles' (`Money.filed`); ``None`` counts what
        # its job's hold drew.
        self.metered_on = metered_on
        self.meters = meters
        self.declared = declared.only(CYCLE_AXES)
        self.ceiling = ceiling
        # The directory of the campaign it draws on (`Hold.ceiling`): what the book files for it lies over *ceiling*, and
        # what each run that joined it brought is added (`OnCampaign.ceiling`).
        self.campaign = campaign
        self.standing = standing or StandingBudgetRecord
        # The launch's ``time.monotonic()``: a book re-armed mid-launch keeps its clock.
        self.opened = opened
        self.ledger: CycleEventLog | None = None
        # A nested run's spawner's book, bound around the run as it arms: each send is admitted
        # against this book AND every book enclosing it, which files it as its job's hold names
        # (`nested_kind`), in its root's round and its host's pass, which a late bill names too.
        self.enclosing: SpendBook | None = None
        self.root_round: int | None = None
        self.root_pass: MeasuredPass | None = None
        # What `fits` answered on the money it last read: the room moves only as a line of the book lands.
        self._fitted: tuple[Money, dict[tuple[SendAsk, str], int]] = (NO_MONEY, {})

    @property
    def money(self) -> Money:
        """The account's lines folded, no job's liveness asked: a book and `Money.leased`
        only drops holds: a dead job's count out until its sweep closes them, never more room than the leased read."""
        return self.charges.folded

    def binds(self, kind: TokenUsageKind) -> bool:
        return kind in METER_KINDS[self.meters]

    def _filed(self, money: Money, hold: Hold) -> TokenUsageKind | None:
        """*hold*'s kind as this book files it; ``None`` where its kept holds miss its job."""
        kind, above = hold.resource, hold.parent
        while above != self.hold_id and above in money.holds:
            parent = money.holds[above]
            # A spawned run's job files every send under it as the kind its spawner named.
            if parent.spawned:
                kind = parent.resource
            above = parent.parent
        return kind if above == self.hold_id else None

    def _own(self, money: Money) -> Budget:
        """What its run joined its campaign with, on each axis that caps it: any other draws on the campaign's ceiling."""
        claim = None if self.campaign is None else money.purses.get(self.hold_id)
        return _NO_BOUND if claim is None else claim.bound.capping

    def _spent(self, money: Money, *, host: bool) -> Bills:
        """All its campaign ever filed (*host*: its job's draw of the coupon, a part nothing bounds at none, as the coupon
        counts it: `Bills.at_bound`)."""
        if host:
            return money.drawn_under(self.hold_id, host=True)._replace(unbounded=0)
        if self.campaign is not None:
            return money.filed_under(self.campaign).metered(self.meters)
        if self.metered_on is None:
            return money.drawn_under(self.hold_id, host=False)
        return money.filed_under(self.charges.held_on(self.metered_on)).metered(self.meters)

    def _holds_out(self, money: Money, *, host: bool) -> Iterator[Hold]:
        """The calls and cells out under its live job, on its purse those it meters."""
        for hold in money.open.values():
            if hold.parent != self.hold_id or hold.hold_id == self._aside_id:
                continue
            if (kind := hold.resource) is not None and (host or self.binds(kind)):
                yield hold

    def _closing(self, money: Money, *, host: bool) -> tuple[Hold, ...]:
        """The sends out under its job, a run it spawned's included, that a wait may wait on: each closes by itself,
        since a send that waits holds nothing and one drawing on its cell's hold never waits. A set-aside, or a job's
        own hold, stands until its run moves, which may wait on the asker."""
        return tuple(
            hold
            for hold in money.open.values()
            if hold.node is not None
            and (kind := self._filed(money, hold)) is not None
            and (host or self.binds(kind))
            and (hold.parent is None or money.holds[hold.parent].node is None)
        )

    def count(self, money: Money | None = None, *, host: bool = False) -> SpendCount:
        """THE count its purse reads (*host*: what it took of the coupon), by part, as every door serves it: *out* holds
        what the other runs drawing on one ceiling hold too."""
        money = self.money if money is None else money
        holds = self._holds_out(money, host=host)

        def held(hold: Hold) -> MeterAmount:
            """On its purse a hold filed at no figure is unknown, never what is out under it; a spawned job names none."""
            kept, bound = MeterAmount.of(money.kept(hold, host=host)), hold.bound
            if host or hold.spawned:
                return kept
            return MeterAmount(
                usd=None if bound.usd is None else kept.usd, tokens=None if bound.tokens is None else kept.tokens
            )

        set_aside = money.open.get(self._aside_id)
        aside = NOTHING_METERED if set_aside is None else held(set_aside)
        out = reduce(MeterAmount.plus, map(held, holds), NOTHING_METERED)
        count = SpendCount.of(self._spent(money, host=host), aside, out)
        if host or self.campaign is None:
            return count
        beside = MeterAmount.of(money.promised(self.campaign, self.meters, but=(self.hold_id,)))
        drew = SpendCount.of(money.drawn.get(self.hold_id, Spend()).metered(self.meters), aside, out)
        return count.model_copy(update={"out": out.plus(beside)}).over(drew, self._own(money).named)

    @property
    def _aside_id(self) -> str:
        return f"{self.hold_id}:set-aside"

    # Each read live: a running change moves the cycle's standing record and the job's hold.
    @property
    def budget(self) -> Budget:
        return self.declared.over(self.standing().budget)

    @property
    def purse(self) -> Budget:
        """On each axis the nearest amount above its sends: its run's own, else its campaign's ceiling."""
        money = self.money
        if self.campaign is None:
            return self.ceiling.only(MONEY_AXES)
        return OnCampaign(self.campaign, self.meters, None).ceiling(money, self.ceiling).over(self._own(money))

    @property
    def reserve(self) -> Budget:
        """What its job took of the coupon. An ended job holds nothing, so nothing is sent on it."""
        if (held := self.money.open.get(self.hold_id)) is None:
            raise SendRefusedError("Nothing was sent: this send's run has ended.", category=ErrorCategory.HALTED)
        return held.bound

    def root(self) -> SpendBook:
        return self if self.enclosing is None else self.enclosing.root()

    def nested_kind(self) -> TokenUsageKind:
        """The kind the book enclosing this one files its sends as (`money_admit.py::job_hold`)."""
        if (kind := self.money.holds[self.hold_id].resource) is None:
            raise RuntimeError(f"job {self.hold_id}'s hold names no kind its enclosing run files")
        return kind

    def clock_left(self) -> float | None:
        limit = self.budget.wall_clock_s
        return None if limit is None else limit - (time.monotonic() - self.opened)

    def replays_free(self, cell_key: str) -> bool:
        """A bill meter prices no replay; the other prices one the first time its campaign reads it."""
        return not METER_PRICES_REPLAYS[self.meters] or campaign_priced(cell_key)

    def exhausted(self) -> ErrorCategory | None:
        """Its purse spent by what settled: a call still out stops nothing, and an unknown count refuses the next
        send in its own words (`unknown`)."""
        purse = self.purse
        if (purse.usd is None and purse.tokens is None) or (left := purse.less(self.count().counted)) is None:
            return None
        # The coupon is not asked: a run on the account's own keys outlives its coupon, and a
        # send on the box's key past it is refused where it is held (`reading`).
        return next((category for category, axis in _CEILINGS if axis in left.run_out), None)

    def _room(self, money: Money, ask: SendAsk, parent: str) -> Iterator[_Side]:
        """Its purse binds every send it meters; what it took of the coupon every one on the box's key."""
        coupon, sides = self.reserve, []
        asks = self._past_cells(money, ask.bound, parent)
        for reserve, limit in ((False, self.purse), (True, coupon if draws_coupon(ask.paid_by) else _NO_BOUND)):
            if limit.usd is None and limit.tokens is None:
                continue
            count = self.count(money, host=reserve)
            settled, left = limit.less(count.counted), limit.less(count.counted, count.out)
            if settled is None or left is None:
                yield _Side(ErrorCategory.NO_RATE, reserve, True, 0.0, None)
            else:
                sides.append((reserve, settled.run_out, left))
        for category, axis in _CEILINGS:
            for reserve, out, left in sides:
                if (room := getattr(left, axis)) < math.inf:
                    yield _Side(category, reserve, axis in out, room, getattr(asks[reserve], axis))

    def fits(self, ask: SendAsk) -> int:
        """The least that every level `reading` refuses on admits, each purse binding only a kind it meters. This
        book's own holds of its kind are the caller's to count, so no level counts them, an enclosing one included."""
        money = self.money
        # The fold hands one view until a line lands, so the view itself is the version.
        if money is not self._fitted[0]:
            self._fitted = (money, {})
        fitted, parent = self._fitted[1], draws_on(self, money)
        if (known := fitted.get(asked := (ask, parent))) is not None:
            return known
        kind = ask.label.kind
        own = {h for h, o in money.open.items() if (o.parent, o.resource) == (self.hold_id, kind)} - {self._aside_id}
        beside = money._replace(open={h: o for h, o in money.open.items() if h not in own})
        fitted[asked] = min(
            (
                side.admits
                for book, filed_as in self._levels(kind)
                for side in book._room(beside, ask, parent)
                if side.reserve or book.binds(filed_as)
            ),
            default=sys.maxsize,
        )
        return fitted[asked]

    def reading(self, ask: SendAsk, money: Money) -> tuple[Hold, ...]:
        """THE read of one send the door, its wait and a phase's stall ask, at every level it binds
        on. Admits (``()``) a send asking nothing past the hold it draws on, or fitting past the holds
        out; where it would fit once the sends out close (`_closing`), answers those, which it waits on;
        else raises the refusal: what settled, or stands until a run moves, leaves it no room. A send
        asking past its cell's reservation holds that cell while it waits, so it is refused."""
        parent = draws_on(self, money)
        held_by: tuple[Hold, ...] = ()
        for book, kind in self._levels(ask.label.kind):
            book.refuse_unpriced(ask, kind)
            for side in book._room(money, ask, parent):
                if side.admits >= 1 or not (side.reserve or book.binds(kind)):
                    continue
                closing = book._closing(money, host=side.reserve) if parent == self.hold_id else ()
                freed = reduce(Amount.plus, (money.kept(hold, host=side.reserve) for hold in closing), NOTHING)
                back = freed.usd if side.category is ErrorCategory.SPEND_CEILING else freed.tokens
                if side._replace(left=side.left + back).admits < 1:
                    book.refuse_unless_room(side, ask.what)
                held_by = closing
        return held_by

    def hold(self, ask: SendAsk, *, ledger: str | None, waited: str | None = None) -> str:
        """THE door a call's or a cell's hold opens through, which never waits: refused as `reading`
        reads it, held out (`HeldOut`) where only other holds fill the room it asks (a cell's first
        send is handed back to its phase; any other send waits in `room`), else taken in the one write that read it on
        the account, under its run's open cell or else its job, at the id its wait named (*waited*, `room`'s)."""
        hold_id = uuid.uuid4().hex if waited is None else waited

        def taken() -> tuple[tuple[Hold], None]:
            if self.reading(ask, money := self.money):
                raise HeldOut(ask.what)
            hold = Hold.account(
                hold_id,
                ask.bound.budget,
                parent=draws_on(self, money),
                key_source=ask.paid_by,
                resource=ask.label.kind,
                node=ask.label.node,
                ledger=ledger,
            )
            return (hold,), None

        self.charges.take(taken)
        if waited is not None:
            append_record(SendAdmitted(hold_id=waited))
        return hold_id

    def expected(self, ask: SendAsk) -> SendAsk:
        """*ask* at what it holds: its worst case, or with the cycle's `overshoot` on the mean its
        node's calls in this run billed, on each axis its bound bounds, never past it.
        A nested run holds by its root's switch, whose book it spends under."""
        if not self.root().standing().overshoot:
            return ask
        if (calls := self.money.by_node.get((self.hold_id, ask.label.node))) is None:
            return ask
        (usd, tokens), bound = calls.mean, ask.bound
        held = SendBound(
            input_tokens=0,
            output_tokens=None if bound.tokens is None else min(bound.tokens, tokens),
            usd=None if bound.usd is None else min(bound.usd, usd),
            unpriced=bound.unpriced,
        )
        return replace(ask, bound=held)

    def _past_cells(self, money: Money, bound: SendBound, parent: str) -> tuple[SendBound, SendBound]:
        """What *bound* asks of this book's purse, and of what it took of the coupon, past what each
        cell between *parent* and its job still holds: a cell's reservation stops a cell, never the
        estimate; on the coupon, only a cell drawing the coupon holds any of it."""
        purse = reserve = bound
        above = parent
        while above != self.hold_id:
            # A hold the book let go between them is an ended run's job: no send draws on it.
            if (cell := money.holds.get(above)) is None or cell.parent is None:
                raise RuntimeError(f"hold {parent} draws on no hold of job {self.hold_id}")
            if cell.resource is not None:
                purse = _past(purse, left := money.left(cell))
                reserve = _past(reserve, left) if draws_coupon(cell.key_source) else reserve
            above = cell.parent
        return purse, reserve

    def _levels(self, kind: TokenUsageKind) -> Iterator[tuple[SpendBook, TokenUsageKind]]:
        """This book and every book enclosing it, each with the kind it files *kind* as, where it
        binds; the root always, whose take of the coupon binds every send on the box's key."""
        book: SpendBook | None = self
        while book is not None:
            if book.binds(kind) or book.enclosing is None:
                yield book, kind
            if book.enclosing is not None:
                kind = book.nested_kind()
            book = book.enclosing

    def refuse_unless_room(self, side: _Side, what: str) -> NoReturn:
        """The refusal of *side*, in what the book reads at this refusing read."""
        if side.category is ErrorCategory.NO_RATE:
            raise self.unknown(self.count(), what)
        refusal = self._refusal(side, what)
        if side.reserve and not self._tiered(side):
            # What the account's other jobs hold of the coupon would admit it once they end, or nothing would.
            others = self.charges.money().held_back((self.hold_id,))
            beside = others.usd if side.category is ErrorCategory.SPEND_CEILING else others.tokens
            reason = LaunchRefusalReason.USED_UP
            if beside > 0 and side._replace(left=side.left + beside).admits >= 1:
                reason = LaunchRefusalReason.HELD
                refusal += f"; {budget_text(others, on=self.reserve)} held by your other running jobs"
            # Whether a key of the account's own would pay this send is not the book's to know.
            raise HostAllowanceExhaustedError(f"{refusal}.", reason=reason, provider=None)
        raise SendRefusedError(refusal, category=side.category)

    def refuse_unpriced(self, ask: SendAsk, kind: TokenUsageKind) -> None:
        priced = (self.binds(kind) and self.purse.usd is not None) or (
            draws_coupon(ask.paid_by) and self.reserve.usd is not None
        )
        if ask.bound.usd is not None or not priced:
            return
        raise _no_rate(ask.what, ask.bound.unpriced)

    def refuse_unbounded_replay(self, kind: TokenUsageKind, bound: Budget | None, what: str) -> None:
        """A replay whose price is unread meters at its *bound*; one holding no USD is refused at every level a
        dollar ceiling that prices replays binds it on, as a send no rate prices is: no coupon reads it."""
        if bound is not None and bound.usd is not None:
            return
        for book, filed_as in self._levels(kind):
            if METER_PRICES_REPLAYS[book.meters] and book.binds(filed_as) and book.purse.usd is not None:
                raise _no_rate(what, ())

    def unknown(self, count: SpendCount, what: str) -> SendRefusedError:
        """The refusal of *what* under a purse whose *count*, its calls out included, holds a figure nothing states."""
        said = count_text(count, CEILING_METER_LABELS[self.meters], on=self.purse)
        axis: MoneyAxis = "usd" if count.counted.plus(count.out).usd is None else "tokens"
        if None in (count.out.usd, count.out.tokens):
            said += "; a call still out holds no figure"
        return SendRefusedError(
            f"{what} was not sent: the {budget_text(self.purse)} {self._purse_words(axis)} cannot be enforced, since what it "
            f"counted is unknown ({said}). Lift the dollar cap and bound the run in tokens "
            "(`budget: {usd: unbounded, tokens: N}`); then resume.",
            category=ErrorCategory.NO_RATE,
        )

    def _purse_words(self, axis: MoneyAxis) -> str:
        own = axis in self._own(self.money).named
        return "budget this run joined its campaign with" if own else "campaign ceiling"

    def _tiered(self, side: _Side) -> bool:
        """Whether *side* is what one free launch may draw, reached, and never the account's allowance."""
        if self.tier is None or not side.reserve or side.category is not ErrorCategory.SPEND_CEILING:
            return False
        return usd_room(self.reserve.usd_amount - whole_run(Budget(usd=self.tier), self.meters).usd_amount) >= 0

    def _refusal(self, side: _Side, what: str) -> str:
        axis: MoneyAxis = "usd" if side.category is ErrorCategory.SPEND_CEILING else "tokens"
        limit = "this run took of the host's allowance" if side.reserve else self._purse_words(axis)
        limit = "one launch of a free account may spend" if self._tiered(side) else limit
        bounds = self.reserve if side.reserve else self.purse
        count = self.count(host=side.reserve)
        if side.category is ErrorCategory.SPEND_CEILING:
            # Only a bounded axis refuses, so the cap it names is set.
            cap = bounds.usd_amount
            left = bounds.less(count.counted, count.out)
            counted = count_text(count, CEILING_METER_LABELS["bill" if side.reserve else self.meters])
            out = f"{usd_text(count.out.usd)} in calls still out" if count.out.usd else ""
            said = ", ".join(filter(None, (counted, out)))
            said = said and f" ({said})"
            if left is None or usd_room(left.usd) <= 0 or side.each is None:
                return f"{what} was not sent: the {usd_text(cap)} {limit} is used up{said}"
            return (
                f"{what} was not sent: it may cost up to {usd_text(side.each)} and the "
                f"{usd_text(cap)} {limit} has {usd_text(left.usd)} left{said}"
            )
        if side.each is None:
            return f"{what}: nothing caps its reply, so it cannot run under a token ceiling"
        unread = f"{counted_tokens_text(count.unreported.tokens)} unreported, " if count.unreported.tokens != 0 else ""
        return (
            f"{what} holds {side.each:,} tokens while it is out, and the "
            f"{bounds.token_amount:,}-token {limit} holds {counted_tokens_text(count.billed.tokens)} spent, {unread}"
            f"{counted_tokens_text(count.out.tokens)} for calls out and {counted_tokens_text(count.set_aside.tokens)} set "
            "aside for the bench"
        )

    def set_aside(self, usd: float | None, tokens: int | None, *, paid_by: KeySource) -> None:
        """The bench's set-aside, a hold under the job on the key source its cells draw, so every
        door folds it and the coupon holds none of it for a run on the account's own keys."""
        aside = Budget(usd=usd, tokens=tokens)
        self.charges.file(
            Hold.account(self._aside_id, aside, parent=self.hold_id, key_source=paid_by, resource="bench")
        )

    def release_aside(self) -> None:
        if self._aside_id in self.money.open:
            self.charges.release(self._aside_id)

    def root_filing(self) -> RootFiling | None:
        """How the root files a send of this nested book: in the ROOT's round (the nested run binds
        its own), in its host's pass, at its spawned hold's kind (`money_fold.py::_filings`); ``None`` on a root book."""
        if self.enclosing is None:
            return None
        host = self.root_pass
        assert host is not None, "a nested book names its host's pass"
        return RootFiling(round=self.root_round, role=host.role, arm=host.arm.key)

    def file_replay(self, ledger: Path, *metered: tuple[ReplayPart, CallPrice, Budget | None]) -> None:
        """The price of each part of a replay its run filed on *ledger*, and the bound it meters at where that is
        unread: the account's book's alone."""
        at, on = self.charges.held_on(ledger), self.hold_id
        self.charges.file(
            *(ReplayMetered(replay_id=r.replay_id, hold_id=on, ledger=at, price=p, bound=b) for r, p, b in metered)
        )

    def prices_sends(self) -> bool:
        """Whether dollars bound its sends. A reserve of nothing needs no price: only the account's own keys send on it
        (`wallet.py::sending_key`)."""
        if self.purse.usd is not None or self.reserve.usd:
            return True
        return self.enclosing is not None and self.enclosing.prices_sends()


def _no_rate(what: str, unpriced: tuple[str, ...]) -> SendRefusedError:
    """THE refusal of what no rate bounds under a dollar ceiling: a send, or a replay whose price is unread."""
    on = f" on {', '.join(unpriced)}" if unpriced else ""
    return SendRefusedError(
        f"{what}: no rate bounds what it may cost{on}, so the dollar ceiling cannot be "
        "enforced for it and nothing was sent. Run it on a (provider, model) pair the rate "
        "table prices (`nodes.{node}.config`), or drop the dollar cap and bound the run in "
        "tokens (`budget: {usd: unbounded, tokens: N}`); then resume.",
        category=ErrorCategory.NO_RATE,
    )


def meter_replay(key: str, spent: Sequence[RecordedSpend], what: str, seconds: Mapping[str, float]) -> None:
    """A replay meters what its answer recorded, on its campaign's first reading of *key* alone, in one order: refused
    where a dollar ceiling cannot count it (a run no book admits meters none), then claimed, then filed, so a refusal
    leaves its key unclaimed and no line behind."""
    if campaign_priced(key):
        return
    if (book := bound_book()) is not None:
        for one in spent:
            if one.price.read == "unread":
                book.refuse_unbounded_replay(one.price.kind, one.bound, f"the replay of {what}")
    parts = [ReplayPart(replay_id=uuid.uuid4().hex, kind=one.price.kind) for one in spent]
    usage = (
        token_usage_record(
            node=one.node, usage=one.usage, duration_s=seconds.get(one.node, 0.0), money=part, served_by=one.served_by
        )
        for part, one in zip(parts, spent, strict=True)
    )
    if claim_replay(key, *usage) and spent and book is not None:
        metered = ((part, one.price, one.bound) for part, one in zip(parts, spent, strict=True))
        book.file_replay(bound_ledger("a replay").path, *metered)


def draws_on(book: SpendBook, money: Money) -> str:
    """The hold a new one under *book* draws on, as *money* stands: its run's open cell reservation, else its job's."""
    cell = None if (at := run_scope().reservation) is None else money.open.get(at)
    return cell.hold_id if cell is not None and cell.parent == book.hold_id else book.hold_id


def spend_counts(
    campaigns: CampaignStore, charges: ChargeBook, hop: CycleHop, meter: CeilingMeter
) -> tuple[SpendCount, SpendCount]:
    """This cycle's count, under the job holding it, and the count the caps bind on: the campaign's bills (a deleted
    cycle's banked), each unpriced one and each call out past its run's end at its hold's bound, and each claimed job's
    set-aside and calls out, once however many of its cycles a rebase claimed."""
    books = {
        cycle: SpendBook(
            charges=charges, hold_id=campaigns.claimer(cycle) or "", metered_on=campaigns.ledger(cycle), meters=meter
        )
        for cycle in {hop, *campaigns.campaign_cycle_hops(hop.campaign_id)}
    }
    # A cycle's claimer may be dead: its holds are read as its job stands.
    money = charges.money()
    counts = {cycle: book.count(money) for cycle, book in books.items()}
    parts = reduce(SpendCount.plus, {books[c].hold_id: n for c, n in counts.items()}.values())
    spent = money.filed_under(charges.held_on(campaigns.campaign_root_dir(hop.campaign_id))).metered(meter)
    return counts[hop], SpendCount.of(spent, parts.set_aside, parts.out)


def bound_book() -> SpendBook | None:
    return None if (book := run_scope().book) is None else held(book, SpendBook)


def require_spend_book(what: str) -> SpendBook:
    if (book := bound_book()) is None:
        raise RuntimeError(f"{what}: no spend book is bound, so no admitted ceiling bounds it")
    return book


def filed(ask: SendAsk) -> SendAsk:
    return replace(ask, label=CallLabel(ask.label.node, filed_kind(ask.label.kind)))


def reservation_left() -> SendBound:
    if run_scope().reservation is None:
        raise RuntimeError("no cell reservation is open to bound this send")
    money = (book := require_spend_book("a cell's reservation")).money
    room = money.left(money.holds[draws_on(book, money)]).budget
    return SendBound(
        input_tokens=0,
        output_tokens=0 if room.tokens is None else room.tokens,
        usd=0.0 if room.usd is None else room.usd,
    )


async def until_moved(book: SpendBook, ask: SendAsk, waits_on: tuple[Hold, ...]) -> None:
    """THE wait for room: until *book*'s reading of *ask* is no longer held out by *waits_on*
    (admitted, refused, or held out by another set) or the run's pause is pressed. Raises nothing:
    its caller's next read does. Every bill, release and hold is a write on the account's book,
    which rings it."""
    pause = run_scope().pause

    def moved() -> bool | None:
        if pause is not None and pause.pause_requested():
            return True
        try:
            return None if book.reading(ask, book.money) == waits_on else True
        except SendRefusedError, HostAllowanceExhaustedError:
            return True

    await Listening().until(moved, book.charges.path, *(() if pause is None else pause.rung_by))


async def room(ask: SendAsk, waited: str | None) -> str | None:
    """Until the door (`SpendBook.hold`) would admit *ask*, awaited BEFORE its send takes a
    ticket or a slot: a waiter holds none, so every hold it waits on closes without it. A node's
    send and a cell's resend wait here; a cell's first send held out is handed back to its scoring
    phase, which sends it again as its own calls land. Holds what `SpendBook.expected` reads. Files
    one `SendWaiting` per hold waited for and answers that hold's id, which its caller takes at
    `SpendBook.hold` and hands back here where the door held it out again (*waited*)."""
    if (book := bound_book()) is None:
        return waited
    ask = book.expected(filed(ask))
    pause = run_scope().pause
    while held_by := book.reading(ask, book.money):
        if waited is None:
            waited = uuid.uuid4().hex
            waits_on = tuple(WaitedOn(hold_id=h.hold_id, node=h.node, holds=h.bound) for h in held_by)
            append_record(SendWaiting(hold_id=waited, node=ask.label.node, kind=ask.label.kind, waits_on=waits_on))
        if pause is not None and pause.pause_requested():
            raise asyncio.CancelledError(f"{ask.what} room wait aborted")
        await _held(until_moved(book, ask, held_by), f"{ask.what} room")
    return waited


@contextmanager
def reserved(ask: SendAsk) -> Iterator[None]:
    """*ask*'s bound is the most the cell's nodes' caps let it cost: a hold its sends draw on,
    released at its exit."""
    book = require_spend_book(ask.label.node)
    bound_ledger(ask.label.node)
    cell = book.hold(filed(ask), ledger=None)
    try:
        with scoped(reservation=cell):
            yield
    finally:
        book.charges.release(cell)


class Billed(NamedTuple):
    usage: TokenAccount
    # Only what the reply SAID it billed, as said; ``call_price`` reads it, or our rate prices it.
    cost_usd: float | None
    served_by: str | None = None
    model: str | None = None
    node: str | None = None
    provider: str | None = None
    duration_s: float | None = None


class _Part(NamedTuple):
    part: Billed
    price: CallPrice
    tokens: int


class Admission:
    def __init__(self, book: SpendBook, ask: SendAsk, waited: str | None) -> None:
        self._ask = ask
        self._started = time.monotonic()
        self._sent_at = utcnow_iso()
        self._charges = book.charges
        # Its usage lands where the ledger was bound at admission, whatever a probe mutes after.
        self._ledger = bound_ledger(ask.label.node)
        self.closed = False
        # What the close booked (`close`).
        self.booked = Booked()
        self._hold_id = book.hold(book.expected(ask), ledger=self._charges.held_on(self._ledger.path), waited=waited)

    def _price(self, part: Billed) -> _Part:
        price = call_price(
            self._ask.label.kind,
            part.usage,
            model=part.model or self._ask.model,
            provider=part.provider or self._ask.provider,
            served_by=part.served_by,
            cost_usd=part.cost_usd,
            recorded=None,
        )
        return _Part(part, price, part.usage.input + part.usage.output)

    def close(self, outcome: SendOutcome) -> None:
        """Each part its reply billed; where it may have billed more than it reported (`SendOutcome.closed_unread`), one
        part at unknown, its hold kept at its bound."""
        reported = outcome.reported
        parts = [] if reported is None else [self._price(part) for part in reported.parts]
        unread = outcome.closed_unread
        priced = (*parts, *self._unread()) if unread else parts
        usd = None if unread else usd_sum(*(one.price.cost_usd for one in priced))
        booked = Booked((BankedSend(usd=usd, closed_unread=unread, bound=self._ask.bound.budget),))
        self._settled(priced, booked, refused=outcome.failure is ErrorCategory.KEY_REJECTED)

    def _unread(self) -> tuple[_Part]:
        ask = self._ask
        unread = CallPrice(kind=ask.label.kind, model=ask.model, provider=ask.provider, read="unread", usd=None)
        return (_Part(Billed(TokenAccount(), None), unread, 0),)

    def _settled(self, priced: Sequence[_Part], booked: Booked, *, refused: bool = False) -> None:
        # Every part is on the account, in one append, before any ledger write can raise.
        if self.closed:
            # A second close would close the hold twice and file a release nobody sent.
            raise RuntimeError(f"{self._ask.label.node}: an admission is closed once")
        self.closed = True
        self.booked = booked
        charged = [(one.price, one.tokens) for one in priced]
        bills = self._charges.settle(self._hold_id, self._ask.paid_by, charged, refused=refused)
        took = time.monotonic() - self._started
        usage = [
            token_usage_record(
                node=part.node or self._ask.label.node,
                usage=part.usage,
                duration_s=took if part.duration_s is None else part.duration_s,
                money=SentPart(hold_id=bill.hold_id, part=bill.part, kind=bill.price.kind),
                served_by=part.served_by,
                sent_at=self._sent_at,
            )
            for (part, *_), bill in zip(priced, bills, strict=True)
        ]
        if usage:
            self._ledger.append(*usage)


@contextmanager
def admitted(ask: SendAsk, waited: str | None = None) -> Iterator[Admission]:
    admission = Admission(require_spend_book(ask.label.node), filed(ask), waited)
    try:
        yield admission
    finally:
        # Left unclosed by a raise: whatever it sent, no one read what it billed.
        if not admission.closed:
            admission.close(UNREAD_SEND)
