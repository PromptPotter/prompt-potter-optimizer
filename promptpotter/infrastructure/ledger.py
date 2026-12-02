from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path

from promptpotter.domain.cycle_paths import CycleDir, WorkspaceDir
from promptpotter.domain.records import CycleRecord
from promptpotter.infrastructure.run_scope import held, run_scope
from promptpotter.infrastructure.store.io import WORKSPACE_STATE_DIR
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex, Projection, ledger_log


class CycleEventLog:
    """A ledger's appender: its offsets and its projections are its `LedgerIndex`'s."""

    def __init__(self, path: Path) -> None:
        self._log = ledger_log(path)

    @classmethod
    def open(cls, cycle_dir: CycleDir) -> CycleEventLog:
        """Makes nothing: its first append makes `.runtime/` under the cycle (`io.py::make_dirs`)."""
        return cls(CycleLayout(Path(cycle_dir)).ledger)

    @staticmethod
    def workspace_path(workspace_dir: WorkspaceDir) -> Path:
        """Never creates it: a read must not mint a `.workspace/` in a tenant that wrote none."""
        return Path(workspace_dir) / WORKSPACE_STATE_DIR / "events.jsonl"

    @classmethod
    def open_workspace(cls, workspace_dir: WorkspaceDir) -> CycleEventLog:
        return cls(cls.workspace_path(workspace_dir))

    @property
    def path(self) -> Path:
        return self._log.path

    def append(self, *records: CycleRecord) -> int:
        """One locked write; the last record's offset. A scored cell's five appends are five moments,
        never one batch: the hold before its send (decisions.md § 0003), a bill per send, the start
        as the live marker, the priced key, the score."""
        index = LedgerIndex.of(self.path)
        # The offset is the record's LINE, as the index counts it, another writer's lines included.
        landed = self._log.append(*records).each()
        return [
            index.land(raw, at, record) for (raw, at), record in zip(landed, records, strict=True)
        ][-1]

    @property
    def next_offset(self) -> int:
        """Complete lines alone, as every reader counts them: a torn tail is no offset, and the next
        append cuts it away before it lands (`io.py::append_line`)."""
        return LedgerIndex.of(self.path).line_count()


class MutedLog:
    """A probe render's ledger: every cycle's records land nowhere (`append_record` answers ``None``)."""

    path = Path(os.devnull)


def bound_ledger(what: str) -> CycleEventLog | None:
    """The run scope's ledger; ``None`` where a probe render mutes it."""
    if (ledger := run_scope().ledger) is None:
        raise RuntimeError(
            f"{what}: no cycle ledger is bound, so this record would reach no file. Bind one "
            "where the entry opens its run scope (`run_optimization`, `verb_ledger`)."
        )
    return None if isinstance(ledger, MutedLog) else held(ledger, CycleEventLog)


def append_record(
    *records: CycleRecord, on: CycleDir | None = None, projecting: Iterable[Projection] = ()
) -> int | None:
    """THE append door: onto the run scope's ledger, or *on*'s, a named cycle's, through the scope's
    own handle where it is bound there (a second is a second appender), with *projecting* held for
    the append. ``None``: the scope is muted, every cycle's. A failed append raises to the call site."""
    if on is None:
        ledger = bound_ledger(type(records[0]).__name__)
    elif isinstance(bound := run_scope().ledger, MutedLog):
        ledger = None
    else:
        ledger = CycleEventLog.open(on)
        if isinstance(bound, CycleEventLog) and bound.path == ledger.path:
            ledger = bound
    if ledger is None:
        return None
    with LedgerIndex.of(ledger.path).projecting() as held:
        for projection in projecting:
            held.add(projection)
        return ledger.append(*records)
