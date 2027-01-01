"""The handles the run scope (`infrastructure/run_scope.py::RunScope`) lends a call deep in a backend
that holds no session, each typed by what tells it apart, so the scope imports none of the modules
reading it back. A handle's own module narrows it at its one reader (`run_scope.py::held`)."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.paired_reading import MeasuredPass
from promptpotter.domain.records.lineage import SpawnedBy
from promptpotter.domain.records.money import RootFiling
from promptpotter.domain.spend import TokenUsageKind
from promptpotter.shared.identity import IdentityContext


class LedgerHandle(Protocol):  # `ledger.py::CycleEventLog`
    @property
    def path(self) -> Path: ...


class RootHandle(Protocol):  # `store/root.py::Root`
    @property
    def home(self) -> Path: ...

    @property
    def jobs_dir(self) -> Path: ...


class AccountHandle(Protocol):  # `stores.py::Stores`: the keys, coupon and rate share sent on
    @property
    def identity(self) -> IdentityContext: ...

    @property
    def root(self) -> RootHandle: ...


class SpendHandle(Protocol):  # `spend_book.py::SpendBook`
    def root_filing(self) -> RootFiling | None: ...


class PauseHandle(Protocol):  # `run_phase_control.py::RunControl`
    def pause_requested(self) -> bool: ...

    @property
    def rung_by(self) -> tuple[Path, ...]: ...


class FlightHandle(Protocol):  # `run_phase_control.py::FlightGauge`
    def touch(self) -> None: ...


class SendBudgetHandle(Protocol):  # `send_pacing.py::SendBudget`
    attempts: int


class MemoryHandle(Protocol):  # `archive_queries.py::MemoryScope`
    @property
    def walks(self) -> object: ...


class CellLineHandle(Protocol):  # `sample_measurement.py::CellLine`
    # Why the cycle it asks for has not started, while its seat waits on a backend.
    waits: str | None

    def hop(self) -> CycleHop | None: ...


@dataclass(frozen=True)
class LaunchClock:
    """A launch's one instant, taken where its scope opens: ISO for the launch's record, monotonic for
    the wall-clock axis its book meters."""

    started_at: str
    monotonic: float


@dataclass
class PressWait:
    """What a press still waits for its backends and its models' list, all their answers together: only the one who
    pressed waits on them."""

    left_s: float = 5.0


@dataclass(frozen=True)
class Spawner:
    """An L4 inner cell's spawner (`tasks.py::enter_inner_cell`): its book, the kind it files the
    cell's sends as, the ROOT's round and the outer pass whose cell it is, the ledger it files them
    on, and the panel cell it measures. Its seat's job holds on it (`money_admit.py::job_hold`); the
    cell's run's book nests in it."""

    book: SpendHandle
    kind: TokenUsageKind
    root_round: int | None
    root_pass: MeasuredPass
    ledger: Path
    task: str

    @property
    def seated_by(self) -> SpawnedBy:
        """The outer work-item its seat measures: what each launch of the seat files as its asker."""
        assert self.root_round is not None, "a seat is asked inside a round"
        host = self.root_pass
        return SpawnedBy(round=self.root_round, individual_id=host.arm.key, role=host.role, task=self.task)
