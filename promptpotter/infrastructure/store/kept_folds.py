"""Each log's folds, and the answers read off them, kept on disk past the process that made them, so the next one reads on
from there: a file per (log, fold, cut) under the install's cache, at its log's own place (`io.py::folds_dir`). The log is
the truth, so any of these files may be deleted at any time."""

import gc
import hashlib
import logging
import pickle
import sys
import time
from collections.abc import Hashable
from compression import zstd
from functools import cache
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
from typing import Any, NamedTuple

import pydantic

from promptpotter.infrastructure.store.io import (
    FileMark,
    folds_dir,
    holds_mark,
    open_bytes_robust,
    rmtree_robust,
    write_bytes,
)
from promptpotter.shared.plugin_registry import installed_entry_points

logger = logging.getLogger(__name__)

# A shorter log is folded sooner than its folds are found.
WORTH_KEEPING_BYTES = 128 << 10
_STARTED = time.time()
type Marks = tuple[tuple[Path, FileMark], ...]


class Kept(NamedTuple):
    """What was read off a log's first *lines* lines. It stands while every file it was read from holds its mark: a
    fork's chain or the charge book that priced it, then the log itself."""

    value: Any
    lines: int
    marks: Marks


@cache
def _code() -> bytes | None:
    """Every byte a fold may run or read: this package's and each plugin's, and the versions that unpickle it. ``None``
    where a file is newer than this process: a release laid under a running one is not the code it runs."""
    signed = hashlib.sha256(f"{sys.version} {pydantic.VERSION}".encode())
    plugins = {ep.module.partition(".")[0] for ep in installed_entry_points() if ep.group.startswith("promptpotter.")}
    for spec in filter(None, map(find_spec, sorted({__name__.partition(".")[0], *plugins}))):
        files = {file for root in spec.submodule_search_locations or () for file in Path(root).rglob("*.*")}
        for file in sorted(files | {Path(spec.origin or "")}):
            if file.suffix in (".py", ".yaml", ".json"):
                if file.stat().st_mtime > _STARTED:
                    return None
                signed.update(file.read_bytes())
    return signed.digest()


def _place(log: Path, make: Hashable, until: int | None) -> tuple[Path, bytes] | None:
    """Its file, and what its digest covers beside its bytes and the code; ``None`` for a log in no data root, or
    a maker no other process can name."""
    if (home := folds_dir(log)) is None:
        return None
    try:
        named = pickle.dumps((str(log), make, until))
    except pickle.PicklingError, AttributeError, TypeError:
        return None
    return home / hashlib.sha256(named).hexdigest()[:32], named


class _Reader(pickle.Unpickler):
    def find_class(self, module: str, name: str, /) -> Any:
        """A model builds itself as it first validates (`strict_model.py`), which an unpickled one never does."""
        found = super().find_class(module, name)
        if isinstance(found, type) and issubclass(found, pydantic.BaseModel):
            found.model_rebuild()
        return found


def take(log: Path, make: Hashable, until: int | None = None) -> Kept | None:
    if (place := _place(log, make, until)) is None:
        return None
    try:
        with open_bytes_robust(place[0]) as fh:
            digest, state = fh.read(32), fh.read()
        if (code := _code()) is None or hashlib.sha256(code + place[1] + state).digest() != digest:
            return None
        # Nothing it builds is garbage, and each collection meanwhile walks all this process holds.
        gc.disable()
        try:
            kept: Kept = _Reader(BytesIO(zstd.decompress(state))).load()
        finally:
            gc.enable()
        for path, mark in kept.marks:
            with open_bytes_robust(path) as fh:
                if not holds_mark(fh, mark):
                    return None
    except OSError:
        return None
    return kept


def lay(log: Path, make: Hashable, kept: Kept, until: int | None = None) -> bool:
    """Whether it is kept: what cannot be written is not, and refuses no read."""
    if (
        kept.marks[-1][1].end < WORTH_KEEPING_BYTES
        or (place := _place(log, make, until)) is None
        or (code := _code()) is None
    ):
        return False
    try:
        state = zstd.compress(pickle.dumps(kept, pickle.HIGHEST_PROTOCOL), 1)
        write_bytes(place[0], hashlib.sha256(code + place[1] + state).digest() + state)
        # A delete takes the log, then what is kept of it: one that ran since this read left this.
        if not log.exists():
            rmtree_robust(place[0].parent)
    except (OSError, pickle.PicklingError, AttributeError, TypeError) as fault:
        logger.warning("%s: a fold is not kept: %s", log, fault)
        return False
    return True
