import asyncio
import math
import re
import sys
import time
import uuid
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from functools import reduce
from pathlib import Path
from typing import NamedTuple, NoReturn

from pydantic import Field

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.money_fold import NO_MONEY, Money, unpriced_usd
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
    WaitedOn,
)
from promptpotter.domain.run_handles import PauseHandle
from promptpotter.domain.spend import (
    CYCLE_AXES,
    METER_KINDS,
    METER_PRICES_REPLAYS,
    MONEY_AXES,
    NOTHING,
    NOTHING_METERED,
    RESERVE_PER_CEILING,
    USD_RESOLUTION,
    Amount,
    Budget,
    CeilingMeter,
    KeySource,
    MeterAmount,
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
    claim_campaign_price,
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


def summed(bounds: Sequence[SendBound]) -> SendBound:
    """Several sends under one hold: an axis one of them is unbounded on is unbounded for all."""
    return SendBound(
        input_tokens=sum(each.input_tokens for each in bounds),
        output_tokens=tokens_sum(*(each.output_tokens for each in bounds)),
        usd=usd_sum(*(each.usd for each in bounds)),
        unpriced=tuple(dict.fromkeys(name for each in bounds for name in each.unpriced)),
    )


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
    # Never a timeout: the provider may still be generating, and a resend is a second bill. A grader's ask alone is
    # asked once more after one (`scoring/replies.py::answered`): its call is small, and a resume buys it again.
    resendable: bool = False
    detail: str = ""
    headers: object | None = None
    # Said with ``PARAMETER_REFUSED`` alone: the request parameter whose value the endpoint refused.
    refused_parameter: str | None = None
    status: int | None = None
    # A reply carrying the answer came back, whatever it reported.
    answered: bool = False

    @property
    def unanswered(self) -> bool:
        """It left and may have billed, its bill unread, and no answer came back: what its cell counts."""
        return self.closed_unread and not self.answered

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
    reported = None if bill is None else ReportedSpend((bill,))
    return SendOutcome(sent=True, may_have_billed=True, reported=reported, answered=True)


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
        answered=200 <= status < 300 or status in answered_on,
    )


# Sends asked together, each at the key that pays it; and what they ask of a book's share, and of its reserve of the
# coupon, ``None`` where the box's key pays none of them.
type Paid = Sequence[tuple[SendBound, KeySource]]
type Asks = tuple[SendBound, SendBound | None]


def _past(bound: SendBound, left: Amount) -> SendBound:
    usd, tokens, room = bound.usd, bound.tokens, left.budget
    if usd is not None and room.usd is not None:
        usd = max(0.0, usd - room.usd)
    if tokens is not None and room.tokens is not None:
        tokens = max(0, tokens - room.tokens)
    return SendBound(input_tokens=0, output_tokens=tokens, usd=usd, unpriced=bound.unpriced)


def _admits(left: float, each: float | None, reserve: bool) -> int:
    """The ceiling admits while any of it is left, read at `USD_RESOLUTION`, so a run stops AT its cap;
    the reserve is what bounds the calls out when it is reached."""
    left = usd_room(left)
    n = 0 if each is None or left < 0 else sys.maxsize if each <= 0 else int((left + USD_RESOLUTION) / each)
    return n if reserve or each is None or left <= 0 else max(n, 1)


# Each axis's refusal, the dollars first.
_CEILINGS = ((ErrorCategory.SPEND_CEILING, "usd"), (ErrorCategory.TOKEN_CEILING, "tokens"))


class _Side(NamedTuple):
    """One bounded axis of a share or a reserve, as a door reads it for one send."""

    category: ErrorCategory
    reserve: bool
    # Whether settled spend leaves nothing, as the stop read (`SpendBook.exhausted`) reads it; what it leaves past the
    # holds out too.
    gone: bool
    left: float
    ask: SendBound

    @property
    def each(self) -> float | None:
        axes = {ErrorCategory.SPEND_CEILING: self.ask.usd, ErrorCategory.TOKEN_CEILING: self.ask.tokens}
        return axes.get(self.category)

    @property
    def admits(self) -> int:
        """None where settled room is gone; any where the send asks nothing past the hold it draws on."""
        if self.each is None or self.gone:
            return 0
        return sys.maxsize if self.each <= 0 else _admits(self.left, self.each, self.reserve)


