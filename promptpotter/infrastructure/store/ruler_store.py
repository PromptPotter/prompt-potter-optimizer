"""The tenant's ONE δ ruler: each election's rows, folded after it; the line count is the version."""

from collections.abc import Iterable
from pathlib import Path
from typing import Any, ClassVar

from promptpotter.domain.ruler import RulerFold, RulerOwn, RulerReach, RulerRow, RulerScope
from promptpotter.infrastructure.store.read_model import Log, line_view, model_line
from promptpotter.shared.errors import FileKind

RULER_FILE = "ruler.jsonl"


class _Folds:
    kind: ClassVar[FileKind] = FileKind.RULER

    def __init__(self) -> None:
        self.at_offset = -1
        self._folds: list[RulerFold | None] = []

    def feed(self, line: dict[str, Any]) -> None:
        # An unreadable line still holds its version, or every later version would shift.
        self._folds.extend([None] * (self.at_offset - len(self._folds)))
        self._folds.append(RulerFold.model_validate(line))

    def value(self) -> tuple[RulerFold | None, ...]:
        return tuple(self._folds)


class RulerStore:
    """Rooted at the TENANT, never the archive home, which accounts may share."""

    def __init__(self, tenant_dir: Path) -> None:
        self.path = tenant_dir / RULER_FILE
        self._log = Log[RulerFold](self.path, model_line)

    def _folds(self) -> tuple[RulerFold | None, ...]:
        return line_view(self.path, _Folds)

    def version(self) -> int:
        return len(self._folds())

    def rows(self, scope: RulerScope, reach: RulerReach) -> list[RulerRow]:
        """Each individual's LAST answer to a cell within *reach*, so a re-measured parent is one row per cell."""
        last: dict[tuple[str, str], RulerRow] = {}
        for line, fold in enumerate(self._folds()[: reach.version]):
            if fold is None or fold.scope != scope or not reach.holds(line, fold):
                continue
            for row in fold.rows:
                last[(row[0], row[1])] = row
        return list(last.values())

    def fold(self, scope: RulerScope, rows: Iterable[RulerRow], *, campaign: str, own: RulerOwn | None) -> None:
        """Only what moves the ruler the folding run reads: a re-closed round or a re-measured
        parent ticks no version. Read under the write, so two runs folding at once never file one row twice."""

        def moved() -> list[RulerFold]:
            now = {(a, key): y for a, key, y in self.rows(scope, RulerReach(version=self.version(), own=own))}
            held = list({(a, key): (a, key, y) for a, key, y in rows if now.get((a, key)) != y}.values())
            return [RulerFold(scope=scope, rows=held, campaign=campaign)] if held else []

        self._log.append_made(moved)
