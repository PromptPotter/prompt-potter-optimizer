"""**A ray reads each cycle's own file**: a ledger file is an own-file read, and a fork's prefix lies in its ancestors' files, which ``read_model.py::fork_chain`` joins."""

from __future__ import annotations

import base64
import hashlib
import json
from bisect import bisect_left
from collections import deque
from functools import partial
from pathlib import Path
from typing import ClassVar, NamedTuple

from promptpotter.domain import activity, narration
from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.cycle_paths import CyclePath, Subject
from promptpotter.domain.hierarchy import MAX_STEP_LIMIT, HierarchyStep, HierarchySteps, StepFacts
from promptpotter.domain.narration import Narrated
from promptpotter.domain.projection_envelope import bearing_record
from promptpotter.domain.record_kinds import RECORDS
from promptpotter.domain.records import CycleRecord
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.lineage_queries import FamilyCycle
from promptpotter.infrastructure.store.read_model import EVERY_ARM, LedgerIndex, file_sig, folded
from promptpotter.shared.clock import epoch_seconds

# `encoded_path`, not the walk's rank: a rank is request-relative, so cursors would not compare.
RayCursor = tuple[float, str, int]

_INNER_KINDS: frozenset[str] = frozenset({"cycle_minted", "round_closed", "round_warning", "error"})

assert RECORDS.registered().keys() >= _INNER_KINDS, (
    f"curation names unknown record kinds: {sorted(_INNER_KINDS - RECORDS.registered().keys())}"
)

# A validator input that moves on DEPLOY, not on a write: left out, a changed one 304s forever.
_CURATION_TAG = (
    sorted(_INNER_KINDS),
    *(
        hashlib.sha256(Path(f).read_bytes()).hexdigest()
        for f in (activity.__file__, narration.__file__, __file__)
    ),
)


class _Raw(NamedTuple):
    offset: int
    epoch: float
    ts: str
    row: Narrated
    # This ledger's previous step or heartbeat: what ends a silence, on this cycle or any after it.
    heard: float | None


class _Tail(NamedTuple):
    rows: list[_Raw]
    total: int


class _RayTail:
    """Every arm, so every line is validated before it is fed, and one no arm names refuses the ray."""

    records: ClassVar[RecordClasses] = EVERY_ARM

    def __init__(
        self, limit: int = MAX_STEP_LIMIT, path_and_bound: tuple[str, RayCursor] | None = None
    ) -> None:
        self.at_offset = -1
        self._below = path_and_bound
        # Fed every bearing record, kept or not: one record declares the round of those after it.
        self._narration = narration.Narration()
        self._own: deque[_Raw] = deque(maxlen=limit)
        self._inner: deque[_Raw] = deque(maxlen=limit)
        self._own_total = 0
        self._inner_total = 0
        self._last_epoch: float | None = None
        self._last_ts = ""
        self._heard: float | None = None

    def feed(self, whole: CycleRecord) -> None:
        offset = self.at_offset
        kind = whole.record_type
        record = bearing_record(whole)
        said = None if record is None else self._narration.read(offset, record)
        own = epoch_seconds(whole.timestamp)
        if own is None or (self._last_epoch is not None and own < self._last_epoch):
            if self._last_epoch is None:
                # A fabricated epoch would sort below every outstanding cursor and mutate served windows.
                return
        else:
            self._last_epoch, self._last_ts = own, whole.timestamp
        if said is None or said.lifetime == "tick":
            # A bare heartbeat takes no slot of a window; it only ends a silence.
            if said is not None:
                self._heard = self._last_epoch
            return
        assert self._last_epoch is not None
        if self._below and (self._last_epoch, self._below[0], offset) >= self._below[1]:
            return
        row = _Raw(offset, self._last_epoch, self._last_ts, said, self._heard)
        self._heard = self._last_epoch
        self._own.append(row)
        self._own_total += 1
        if kind in _INNER_KINDS:
            self._inner.append(row)
            self._inner_total += 1

    def value(self) -> tuple[_Tail, _Tail]:
        return (
            _Tail(list(self._own), self._own_total),
            _Tail(list(self._inner), self._inner_total),
        )