class HeldOut(Exception):  # noqa: N818 - a signal, never an error: no refusal and no `ErrorCategory`
    """Other sends' holds took the room a send's wait read: its site gives back its ticket and
    slots, and waits again where its wait lives (`room` for a node's send or a cell's resend; a
    cell's first send is handed back to its scoring phase, read by `scoring/walk.py::held_out`)."""


class LiveCycle(NamedTuple):
    campaigns: CampaignStore
    hop: CycleHop

    def standing(self) -> Budget:
        return self.campaigns.read_standing_budget(self.hop).budget

    def overshoot(self) -> bool:
        return self.campaigns.read_standing_budget(self.hop).overshoot

    def share(self, job_id: str) -> Budget:
        """*job_id*'s claim of its campaign's ceiling, which a reshare moves."""
        claim = self.campaigns.claim(self.hop, job_id)
        if claim is None:
            raise RuntimeError(f"no claim of {self.hop} was filed before its book opened")
        return claim.bound


_NO_BOUND = Budget()


class SpendBook:
    """A job's sends counted on the ledger it meters, off the one fold of money, and its admission
    read at each send: its share off its claim of that ledger's cycle, its reserve off its job's
    hold, both on the account's book."""

    def __init__(
        self,
        *,
        charges: ChargeBook,
        hold_id: str,
        metered_on: Path | None,
        meters: CeilingMeter,
        declared: Budget = _NO_BOUND,
        share: Budget | LiveCycle = _NO_BOUND,
        headroom: Budget = _NO_BOUND,
        opened: float = 0.0,
        cycle: LiveCycle | None = None,
    ) -> None:
        self.charges = charges
        # The job's hold every call and cell of this book draws on.
        self.hold_id = hold_id
        # The cycle's ledger its share meters, with its L4 inner cycles' (`Money.filed`); ``None`` meters what its
        # job's hold drew.
        self.metered_on = metered_on
        self.meters = meters
        self.declared = declared.only(CYCLE_AXES)
        self.share = share
        # What the coupon admits on an axis the job's hold leaves unbounded: a paid call's.
        self.headroom = headroom
        self.cycle = cycle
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
        self._fitted: tuple[Money, dict[tuple[SendBound, str, TokenUsageKind, KeySource], int]] = (NO_MONEY, {})

    @property
    def money(self) -> Money:
        """The account's lines folded, no job's liveness asked: a book reads its own job's hold tree alone, and
        `Money.leased` drops only other jobs' holds, which it never counts, so leasing could free no room here. Were
        its own job read dead, its holds would still count out: never more room than the leased read."""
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

    def _spent(self, money: Money, *, host: bool) -> tuple[Amount, float | None]:
        """What the share counts as billed, its run's sends' and an earlier run's on its cycle (*host*: the reserve, what
        was drawn under its job's hold, on whichever cycle), and the USD their unread replays and unpriced bills may
        have cost, ``None`` on the share where nothing bounds one of them."""
        if host or self.metered_on is None:
            drawn = money.drawn_under(self.hold_id, host=host)
            mine = (h for h in money.unpriced if (kind := self._filed(money, h)) is not None and self.binds(kind))
            bounded = host or unpriced_usd(mine) is not None
            return Amount(drawn.sent_usd, drawn.used_tokens), drawn.unreported_usd if bounded else None
        filed = money.filings_under(self.charges.held_on(self.metered_on)).metered[self.meters]
        return filed.billed, filed.unreported_usd

    def _holds_out(self, money: Money, *, host: bool) -> Iterator[Hold]:
        """The calls and cells out under its live job, on the share those it meters."""
        for hold in money.open.values():
            if hold.parent != self.hold_id or hold.hold_id == self._aside_id:
                continue
            # A send its closed job left open ended with no bill: it costs nothing.
            if not money.holding(hold.hold_id):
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
            and money.holding(hold.hold_id)
        )

    def count(self, money: Money | None = None, *, host: bool = False) -> SpendCount:
        """THE share's (*host*: the reserve's) count, by part, as every door serves it."""
        money = self.money if money is None else money
        billed, unreported = self._spent(money, host=host)
        holds = self._holds_out(money, host=host)

        def held(hold: Hold) -> MeterAmount:
            """On the share a hold filed at no figure is unknown, never what is out under it; a spawned job names none."""
            kept, bound = MeterAmount.of(money.kept(hold, host=host)), hold.bound
            if host or hold.spawned:
                return kept
            return MeterAmount(
                usd=None if bound.usd is None else kept.usd, tokens=None if bound.tokens is None else kept.tokens
            )

        aside = money.open.get(self._aside_id)
        return SpendCount(
            billed=MeterAmount.of(billed),
            unreported=MeterAmount(usd=unreported, tokens=0),
            set_aside=NOTHING_METERED if aside is None else held(aside),
            out=reduce(MeterAmount.plus, map(held, holds), NOTHING_METERED),
        )

    @property
    def _aside_id(self) -> str:
        return f"{self.hold_id}:set-aside"

    # Each read live: a running change moves the cycle's standing record and the job's hold.
    @property
    def budget(self) -> Budget:
        if self.cycle is None:
            return self.declared
        return self.declared.over(self.cycle.standing())

    @property
    def allotment(self) -> Budget:
        share = self.share if isinstance(self.share, Budget) else self.share.share(self.hold_id)
        return share.only(MONEY_AXES)

    @property
    def reserve(self) -> Budget:
        return self.headroom.over(self.money.holds[self.hold_id].bound)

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
        """The share spent by what settled: a call still out stops nothing, and an unknown count refuses the next
        send in its own words (`unknown`)."""
        share = self.allotment
        if (share.usd is None and share.tokens is None) or (left := share.less(self.count().counted)) is None:
            return None
        # The reserve is not asked: a run on the account's own keys outlives its coupon, and a
        # send on the box's key past it is refused where it is held (`reading`).
        return next((category for category, axis in _CEILINGS if axis in left.run_out), None)

    def _room(self, money: Money, asks: Asks) -> Iterator[_Side]:
        """The campaign's share binds every send it meters; the coupon's reserve every one on the
        box's key."""
        sides = []
        for reserve, limit, ask in ((False, self.allotment, asks[0]), (True, self.reserve, asks[1])):
            if ask is None or (limit.usd is None and limit.tokens is None):
                continue
            count = self.count(money, host=reserve)
            settled, left = limit.less(count.counted), limit.less(count.counted, count.out)
            if settled is None or left is None:
                yield _Side(ErrorCategory.NO_RATE, reserve, True, 0.0, ask)
            else:
                sides.append((reserve, settled.run_out, left, ask))
        for category, axis in _CEILINGS:
            for reserve, out, left, ask in sides:
                if (room := getattr(left, axis)) < math.inf:
                    yield _Side(category, reserve, axis in out, room, ask)

    # These two plan cells alone, on what the cell's connector declares pays it.
    def fits(self, bound: SendBound, *, paid_by: KeySource, kind: TokenUsageKind) -> int:
        """The least that every level `reading` refuses on admits, each share binding only a kind it meters. This
        book's own holds of *kind* are the caller's to count, so no level counts them, an enclosing one included."""
        money = self.money
        # The fold hands one view until a line lands, so the view itself is the version.
        if money is not self._fitted[0]:
            self._fitted = (money, {})
        fitted, parent = self._fitted[1], draws_on(self, money)
        if (known := fitted.get(asked := (bound, parent, kind, paid_by))) is not None:
            return known
        own = {h for h, o in money.open.items() if (o.parent, o.resource) == (self.hold_id, kind)} - {self._aside_id}
        beside = money._replace(open={h: o for h, o in money.open.items() if h not in own})
        fitted[asked] = min(
            (
                side.admits
                for book, filed_as in self._levels(kind)
                for side in book._room(beside, book._past_cells(beside, [(bound, paid_by)], parent))
                if side.reserve or book.binds(filed_as)
            ),
            default=sys.maxsize,
        )
        return fitted[asked]

    def reading(self, sends: Paid, label: CallLabel, *, what: str) -> tuple[Hold, ...]:
        """THE read of one send, or of several asked together, the door, its wait and a phase's stall ask, at every level it
        binds on. Admits (``()``) a send asking nothing past the hold it draws on, whatever settled since, or fitting past the holds
        out; where it would fit once the sends out close (`_closing`), answers those, which it waits on;
        else raises the refusal: what settled, or stands until a run moves, leaves it no room. A send
        asking past its cell's reservation holds that cell while it waits, so it is refused."""
        money = self.money
        return self._reading(money, draws_on(self, money), sends, label, what)

    def _reading(self, money: Money, parent: str, sends: Paid, label: CallLabel, what: str) -> tuple[Hold, ...]:
        held_by: tuple[Hold, ...] = ()
        for book, kind in self._levels(label.kind):
            for bound, paid_by in sends:
                book.refuse_unpriced(bound, kind, what, paid_by)
            for side in book._room(money, book._past_cells(money, sends, parent)):
                if side.admits >= 1 or not (side.reserve or book.binds(kind)):
                    continue
                # Its hold was admitted: what settled since, a sibling's bill past its own hold, takes none of it back.
                if parent != self.hold_id and side.each is not None and side.each <= 0:
                    continue
                closing = book._closing(money, host=side.reserve) if parent == self.hold_id else ()
                freed = reduce(Amount.plus, (money.kept(hold, host=side.reserve) for hold in closing), NOTHING)
                back = freed.usd if side.category is ErrorCategory.SPEND_CEILING else freed.tokens
                if side._replace(left=side.left + back).admits < 1:
                    book.refuse_unless_room(side, what)
                held_by = closing
        return held_by

    def hold(
        self,
        bound: SendBound,
        label: CallLabel,
        *,
        what: str,
        paid_by: KeySource,
        ledger: str | None,
        waited: str | None = None,
    ) -> str:
        """THE door a call's or a cell's hold opens through, which never waits: refused as `reading`
        reads it, held out (`HeldOut`) where only other holds fill the room it asks (a cell's first
        send is handed back to its phase; any other send waits in `room`), else one write on the
        account, under its run's open cell or else its job, at the id its wait named (*waited*, `room`'s)."""
        (held,) = self.holds([(bound, paid_by)], label, what=what, ledger=ledger, waited=waited)
        return held

    def holds(
        self, sends: Paid, label: CallLabel, *, what: str, ledger: str | None, waited: str | None = None
    ) -> list[str]:
        """`hold` for several sends at once, admitted on their sum, of the coupon on what the box's key pays of it, and
        filed in one write, a hold for each: what one of them bills past its own takes no room another was admitted at.
        *waited* names the first."""
        parent, line = draws_on(self, money := self.money), run_scope().cell_line
        if self._reading(money, parent, sends, label, what):
            raise HeldOut(what)
        ids = [uuid.uuid4().hex for _ in sends]
        if waited is not None:
            ids[0] = waited
        self.charges.file(
            *(
                Hold.account(
                    hold_id,
                    bound.budget,
                    parent=parent,
                    key_source=paid_by,
                    resource=label.kind,
                    node=label.node,
                    ledger=ledger,
                    cell=None if ledger is None or line is None else line.id,
                )
                for hold_id, (bound, paid_by) in zip(ids, sends, strict=True)
            )
        )
        if waited is not None:
            append_record(SendAdmitted(hold_id=waited))
        return ids

    def expected(self, bound: SendBound, node: str) -> SendBound:
        """What a call of *node* holds: under a hold it draws on, what that hold was taken for, so nothing billed since
        moves it; else its worst case *bound*, or with the cycle's `overshoot` on the mean its node's calls in this
        run billed. Never past *bound*, on each axis it bounds. A nested run holds by its root's switch, whose book it
        spends under."""
        if (on := draws_on(self, money := self.money)) != self.hold_id:
            usd, tokens = money.holds[on].bound.usd, money.holds[on].bound.tokens
        else:
            cycle = self.root().cycle
            if cycle is None or not cycle.overshoot():
                return bound
            if (calls := money.by_node.get((self.hold_id, node))) is None:
                return bound
            usd, tokens = calls.mean
        return SendBound(
            input_tokens=0,
            output_tokens=bound.tokens if bound.tokens is None or tokens is None else min(bound.tokens, tokens),
            usd=bound.usd if bound.usd is None or usd is None else min(bound.usd, usd),
            unpriced=bound.unpriced,
        )

    def _past_cells(self, money: Money, sends: Paid, parent: str) -> Asks:
        """What *sends* ask of this book past what each cell between *parent* and its job still
        holds: a cell's reservation stops a cell, never the estimate; on the reserve, only a cell
        drawing the coupon holds any of it."""
        hosted = [bound for bound, paid_by in sends if draws_coupon(paid_by)]
        share, reserve = summed([bound for bound, _ in sends]), summed(hosted) if hosted else None
        above = parent
        while above != self.hold_id:
            # A hold the book let go between them is an ended run's job: no send draws on it.
            if (cell := money.holds.get(above)) is None or cell.parent is None:
                raise RuntimeError(f"hold {parent} draws on no hold of job {self.hold_id}")
            if cell.resource is not None:
                share = _past(share, left := money.left(cell))
                reserve = _past(reserve, left) if reserve and draws_coupon(cell.key_source) else reserve
            above = cell.parent
        return share, reserve

    def _levels(self, kind: TokenUsageKind) -> Iterator[tuple[SpendBook, TokenUsageKind]]:
        """This book and every book enclosing it, each with the kind it files *kind* as, where it
        binds; the root always, whose reserve binds every send on the box's key."""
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
        refusal = self._refusal(side.category, side.reserve, side.ask, what)
        if side.reserve and not self.reserve_is_own():
            # Whether a key of the account's own would pay this send is not the book's to know.
            raise HostAllowanceExhaustedError(f"{refusal}.", reason=LaunchRefusalReason.USED_UP, provider=None)
        raise SendRefusedError(refusal, category=side.category)

    def refuse_unpriced(self, bound: SendBound, kind: TokenUsageKind, what: str, paid_by: KeySource) -> None:
        priced = (self.binds(kind) and self.allotment.usd is not None) or (
            draws_coupon(paid_by) and self.reserve.usd is not None
        )
        if bound.usd is not None or not priced:
            return
        raise _no_rate(what, bound.unpriced)

    def refuse_unbounded_replay(self, kind: TokenUsageKind, bound: Budget | None, what: str) -> None:
        """A replay whose price is unread meters at its *bound*; one holding no USD is refused at every level a
        dollar ceiling that prices replays binds it on, as a send no rate prices is: no wallet's reserve reads it."""
        if bound is not None and bound.usd is not None:
            return
        for book, filed_as in self._levels(kind):
            if METER_PRICES_REPLAYS[book.meters] and book.binds(filed_as) and book.allotment.usd is not None:
                raise _no_rate(what, ())

    def unknown(self, count: SpendCount, what: str) -> SendRefusedError:
        """The refusal of *what* under a share whose *count*, its calls out included, holds a figure nothing states."""
        on = "its job's hold" if self.metered_on is None else self.charges.held_on(self.metered_on)
        said = count_text(count, CEILING_METER_LABELS[self.meters], on=self.allotment)
        if None in (count.out.usd, count.out.tokens):
            said += "; a call still out holds no figure"
        return SendRefusedError(
            f"{what} was not sent: the {budget_text(self.allotment)} cycle's share of the campaign ceiling cannot be "
            f"enforced, since what {on} counted is unknown ({said}). Lift the dollar cap and bound the run in tokens "
            "(`budget: {usd: unbounded, tokens: N}`); then resume.",
            category=ErrorCategory.NO_RATE,
        )

    def _refusal(self, category: ErrorCategory, reserve: bool, each: SendBound, what: str) -> str:
        limit = (
            "cycle's share of the campaign ceiling"
            if not reserve
            else f"reserve the host's allowance holds for this run, {RESERVE_PER_CEILING} times "
            "its share of the campaign ceiling,"
            if self.reserve_is_own()
            else "this run's reserve of the host's allowance, beside sends on the account's own keys,"
        )
        bounds = self.reserve if reserve else self.allotment
        count = self.count(host=reserve)
        if category is ErrorCategory.SPEND_CEILING:
            # Only a bounded axis refuses, so the cap it names is set.
            cap = bounds.usd_amount
            left = bounds.less(count.counted, count.out)
            counted = count_text(count, CEILING_METER_LABELS["bill" if reserve else self.meters])
            out = f"{usd_text(count.out.usd)} in calls still out" if count.out.usd else ""
            said = ", ".join(filter(None, (counted, out)))
            if left is None or usd_room(left.usd) <= 0 or each.usd is None:
                return f"{what} was not sent: the {usd_text(cap)} {limit} is used up ({said})"
            return (
                f"{what} was not sent: it may cost up to {usd_text(each.usd)} and the "
                f"{usd_text(cap)} {limit} has {usd_text(left.usd)} left ({said})"
            )
        if each.tokens is None:
            return f"{what}: nothing caps its reply, so it cannot run under a token ceiling"
        return (
            f"{what} holds {each.tokens:,} tokens while it is out, and the "
            f"{bounds.token_amount:,}-token {limit} holds {counted_tokens_text(count.billed.tokens)} spent, "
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
        its own), in its host's pass, at its spawned hold's kind (`MoneyFold._filings`); ``None`` on a root book."""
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
        if self.allotment.usd is not None or self.reserve.usd is not None:
            return True
        return self.enclosing is not None and self.enclosing.prices_sends()

    def reserve_is_own(self) -> bool:
        """The reserve holds `RESERVE_PER_CEILING` times the cycle's share on an axis the share
        bounds: the run's ceiling sized it, not the allowance's room, so past it is past its own."""
        share, held = self.allotment, self.reserve
        return any(
            (cap := getattr(share, axis)) is not None
            and (kept := getattr(held, axis)) is not None
            and kept >= RESERVE_PER_CEILING * cap
            for axis in MONEY_AXES
        )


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
    if claim_campaign_price(key, *usage) and spent and book is not None:
        metered = ((part, one.price, one.bound) for part, one in zip(parts, spent, strict=True))
        book.file_replay(bound_ledger("a replay").path, *metered)


def draws_on(book: SpendBook, money: Money) -> str:
    """The hold a new one under *book* draws on, as *money* stands: its run's cell reservation,
    else its job's; a cell the book no longer names is none of its, so its job's end decides."""
    cell = None if (at := run_scope().reservation) is None else money.holds.get(at)
    return cell.hold_id if cell is not None and cell.parent == book.hold_id else book.hold_id


def spend_counts(
    campaigns: CampaignStore, charges: ChargeBook, hop: CycleHop, meter: CeilingMeter
) -> tuple[SpendCount, SpendCount]:
    """This cycle's count, under the job holding it, and the count the caps bind on: the
    campaign's bills (a deleted cycle's banked), each unpriced one at its hold's bound, and each
    claimed job's set-aside and calls out, once however many of its cycles a rebase claimed."""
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
    return counts[hop], campaigns.metered_spend(hop.campaign_id, meter).beside(parts.set_aside, parts.out)


