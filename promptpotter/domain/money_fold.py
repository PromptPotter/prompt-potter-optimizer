"""THE money fold: holds, bills and releases, read off an account's charge book or a
ledger's own lines, which every spend book and spend read folds."""

from collections.abc import Callable, Collection, Iterable, Mapping
from datetime import datetime
from functools import reduce
from typing import ClassVar, NamedTuple, assert_never, get_args

from promptpotter.domain.cycle_line import NamedSpan, RecordClasses
from promptpotter.domain.records.money import (
    Bill,
    BillsLanded,
    CallPrice,
    Granted,
    HeldOn,
    Hold,
    Refund,
    Release,
    ReplayMetered,
    SpentBefore,
    TokenUsageRecord,
)
from promptpotter.domain.spend import (
    METER_KINDS,
    NESTED_NODE_PREFIX,
    NO_BILLS,
    NO_OVERSHOOT,
    NOTHING,
    Amount,
    Bills,
    BookKey,
    Budget,
    CeilingMeter,
    KeySource,
    LineKey,
    Overshoot,
    Spend,
    TokenAccount,
    TokenUsageKind,
    draws_coupon,
    spend_slot,
    usd_room,
    usd_sum,
)

MoneyRecord = Hold | Bill | Release | Refund | Granted | SpentBefore | ReplayMetered | BillsLanded | TokenUsageRecord


class BookedPrice(NamedTuple):
    """One bill's or replay's price on the account's book, and the kind the root of a spawned run
    files it as (`Hold.spawned`), ``None`` under none; and the USD the book counts one at no price
    at, ``None`` where nothing bounds it."""

    price: CallPrice
    root_kind: TokenUsageKind | None
    bound_usd: float | None


