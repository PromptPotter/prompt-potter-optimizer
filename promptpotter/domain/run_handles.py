"""The handles the run scope (`infrastructure/run_scope.py::RunScope`) lends a call deep in a backend
that holds no session, each typed by what tells it apart, so the scope imports none of the modules
reading it back. A handle's own module narrows it at its one reader (`run_scope.py::held`)."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from promptpotter.domain.records.money import RootFiling
from promptpotter.shared.identity import TenantId


class LedgerHandle(Protocol):  # `ledger.py::CycleEventLog`
    @property
    def path(self) -> Path: ...


class AccountHandle(Protocol):  # `stores.py::Stores`: the keys, coupon and rate share sent on
    @property
    def tenant_id(self) -> TenantId: ...


class SpendHandle(Protocol):  # `spend_book.py::SpendBook`
    def root_filing(self) -> RootFiling | None: ...


class SendBudgetHandle(Protocol):  # `send_pacing.py::SendBudget`
    attempts: int


class MemoryHandle(Protocol):  # `archive_queries.py::MemoryScope`
    @property
    def walks(self) -> object: ...
