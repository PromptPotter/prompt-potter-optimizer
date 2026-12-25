"""The data root's row vocabulary, below every store, so a layout declares its files as rows (`data_root.py::KINDS`)."""

import functools
import re
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from pathlib import Path, PurePath
from typing import Any, NamedTuple, overload

from pydantic import TypeAdapter

from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.infrastructure.store.io import (
    ARCHIVE_HOMES_DIR,
    WORKSPACE_SHAPES,
    globbed,
    keyed_hold,
    write_lock_name,
)
from promptpotter.shared.worded import Worded


class Fate(Enum):
    # Who an account is, what it was charged and granted and authored, what the install is configured with, who the
    # host is, or what it told the accounts: kept, and one that does not load refuses a landing, but a dataset
    # (`data_root.py::DEFINITION_SET`), which starts nothing.
    SURVIVOR = "SURVIVOR"
    # Kept while it loads, and dropped by a landing once it does not, which says so: what is content-keyed, paid for (on
    # `land-data` alone: `data_root.py::PAID_CACHES`) or not, or a sign-in its person makes again. A line file drops by the row (`Kind.drops_rows`), counted by why.
    CACHE = "CACHE"
    # Dropped by a reset, on the operator's word alone. One a landing cannot prove (it does not load, or its fold
    # refuses) refuses it, named.
    RUN = "RUN"
    # A lock or marker the box's processes hold: kept, never parsed.
    MACHINE = "MACHINE"


class Scope(Enum):
    prefixes: tuple[str, ...]

    INSTALL = ("",)
    ACCOUNT = (f"{PROJECTS_DIR}/*",)
    WORKSPACE = WORKSPACE_SHAPES
    ARCHIVE_HOME = (f"{PROJECTS_DIR}/*", f"{ARCHIVE_HOMES_DIR}/*")

    def __init__(self, *prefixes: str) -> None:
        self.prefixes = prefixes


class Opaque(NamedTuple):
    """A row a landing proves by presence alone, and why no shape loads its bytes."""

    why: str


class Parsed(NamedTuple):
    """A row a landing proves by its reader's parse; ``model`` is what the reader parses into (a
    type, or the `KindTable` whose kinds it parses by), and its shape is what the row hashes."""

    read: Callable[[bytes], object]
    model: object


class FoldedLines(NamedTuple):
    """A row a landing proves by its reader's fold over the whole file, never each line's parse:
    lines that each parse can still fold wrong. ``model`` is the line shape the file stores, the
    shape its row hashes, never the shape it folds to: a line's reshape moves the key."""

    fold: Callable[[bytes], object]
    model: object


type Shape = TypeAdapter[Any] | Parsed | Opaque | FoldedLines

HELD = Opaque("a lock or marker its process holds, never parsed")
FOR_A_PERSON = Opaque("written for a person to read, never read back")

# Any JSON spacing: a line rewritten through `io.write_jsonl` is as readable as the appender's compact one.
RECORD_TYPE = re.compile(rb'"record_type"\s*:\s*"([^"]+)"')


def ledger_line(raw: bytes) -> CycleRecord:
    """One line read whole, as a survey of the file asks: a line no arm names raises."""
    if (kind := RECORD_TYPE.search(raw)) is None:
        raise ValueError("no record_type")
    return RECORDS.parse(kind[1].decode(), raw)


# What a run IS: one that does not load takes its campaign or draft with it (`data_root.py::run_owner`).
LEDGER = Parsed(ledger_line, RECORDS)

compiled = functools.cache(globbed)


