"""THE money fold: holds, bills and releases, read off an account's charge book or a
ledger's own lines, which every spend book and spend read folds."""

import pickle
from collections.abc import Callable, Collection, Iterable
from datetime import datetime
from fractions import Fraction
from functools import reduce
from typing import ClassVar, NamedTuple, assert_never, get_args

from promptpotter.domain.cycle_line import NamedSpan, RecordClasses
from promptpotter.domain.records.money import (
    Bill,
    CallPrice,
    Granted,
    HeldOn,
    Hold,
    Refund,
    Release,
    ReplayMetered,
    ReplayPart,
    SentPart,
    TokenUsageRecord,
)
from promptpotter.domain.spend import (
    NO_OVERSHOOT,
    NOTHING,
    NOTHING_PAID,
    SEARCH_KINDS,
    ZERO_SPEND,
    Amount,
    Budget,
    CeilingMeter,
    Overshoot,
    PaidSpend,
    TokenUsageKind,
    UsdTally,
    UserSpend,
    draws_coupon,
    spend_slot,
    usd_room,
    usd_sum,
)
from promptpotter.domain.spend_rollup import FiledMeter, SpendRollup, metered


def bill_paid(bill: Bill) -> PaidSpend:
    price, tokens = bill.price, bill.tokens
    if price.usd is None:
        return PaidSpend.of(bill.key_source, UserSpend(used_tokens=tokens, unpriced_tokens=tokens, unpriced_parts=1))
    used, rate_priced = Fraction(price.cost_usd or 0), Fraction(price.rate_priced_usd or 0)
    return PaidSpend.of(bill.key_source, UserSpend(used, tokens, rate_priced=rate_priced))


def _unpriced_of(hold: Hold) -> PaidSpend:
    """Its bill already filed the tokens, as residue (:func:`bill_paid`); only the money is kept."""
    usd = hold.bound.usd
    return NOTHING_PAID if usd is None else PaidSpend.of(hold.key_source, UserSpend(unreported=Fraction(usd)))


def still_held(unpriced: Iterable[Hold]) -> PaidSpend:
    """What *unpriced* bills' holds keep of their bound."""
    return reduce(PaidSpend.plus, map(_unpriced_of, unpriced), NOTHING_PAID)


def unpriced_usd(unpriced: Iterable[Hold]) -> float | None:
    """What *unpriced* bills count toward a ceiling, each at its hold's bound; ``None`` where one holds no USD."""
    return usd_sum(*(hold.bound.usd for hold in unpriced))


MoneyRecord = Hold | Bill | Release | Refund | Granted | ReplayMetered | TokenUsageRecord


class BookedPrice(NamedTuple):
    """One bill's or replay's price on the account's book, and the kind the root of a spawned run
    files it as (`Hold.spawned`), ``None`` under none; and the USD the book counts one at no price
    at, ``None`` where nothing bounds it."""

    price: CallPrice
    root_kind: TokenUsageKind | None
    bound_usd: float | None


class Filed(NamedTuple):
    """What the bills filed on one ledger drew: its sends' own, and a spawned run's its spawner's;
    and the calls among them a bill closed unpriced (`Money.unpriced`)."""

    spent: PaidSpend
    metered: dict[CeilingMeter, FiledMeter]
    unpriced: frozenset[str]
    # What the search of the runs spawned off it incurred, replays included; ``None`` once a part's price is unknown.
    nested: UsdTally | None = UsdTally()

    def plus(self, other: Filed) -> Filed:
        nested = None if self.nested is None or other.nested is None else self.nested.absorb(other.nested)
        return Filed(
            self.spent.plus(other.spent),
            {meter: held.plus(other.metered[meter]) for meter, held in self.metered.items()},
            self.unpriced | other.unpriced,
            nested,
        )

    def nesting(self, kind: TokenUsageKind, usd: float | None) -> UsdTally | None:
        """`nested` with one more part, filed as *kind*."""
        if self.nested is None or kind not in SEARCH_KINDS:
            return self.nested
        return None if usd is None else self.nested.plus(usd)