class NodeCalls(NamedTuple):
    calls: int
    cost: Bills

    @property
    def mean(self) -> tuple[float, int]:
        return self.cost.at_bound.usd / self.calls, -(-self.cost.tokens // self.calls)


class Money(NamedTuple):
    """One subject's money: the account's charge book, or one ledger's OWN lines."""

    # Every answered send it holds, each filed once, its `SpentBefore`, and each `Refund` less.
    spent: Spend[BookKey]
    # Each hold no bill or release closed yet: a claim closes with its job's hold.
    open: dict[str, Hold]
    # Each hold at its latest bound, while open or while a kept hold or an unreported send names
    # it; a claim for good, so a stop reads what its run's line claimed.
    holds: dict[str, Hold]
    # Each claim and ceiling `holds` keeps, by its subject (`on`, `ledger`, `job`): its id.
    by_subject: dict[tuple[HeldOn, str | None, str | None], str]
    # What was drawn under each kept hold, by every call and replay beneath it, a spawned job's at its spawner's kind.
    drawn: dict[str, Spend[BookKey]]
    # Every ledger a hold's sends landed on (`Hold.ledger`).
    ledgers: frozenset[str]
    # On the book, by `Hold.ledger`, there from its first call's hold on: each bill and replay on its call's own, and on
    # each spawned job's spawner's above it at that job's kind (`Hold.spawned`). No delete reaches it.
    filed: dict[str, Spend[BookKey]]
    # On the book, by `SentPart.at` or `ReplayPart.at`; only grows, so a view shares it.
    prices: dict[tuple[str, int], BookedPrice]
    # The coupon's face as last granted; ``None`` where no grant names one (`money_admit.py::CouponTerms`).
    granted: Granted | None
    # What the box's keys paid in the coupon's window (`Granted.since`, else ever), less what landings refunded in it.
    coupon_spent: Bills
    # On a ledger: its sent parts and replays by round, banked at their price on the book (`MoneyFold.bank`); and those
    # since, which the book prices at the read (`priced_by_round`).
    banked: dict[int, Spend[LineKey]]
    unbanked: tuple[TokenUsageRecord, ...]
    calls: int
    worked_s: float
    # By (open job hold, node): what a call of the node holds at with `overshoot` on.
    by_node: dict[tuple[str, str], NodeCalls]
    # By each ledger a call's bill is filed on: its own and each spawner's above it (`MoneyFold._filings`).
    overshot: dict[str, Overshoot]
    # A nested run's ledger's sends as its root files them (`TokenUsageRecord.filed_by_root`).
    enclosed: Money | None
    # Each key's latest answer, and whether it was its provider turning the key away.
    answered: dict[KeySource, tuple[str, bool]]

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
        """The claim or ceiling (*job* ``None``) the book keeps on *ledger*, closed or not."""
        hold_id = self.by_subject.get((on, ledger, job))
        return None if hold_id is None else self.holds[hold_id]

    def refiling(self, hold: Hold) -> Hold:
        """*hold* under the id the book filed for its subject (`of_subject`), else as minted: THE door a claim
        or a ceiling is filed through, so a subject keeps one id however its ledger is spelled."""
        filed = self.by_subject.get((hold.on, hold.ledger, hold.job))
        return hold if filed is None else hold.model_copy(update={"hold_id": filed})

    def filed_under(self, under: str) -> Spend[BookKey]:
        """What is filed on each ledger under *under* (relative to the account: a ledger, a cycle's or a campaign's
        directory), its L4 inner runs' by its spawner (`filed`)."""
        # A ledger is a file: none lies under it.
        if (ledger := self.filed.get(under)) is not None:
            return ledger
        return Spend.sum(filed for ledger, filed in self.filed.items() if ledger.startswith(f"{under}/"))

    def prices_more(self, own: Money) -> bool:
        """Whether this book prices a line the ledger's *own* has not banked (`MoneyFold.bank`)."""
        lines = (*own.unbanked, *(() if own.enclosed is None else own.enclosed.unbanked))
        return any(line.money.at in self.prices for line in lines)

    def holding(self, hold_id: str) -> bool:
        above: str | None = hold_id
        while above is not None:
            if above not in self.open:
                return False
            above = self.open[above].parent
        return True

    def runs(self, campaign: str) -> dict[str, Hold]:
        """Each job in flight on a cycle under *campaign* (its directory, `Hold.ceiling`), its claim of the last one it
        landed on: a claim bounding a money axis is the run's own purse, any other draws on the campaign's ceiling."""
        claims = (c for c in self.open.values() if c.job in self.open and (c.ledger or "").startswith(f"{campaign}/"))
        return {claim.job: claim for claim in claims if claim.job is not None}

    def promised(self, campaign: str, meter: CeilingMeter, *, but: str | None) -> dict[str, Amount]:
        """What each run on *campaign* but *but*'s still holds of its ceiling: its purse less what it drew, never under
        its calls out, which are all a run with no purse holds."""

        def held(job: str, purse: Budget) -> Amount:
            calls = (h for h in self.open.values() if h.parent == job and h.resource in METER_KINDS[meter])
            out = reduce(Amount.plus, (self.kept(call, host=False) for call in calls), NOTHING)
            return purse.as_amount.less(self.drawn.get(job, Spend()).metered(meter).at_bound).floored(out)

        return {job: held(job, claim.bound) for job, claim in self.runs(campaign).items() if job != but}

    def drawn_under(self, hold_id: str, *, host: bool) -> Bills:
        if (drawn := self.drawn.get(hold_id)) is None:
            return NO_BILLS
        return drawn.of("host") if host else drawn.sent

    def below(self, hold_id: str, *, host: bool) -> Amount:
        below = (self.kept(child, host=host) for child in self.open.values() if child.parent == hold_id)
        return reduce(Amount.plus, below, NOTHING)

    def kept(self, hold: Hold, *, host: bool) -> Amount:
        """What *hold* still holds of the money above it (*host*: of the coupon): on a bounded
        axis its bound less what was drawn under it, never below what its open children hold; on
        an unbounded one, or on the coupon where it draws no coupon, what they hold."""
        below = self.below(hold.hold_id, host=host)
        if host and not draws_coupon(hold.key_source):
            return below
        spent = self.drawn_under(hold.hold_id, host=host)
        return hold.bound.as_amount.less(spent.at_bound).floored(below)

    def left(self, hold: Hold) -> Amount:
        """*hold*'s bound less what was drawn under it and what its open children hold."""
        drawn = self.drawn_under(hold.hold_id, host=False).at_bound
        return hold.bound.as_amount.less(drawn).less(self.below(hold.hold_id, host=False))

    def held_back(self, excluding: Collection[str]) -> Amount:
        """What the open holds on the account still hold of its coupon, from each root but those
        *excluding* names (`kept`): a bill past a bound is drawn all the same."""
        roots = (
            self.kept(hold, host=True)
            for hold in self.open.values()
            if hold.parent is None and hold.on == "account" and hold.hold_id not in excluding
        )
        return reduce(Amount.plus, roots, NOTHING)


class Claimants:
    """By a claim's subject (`Hold.ledger`: a cycle's ledger), the job whose claim of it the book
    filed last: its holder while in flight (`holders.py::holder_of`), held or not. Its own fold, off the book's holds
    alone, so a run state's one claim folds no money."""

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
        self._spent: Spend[BookKey] = Spend()
        self._enclosed: MoneyFold | None = None
        self._open: dict[str, Hold] = {}
        self._drawn: dict[str, Spend[BookKey]] = {}
        self._holds: dict[str, Hold] = {}
        self._by_subject: dict[tuple[HeldOn, str | None, str | None], str] = {}
        # How many kept holds name each hold as their parent, kept or not: a restate keeps them.
        self._children: dict[str, int] = {}
        # Each job's claims, which close with its hold.
        self._claims: dict[str, set[str]] = {}
        # The call a bill closed, whose settle's later lines may still name it.
        self._settling: str | None = None
        self._ledgers: frozenset[str] = frozenset()
        self._filed: dict[str, Spend[BookKey]] = {}
        self._prices: dict[tuple[str, int], BookedPrice] = {}
        # Rounds' spends each replaced, never mutated, once a view holds them; and the lines past them.
        self._banked: dict[int, Spend[LineKey]] = {}
        self._unbanked: list[TokenUsageRecord] = []
        self._overshot: dict[str, Overshoot] = {}
        self._granted: Granted | None = None
        # Each host bill and refund on the book, by time: a grant sums its window off them once.
        self._host_paid: list[tuple[datetime, Bills]] = []
        self._coupon = NO_BILLS
        self._calls = 0
        self._worked_s = 0.0
        # What each kept call's bills drew, by its hold.
        self._cost: dict[str, Bills] = {}
        self._by_node: dict[tuple[str, str], NodeCalls] = {}
        self._answered: dict[KeySource, tuple[str, bool]] = {}
        # A copy, since the next feed banks into the live sums; one per feed, not per read.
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
                self._close(record.hold_id)
                if record.refused is not None:
                    self._answered[record.refused] = (record.timestamp, True)
            case Refund():
                self._pay(record.timestamp, BookKey(None, "host"), NO_BILLS.less(record.refunded.bills))
            case Granted():
                self._grant(record)
            case SpentBefore():
                self._pay(record.timestamp, BookKey(None, "host"), record.spent.bills)
            case ReplayMetered():
                self._replayed(record)
            case BillsLanded():
                self._filed[record.onto] = self._filed.pop(record.ledger, Spend())
                self._overshot[record.onto] = self._overshot.pop(record.ledger, NO_OVERSHOOT)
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
            self._filed.setdefault(hold.ledger, Spend())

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
            and not self._cost.get(hold_id, NO_BILLS).floor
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
        self._coupon = Bills.sum(paid for at, paid in self._host_paid if self._in_window(at))

    def _pay(self, timestamp: str, key: BookKey, paid: Bills) -> None:
        self._spent = self._spent.adding(key, paid)
        if draws_coupon(key.payer):
            self._host_paid.append((at := datetime.fromisoformat(timestamp), paid))
            if self._in_window(at):
                self._coupon = self._coupon.plus(paid)

    def _replayed(self, replayed: ReplayMetered) -> None:
        """A replay charges nothing: it meters at its own price where a meter prices it, its run's purse included."""
        price, bound_usd = replayed.price, None if replayed.bound is None else replayed.bound.usd
        filings = self._filings(replayed.ledger, price.kind, replayed.hold_id)
        self._prices[replayed.replay_id, 0] = BookedPrice(price, _root_kind(filings), bound_usd)
        bills = price.bills(0, bound_usd)
        self._file(filings, BookKey(None, None, replayed=True), bills)
        self._draw(replayed.hold_id, BookKey(price.kind, None, replayed=True), bills)

    def _bill(self, bill: Bill) -> None:
        price, call = bill.price, self._holds.get(bill.hold_id)
        self._answered[bill.key_source] = (bill.timestamp, False)
        filings = [] if call is None else self._filings(call.ledger, call.resource, call.parent)
        # A call counts its hold's bound once, at its first unpriced bill.
        counted = self._cost.get(bill.hold_id, NO_BILLS).floor
        bound_usd = None if call is None else 0.0 if counted else call.bound.usd
        self._prices[bill.hold_id, bill.part] = BookedPrice(price, _root_kind(filings), bound_usd)
        key, bills = BookKey(price.kind, bill.key_source), price.bills(bill.tokens, bound_usd)
        self._pay(bill.timestamp, key, bills)
        if call is None:
            return
        self._file(filings, key, bills)
        self._settling = call.hold_id
        self._open.pop(call.hold_id, None)
        self._draw(call.parent, key, bills)
        self._cost_of(call, bills)

    def _draw(self, above: str | None, key: BookKey, bills: Bills) -> None:
        while above is not None and (hold := self._holds.get(above)) is not None:
            self._drawn[above] = self._drawn.get(above, Spend()).adding(key, bills)
            if hold.spawned:
                key = key._replace(kind=hold.resource, nested=True)
            above = hold.parent

    def _cost_of(self, call: Hold, part: Bills) -> None:
        """*part* of what *call* drew, by node under its job, and past its hold on each ledger its bill is filed on."""
        before = self._cost.get(call.hold_id)
        first = before is None
        cost = part if before is None else before.plus(part)
        self._cost[call.hold_id] = cost
        if (held := call.bound.usd) is not None:
            was = 0.0 if before is None else max(0.0, usd_room(usd_sum(before.at_bound.usd, -held)))
            past = max(0.0, usd_room(usd_sum(cost.at_bound.usd, -held)))
            if past > was:
                for ledger, _ in self._filings(call.ledger, call.resource, call.parent):
                    if ledger is not None:
                        self._overshot[ledger] = self._overshot.get(ledger, NO_OVERSHOOT).past(was, past)
        job = call.parent
        # A cell between a call and its job names a node; a job's hold names none.
        while job in self._holds and self._holds[job].node is not None:
            job = self._holds[job].parent
        if job is not None and job in self._holds and call.node is not None:
            calls, spent = self._by_node.get((job, call.node), NodeCalls(0, NO_BILLS))
            self._by_node[job, call.node] = NodeCalls(calls + first, spent.plus(part))

    def _file(self, filings: _Filings, key: BookKey, bills: Bills) -> None:
        """*bills* filed on their call's ledger at its own kind, and on each spawned job's spawner's above it at that
        job's kind."""
        for above, (ledger, kind) in enumerate(filings):
            if ledger is not None and kind is not None:
                filed = self._filed.get(ledger, Spend())
                self._filed[ledger] = filed.adding(key._replace(kind=kind, nested=above > 0), bills)

    def _filings(self, ledger: str | None, kind: TokenUsageKind | None, above: str | None) -> _Filings:
        """*ledger* at *kind*, then each spawned job's spawner's ledger at that job's kind, from *above* up."""
        filings = [(ledger, kind)]
        while above is not None and (hold := self._holds.get(above)) is not None:
            if hold.spawned:
                filings.append((hold.ledger, hold.resource))
            above = hold.parent
        return filings

    def _call(self, usage: TokenUsageRecord) -> None:
        self._unbanked.append(usage)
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
                self._ledgers,
                dict(self._filed),
                self._prices,
                self._granted,
                self._coupon.less(NO_BILLS),
                dict(self._banked),
                tuple(self._unbanked),
                self._calls,
                self._worked_s,
                dict(self._by_node),
                dict(self._overshot),
                None if self._enclosed is None else self._enclosed.value(),
                dict(self._answered),
            )
        return self._view

    def bank(self, book: Money) -> None:
        """This ledger's usage lines that the account's *book* prices, banked by round at that price
        (`priced_by_round`), and those its root files (`filed`) at its root's: a price once filed never moves, and a
        line it prices nothing for yet stays unread until it does."""
        self._view = None
        if self._enclosed is not None:
            self._enclosed.bank(book)
        lines: list[TokenUsageRecord] = []
        kept: list[TokenUsageRecord] = []
        for line in self._unbanked:
            (lines if line.money.at in book.prices else kept).append(line)
        self._banked, self._unbanked = _priced(self._banked, lines, book, enclosed=self._root_filed), kept


