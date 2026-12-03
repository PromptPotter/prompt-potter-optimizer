"""A campaign's spend is the bills the account's charges filed under it, never `dashboard.json`,
whose spend is cumulative-from-seed and double-counts a fork; the account's is its charges'."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import ClassVar, NamedTuple

from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import Subject, WorkspaceDir
from promptpotter.domain.money_fold import bill_paid, still_held
from promptpotter.domain.records.money import Bill, Hold, Refund
from promptpotter.domain.records.workspace import TombstoneRecord
from promptpotter.domain.spend import (
    NOTHING_METERED,
    NOTHING_PAID,
    ZERO_SPEND,
    Budget,
    CeilingMeter,
    PaidSpend,
    UserSpend,
)
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.layout import campaign_root_dir_for
from promptpotter.infrastructure.store.read_model import LedgerIndex, folded, money_on
from promptpotter.infrastructure.store.wallet_store import ChargeBook


class _Tombstones:
    records: ClassVar[RecordClasses] = (TombstoneRecord,)

    def __init__(self) -> None:
        self._metered: dict[tuple[str, CeilingMeter], Budget] = {}
        self._subjects: set[Subject] = set()

    def feed(self, banked: TombstoneRecord) -> None:
        # Filed under the top-level campaign: a sandbox's costs its owner's.
        owner = banked.subject.root_campaign_id
        self._subjects.add(banked.subject)
        for meter, counted in banked.replays_metered.items():
            key = (owner, meter)
            self._metered[key] = self._metered.get(key, NOTHING_METERED).plus(counted)

    def value(self) -> WorkspaceBank:
        return WorkspaceBank(dict(self._metered), frozenset(self._subjects))


class WorkspaceBank(NamedTuple):
    # What a deleted cycle's replays metered: its sends' bills are the account's charges'.
    replays_metered: dict[tuple[str, CeilingMeter], Budget]
    subjects: frozenset[Subject]

    def deleted(self, campaign_id: str) -> bool:
        """Its own tombstone IS the delete's commit: rows a torn delete left count for nothing."""
        return Subject(campaign_id, "") in self.subjects


class _Bills:
    """An account's bills, the ledger each hold's sends land on, and its refunds: for the activity
    windows, a coupon's (`account_bill`'s *since*) and a landing's refund (`billed_under`);
    opened by those reads alone, never by a send."""

    records: ClassVar[RecordClasses] = (Bill, Hold, Refund)

    def __init__(self) -> None:
        self._bills: list[Bill] = []
        self._ledger_of: dict[str, str | None] = {}
        self.refunds: list[Refund] = []
        # Per *since*: how many bills its sum has passed, and that sum.
        self._since: dict[str, tuple[int, PaidSpend]] = {}

    def feed(self, line: Bill | Hold | Refund) -> None:
        match line:
            case Bill():
                self._bills.append(line)
            case Hold():
                self._ledger_of[line.hold_id] = line.ledger
            case Refund():
                self.refunds.append(line)

    def billed_under(self, under: PurePosixPath, since: str | None) -> UserSpend:
        """What the host's key billed, at or after *since*, on the holds whose ledger lies under *under*."""
        start = None if since is None else datetime.fromisoformat(since)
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

    def refunded(self, since: str | None) -> UserSpend:
        start = None if since is None else datetime.fromisoformat(since)
        refunded = ZERO_SPEND
        for refund in self.refunds:
            if start is None or datetime.fromisoformat(refund.timestamp) >= start:
                refunded = refunded.plus(refund.refunded.spend)
        return refunded

    def value(self) -> _Bills:
        return self

    def window(self, since: float, until: float) -> list[Bill]:
        return [
            bill
            for bill in self._bills
            if since <= datetime.fromisoformat(bill.timestamp).timestamp() < until
        ]

    def billed_since(self, since: str) -> PaidSpend:
        """Summed on from the bill its last ask stood at, in filing order: a read under the
        admission gate costs the bills filed since, never the book."""
        start = datetime.fromisoformat(since)
        at, billed = self._since.get(since, (0, NOTHING_PAID))
        fresh = self._bills[at:]
        for bill in fresh:
            if datetime.fromisoformat(bill.timestamp) >= start:
                billed = billed.plus(bill_paid(bill))
        self._since[since] = (at + len(fresh), billed)
        return billed


LedgerIndex.readers(_Tombstones, _Bills)


def spent_under(charges: ChargeBook, root: Path) -> PaidSpend:
    """What the sends filed under *root* (a ledger, a cycle's or a campaign's directory) cost, its
    L4 inner runs' by their spawner (`Money.filings_under`), and what its unpriced bills still
    hold (`Money.unpriced`): no delete reaches it."""
    money = money_on(charges.path)
    filed = money.filings_under(charges.held_on(root))
    return filed.spent.plus(still_held(h for h in money.unpriced if h.hold_id in filed.unpriced))


def campaign_spend(workspace: WorkspaceDir, charges: ChargeBook, campaign_id: str) -> PaidSpend:
    """What the campaign cost, its cycles' L4 inner runs and its deleted cycles included; the
    account's bill is :func:`account_bill`'s."""
    return spent_under(charges, campaign_root_dir_for(workspace, campaign_id))


def workspace_bank(workspace: WorkspaceDir) -> WorkspaceBank:
    workspace_ledger = CycleEventLog.workspace_path(workspace)
    return LedgerIndex.of(workspace_ledger).view(_Tombstones)


def account_usage(charges: ChargeBook, *, since: float, until: float) -> list[Bill]:
    return LedgerIndex.of(charges.path).view(_Bills).window(since, until)


def account_bill(charges: ChargeBook, *, since: str | None = None) -> PaidSpend:
    """Every send the account made, a deleted campaign's and an L4 sandbox's included: no delete
    reaches a charge, and a landing's refund is a line of its own, less. *since* (a coupon's
    `CouponGrant.granted_at`) windows it: each bill, unpriced hold and refund at or after it."""
    money = money_on(charges.path)
    bills = LedgerIndex.of(charges.path).view(_Bills)
    if since is None:
        bill = money.spent.plus(still_held(money.unpriced))
    else:
        start = datetime.fromisoformat(since)

        def after(line: Hold) -> bool:
            return datetime.fromisoformat(line.timestamp) >= start

        bill = bills.billed_since(since).plus(still_held(filter(after, money.unpriced)))
    return bill._replace(host=bill.host.less(bills.refunded(since)))


def billed_under(
    charges: ChargeBook, roots: Iterable[Path], *, since: str | None
) -> dict[Path, UserSpend]:
    """What the host's key billed the account, at or after *since*, for the sends that landed
    under each of *roots* (a run's directory): a landing that drops it refunds that (`Refund`).
    Folded once, held by no index, so a landing's plan writes nothing (no fold snapshot)."""
    bills = folded(charges.path, _Bills, start=None, until=None)
    return {root: bills.billed_under(PurePosixPath(charges.held_on(root)), since) for root in roots}
