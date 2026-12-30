from collections.abc import Collection, Sequence
from functools import partial
from pathlib import Path

from promptpotter.domain.activity import ActivityAt
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.cycle_paths import CyclePath, Subject
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.projection_envelope import ProjectionEnvelope
from promptpotter.infrastructure.store.layout import CycleLayout
from promptpotter.infrastructure.store.read_model import LedgerIndex


class CycleLedgerTail:
    """A cycle's frames off its ledger's index, as a reader filing *kinds* reads them: its one cursor is the line it
    stands past, and a frame's activity and its sequence are read off one head. Opened on a *since*, it stands past that
    line; on none, its first batch is a snapshot. It opens no file, so a caller on an event loop offloads only the
    index's own read of another process's appends (``asyncio.to_thread``)."""

    def __init__(self, cycle_dir: Path, path: CyclePath, kinds: Collection[CommandKind], since: int | None) -> None:
        self._path = path
        self._kinds = kinds
        self._ledger_path = CycleLayout(cycle_dir).ledger
        self._line = None if since is None else since + 1

    def read_new(self) -> list[ProjectionEnvelope]:
        """A batch ends at the index's head, so its frames carry the activity there and no batch refolds: a line
        landing after the view waits for the next batch."""
        index = LedgerIndex.of(self._ledger_path)
        if self._line is None:
            feed = index.view(CycleState, read=CycleState.chat)
            # The feeder stamps every line it reads on a `Positioned` fold, so this is the head's offset.
            self._line = feed.at_offset + 1
            return self._frames(feed, [(feed.at_offset if self._line else None, "stream_snapshot")])
        feed, lines = index.view(CycleState, read=partial(CycleState.lines_past, line=self._line))
        # A cursor past the head (one no frame served) answers nothing until the ledger grows past it.
        self._line = max(self._line, feed.at_offset + 1)
        return self._frames(feed, lines)

    def _frames(self, feed: ActivityAt, lines: Sequence[tuple[int | None, str]]) -> list[ProjectionEnvelope]:
        activity = feed.read_by(self._kinds, Subject.of(self._path).address)
        cycle_id = self._path[-1].cycle_id
        return [ProjectionEnvelope(kind=kind, cycle_id=cycle_id, sequence=at, activity=activity) for at, kind in lines]