def bound_book() -> SpendBook | None:
    return None if (book := run_scope().book) is None else held(book, SpendBook)


def require_spend_book(what: str) -> SpendBook:
    if (book := bound_book()) is None:
        raise RuntimeError(f"{what}: no spend book is bound, so no admitted ceiling bounds it")
    return book


def cell_unread_sends() -> int:
    if (line := run_scope().cell_line) is None:
        raise RuntimeError("no cell is being measured to count the sends of")
    return line.unread_sends()


def filed(label: CallLabel) -> CallLabel:
    return CallLabel(label.node, filed_kind(label.kind))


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


async def until_moved(
    book: SpendBook, sends: Paid, label: CallLabel, *, what: str, waits_on: tuple[Hold, ...], pause: PauseHandle | None
) -> None:
    """THE wait for room: until *book*'s reading of *sends* is no longer held out by *waits_on*
    (admitted, refused, or held out by another set) or *pause* is pressed. Raises nothing: its
    caller's next read does. Every bill, release and hold is a write on the account's book, which
    rings it."""

    def moved() -> bool | None:
        if pause is not None and pause.pause_requested():
            return True
        try:
            return None if book.reading(sends, label, what=what) == waits_on else True
        except SendRefusedError, HostAllowanceExhaustedError:
            return True

    await Listening().until(moved, book.charges.path, *(() if pause is None else pause.rung_by))


