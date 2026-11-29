"""**A ray reads each cycle's own `CycleState`**, which a fork starts from its parent's at the cut."""

from __future__ import annotations

import base64
import hashlib
import json
from bisect import bisect_left
from pathlib import Path

from promptpotter.domain import activity, cycle_state, narration
from promptpotter.domain.cycle_paths import CyclePath, Subject
from promptpotter.domain.cycle_state import CycleState, LedgerClock, RayRow, RayTail
from promptpotter.domain.hierarchy import HierarchyStep, HierarchySteps, StepFacts
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.lineage_queries import FamilyCycle
from promptpotter.infrastructure.store.read_model import LedgerIndex, file_sig

# `encoded_path`, not the walk's rank: a rank is request-relative, so cursors would not compare.
RayCursor = tuple[float, str, int]

# A validator input that moves on DEPLOY, not on a write: left out, a changed one 304s forever.
_CURATION_TAG = (
    sorted(cycle_state.RAY_INNER_KINDS),
    *(
        hashlib.sha256(Path(f).read_bytes()).hexdigest()
        for f in (activity.__file__, narration.__file__, cycle_state.__file__, __file__)
    ),
)


def _tail(ledger: Path, depth: int, until: int | None = None) -> RayTail:
    return LedgerIndex.of(ledger).view(CycleState, until, read=CycleState.ray)[min(depth, 1)]


def _read_curated(
    ledger: Path, *, encoded_path: str, depth: int, keep: int, bound: RayCursor | None
) -> tuple[list[RayRow], bool]:
    tail = _tail(ledger, depth)
    if bound is not None:
        below = [r for r in tail.rows if (r.epoch, encoded_path, r.offset) < bound]
        if len(below) < keep and tail.total > len(tail.rows):
            # A row's epoch is its ledger's clock, which never runs back, so the rows below the
            # bound are a prefix's: the state at the first line past it holds them.
            clock = LedgerIndex.of(ledger).view(LedgerClock)
            until = next(
                (at for at, epoch in enumerate(clock) if (epoch, encoded_path, at) >= bound),
                len(clock),
            )
            deeper = _tail(ledger, depth, until)
            return deeper.rows[-keep:], deeper.total > keep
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
    pool: list[tuple[RayCursor, CyclePath, RayRow]] = []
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