class Kind(NamedTuple):
    name: str
    scope: Scope
    glob: str
    fate: Fate
    shape: Shape

    @property
    def patterns(self) -> tuple[str, ...]:
        return tuple(f"{p}/{self.glob}" if p else self.glob for p in self.scope.prefixes)

    @property
    def lock_patterns(self) -> tuple[str, ...]:
        """The lock file beside each file the row names, of one replaced whole or pruned: a log is its own lock
        (`io.py::append_lines`), and one beside it is an older build's. A subtree's rows name their own, and an archive
        file locks in its archive's `keys.lock` (`io.py::keyed_hold`)."""
        return tuple(
            f"{head}/{write_lock_name(tail)}" if head else write_lock_name(tail)
            for p in self.patterns
            for head, _, tail in [p.rpartition("/")]
            if tail != "**" and not keyed_hold(p)
        )

    @property
    def durable(self) -> bool:
        """Its write fsyncs file and directory (`io.py::complete_durable`): who an account is, its book and what the
        install is set with, which a power loss must not empty; run data stays fast."""
        return self.fate is Fate.SURVIVOR

    @property
    def per_line(self) -> bool:
        return self.glob.endswith(".jsonl") and not isinstance(self.shape, FoldedLines)

    @property
    def drops_rows(self) -> bool:
        """A line cache a landing proves row by row: a row that does not load drops, the rest kept."""
        return self.fate is Fate.CACHE and self.per_line and not isinstance(self.shape, Opaque)

    @property
    def authored(self) -> bool:
        """YAML, decoded before its model checks it."""
        return self.glob.endswith(".yaml")

    def matches(self, rel: PurePath) -> bool:
        return compiled(self.patterns).match(rel.as_posix()) is not None

    def locks(self, rel: PurePath) -> bool:
        patterns = self.lock_patterns
        return bool(patterns) and compiled(patterns).match(rel.as_posix()) is not None


def rows(scope: Scope, *rows: tuple[str, str, Fate, Shape]) -> tuple[Kind, ...]:
    return tuple(Kind(name, scope, glob, fate, shape) for name, glob, fate, shape in rows)


class Leaf(Enum):
    """Where a campaign file's bytes count in the storage report."""

    CONNECTOR = "connector"
    # A round checkout less its per-sample rows, which count as `CONNECTOR`.
    STATE = "state"
    TRACE = "trace"
    HISTORY = "history"
    REPORTS = "reports"
    UNCLASSIFIED = "unclassified"


class LeafInfo(NamedTuple):
    label: str
    description: str
    # In the loop's subtotal: what the loop itself wrote, beside the data it read and the backend's.
    loop: bool


LEAF_INFO: Worded[Leaf, LeafInfo] = Worded(
    {
        Leaf.CONNECTOR: LeafInfo(
            "Connector", "What the backend produced: node-I/O cache and per-sample arrays.", False
        ),
        Leaf.STATE: LeafInfo("State", "Round checkouts, less their per-sample rows.", True),
        Leaf.TRACE: LeafInfo("Trace", "Loop telemetry: locks, a detached launch's log.", True),
        Leaf.HISTORY: LeafInfo("History", "The loop's event spine: its ledger.", True),
        Leaf.REPORTS: LeafInfo("Reports", "Readable output: manifest, reports, hard samples.", True),
        Leaf.UNCLASSIFIED: LeafInfo(
            "Unclassified", "A file no data-root row names: no leaf claims it, and a landing refuses it.", False
        ),
    }
)
assert LEAF_INFO.keys() == set(Leaf)


@dataclass(frozen=True)
class LayoutFile:
    """A file a layout holds, declared on its class as the data root's row of it: read on a layout, its path.

    ``under`` names the files a directory holds; ``keepsake`` is what `delete --keep-results` keeps."""

    rel: str
    leaf: Leaf
    shape: Shape = FOR_A_PERSON
    keepsake: bool = False
    under: str | None = None

    @property
    def glob(self) -> str:
        return self.rel if self.under is None else f"{self.rel}/{self.under}"

    @overload
    def __get__(self, layout: None, owner: type) -> LayoutFile: ...
    @overload
    def __get__(self, layout: object, owner: type) -> Path: ...
    def __get__(self, layout: object, owner: type) -> LayoutFile | Path:
        # A layout is a slotted dataclass of its one directory.
        return self if layout is None else Path(getattr(layout, owner.__dict__["__slots__"][0]), self.rel)


def layout_files(layout: type) -> dict[str, LayoutFile]:
    """A layout's rows by attribute, in declaration order: the data root's order (`data_root.py::_named_first`)."""
    return {name: f for name, f in vars(layout).items() if isinstance(f, LayoutFile)}