def asked_of(label: CallLabel, bound: SendBound) -> SendBound:
    """What a send of *bound* holds (`SpendBook.expected`), asked once a send: its wait and its door read this one."""
    return bound if (book := bound_book()) is None else book.expected(bound, filed(label).node)


async def room(label: CallLabel, asked: Paid, *, model: str | None, waited: str | None = None) -> str | None:
    """Until the door (`SpendBook.hold`) would admit *asked* (`asked_of`), awaited BEFORE its send takes a
    ticket or a slot: a waiter holds none, so every hold it waits on closes without it. A node's
    send and a cell's resend wait here; a cell's first send held out is handed back to its scoring
    phase, which sends it again as its own calls land. Files one `SendWaiting` per hold waited for
    and answers that hold's id, which its caller takes at `SpendBook.hold` and hands back here
    where the door held it out again (*waited*)."""
    label = filed(label)
    if (book := bound_book()) is None:
        return waited
    what = f"{label.node} on {model}" if model else label.node
    pause = run_scope().pause
    while held_by := book.reading(asked, label, what=what):
        if waited is None:
            waited = uuid.uuid4().hex
            waits_on = tuple(WaitedOn(hold_id=h.hold_id, node=h.node, holds=h.bound) for h in held_by)
            append_record(SendWaiting(hold_id=waited, node=label.node, kind=label.kind, waits_on=waits_on))
        if pause is not None and pause.pause_requested():
            raise asyncio.CancelledError(f"{what} room wait aborted")
        moved = until_moved(book, asked, label, what=what, waits_on=held_by, pause=pause)
        await _held(moved, f"{what} room")
    return waited


