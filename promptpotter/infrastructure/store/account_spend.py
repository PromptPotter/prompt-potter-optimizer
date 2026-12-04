"""A campaign's spend is the bills the account's charges filed under it, never `dashboard.json`,
whose spend is cumulative-from-seed and double-counts a fork; the account's is its charges'."""

from collections.abc import Iterable
from datetime import datetime
from functools import reduce
from pathlib import Path, PurePosixPath
from typing import ClassVar, NamedTuple

from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import Subject, WorkspaceDir
from promptpotter.domain.money_fold import bill_paid, still_held
from promptpotter.domain.records.money import Bill, Granted, Hold, Refund
from promptpotter.domain.records.workspace import TombstoneRecord
from promptpotter.domain.spend import ZERO_SPEND, PaidSpend, UserSpend
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.layout import campaign_root_dir_for
from promptpotter.infrastructure.store.read_model import LedgerIndex, folded, money_on
from promptpotter.infrastructure.store.wallet_store import ChargeBook


class _Tombstones:
    records: ClassVar[RecordClasses] = (TombstoneRecord,)

    def __init__(self) -> None:
        self._subjects: set[Subject] = set()

    def feed(self, banked: TombstoneRecord) -> None:
        self._subjects.add(banked.subject)

    def value(self) -> WorkspaceBank:
        return WorkspaceBank(frozenset(self._subjects))


class WorkspaceBank(NamedTuple):
    subjects: frozenset[Subject]

    def deleted(self, campaign_id: str) -> bool:
        """Its own tombstone IS the delete's commit: rows a torn delete left count for nothing."""
        return Subject(campaign_id, "") in self.subjects


class _Bills:
    """An account's bills, the ledger each hold's sends land on, its refunds and its coupon's window: for the activity
    windows, the account's bill and a landing's refund (`billed_under`); opened by those reads alone, never by a
    send."""

    records: ClassVar[RecordClasses] = (Bill, Hold, Refund, Granted)

    def __init__(self) -> None:
        self._bills: list[Bill] = []
        # Where the coupon draws from (`Granted.since`): ``None`` is the account's whole life.
        self.since: str | None = None
        self._ledger_of: dict[str, str | None] = {}
        self.refunds: list[Refund] = []

    def feed(self, line: Bill | Hold | Refund | Granted) -> None:
        match line:
            case Granted():
                self.since = line.since
            case Bill():
                self._bills.append(line)
            case Hold():
                self._ledger_of[line.hold_id] = line.ledger
            case Refund():
                self.refunds.append(line)

    def billed_under(self, under: PurePosixPath) -> UserSpend:
        """What the host's key billed in the coupon's window on the holds whose ledger lies under *under*."""
        start = None if self.since is None else datetime.fromisoformat(self.since)
        billed = ZERO_SPEND
        for bill in self._bills:
            ledger = self._ledger_of.get(bill.hold_id)
            if (
                ledger is not None
                and PurePosixPath(ledger).is_relative_to(under)
                and (start is None or datetime.fromisoformat(bill.timestamp) >= start)
            ):
                billed = billed.plus(bill_paid(bill).host)
        return billed

    @property
    def refunded(self) -> UserSpend:
        return reduce(UserSpend.plus, (refund.refunded.spend for refund in self.refunds), ZERO_SPEND)

    def value(self) -> _Bills:
        return self

    def window(self, since: float, until: float) -> list[Bill]:
        return [bill for bill in self._bills if since <= datetime.fromisoformat(bill.timestamp).timestamp() < until]


LedgerIndex.readers(_Tombstones, _Bills)


def spent_under(charges: ChargeBook, root: Path) -> PaidSpend:
    """What the sends filed under *root* (a ledger, a cycle's or a campaign's directory) cost, its L4 inner runs' by
    their spawner (`Money.spent_under`)."""
    return money_on(charges.path).spent_under(charges.held_on(root))


def campaign_spend(workspace: WorkspaceDir, charges: ChargeBook, campaign_id: str) -> PaidSpend:
    """What the campaign cost, its cycles' L4 inner runs and its deleted cycles included; the
    account's bill is :func:`account_bill`'s."""
    return spent_under(charges, campaign_root_dir_for(workspace, campaign_id))


def workspace_bank(workspace: WorkspaceDir) -> WorkspaceBank:
    workspace_ledger = CycleEventLog.workspace_path(workspace)
    return LedgerIndex.of(workspace_ledger).view(_Tombstones)


def account_usage(charges: ChargeBook, *, since: float, until: float) -> list[Bill]:
    return LedgerIndex.of(charges.path).view(_Bills).window(since, until)


def account_bill(charges: ChargeBook) -> PaidSpend:
    """Every send the account made, a deleted campaign's and an L4 sandbox's included: no delete reaches a charge, and a
    landing's refund is a line of its own, less. What the coupon drew is its window's (`Money.coupon_spent`)."""
    money = money_on(charges.path)
    bill = money.spent.plus(still_held(money.unpriced))
    return bill._replace(host=bill.host.less(LedgerIndex.of(charges.path).view(_Bills).refunded))


def billed_under(charges: ChargeBook, roots: Iterable[Path]) -> dict[Path, UserSpend]:
    """What the host's key billed the account in its coupon's window (`Granted.since`) for the sends that landed under
    each of *roots* (a run's directory): a landing that drops it refunds that (`Refund`). Folded once, held by no
    index, so a landing's plan writes nothing (no fold snapshot)."""
    bills = folded(charges.path, _Bills, start=None, until=None)
    return {root: bills.billed_under(PurePosixPath(charges.held_on(root))) for root in roots}
