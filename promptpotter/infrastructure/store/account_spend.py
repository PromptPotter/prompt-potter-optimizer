"""A campaign's spend is the bills the account's charges filed under it, never `dashboard.json`,
whose spend is cumulative-from-seed and double-counts a fork; the account's is its charges'."""

from collections.abc import Iterable
from datetime import datetime
from math import inf
from pathlib import Path
from typing import ClassVar, NamedTuple

from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import Subject, WorkspaceDir
from promptpotter.domain.records.money import Bill
from promptpotter.domain.records.workspace import TombstoneRecord
from promptpotter.domain.spend import HOST, NO_BILLS, Bills, BookKey, KeySource, Spend
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.layout import campaign_root_dir_for
from promptpotter.infrastructure.store.read_model import LedgerIndex, money_on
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
    """An account's bills, for the activity windows; opened by those reads alone, never by a send."""

    records: ClassVar[RecordClasses] = (Bill,)

    def __init__(self) -> None:
        self._bills: list[Bill] = []

    def feed(self, line: Bill) -> None:
        self._bills.append(line)

    def value(self) -> _Bills:
        return self

    def window(self, since: float, until: float) -> list[Bill]:
        return [bill for bill in self._bills if since <= datetime.fromisoformat(bill.timestamp).timestamp() < until]


LedgerIndex.readers(_Tombstones, _Bills)


def spent_under(charges: ChargeBook, root: Path) -> Spend[BookKey]:
    """What is filed under *root* (a ledger, a cycle's or a campaign's directory), its L4 inner runs' by their
    spawner (`Money.filed_under`)."""
    return money_on(charges.path).filed_under(charges.held_on(root))


def campaign_spend(workspace: WorkspaceDir, charges: ChargeBook, campaign_id: str) -> Spend[BookKey]:
    """What the campaign cost, its cycles' L4 inner runs and its deleted cycles included; the
    account's bill is :func:`account_bill`'s."""
    return spent_under(charges, campaign_root_dir_for(workspace, campaign_id))


def spent_off_line(charges: ChargeBook, campaign_root: Path, line: Iterable[Path]) -> Spend[BookKey]:
    """What the campaign's other branches cost, deleted ones included: all but the cycles of *line*."""
    under, kept = f"{charges.held_on(campaign_root)}/", tuple(f"{charges.held_on(cycle)}/" for cycle in line)
    filed = money_on(charges.path).filed.items()
    return Spend.sum(bills for at, bills in filed if at.startswith(under) and not at.startswith(kept))


def workspace_bank(workspace: WorkspaceDir) -> WorkspaceBank:
    workspace_ledger = CycleEventLog.workspace_path(workspace)
    return LedgerIndex.of(workspace_ledger).view(_Tombstones)


def account_usage(charges: ChargeBook, *, since: float, until: float) -> list[Bill]:
    return LedgerIndex.of(charges.path).view(_Bills).window(since, until)


def key_bills(charges: ChargeBook, key: KeySource, *, since: str) -> Bills:
    """What the key held as *key* paid since it was added: one removed before it may have borne the name."""
    prices, sent = (
        charges.folded.prices,
        account_usage(charges, since=datetime.fromisoformat(since).timestamp(), until=inf),
    )
    paid = (bill for bill in sent if bill.key_source == key)
    return Bills.sum(bill.price.bills(bill.tokens, prices[bill.hold_id, bill.part].bound) for bill in paid)


def account_bill(charges: ChargeBook) -> dict[KeySource, Bills]:
    """By whose key paid, every send since the book's first line, a deleted campaign's and an L4 inner tree's included:
    no campaign delete reaches a charge, and a filed refund (`Refund`) is a line of its own, less. The coupon's
    draw: `Money.coupon_spent`."""
    spent = money_on(charges.path).spent
    return {payer: spent.of(payer).less(NO_BILLS) for payer in (HOST, *spent.by(lambda key: key.payer or HOST))}