@contextmanager
def reserved(label: CallLabel, bound: SendBound, *, paid_by: KeySource) -> Iterator[None]:
    """``bound`` is the most the cell's nodes' caps let it cost: a hold its sends draw on,
    released at its exit."""
    label = filed(label)
    book = require_spend_book(label.node)
    bound_ledger(label.node)
    cell = book.hold(bound, label, what=label.node, paid_by=paid_by, ledger=None)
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
    def __init__(
        self,
        book: SpendBook,
        label: CallLabel,
        bound: SendBound,
        *,
        model: str | None,
        provider: str | None,
        paid_by: KeySource,
        asked: SendBound | None = None,
        waited: str | None = None,
    ) -> None:
        """*asked*: what its wait (`room`) was admitted at; a send that never waits asks it here."""
        self._book = book
        self._label = label
        self._bound = bound.budget
        self._paid_by = paid_by
        self._model = model
        self._provider = provider
        self._started = time.monotonic()
        self._sent_at = utcnow_iso()
        self._charges = book.charges
        # Its usage lands where the ledger was bound at admission, whatever a probe mutes after.
        self._ledger = bound_ledger(label.node)
        self.closed = False
        # What the close booked (`close`).
        self.booked = Booked()
        what = f"{label.node} on {model}" if model else label.node
        self._hold_id = book.hold(
            book.expected(bound, label.node) if asked is None else asked,
            label,
            what=what,
            paid_by=paid_by,
            ledger=self._charges.held_on(self._ledger.path),
            waited=waited,
        )

    def _price(self, part: Billed) -> _Part:
        price = call_price(
            self._label.kind,
            part.usage,
            model=part.model or self._model,
            provider=part.provider or self._provider,
            served_by=part.served_by,
            cost_usd=part.cost_usd,
            recorded=None,
        )
        return _Part(part, price, part.usage.input + part.usage.output)

    def close(self, outcome: SendOutcome) -> None:
        """Each part its reply billed; a bill it says no one read (`ReportedSpend.unread`) closes
        at unknown, its hold kept at its bound. A send whose reply reports nothing closes at no
        cost on the book, and books unknown where it may have billed (`SendOutcome.closed_unread`); its
        close says whether it left and no answer came back (`SendOutcome.unanswered`)."""
        reported = outcome.reported
        parts = [] if reported is None else [self._price(part) for part in reported.parts]
        priced = (*parts, *self._unread()) if reported and reported.unread else parts
        unread = outcome.closed_unread
        usd = None if unread else usd_sum(*(one.price.cost_usd for one in priced))
        if self.closed:
            # A second close would close the hold twice and file a release nobody sent.
            raise RuntimeError(f"{self._label.node}: an admission is closed once")
        self.closed = True
        self.booked = Booked((BankedSend(usd=usd, closed_unread=unread, bound=self._bound),))
        # Every part is on the account, in one append, before any ledger write can raise.
        billed = [(one.price, one.tokens) for one in priced]
        bills = self._charges.settle(self._hold_id, self._paid_by, billed, unanswered=outcome.unanswered)
        took = time.monotonic() - self._started
        usage = [
            token_usage_record(
                node=part.node or self._label.node,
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

    def _unread(self) -> tuple[_Part]:
        unread = CallPrice(kind=self._label.kind, model=self._model, provider=self._provider, read="unread", usd=None)
        return (_Part(Billed(TokenAccount(), None), unread, 0),)


@contextmanager
def admitted(
    label: CallLabel,
    bound: SendBound,
    *,
    model: str | None,
    provider: str | None,
    paid_by: KeySource,
    asked: SendBound | None = None,
    waited: str | None = None,
) -> Iterator[Admission]:
    label = filed(label)
    book = require_spend_book(label.node)
    admission = Admission(
        book, label, bound, model=model, provider=provider, paid_by=paid_by, asked=asked, waited=waited
    )
    try:
        yield admission
    finally:
        # Left unclosed by a raise: whatever it sent, no one read what it billed.
        if not admission.closed:
            admission.close(UNREAD_SEND)
