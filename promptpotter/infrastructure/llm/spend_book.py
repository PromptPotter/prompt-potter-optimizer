from __future__ import annotations

import re
import sys
import time
import uuid
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from functools import reduce
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.money_fold import Money, still_held
from promptpotter.domain.money_text import CEILING_METER_LABELS, count_text, usd_text
from promptpotter.domain.pipeline_params import PARAM_SCOPE_KEYS
from promptpotter.domain.records.money import (
    Bill,
    CallPrice,
    Hold,
    RootFiling,
    SentPart,
)
from promptpotter.domain.spend import (
    CYCLE_AXES,
    METER_KINDS,
    METER_PRICES_REPLAYS,
    MONEY_AXES,
    NOTHING_PAID,
    RESERVE_PER_CEILING,
    Budget,
    CeilingMeter,
    KeySource,
    Remainder,
    SpendCount,
    TokenAccount,
    TokenUsageKind,
    UserSpend,
    draws_coupon,
)
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.telemetry import (
    billing_ledger,
    call_price,
    campaign_priced,
    filed_kind,
    token_usage_record,
)
from promptpotter.infrastructure.run_scope import held, run_scope, scoped
from promptpotter.infrastructure.store.read_model import replays_metered
from promptpotter.infrastructure.store.wallet_store import ChargeBook
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import (
    ErrorCategory,
    HostAllowanceExhaustedError,
    LaunchRefusalReason,
    SendRefusedError,
    is_provider_credit_refusal,
)

if TYPE_CHECKING:
    from promptpotter.infrastructure.store.campaign_store import CampaignStore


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


# Tokens a provider may add around a request's own text: chat-template markers, a rendered schema.
FRAMING_TOKENS = 512


class ReportedSpend(NamedTuple):
    """The parts a send's reply billed; *unread* where an attempt inside it left and reported
    nothing, whose bill no one read."""

    parts: tuple[Billed, ...]
    unread: bool = False


class SendOutcome(NamedTuple):
    sent: bool
    may_have_billed: bool
    reported: ReportedSpend | None = None
    failure: ErrorCategory | None = None
    # Never a timeout: the provider may still be generating, and a resend is a second bill.
    resendable: bool = False
    detail: str = ""
    headers: object | None = None
    # Said with ``PARAMETER_REFUSED`` alone: the request parameter whose value the endpoint refused.
    refused_parameter: str | None = None
    status: int | None = None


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
    if 400 <= status < 500 and status != 408:
        named = (key for key, pattern in _NAMED_PARAMETER.items() if pattern.search(said))
        if (parameter := next(named, None)) is not None:
            return ErrorCategory.PARAMETER_REFUSED, parameter
        return ErrorCategory.CLIENT, None
    return ErrorCategory.SERVER, None


def answered(bill: Billed | None) -> SendOutcome:
    return SendOutcome(
        sent=True, may_have_billed=True, reported=None if bill is None else ReportedSpend((bill,))
    )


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


def _times(left: float, each: float | None) -> int:
    if each is None or left < 0:
        return 0
    if each <= 0:
        return sys.maxsize
    return int(left / each)


# What one send asks of a book's share, and of its reserve of the coupon.
type Asks = tuple[SendBound, SendBound]


def _past(bound: SendBound, left: Remainder) -> SendBound:
    usd, tokens, room = bound.usd, bound.tokens, left.budget
    if usd is not None and room.usd is not None:
        usd = max(0.0, usd - room.usd)
    if tokens is not None and room.tokens is not None:
        tokens = max(0, tokens - room.tokens)
    return SendBound(input_tokens=0, output_tokens=tokens, usd=usd, unpriced=bound.unpriced)


def _admits(left: float, each: float | None, reserve: bool) -> int:
    """The ceiling admits while any of it is left, so a run stops AT its cap; the reserve is what
    bounds the calls out when it is reached."""
    n = _times(left, each)
    return n if reserve or each is None or left <= 0 else max(n, 1)


