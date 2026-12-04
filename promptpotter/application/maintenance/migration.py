"""Run data carried from the landing key it was written under to this code's: one step per key move, each a pure
translator over the files of the shapes it leaves, walked in order before the landing's proof. The code reads one
shape; a step is the only place an old shape is named (`steps.py::STEPS`)."""

import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Sequence
from pathlib import Path
from typing import Any, NamedTuple

from promptpotter.infrastructure.store.file_kinds import compiled
from promptpotter.infrastructure.store.io import (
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
    """A data root as one walk of steps reads and writes it: on disk, or, for a dry run, into an overlay that each
    later step reads, so its counts are the ones a landing would write. Counts what each step did, by what."""

    def __init__(self, home: Path, *, writes: bool) -> None:
        self.home = home
        self._writes = writes
        self._overlay: dict[Path, bytes | None] = {}
        # Listed once, then kept by the steps' own writes and removes: a root's archive is large.
        self._present: set[Path] | None = None
        self.did: Counter[str] = Counter()

    def _listed(self) -> set[Path]:
        if self._present is None:
            self._present = {path for path, _st in iter_files(self.home)} if self.home.is_dir() else set()
        return self._present

    def files(self, *globs: str) -> list[Path]:
        """Every file under the root whose path from it matches one of *globs*, in path order."""
        matcher = compiled(globs)
        return sorted(p for p in self._listed() if matcher.match(p.relative_to(self.home).as_posix()) is not None)

    def read(self, path: Path) -> bytes:
        raw = self._overlay[path] if path in self._overlay else read_bytes_optional(path)
        if raw is None:
            raise StepRefusedError(path, "gone since the step listed it")
        return raw

    def json(self, path: Path) -> Any:
        try:
            return json.loads(self.read(path))
        except ValueError as exc:
            raise StepRefusedError(path, f"not JSON: {exc}") from exc

    def lines(self, path: Path) -> list[dict[str, Any]]:
        """Its JSON lines; a line that is not a JSON object refuses."""
        rows: list[dict[str, Any]] = []
        for at, line in enumerate(self.read(path).decode("utf-8").splitlines(), start=1):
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
        self._listed().add(path)
        if self._writes:
            path.parent.mkdir(parents=True, exist_ok=True)
            write_bytes(path, raw)
        else:
            self._overlay[path] = raw

    def write_lines(self, path: Path, rows: Iterable[dict[str, Any]]) -> None:
        self.write(path, "".join(f"{json.dumps(row, separators=(',', ':'))}\n" for row in rows).encode("utf-8"))

    def remove(self, path: Path) -> None:
        self._listed().discard(path)
        if self._writes:
            unlink_robust(path)
        else:
            self._overlay[path] = None

    def move(self, path: Path, to: Path, rows: Iterable[dict[str, Any]] | None = None) -> None:
        """*path* under the name *to*, as its bytes or as *rows*, its write lock gone with it: no process holds one
        while a landing walks its steps (`landing.py::walk_steps`)."""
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
    """Each step translated over *tree* in order, with its line: a caller that writes stamps each before the next."""
    for step in walk:
        tree.did = Counter()
        if step.translate is not None:
            step.translate(tree)
        yield step, step.said(tree.did)
