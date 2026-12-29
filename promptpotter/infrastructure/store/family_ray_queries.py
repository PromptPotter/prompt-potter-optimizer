"""**A ray reads each cycle's own `CycleState`**, which a fork starts from its parent's at the cut."""

import base64
import json
import math
from bisect import bisect_left
from collections.abc import Callable
from functools import lru_cache, partial

from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.cycle_state import CycleState, RayRow
from promptpotter.domain.hierarchy import HierarchyStep, HierarchySteps, StepFacts
from promptpotter.infrastructure.store.lineage_queries import Family, FamilyCycle
from promptpotter.infrastructure.store.read_model import LedgerSpan, read_fold

# The cycle's `Subject.address`, not the walk's rank: a rank is request-relative, so cursors would not compare.
RayCursor = tuple[float, str, int]


@lru_cache(maxsize=1024)
def _paged(
    inner: bool, below: tuple[float, float] | None, keep: int
) -> Callable[[CycleState], tuple[list[RayRow], bool]]:
    """One read a page, the same at every ask of it, so `read_fold` keeps its answer."""
    return partial(CycleState.ray_page, inner=inner, below=below, keep=keep)


def _page(cycle: FamilyCycle, key: str, keep: int, bound: RayCursor | None) -> tuple[list[RayRow], bool]:
    """The cycle's newest *keep* rows below *bound*, and whether rows stand below them. A ledger's rows sort by
    `(epoch, offset)`, so where its key is not the bound's, the key decides every row at the bound's epoch at once."""
    below = None
    if bound is not None:
        epoch, path, offset = bound
        below = (epoch, math.inf if key < path else offset if key == path else -1)
    span = LedgerSpan(cycle.store.campaigns.ledger(cycle.path[-1]))
    return read_fold(span, CycleState, _paged(cycle.depth > 0, below, keep))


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


def _silence(epoch: float, heard: list[float]) -> float:
    """Since the newest step or heartbeat before *epoch* anywhere in the pool; 0 where none."""
    at = bisect_left(heard, epoch)
    return epoch - heard[at - 1] if at else 0.0


def _step(cycle: FamilyCycle, key: str, row: RayRow, gap_before_s: float) -> HierarchyStep:
    path = cycle.path
    subject = Subject.of(path)
    rnd, arm, host = row.row.round, row.row.arm, row.host
    return HierarchyStep(
        address=subject._replace(at=row.offset).address,
        parent=key,
        facts=StepFacts(
            offset=row.offset,
            ts=row.ts,
            gap_before_s=gap_before_s,
            activity=cycle.store.campaigns.keys_said(row.row.said),
            round=rnd,
            arm=arm,
            candidate=None if rnd is None or arm is None else subject._replace(round=rnd, candidate_id=arm).address,
            host=None
            if host is None
            else Subject.of(path[:-1])._replace(round=host.round, candidate_id=host.arm).address,
            scored=row.row.scored,
        ),
    )


def build_family_ray(family: Family, *, limit: int, before: RayCursor | None) -> HierarchySteps:
    pool: list[tuple[RayCursor, FamilyCycle, RayRow]] = []
    truncated = False

    # The latest first: once the window is full, a cycle silent since before its oldest row holds none of it, nor does any
    # after, so no ledger past those is read.
    for cycle in sorted(family.cycles, key=lambda cycle: cycle.last_at, reverse=True):
        if before is not None and cycle.first_at > before[0]:
            continue
        if len(pool) == limit and cycle.last_at < pool[0][0][0]:
            truncated = True
            break
        key = Subject.of(cycle.path).address
        rows, dropped = _page(cycle, key, limit, before)
        truncated = truncated or dropped
        for row in rows:
            pool.append(((row.epoch, key, row.offset), cycle, row))
        pool.sort(key=lambda entry: entry[0])
        if len(pool) > limit:
            pool = pool[-limit:]
            truncated = True

    # Family-wide: a cycle whose inner run beats is not silent.
    heard = sorted(
        {row.epoch for _key, _cycle, row in pool} | {row.heard for _key, _cycle, row in pool if row.heard is not None}
    )
    steps = [_step(cycle, key, row, _silence(row.epoch, heard)) for (_epoch, key, _offset), cycle, row in pool]
    return HierarchySteps(
        steps=steps,
        cursor_prev=_encode_ray_cursor(pool[0][0]) if truncated and pool else None,
        unreadable_inner=family.unreadable,
    )
