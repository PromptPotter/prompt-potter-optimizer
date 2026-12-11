from collections.abc import Collection
from functools import partial
from pathlib import Path

from promptpotter.domain.activity import ActivityAt
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.projection_envelope import ProjectionEnvelope
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex


class CycleLedgerTail:
    """A cycle's frames off its ledger's index, as a reader filing *kinds* reads them: its one cursor is the line it
    stands at, and a frame's activity and its sequence are read off one head. It opens no file, so a caller on an
    event loop offloads only the index's own read of another process's appends (``asyncio.to_thread``)."""

    def __init__(self, cycle_dir: Path, cycle_id: str, kinds: Collection[CommandKind]) -> None:
        self._cycle_id = cycle_id
        self._kinds = kinds
        self._ledger_path = CycleLayout(cycle_dir).ledger
        self._line = 0

    def _frames(self, feed: ActivityAt, lines: list[tuple[int, str]]) -> list[ProjectionEnvelope]:
        activity = feed.read_by(self._kinds)
        return [
            ProjectionEnvelope(kind=kind, cycle_id=self._cycle_id, sequence=at, activity=activity) for at, kind in lines
        ]

    def snapshot_frame(self) -> ProjectionEnvelope:
        """The head the index holds and its activity: no prefix is folded for a connect, and a record landing past
        that head is the tail's next frame."""
        feed = LedgerIndex.of(self._ledger_path).view(CycleState, read=CycleState.chat)
        # The feeder stamps every line it reads on a `Positioned` fold, so this is the head's count.
        self._line = feed.at_offset + 1
        return self._frames(feed, [(self._line, "stream_snapshot")])[0]

    def read_new(self) -> list[ProjectionEnvelope]:
        """A batch ends at the index's head, so its frames carry the activity there and no batch refolds: a line
        landing after the view waits for the next batch. A ledger that restarted below the cursor (its file made
        again, shorter) is a snapshot at its new head, never a stall on lines the cursor stands past."""
        stood, read = self._line, partial(CycleState.lines_past, line=self._line)
        feed, lines = LedgerIndex.of(self._ledger_path).view(CycleState, read=read)
        self._line = feed.at_offset + 1
        return self._frames(feed, [(self._line, "stream_snapshot")] if self._line < stood else lines)