NOTHING_FILED = Filed(NOTHING_PAID, dict.fromkeys(get_args(CeilingMeter), FiledMeter()), frozenset())


class UsageLine(NamedTuple):
    """A sent call's part or a replay as its ledger files it (*usage*, banked in its round); its
    price is the account's book's (`BookedPrice`), fixed once the book files it."""

    part: SentPart | ReplayPart
    usage: TokenUsageRecord


class NodeCalls(NamedTuple):
    calls: int
    usd: float
    tokens: int

    @property
    def mean(self) -> tuple[float, int]:
        return self.usd / self.calls, -(-self.tokens // self.calls)

    def plus(self, cost: UserSpend, *, first: bool) -> NodeCalls:
        return NodeCalls(self.calls + first, usd_sum(self.usd, cost.at_most_usd), self.tokens + cost.used_tokens)


NO_CALLS = NodeCalls(0, 0.0, 0)


class Money(NamedTuple):
    """One subject's money: the account's charge book, or one ledger's OWN lines."""

    # Every answered send it holds, each filed once.
    spent: PaidSpend
    # Each hold no bill or release closed yet: a claim closes with its job's hold.
    open: dict[str, Hold]
    # Each hold at its latest bound, while open or while a kept hold or an unreported send names
    # it; a claim for good, so a stop reads what its run's line claimed.
    holds: dict[str, Hold]
    # Each claim, campaign name's hold and ceiling `holds` keeps, by its subject (`on`, `ledger`, `job`): its id.
    by_subject: dict[tuple[HeldOn, str | None, str | None], str]
    # What was drawn under each kept hold, by every call beneath it: its bills and an unpriced bill's bound money.
    drawn: dict[str, PaidSpend]
    # The holds a bill closed in tokens alone, naming neither a provider's figure nor a rate's
    # price: the bound's money stays held.
    unpriced: tuple[Hold, ...]
    # Every ledger a hold's sends landed on (`Hold.ledger`).
    ledgers: frozenset[str]
    # On the book, by `Hold.ledger`, there from its first call's hold on: each bill on its call's own, and on each
    # spawned job's spawner's above it at that job's kind (`Hold.spawned`). No delete reaches it.
    filed: dict[str, Filed]
    # On the book, how many sends left and no answer came back to, one still out among them, by the cell that made
    # them (`Hold.cell`) and by each ledger `filed` files them on; no key where none (`unanswered_under`).
    unanswered: dict[str, int]
    # On the book, each bill by its call and part, and each replay by its id; only grow, so a view shares them.
    parts: dict[tuple[str, int], BookedPrice]
    replays: dict[str, BookedPrice]
    # The coupon's face as last granted; ``None`` where no grant names one (`money_admit.py::CouponTerms`).
    granted: Granted | None
    # What the box's keys billed, and what landings refunded, in the coupon's window (`Granted.since`, else ever).
    coupon_billed: UserSpend
    coupon_refunded: UserSpend
    # Every landing's refund: the account's bill is less it (`account_spend.py::account_bill`).
    refunded: UserSpend
    # On a ledger: its sent parts and replays by round, banked at their price on the book (`MoneyFold.bank`); and those
    # since, which the book prices at the read (`priced_by_round`).
    banked: dict[int, SpendRollup]
    unbanked: tuple[UsageLine, ...]
    calls: int
    worked_s: float
    # By (open job hold, node): what a call of the node holds at with `overshoot` on.
    by_node: dict[tuple[str, str], NodeCalls]
    # By each ledger a call's bill is filed on: its own and each spawner's above it (`MoneyFold._filings`).
    overshot: dict[str, Overshoot]
    # A nested run's ledger's sends as its root files them (`TokenUsageRecord.filed_by_root`).
    enclosed: Money | None

    def leased(self, ended: Callable[[str], bool]) -> Money:
        """This account's money as its jobs stand: each open hold under a root whose job *ended*
        reads (`holders.py::in_flight`), and that root, holds nothing, its end filed or not; a
        claim holds while its job's hold does, and a ceiling stands. Every root on the account is
        a job's (`money_admit.py::job_hold`), so *ended* is asked of a job's alone."""
        gone = {h for h, hold in self.open.items() if hold.parent is None and hold.on == "account" and ended(h)}
        if not gone and all(o.job in self.open for o in self.open.values() if o.job is not None):
            return self

        def held(hold: Hold) -> bool:
            if hold.job is not None:
                if hold.job not in self.open:
                    return False
                hold = self.open[hold.job]
            if not gone:
                return True
            while hold.parent in self.holds:
                hold = self.holds[hold.parent]
            return hold.hold_id not in gone

        return self._replace(open={h: o for h, o in self.open.items() if held(o)})

    def of_subject(self, on: HeldOn, ledger: str, job: str | None = None) -> Hold | None:
        """The claim, name's hold or ceiling (*job* ``None``) the book keeps on *ledger*, closed or not."""
        hold_id = self.by_subject.get((on, ledger, job))
        return None if hold_id is None else self.holds[hold_id]

    def refiling(self, hold: Hold) -> Hold:
        """*hold* under the id the book filed for its subject (`of_subject`), else as minted: THE door a claim, a
        name's hold or a ceiling is filed through, so a subject keeps one id however its ledger is spelled."""
        filed = self.by_subject.get((hold.on, hold.ledger, hold.job))
        return hold if filed is None else hold.model_copy(update={"hold_id": filed})

    def filings_under(self, under: str) -> Filed:
        """What the bills filed on each ledger under *under* (relative to the account: a ledger,
        a cycle's or a campaign's directory) drew (`filed`), its L4 inner runs' by its spawner."""
        # A ledger is a file: none lies under it.
        if (ledger := self.filed.get(under)) is not None:
            return ledger
        total = NOTHING_FILED
        for ledger_of, filed in self.filed.items():
            if ledger_of.startswith(f"{under}/"):
                total = total.plus(filed)
        return total

    def unanswered_under(self, under: str) -> int:
        """THE count of sends that closed unread with no answer (`unanswered`) of *under*: a cell, or a campaign's
        directory, relative to the account."""
        return sum(n for of, n in self.unanswered.items() if of == under or of.startswith(f"{under}/"))

    def spent_under(self, under: str) -> PaidSpend:
        """What the sends filed under *under* cost (`filings_under`), and what its unpriced bills still hold: no
        delete reaches it."""
        filed = self.filings_under(under)
        return filed.spent.plus(still_held(h for h in self.unpriced if h.hold_id in filed.unpriced))

    @property
    def coupon_spent(self) -> UserSpend:
        """What the box's keys paid in the coupon's window: its bills and what its unpriced bills still hold, less
        what a landing refunded."""
        since = None if self.granted is None else datetime.fromisoformat(self.granted.since)
        unpriced = (h for h in self.unpriced if since is None or datetime.fromisoformat(h.timestamp) >= since)
        return UserSpend.sum((self.coupon_billed, still_held(unpriced).host)).less(self.coupon_refunded)

    def booked(self, part: SentPart | ReplayPart) -> BookedPrice | None:
        """*part*'s price on this book; ``None`` where the book filed none."""
        if isinstance(part, SentPart):
            return self.parts.get((part.hold_id, part.part))
        return self.replays.get(part.replay_id)

    def prices(self, own: Money) -> bool:
        """Whether this book prices a line the ledger's *own* has not banked (`MoneyFold.bank`)."""
        lines = (*own.unbanked, *(() if own.enclosed is None else own.enclosed.unbanked))
        return any(self.booked(line.part) is not None for line in lines)

    def holding(self, hold_id: str) -> bool:
        above: str | None = hold_id
        while above is not None:
            if above not in self.open:
                return False
            above = self.open[above].parent
        return True

    def drawn_under(self, hold_id: str, *, host: bool) -> UserSpend:
        drawn = self.drawn.get(hold_id, NOTHING_PAID)
        return drawn.host if host else drawn.total

    def _below(self, hold_id: str, host: bool) -> Amount:
        below = (self.kept(child, host=host) for child in self.open.values() if child.parent == hold_id)
        return reduce(Amount.plus, below, NOTHING)

    def kept(self, hold: Hold, *, host: bool) -> Amount:
        """What *hold* still holds of the money above it (*host*: of the coupon): on a bounded
        axis its bound less what was drawn under it, never below what its open children hold; on
        an unbounded one, or on the coupon where it draws no coupon, what they hold."""
        below = self._below(hold.hold_id, host)
        if host and not draws_coupon(hold.key_source):
            return below
        spent = self.drawn_under(hold.hold_id, host=host)
        return hold.bound.as_amount.less(spent.drawn).floored(below)

    def left(self, hold: Hold) -> Amount:
        """*hold*'s bound less what was drawn under it and what its open children hold."""
        drawn = self.drawn_under(hold.hold_id, host=False).drawn
        return hold.bound.as_amount.less(drawn).less(self._below(hold.hold_id, False))

    def held_back(self, excluding: Collection[str]) -> Amount:
        """What the open holds on the account still hold of its coupon, from each root but those
        *excluding* names (`kept`): a bill past a bound is drawn all the same."""
        roots = (
            self.kept(hold, host=True)
            for hold in self.open.values()
            if hold.parent is None and hold.on == "account" and hold.hold_id not in excluding
        )
        return reduce(Amount.plus, roots, NOTHING)


# How many values a `Grown` seals in one part.
PART_VALUES = 500


class _Sealed(NamedTuple):
    """Values `Grown` sealed, as their own bytes: a checkpoint writes one once and names it after, and nothing in it is
    named by a number that another writer of the file may have dropped (`read_model.py::_Frames`)."""

    raw: bytes


class Grown[K, V]:
    """What a fold only ever adds to, so a filing pickles what came since the last full part, never the book's age."""

    def __init__(self) -> None:
        self.held: dict[K, V] = {}
        self._full: tuple[_Sealed, ...] = ()
        self._since: dict[K, V] = {}

    def add(self, key: K, value: V) -> None:
        self.held[key] = self._since[key] = value
        if len(self._since) == PART_VALUES:
            self._full = (*self._full, _Sealed(pickle.dumps(self._since, pickle.HIGHEST_PROTOCOL)))
            self._since = {}

    def __getstate__(self) -> tuple[tuple[_Sealed, ...], dict[K, V]]:
        return self._full, self._since

    def __setstate__(self, state: tuple[tuple[_Sealed, ...], dict[K, V]]) -> None:
        self._full, self._since = state
        self.held = {}
        for part in self._full:
            self.held |= pickle.loads(part.raw)
        self.held |= self._since


class Claimants:
    """By a claim's subject (`Hold.ledger`: a cycle's ledger or a campaign's name), the job whose claim of it the book
    filed last: its holder while in flight (`holders.py::holder_of`), held or not. Its own fold, off the book's holds
    alone, so a run state's one claim resumes kilobytes, never the book's money."""

    records: ClassVar[RecordClasses] = (Hold,)

    def __init__(self) -> None:
        self._by: dict[str, str] = {}

    def feed(self, hold: Hold) -> None:
        if hold.job is not None and hold.ledger is not None:
            self._by[hold.ledger] = hold.job

    def value(self) -> dict[str, str]:
        return dict(self._by)


class MoneyFold:
    """THE fold of money: a hold opens under its parent, each bill closes a call's and draws on every hold above it, a
    release closes one and draws nothing, a replay is priced and charges nothing. It keeps aggregates and the holds
    still named: a settle's lines land in one append, so a closed call leaves at the first line naming another."""

    records: ClassVar[RecordClasses] = get_args(MoneyRecord)

    def __init__(self, *, root_filed: bool = False) -> None:
        # The lines a nested run's root files (`TokenUsageRecord.filed_by_root`), priced at its kind.
        self._root_filed = root_filed
        self._spent = NOTHING_PAID
        self._enclosed: MoneyFold | None = None
        self._open: dict[str, Hold] = {}
        self._drawn: dict[str, PaidSpend] = {}
        self._holds: dict[str, Hold] = {}
        self._by_subject: dict[tuple[HeldOn, str | None, str | None], str] = {}
        # How many kept holds name each hold as their parent, kept or not: a restate keeps them.
        self._children: dict[str, int] = {}
        # Each job's claims, which close with its hold.
        self._claims: dict[str, set[str]] = {}
        # The call a bill closed, whose settle's later lines may still name it.
        self._settling: str | None = None
        # Unpriced bills' holds, kept with every hold above them for the books that file them.
        self._unreported: set[str] = set()
        # Replaced, never mutated, so a view shares them: they grow past what one send changes.
        self._unpriced: tuple[Hold, ...] = ()
        self._ledgers: frozenset[str] = frozenset()
        self._filed: dict[str, Filed] = {}
        self._unanswered: dict[str, int] = {}
        self._parts = Grown[tuple[str, int], BookedPrice]()
        self._replays = Grown[str, BookedPrice]()
        # Rounds' rollups each replaced, never mutated, once a view holds them; and the lines past them.
        self._banked: dict[int, SpendRollup] = {}
        self._unbanked: list[UsageLine] = []
        self._overshot: dict[str, Overshoot] = {}
        self._granted: Granted | None = None
        # Each host bill and refund on the book, by time: a grant sums its window off them once, wherever it starts (one a
        # v0.9.2 landing filed starts before bills the book already held).
        self._host_billed = Grown[int, tuple[datetime, UserSpend]]()
        self._refunded: list[tuple[datetime, UserSpend]] = []
        self._coupon_billed = ZERO_SPEND
        self._coupon_refunded = ZERO_SPEND
        self._calls = 0
        self._worked_s = 0.0
        # What each kept call's bills drew, by its hold.
        self._cost: dict[str, UserSpend] = {}
        self._by_node: dict[tuple[str, str], NodeCalls] = {}
        # A copy, since the next feed banks into the live rollups; one per feed, not per read.
        self._view: Money | None = None

    def feed(self, record: MoneyRecord) -> None:
        self._view = None
        match record:
            case Bill() if record.hold_id == self._settling:
                pass
            case _:
                self._settled()
        match record:
            case Hold():
                self._hold(record)
            case Bill():
                self._bill(record)
            case Release():
                self._answered(record)
                self._close(record.hold_id)
            case Refund():
                self._refund(record)
            case Granted():
                self._grant(record)
            case ReplayMetered():
                self._replayed(record)
            case TokenUsageRecord():
                self._call(record)
            case _:
                assert_never(record)

    def _hold(self, hold: Hold) -> None:
        if hold.hold_id not in self._holds and hold.parent is not None:
            self._children[hold.parent] = self._children.get(hold.parent, 0) + 1
        self._holds[hold.hold_id] = hold
        self._open[hold.hold_id] = hold
        if hold.on != "account":
            self._by_subject[(hold.on, hold.ledger, hold.job)] = hold.hold_id
        if hold.job is not None and hold.ledger is not None:
            self._claims.setdefault(hold.job, set()).add(hold.hold_id)
        if hold.ledger is not None and hold.ledger not in self._ledgers:
            self._ledgers = self._ledgers | {hold.ledger}
        # A send's, however it closes: one that left is never read as none.
        if hold.node is not None and hold.ledger is not None:
            self._filed.setdefault(hold.ledger, NOTHING_FILED)
            self._count_unanswered(hold, 1)

    def _answered(self, close: Bill | Release) -> None:
        """A send is out from its hold on, so unanswered until a close says otherwise: one whose process died stays."""
        send = self._open.get(close.hold_id)
        if send is not None and send.node is not None and send.ledger is not None and not close.unanswered:
            self._count_unanswered(send, -1)

    def _count_unanswered(self, send: Hold, by: int) -> None:
        for of in {send.cell, *(ledger for ledger, _ in self._filings(send.ledger, send.resource, send.parent))}:
            if of is not None and (left := self._unanswered.pop(of, 0) + by):
                self._unanswered[of] = left

    def _settled(self) -> None:
        settled, self._settling = self._settling, None
        if settled is not None:
            self._leave(settled)

    def _close(self, hold_id: str) -> None:
        self._open.pop(hold_id, None)
        for claim in self._claims.pop(hold_id, ()):
            self._open.pop(claim, None)
        self._leave(hold_id)

    def _leave(self, hold_id: str | None) -> None:
        """*hold_id* and each closed hold above it leave once no kept hold, settle or unreported
        send names them."""
        while (
            hold_id is not None
            and hold_id in self._holds
            and hold_id not in self._open
            and hold_id not in self._unreported
            and hold_id != self._settling
            and not self._children.get(hold_id)
        ):
            held = self._holds.pop(hold_id)
            self._drawn.pop(hold_id, None)
            self._cost.pop(hold_id, None)
            self._children.pop(hold_id, None)
            if self._by_subject.get(subject := (held.on, held.ledger, held.job)) == hold_id:
                del self._by_subject[subject]
            if held.node is None:
                self._by_node = {k: v for k, v in self._by_node.items() if k[0] != hold_id}
            hold_id = held.parent
            if hold_id is not None:
                self._children[hold_id] -= 1

    def _in_window(self, at: datetime) -> bool:
        return self._granted is None or at >= datetime.fromisoformat(self._granted.since)

    def _grant(self, granted: Granted) -> None:
        self._granted = granted
        self._coupon_billed = UserSpend.sum(
            spend for at, spend in self._host_billed.held.values() if self._in_window(at)
        )
        self._coupon_refunded = UserSpend.sum(spend for at, spend in self._refunded if self._in_window(at))

    def _refund(self, refund: Refund) -> None:
        at, spend = datetime.fromisoformat(refund.timestamp), refund.refunded.spend
        self._refunded.append((at, spend))
        if self._in_window(at):
            self._coupon_refunded = UserSpend.sum((self._coupon_refunded, spend))

    def _replayed(self, replayed: ReplayMetered) -> None:
        """A replay charges nothing: it meters at its own price where a meter prices it."""
        price = replayed.price
        filings = self._filings(replayed.ledger, price.kind, replayed.hold_id)
        bound_usd = None if replayed.bound is None else replayed.bound.usd
        self._replays.add(replayed.replay_id, BookedPrice(price, _root_kind(filings), bound_usd))
        for above, (ledger, kind) in enumerate(filings):
            if ledger is None or kind is None:
                continue
            was = self._filed.get(ledger, NOTHING_FILED)
            metered_now = {
                meter: counted.plus(metered(kind, price, 0, meter, billed=False, bound=replayed.bound))
                for meter, counted in was.metered.items()
            }
            nested = was.nesting(kind, price.usd) if above else was.nested
            self._filed[ledger] = was._replace(metered=metered_now, nested=nested)

    def _bill(self, bill: Bill) -> None:
        self._answered(bill)
        paid = bill_paid(bill)
        self._spent = self._spent.plus(paid)
        at = datetime.fromisoformat(bill.timestamp)
        self._host_billed.add(len(self._host_billed.held), (at, paid.host))
        if self._in_window(at):
            self._coupon_billed = UserSpend.sum((self._coupon_billed, paid.host))
        if (held := self._holds.get(bill.hold_id)) is None:
            self._parts.add((bill.hold_id, bill.part), BookedPrice(bill.price, None, None))
            return
        first_unpriced = bill.price.usd is None and held.hold_id not in self._unreported
        self._file(bill, paid, held, unpriced=first_unpriced)
        self._settling = held.hold_id
        self._draw(held.parent, paid)
        self._open.pop(held.hold_id, None)
        if first_unpriced:
            self._unpriced = (*self._unpriced, held)
            self._unreported.add(held.hold_id)
            unpriced = _unpriced_of(held)
            self._draw(held.parent, unpriced)
            paid = paid.plus(unpriced)
        self._cost_of(held, paid.total)

    def _draw(self, above: str | None, paid: PaidSpend) -> None:
        while above is not None and above in self._holds:
            self._drawn[above] = self._drawn.get(above, NOTHING_PAID).plus(paid)
            above = self._holds[above].parent

    def _cost_of(self, call: Hold, part: UserSpend) -> None:
        """*part* of what *call* drew, by node under its job, and past its hold on each ledger its bill is filed on."""
        before = self._cost.get(call.hold_id)
        first = before is None
        cost = part if before is None else UserSpend.sum((before, part))
        self._cost[call.hold_id] = cost
        if (held := call.bound.usd) is not None:
            was = 0.0 if before is None else max(0.0, usd_room(usd_sum(before.at_most_usd, -held)))
            past = max(0.0, usd_room(usd_sum(cost.at_most_usd, -held)))
            if past > was:
                for ledger, _ in self._filings(call.ledger, call.resource, call.parent):
                    if ledger is not None:
                        self._overshot[ledger] = self._overshot.get(ledger, NO_OVERSHOOT).past(was, past)
        job = call.parent
        # A cell between a call and its job names a node; a job's hold names none.
        while job in self._holds and self._holds[job].node is not None:
            job = self._holds[job].parent
        if job is not None and job in self._holds and call.node is not None:
            key = (job, call.node)
            self._by_node[key] = self._by_node.get(key, NO_CALLS).plus(part, first=first)

    def _file(self, bill: Bill, paid: PaidSpend, call: Hold, *, unpriced: bool) -> None:
        """*bill* filed on its call's ledger at its own kind, and on each spawned job's spawner's
        above it at that job's kind; *unpriced*, the first time a bill closed its call unpriced."""
        filings = self._filings(call.ledger, call.resource, call.parent)
        # A call counts its hold's bound once, at its first unpriced bill.
        bound = call.bound if unpriced else Budget(usd=0.0)
        self._parts.add((bill.hold_id, bill.part), BookedPrice(bill.price, _root_kind(filings), bound.usd))
        for above, (ledger, kind) in enumerate(filings):
            if ledger is None or kind is None:
                continue
            was = self._filed.get(ledger, NOTHING_FILED)
            self._filed[ledger] = Filed(
                was.spent.plus(paid),
                {
                    meter: counted.plus(metered(kind, bill.price, bill.tokens, meter, billed=True, bound=bound))
                    for meter, counted in was.metered.items()
                },
                was.unpriced | {call.hold_id} if unpriced else was.unpriced,
                was.nesting(kind, bill.price.usd) if above else was.nested,
            )

    def _filings(
        self, ledger: str | None, kind: TokenUsageKind | None, above: str | None
    ) -> list[tuple[str | None, TokenUsageKind | None]]:
        """*ledger* at *kind*, then each spawned job's spawner's ledger at that job's kind, from *above* up."""
        filings = [(ledger, kind)]
        while above is not None and (hold := self._holds.get(above)) is not None:
            if hold.spawned:
                filings.append((hold.ledger, hold.resource))
            above = hold.parent
        return filings

    def _call(self, usage: TokenUsageRecord) -> None:
        self._unbanked.append(UsageLine(usage.money, usage))
        if usage.sent is not None:
            self._calls += 1
            self._worked_s += usage.duration_s
        if usage.root_filing is not None:
            if self._enclosed is None:
                self._enclosed = MoneyFold(root_filed=True)
            self._enclosed.feed(usage.filed_by_root())

    def value(self) -> Money:
        if self._view is None:
            self._view = Money(
                self._spent,
                dict(self._open),
                dict(self._holds),
                dict(self._by_subject),
                dict(self._drawn),
                self._unpriced,
                self._ledgers,
                dict(self._filed),
                dict(self._unanswered),
                self._parts.held,
                self._replays.held,
                self._granted,
                self._coupon_billed,
                self._coupon_refunded,
                UserSpend.sum(spend for _, spend in self._refunded),
                dict(self._banked),
                tuple(self._unbanked),
                self._calls,
                self._worked_s,
                dict(self._by_node),
                dict(self._overshot),
                None if self._enclosed is None else self._enclosed.value(),
            )
        return self._view

    def bank(self, book: Money) -> None:
        """This ledger's usage lines that the account's *book* prices, banked by round at that price
        (`priced_by_round`), and those its root files (`filed`) at its root's: a price once filed never moves, and a
        line it prices nothing for yet stays unread until it does."""
        self._view = None
        if self._enclosed is not None:
            self._enclosed.bank(book)
        lines: list[UsageLine] = []
        kept: list[UsageLine] = []
        for line in self._unbanked:
            (kept if book.booked(line.part) is None else lines).append(line)
        self._unbanked = kept
        for n, rollup in _banked_lines(lines, book, enclosed=self._root_filed).items():
            if (held := self._banked.get(n)) is not None:
                rollup.absorb(held)
            self._banked[n] = rollup


def _root_kind(filings: list[tuple[str | None, TokenUsageKind | None]]) -> TokenUsageKind | None:
    """The kind a spawned run's root files a price at: its first spawner's (`MoneyFold._filings`)."""
    return filings[1][1] if len(filings) > 1 else None


NO_MONEY = MoneyFold().value()


def filed(own: Money, span: NamedSpan) -> Money:
    """*span*'s money as the line reading it files it: an L4 inner ledger's as its root does."""
    if not span.enclosed:
        return own
    return NO_MONEY if own.enclosed is None else own.enclosed


def priced_by_round(own: Money, book: Money, *, enclosed: bool) -> dict[int, SpendRollup]:
    """*own*'s rounds (one ledger's, as `filed` files it): those it banked, and each sent part and replay since at its
    price on the account's *book*."""
    rounds = _banked_lines(own.unbanked, book, enclosed=enclosed)
    for n, rollup in own.banked.items():
        spend_slot(rounds, n, SpendRollup).absorb(rollup)
    return rounds


def _banked_lines(lines: Iterable[UsageLine], book: Money, *, enclosed: bool) -> dict[int, SpendRollup]:
    """*lines* by round, each at its price on *book* (`Money.booked`), filed at that price's kind or, *enclosed*, its
    root's. A part the book prices nothing for is unread there, at the kind its line names."""
    rounds: dict[int, SpendRollup] = {}
    for line in lines:
        part = line.part
        booked = book.booked(part)
        if booked is None:
            price = CallPrice(kind=part.kind, model=None, provider=None, read="unread", usd=None)
            kind, bound_usd = part.kind, None
        else:
            price, bound_usd = booked.price, booked.bound_usd
            root = booked.root_kind if enclosed else None
            kind = price.kind if root is None else root
        billed = isinstance(part, SentPart)
        rollup = spend_slot(rounds, line.usage.spend_round, SpendRollup)
        rollup.bank(line.usage, kind, price, billed=billed, bound_usd=bound_usd)
    return rounds