def _read_curated(
    ledger: Path, *, encoded_path: str, depth: int, keep: int, bound: RayCursor | None
) -> tuple[list[_Raw], bool]:
    tail = LedgerIndex.of(ledger).view(_RayTail)[min(depth, 1)]
    if bound is not None:
        below = [r for r in tail.rows if (r.epoch, encoded_path, r.offset) < bound]
        if len(below) < keep and tail.total > len(tail.rows):
            window = partial(_RayTail, keep, (encoded_path, bound))
            deeper = folded(ledger, window, start=None, until=None).value()[min(depth, 1)]
            return deeper.rows, deeper.total > keep
        older = tail.total - len(tail.rows) + len(below)
        return below[-keep:], older > keep
    return tail.rows[-keep:], tail.total > keep


def _encode_ray_cursor(key: RayCursor) -> str:
    blob = json.dumps(list(key), separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(blob).decode()


def decode_ray_cursor(raw: str | None) -> RayCursor | None:
    """Deliberately intolerant: a mangled cursor re-serves or skips a window."""
    if not raw:
        return None
    try:
        data = json.loads(base64.urlsafe_b64decode(raw.encode()))
    except ValueError as exc:
        raise ValueError(f"Malformed ray cursor: {exc}") from exc
    if (
        not isinstance(data, list)
        or len(data) != 3
        or isinstance(data[0], bool)
        or not isinstance(data[0], int | float)
        or not isinstance(data[1], str)
        or isinstance(data[2], bool)
        or not isinstance(data[2], int)
        or data[2] < 0
    ):
        raise ValueError("Malformed ray cursor: expected [epoch, path, offset]")
    return (float(data[0]), data[1], data[2])


def ray_validator_parts(
    cycles: list[FamilyCycle], *, limit: int, before: str | None
) -> tuple[object, ...]:
    """Deep windows revalidate like the head: immutability would bet against a backdated append."""
    parts: list[object] = ["ray", _CURATION_TAG, limit, before]
    for cycle in cycles:
        parts.append(Subject.of(cycle.path).address)
        cycle_dir = cycle_dir_for(cycle.store.base_dir, cycle.path[-1])
        parts.append(file_sig(CycleLayout(cycle_dir).ledger))
    return tuple(parts)


def _silence(epoch: float, heard: list[float]) -> float:
    """Since the newest step or heartbeat before *epoch* anywhere in the pool; 0 where none."""
    at = bisect_left(heard, epoch)
    return epoch - heard[at - 1] if at else 0.0


def build_family_ray(
    cycles: list[FamilyCycle], *, limit: int, before: RayCursor | None
) -> HierarchySteps:
    pool: list[tuple[RayCursor, CyclePath, _Raw]] = []
    truncated = False

    for cycle in cycles:
        ledger = cycle.store.campaigns.ledger(cycle.path[-1])
        key = Subject.of(cycle.path).address
        rows, dropped = _read_curated(
            ledger, encoded_path=key, depth=cycle.depth, keep=limit, bound=before
        )
        truncated = truncated or dropped
        for row in rows:
            pool.append(((row.epoch, key, row.offset), cycle.path, row))

    pool.sort(key=lambda entry: entry[0])
    if len(pool) > limit:
        pool = pool[-limit:]
        truncated = True

    # Family-wide: a fork's step after its parent's long, beating call ends no silence of its own.
    heard = sorted(
        {row.epoch for _key, _path, row in pool}
        | {row.heard for _key, _path, row in pool if row.heard is not None}
    )
    steps = [
        HierarchyStep(
            address=Subject.of(path)._replace(at=row.offset).address,
            parent=key,
            facts=StepFacts(
                offset=row.offset,
                ts=row.ts,
                gap_before_s=_silence(row.epoch, heard),
                activity=row.row.said,
                round=row.row.round,
                arm=row.row.arm,
            ),
        )
        for (_epoch, key, _offset), path, row in pool
    ]
    return HierarchySteps(
        steps=steps,
        cursor_prev=_encode_ray_cursor(pool[0][0]) if truncated and pool else None,
    )
