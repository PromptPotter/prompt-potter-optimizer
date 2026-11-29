from __future__ import annotations

import threading
from pathlib import Path
from typing import ClassVar

from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.dashboard_fold import LiveDashboard
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.rounds import RoundClosedRecord
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection


class DashboardCheckout(Projection):
    """`dashboard.json`: its ledger's `CycleState.dashboard`, written out at each round's close and
    at its drain, so two runs of one tree write it at the same lines; a write that cannot land is
    its ledger's warning (`LedgerIndex.shielded`). It folds nothing: a close only times the write."""

    derives: ClassVar[str] = "dashboard.json"

    def __init__(self, cycle_dir: CycleDir) -> None:
        self._index = LedgerIndex.of(CycleLayout(Path(cycle_dir)).ledger)
        self._path = CycleLayout(Path(cycle_dir)).dashboard
        self._lock = threading.Lock()

    def state(self) -> LiveDashboard | None:
        """The dashboard as its ledger stands now; ``None`` before its first wiring."""
        return self._index.view(CycleState, read=CycleState.dashboard)

    def feed(self, record: CycleRecord) -> None:
        if isinstance(record, RoundClosedRecord):
            self._drained()

    def drain(self) -> None:
        """Writes it now, through its index's guard."""
        self._index.shielded(self, self._drained)

    def _drained(self) -> None:
        with self._lock:
            if (state := self.state()) is not None:
                write_json(self._path, state.model_dump(), default=str)
