"""Run data carried from the landing key it was written under to this code's: one step per key move, each a pure
translator over the files of the shapes it leaves, walked in order before the landing's proof. The code reads one
shape; a step is the only place an old shape is named (`steps.py::STEPS`)."""

import gzip
import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from pathlib import Path
from typing import Any, NamedTuple

from promptpotter.infrastructure.store.file_kinds import compiled
from promptpotter.infrastructure.store.io import (
    gzipped,
    iter_files,
    read_bytes_optional,
    unlink_robust,
    write_bytes,
    write_lock_name,
)


class StepRefusedError(Exception):
    """A file a step cannot translate: named, and the landing writes nothing more."""

    def __init__(self, path: Path | None, why: str) -> None:
        super().__init__(why if path is None else f"{path}: {why}")
        self.path = path
        self.why = why


class StepTree:
    """A data root as one walk of steps reads and writes it, a dry run's on a clone (`landing.py::_proven_on_clone`).
    Counts what each step did, by what."""

    def __init__(self, home: Path) -> None:
        self.home = home
        # Listed once, then kept by the steps' own writes and removes: a root's archive is large.
        self._present: set[Path] | None = None
        self.did: Counter[str] = Counter()
        # The file a stray error in a translator is laid to (`translated`).
        self.last_read: Path | None = None

    def _listed(self) -> set[Path]:
        if self._present is None:
            self._present = {path for path, _st in iter_files(self.home)} if self.home.is_dir() else set()
        return self._present

    def files(self, *globs: str) -> list[Path]:
        """Every file under the root whose path from it matches one of *globs*, in path order."""
        matcher = compiled(globs)
        return sorted(p for p in self._listed() if matcher.match(p.relative_to(self.home).as_posix()) is not None)

    def read(self, path: Path) -> bytes:
        self.last_read = path
        if (raw := read_bytes_optional(path)) is None:
            raise StepRefusedError(path, "gone since the step listed it")
        return raw

    def json(self, path: Path) -> Any:
        try:
            return json.loads(self.read(path))
        except ValueError as exc:
            raise StepRefusedError(path, f"not JSON: {exc}") from exc

    def lines(self, path: Path) -> list[dict[str, Any]]:
        """Its JSON lines, split on ``\n`` alone (a row's text may hold a U+2028), a ``.gz`` file's unzipped (the
        archive's cold tier, `io.py::gzipped`); a line not a JSON object refuses."""
        raw = self.read(path)
        text = (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode("utf-8")
        rows: list[dict[str, Any]] = []
        for at, line in enumerate(text.split("\n"), start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError as exc:
                raise StepRefusedError(path, f"line {at} is not JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise StepRefusedError(path, f"line {at} is no JSON object")
            rows.append(row)
        return rows

    def write(self, path: Path, raw: bytes) -> None:
        """Whole, replacing the file (`io.py::write_bytes`), never in place: a clone's write reaches no original."""
        self._listed().add(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_bytes(path, raw)

    def write_json(self, path: Path, doc: object) -> None:
        """A JSON document as its store writes one (`io.py::write_json`): a text outside ASCII as itself."""
        self.write(path, json.dumps(doc, indent=2, ensure_ascii=False).encode("utf-8"))

    def write_lines(self, path: Path, rows: Iterable[dict[str, Any]]) -> None:
        """Its JSON lines, a ``.gz`` file's zipped as the cold tier writes one (`io.py::gzipped`)."""
        text = "".join(f"{json.dumps(row, separators=(',', ':'))}\n" for row in rows)
        self.write(path, gzipped(text) if path.suffix == ".gz" else text.encode("utf-8"))

    def remove(self, path: Path) -> None:
        self._listed().discard(path)
        unlink_robust(path)

    def move(self, path: Path, to: Path, rows: Iterable[dict[str, Any]] | None = None) -> None:
        """*path* under the name *to*, as its bytes or as *rows*, its write lock gone with it: no process holds one
        while a landing walks its steps (`landing.py::land`)."""
        if rows is None:
            self.write(to, self.read(path))
        else:
            self.write_lines(to, rows)
        self.remove(path)
        if (lock := path.with_name(write_lock_name(path.name))) in self._listed():
            self.remove(lock)


class Step(NamedTuple):
    """One landing-key move: the key whose shapes it *leaves*, the one it *enters*, and why in one line. An empty step
    (`translate` ``None``) is a move no written file needs translated for."""

    leaves: str
    enters: str
    why: str
    translate: Callable[[StepTree], None] | None = None

    def said(self, did: Counter[str]) -> str:
        counted = ", ".join(f"{n:,} {what}" for what, n in sorted(did.items()) if n) or "nothing to translate"
        return f"step {self.leaves[:8]} → {self.enters[:8]} ({self.why}): {counted}"


def steps_from(key: str, current: str, steps: Sequence[Step]) -> tuple[Step, ...]:
    """The walk from the data written under *key* to *current*: a key no step leaves refuses."""
    by_leaves = {step.leaves: step for step in steps}
    walk: list[Step] = []
    while key != current:
        if (step := by_leaves.get(key)) is None:
            raise StepRefusedError(None, f"the data root was written under landing key {key}, which no step leaves")
        walk.append(step)
        key = step.enters
    return tuple(walk)


def translated(tree: StepTree, walk: Sequence[Step]) -> Iterator[tuple[Step, str]]:
    """Each step translated over *tree* in order, with its line: a caller that writes stamps each before the next.

    Any other error a translator raises (a key a shape it did not expect lacks) refuses on the file the tree, the one
    read door, read last, its type and text the why. One that reads A, then B, then fails on A's data is laid to B:
    its read order is what moves then, never a second tracker."""
    for step in walk:
        tree.did, tree.last_read = Counter(), None
        if step.translate is not None:
            try:
                step.translate(tree)
            except Exception as stray:
                if isinstance(stray, StepRefusedError):
                    raise
                raise StepRefusedError(tree.last_read, f"{type(stray).__name__}: {stray}") from stray
        yield step, step.said(tree.did)