class LiveCycle(NamedTuple):
    """The cycle a live book re-reads at each send, through its store."""

    campaigns: CampaignStore
    hop: CycleHop

    def standing(self) -> Budget:
        return self.campaigns.read_standing_budget(self.hop).budget

    def overshoot(self) -> bool:
        return self.campaigns.read_standing_budget(self.hop).overshoot

    def share(self, job_id: str) -> Budget:
        """The most the cycle may have metered of its campaign's ceiling, which a reshare moves:
        *job_id*'s claim of it on the account's book."""
        claim = self.campaigns.claim(self.hop, job_id)
        if claim is None:
            raise RuntimeError(f"no claim of {self.hop} was filed before its book opened")
        return claim.bound


_NO_BOUND = Budget()


class SpendBook:
    """A job's sends counted on the ledger it meters, read off the one fold of money
    (`money_fold.Money`), and a run's admission read at each send: its share off its claim of that
    ledger's cycle, its reserve off its job's hold, both on the account's book. A cycle no run
    holds is counted by a book admitting nothing (`spend_counts`)."""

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
        # The cycle's ledger its share meters, with its L4 inner cycles' (`Money.filed`,
        # `replays_metered`); ``None`` meters what its job's hold drew.
        self.metered_on = metered_on
        self.meters = meters
        # The launch's own axis (`wall_clock_s`); money binds on the share and the reserve.
        self.declared = declared.only(CYCLE_AXES)
        self.share = share
        # What the coupon admits on an axis the job's hold leaves unbounded: a paid call's.
        self.headroom = headroom
        self.cycle = cycle
        # The launch's ``time.monotonic()``: a book re-armed mid-launch keeps its clock.
        self.opened = opened
        # The ledger its run bills, armed at the run's start.
        self.ledger: CycleEventLog | None = None
        # A nested run's spawner's book, bound around the run as it arms: each send is admitted
        # against this book AND every book enclosing it, which files it as its job's hold names
        # (`nested_kind`), in its root's round, which a late bill names too.
        self.enclosing: SpendBook | None = None
        self.root_round: int | None = None

    def _money(self) -> Money:
        return self.charges.money()

    def binds(self, kind: TokenUsageKind) -> bool:
        return kind in METER_KINDS[self.meters]

    @property
    def spent(self) -> UserSpend:
        """What the share counts, in its meter's units, set-aside and calls out apart."""
        return self._spent(self._money(), host=False)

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

    def unpriced(self, money: Money, *, host: bool) -> list[Hold]:
        """The unpriced bills whose bound the share (*host*: the reserve) counts: its job's sends
        of a kind it meters, and an earlier run's on its cycle."""
        on = (
            None
            if self.metered_on is None
            else money.filings_under(self.charges.held_on(self.metered_on))
        )

        def mine(hold: Hold) -> bool:
            kind = self._filed(money, hold)
            if kind is None:
                return on is not None and hold.hold_id in on.unpriced
            return host or self.binds(kind)

        return [hold for hold in money.unpriced if mine(hold)]

    def _spent(self, money: Money, *, host: bool) -> UserSpend:
        """What the share (*host*: the reserve, on the box's key) counts as spent and unreported:
        its run's sends, and an earlier run's on its cycle."""
        if self.metered_on is None:
            drawn = money.drawn.get(self.hold_id, NOTHING_PAID)
            return drawn.host if host else drawn.total
        on = money.filings_under(self.charges.held_on(self.metered_on))
        left = still_held(self.unpriced(money, host=host))
        if host:
            return on.spent.host.plus(left.host)
        metered = on.metered[self.meters].plus(replays_metered(self.metered_on)[self.meters])
        return UserSpend(metered.usd_amount, metered.token_amount, 0).plus(left.total)

    def _out(self, money: Money, *, host: bool, beside: TokenUsageKind | None) -> tuple[float, int]:
        """What the calls and cells out under its live job still hold, on the share those it
        meters; *beside*'s are the caller's to count."""
        usd, tokens = 0.0, 0
        for hold in money.open.values():
            if hold.parent != self.hold_id or hold.hold_id == self._aside_id:
                continue
            # A send its closed job left open ended with no bill: it costs nothing.
            if not money.holding(hold.hold_id):
                continue
            if (kind := hold.resource) is None or kind == beside:
                continue
            if host or self.binds(kind):
                held_usd, held_tokens = money.kept(hold, host=host)
                usd, tokens = usd + held_usd, tokens + held_tokens
        return usd, tokens

    def _count(self, money: Money, *, host: bool, beside: TokenUsageKind | None) -> SpendCount:
        spent = self._spent(money, host=host)
        out_usd, out_tokens = self._out(money, host=host, beside=beside)
        aside = money.open.get(self._aside_id)
        return SpendCount(
            billed=Budget(usd=spent.sent_usd, tokens=spent.used_tokens),
            unreported=Budget(usd=spent.unreported_usd, tokens=0),
            set_aside=Budget.amount(*(money.kept(aside, host=host) if aside else (0.0, 0))),
            out=Budget(usd=out_usd, tokens=out_tokens),
        )

    def count(self) -> SpendCount:
        """THE share's count, by part: what its stop reads, and what every door serves."""
        return self._count(self._money(), host=False, beside=None)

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
        return self.headroom.over(self._money().holds[self.hold_id].bound)

    def root(self) -> SpendBook:
        return self if self.enclosing is None else self.enclosing.root()

    def nested_kind(self) -> TokenUsageKind:
        """What the book enclosing this one files its sends as: the kind its spawning pass named
        on this run's job hold (`money_admit.py::job_hold`)."""
        if (kind := self._money().holds[self.hold_id].resource) is None:
            raise RuntimeError(f"job {self.hold_id}'s hold names no kind its enclosing run files")
        return kind

    def clock_left(self) -> float | None:
        """Seconds this launch may still run; ``None`` where no wall clock bounds it."""
        limit = self.budget.wall_clock_s
        return None if limit is None else limit - (time.monotonic() - self.opened)

    def replays_free(self, cell_key: str) -> bool:
        """A bill meter prices no replay; the other prices one the first time its campaign reads it."""
        return not METER_PRICES_REPLAYS[self.meters] or campaign_priced(cell_key)

    def _left(self, money: Money, *, host: bool, beside: TokenUsageKind | None) -> Remainder:
        """What the share (*host*: the reserve) still admits."""
        limit = self.reserve if host else self.allotment
        if limit.usd is None and limit.tokens is None:
            return Remainder()
        count = self._count(money, host=host, beside=beside)
        return limit.less(count.counted, count.out)

    def exhausted(self) -> ErrorCategory | None:
        """The share spent by what settled: a call still out stops nothing."""
        share, left = self.allotment, Remainder()
        if share.usd is not None or share.tokens is not None:
            left = share.less(self.count().counted)
        # The reserve is not asked: a run on the account's own keys outlives its coupon, and a
        # send on the box's key past it is refused where it is held (`refuse_unless_room`).
        if left.usd is not None and left.usd <= 0:
            return ErrorCategory.SPEND_CEILING
        if left.tokens is not None and left.tokens <= 0:
            return ErrorCategory.TOKEN_CEILING
        return None

    def _room(
        self, asks: Asks, beside: TokenUsageKind | None, paid_by: KeySource
    ) -> Iterator[tuple[ErrorCategory, bool, int]]:
        """The campaign's share binds every send it meters; the coupon's reserve every one on the
        box's key; each holds what the send asks of it."""
        money = self._money()
        share = self._left(money, host=False, beside=beside)
        held = self._left(money, host=True, beside=beside) if draws_coupon(paid_by) else Remainder()
        for reserve, left in ((False, share.usd), (True, held.usd)):
            if left is not None:
                n = _admits(left, asks[reserve].usd, reserve)
                yield ErrorCategory.SPEND_CEILING, reserve, n
        for reserve, left_t in ((False, share.tokens), (True, held.tokens)):
            if left_t is not None:
                n = _admits(left_t, asks[reserve].tokens, reserve)
                yield ErrorCategory.TOKEN_CEILING, reserve, n

    # These two plan cells alone, on what the cell's connector declares pays it.
    def fits(
        self, bound: SendBound, *, paid_by: KeySource, kind: TokenUsageKind | None = None
    ) -> int:
        """*kind*'s own holds out are the caller's to count; the share binds only a kind it meters,
        as `refuse_unless_room` refuses. ``None`` counts every side and every hold."""
        return min(
            (
                n
                for _, reserve, n in self._room((bound, bound), kind, paid_by)
                if reserve or kind is None or self.binds(kind)
            ),
            default=sys.maxsize,
        )

    def hold(
        self,
        bound: SendBound,
        label: CallLabel,
        *,
        what: str,
        paid_by: KeySource,
        ledger: str | None,
    ) -> str:
        """THE door a call's or a cell's hold opens through: refused where a level has no room for
        it, then one write on the account, under its run's open cell or else its job."""
        parent = draws_on(self, money := self._money())
        for book, filed_as in self._levels(label.kind):
            book.refuse_unless_room(book._past_cells(money, bound, parent), filed_as, what, paid_by)
        hold_id = uuid.uuid4().hex
        self.charges.file(
            Hold.account(
                hold_id,
                bound.budget,
                parent=parent,
                key_source=paid_by,
                resource=label.kind,
                node=label.node,
                ledger=ledger,
            )
        )
        return hold_id

    def expected(self, bound: SendBound, node: str) -> SendBound:
        """What a call of *node* holds: its worst case *bound*, or with the cycle's `overshoot` on
        the mean its node's calls in this run billed, on each axis *bound* bounds, never past it.
        A nested run holds by its root's switch, whose book it spends under."""
        cycle = self.root().cycle
        if cycle is None or not cycle.overshoot():
            return bound
        if (calls := self._money().by_node.get((self.hold_id, node))) is None:
            return bound
        usd, tokens = calls.mean
        return SendBound(
            input_tokens=0,
            output_tokens=None if bound.tokens is None else min(bound.tokens, tokens),
            usd=None if bound.usd is None else min(bound.usd, usd),
            unpriced=bound.unpriced,
        )

    def _past_cells(self, money: Money, bound: SendBound, parent: str) -> Asks:
        """What *bound* asks of this book past what each cell between *parent* and its job still
        holds: a cell's reservation stops a cell, never the estimate; on the reserve, only a cell
        drawing the coupon holds any of it."""
        share = reserve = bound
        above = parent
        while above != self.hold_id:
            # A hold the book let go between them is an ended run's job: no send draws on it.
            if (cell := money.holds.get(above)) is None or cell.parent is None:
                raise RuntimeError(f"hold {parent} draws on no hold of job {self.hold_id}")
            if cell.resource is not None:
                share = _past(share, left := money.left(cell))
                reserve = _past(reserve, left) if draws_coupon(cell.key_source) else reserve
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

    def refuse_unless_room(
        self, asks: Asks, kind: TokenUsageKind, what: str, paid_by: KeySource
    ) -> None:
        """*kind* as this book files it: the share refuses only a send it meters."""
        self.refuse_unpriced(asks[0], kind, what, paid_by)
        for category, reserve, n in self._room(asks, None, paid_by):
            if n < 1 and (reserve or self.binds(kind)):
                refusal = self._refusal(category, reserve, asks[reserve], what)
                if reserve and not self.reserve_is_own():
                    # Whether a key of the account's own would pay this send is not the book's to know.
                    raise HostAllowanceExhaustedError(
                        f"{refusal}.", reason=LaunchRefusalReason.USED_UP, provider=None
                    )
                raise SendRefusedError(refusal, category=category)

    def refuse_unpriced(
        self, bound: SendBound, kind: TokenUsageKind, what: str, paid_by: KeySource
    ) -> None:
        priced = (self.binds(kind) and self.allotment.usd is not None) or (
            draws_coupon(paid_by) and self.reserve.usd is not None
        )
        if bound.usd is not None or not priced:
            return
        on = f" on {', '.join(bound.unpriced)}" if bound.unpriced else ""
        raise SendRefusedError(
            f"{what}: no rate bounds what it may cost{on}, so the dollar ceiling cannot be "
            "enforced for it and nothing was sent. Run it on a (provider, model) pair the rate "
            "table prices (`nodes.{node}.config`), or drop the dollar cap and bound the run in "
            "tokens (`budget: {usd: unbounded, tokens: N}`); then resume.",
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
        count = self._count(self._money(), host=reserve, beside=None)
        if category is ErrorCategory.SPEND_CEILING:
            # Only a bounded axis refuses, so the cap it names is set.
            cap = bounds.usd_amount
            left = cap - count.counted.usd_amount - count.out.usd_amount
            counted = count_text(count, CEILING_METER_LABELS["bill" if reserve else self.meters])
            out = f"{usd_text(count.out.usd_amount)} in calls still out" if count.out.usd else ""
            said = ", ".join(filter(None, (counted, out)))
            if left <= 0 or each.usd is None:
                return f"{what} was not sent: the {usd_text(cap)} {limit} is used up ({said})"
            return (
                f"{what} was not sent: it may cost up to {usd_text(each.usd)} and the "
                f"{usd_text(cap)} {limit} has {usd_text(left)} left ({said})"
            )
        if each.tokens is None:
            return f"{what}: nothing caps its reply, so it cannot run under a token ceiling"
        return (
            f"{what} holds {each.tokens:,} tokens while it is out, and the "
            f"{bounds.token_amount:,}-token {limit} holds {count.billed.token_amount:,} spent, "
            f"{count.out.token_amount:,} for calls out and {count.set_aside.token_amount:,} set "
            "aside for the bench"
        )

    def set_aside(self, usd: float, tokens: int, *, paid_by: KeySource) -> None:
        """The bench's set-aside, a hold under the job on the key source its cells draw, so every
        door folds it and the coupon holds none of it for a run on the account's own keys."""
        aside = Budget(usd=usd, tokens=tokens)
        self.charges.file(
            Hold.account(
                self._aside_id, aside, parent=self.hold_id, key_source=paid_by, resource="bench"
            )
        )

    def release_aside(self) -> None:
        if self._aside_id in self._money().open:
            self.charges.release(self._aside_id)

    def root_filing(self, *, replay: bool) -> RootFiling | None:
        """How the root files a send of this nested book: in the ROOT's round (the nested run binds
        its own), a *replay* at the spawner's kind, a sent call at its spawned hold's
        (`MoneyFold._file`); ``None`` on a root book."""
        if self.enclosing is None:
            return None
        return RootFiling(round=self.root_round, kind=self.nested_kind() if replay else None)

    def prices_sends(self) -> bool:
        """Whether ANY send is held in dollars here: a price list is then needed whoever pays."""
        return self.allotment.usd is not None or self.reserve.usd is not None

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

    def coupon_left(self) -> Remainder:
        """What the reserve still admits on the box's key, past what it counted and has out."""
        return self._left(self._money(), host=True, beside=None)

    def money_left(self, money: Money) -> Remainder:
        """What the allotment still admits past spend and holds, as *money* stands: an enclosed
        run's whole ceiling."""
        return self._left(money, host=False, beside=None)


def draws_on(book: SpendBook, money: Money) -> str:
    """The hold a new one under *book* draws on, as *money* stands: its run's cell reservation,
    else its job's; a cell the book no longer names is none of its, so its job's end decides."""
    cell = None if (at := run_scope().reservation) is None else money.holds.get(at)
    return cell.hold_id if cell is not None and cell.parent == book.hold_id else book.hold_id


def spend_counts(
    campaigns: CampaignStore, charges: ChargeBook, hop: CycleHop, meter: CeilingMeter
) -> tuple[SpendCount, SpendCount]:
    """This cycle's count, under the job holding it, and the count the caps bind on: the
    campaign's bills (a deleted cycle's banked), each priceless bill its cycles count, and each
    claimed job's set-aside and calls out, once however many of its cycles a rebase claimed."""
    books = {
        cycle: SpendBook(
            charges=charges,
            hold_id=holder.hold_id if (holder := campaigns.holds(cycle).holder) else "",
            metered_on=campaigns.ledger(cycle),
            meters=meter,
        )
        for cycle in {hop, *campaigns.campaign_cycle_hops(hop.campaign_id)}
    }
    counts = {cycle: book.count() for cycle, book in books.items()}
    parts = reduce(SpendCount.plus, {books[c].hold_id: n for c, n in counts.items()}.values())
    money = charges.money()
    unpriced = {h.hold_id: h for book in books.values() for h in book.unpriced(money, host=False)}
    billed = campaigns.metered_spend(hop.campaign_id, meter)
    return counts[hop], SpendCount(
        billed=billed,
        unreported=Budget(usd=still_held(unpriced.values()).total.unreported_usd, tokens=0),
        set_aside=parts.set_aside,
        out=parts.out,
    )


def bound_book() -> SpendBook | None:
    return None if (book := run_scope().book) is None else held(book, SpendBook)


def require_spend_book(what: str) -> SpendBook:
    if (book := bound_book()) is None:
        raise RuntimeError(f"{what}: no spend book is bound, so no admitted ceiling bounds it")
    return book


def filed(label: CallLabel) -> CallLabel:
    """Admits a send in the bucket its bill lands in, so a bench pass is never held as search."""
    return CallLabel(label.node, filed_kind(label.kind))


def reservation_left() -> SendBound:
    if run_scope().reservation is None:
        raise RuntimeError("no cell reservation is open to bound this send")
    money = (book := require_spend_book("a cell's reservation")).charges.money()
    room = money.left(money.holds[draws_on(book, money)]).budget
    return SendBound(
        input_tokens=0,
        output_tokens=0 if room.tokens is None else room.tokens,
        usd=0.0 if room.usd is None else room.usd,
    )


@contextmanager
def reserved(label: CallLabel, bound: SendBound, *, paid_by: KeySource) -> Iterator[None]:
    """``bound`` is the run a cell DECLARES, never its worst case, which fits one cell at a time:
    a hold its sends draw on, released at its exit."""
    label = filed(label)
    book = require_spend_book(label.node)
    billing_ledger(label.node)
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


def booked_sum(*usd: float | None) -> float | None:
    """The parts that named a price, summed; absent only when none did."""
    known = [one for one in usd if one is not None]
    return sum(known, 0.0) if known else None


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
    ) -> None:
        self._book = book
        self._label = label
        self._paid_by = paid_by
        self._model = model
        self._provider = provider
        self._started = time.monotonic()
        self._sent_at = utcnow_iso()
        self._charges = book.charges
        # Its usage lands where the ledger was bound at admission, whatever a probe mutes after.
        self._ledger = billing_ledger(label.node)
        self.closed = False
        # What the close booked: each reported bill; one no one read books no figure.
        self.booked_usd: float | None = None
        what = f"{label.node} on {model}" if model else label.node
        self._hold_id = book.hold(
            book.expected(bound, label.node),
            label,
            what=what,
            paid_by=paid_by,
            ledger=self._charges.held_on(self._ledger.path),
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

    def _write(self, one: _Part, bill: Bill) -> None:
        part = one.part
        record = token_usage_record(
            node=part.node or self._label.node,
            usage=part.usage,
            duration_s=(
                time.monotonic() - self._started if part.duration_s is None else part.duration_s
            ),
            money=SentPart(hold_id=bill.hold_id, part=bill.part, kind=bill.price.kind),
            served_by=part.served_by,
            sent_at=self._sent_at,
        )
        self._ledger.append(record)

    def close(self, outcome: SendOutcome) -> None:
        """Each part its reply billed; a bill it says no one read (`ReportedSpend.unread`) closes
        at unknown, its hold kept at its bound. A send whose reply reports nothing closes at no
        cost."""
        reported = outcome.reported
        parts = [] if reported is None else [self._price(part) for part in reported.parts]
        self._settled((*parts, *self._unread()) if reported and reported.unread else parts)

    def settle(self, *parts: Billed) -> None:
        self._settled([self._price(part) for part in parts])

    def _unread(self) -> tuple[_Part]:
        unread = CallPrice(
            kind=self._label.kind,
            model=self._model,
            provider=self._provider,
            read="unread",
            usd=None,
        )
        return (_Part(Billed(TokenAccount(), None), unread, 0),)

    def _settled(self, priced: Sequence[_Part]) -> None:
        """Every part is on the account, in one append, before any ledger write can raise."""
        if self.closed:
            # A second close would close the hold twice and file a release nobody sent.
            raise RuntimeError(f"{self._label.node}: an admission is closed once")
        self.closed = True
        self.booked_usd = booked_sum(*(one.price.cost_usd for one in priced))
        bills = self._charges.settle(
            self._hold_id, self._paid_by, [(one.price, one.tokens) for one in priced]
        )
        for one, bill in zip(priced, bills, strict=True):
            self._write(one, bill)


@contextmanager
def admitted(
    label: CallLabel,
    bound: SendBound,
    *,
    model: str | None,
    provider: str | None,
    paid_by: KeySource,
) -> Iterator[Admission]:
    label = filed(label)
    admission = Admission(
        require_spend_book(label.node),
        label,
        bound,
        model=model,
        provider=provider,
        paid_by=paid_by,
    )
    try:
        yield admission
    finally:
        # Left unclosed by a raise: whatever it sent, no one read what it billed.
        if not admission.closed:
            admission.close(UNREAD_SEND)