type _Filings = list[tuple[str | None, TokenUsageKind | None]]


def _root_kind(filings: _Filings) -> TokenUsageKind | None:
    """The kind a spawned run's root files a price at: its first spawner's (`MoneyFold._filings`)."""
    return filings[1][1] if len(filings) > 1 else None


NO_MONEY = MoneyFold().value()


def filed(own: Money, span: NamedSpan) -> Money:
    """*span*'s money as the line reading it files it: an L4 inner ledger's as its root does."""
    if not span.enclosed:
        return own
    return NO_MONEY if own.enclosed is None else own.enclosed


def priced_by_round(own: Money, book: Money, *, enclosed: bool) -> dict[int, Spend[LineKey]]:
    """*own*'s rounds (one ledger's, as `filed` files it): those it banked, and each sent part and replay since at its
    price on the account's *book*."""
    return _priced(own.banked, own.unbanked, book, enclosed=enclosed)


def _priced(
    banked: Mapping[int, Spend[LineKey]], lines: Iterable[TokenUsageRecord], book: Money, *, enclosed: bool
) -> dict[int, Spend[LineKey]]:
    """*banked* with *lines* in their rounds, each at its price on *book* (`Money.prices`), filed at that price's kind
    or, *enclosed*, its root's. A part the book prices nothing for is unread there, at the kind its line names."""
    rounds = {n: Spend(held) for n, held in banked.items()}
    for line in lines:
        price, root_kind, bound_usd = book.prices.get(line.money.at) or BookedPrice(
            CallPrice(kind=line.money.kind, model=None, provider=None, read="unread", usd=None), None, None
        )
        split, tokens = line.tokens, line.tokens.total
        if line.sent is None:
            # Its cache counts would report a prefix holding on calls never made.
            split, tokens = TokenAccount(input=split.input, output=split.output, reasoning=split.reasoning), 0
        key = LineKey(
            (root_kind if enclosed else None) or price.kind,
            line.sent is None,
            line.node.startswith(NESTED_NODE_PREFIX),
            line.node.removeprefix(NESTED_NODE_PREFIX),
            line.role,
            line.arm,
        )
        spend_slot(rounds, line.spend_round, Spend).add(
            key, price.bills(line.tokens.total, bound_usd)._replace(tokens=tokens, split=split)
        )
    return rounds
