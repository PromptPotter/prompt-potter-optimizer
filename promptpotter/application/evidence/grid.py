from __future__ import annotations

from collections.abc import Mapping
from typing import Literal

from promptpotter.application.evidence.metric_catalogue import (
    MetricSpec,
    merge_cells,
    scale_refusal,
)
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.domain.paired_reading import Estimate, MeasurandUnit
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.errors import BadRequestError

_POOLABLE_UNITS: frozenset[MeasurandUnit] = frozenset({"seconds", "usd", "tokens", "rounds"})
"""Metric units whose meaning does not depend on WHICH dataset produced the number.

A second is a second on any bank, so a marginal that pools an agent episode on one dataset with a
call on another still answers "how long did this level take". A rate, a score or a θ is not:
fitness on two banks answers two different questions, and averaging them reports a number about
no exam anyone sat. This is the same distinction ``Comparability`` draws for the roster — *"the
roster and spend still compare, the numbers do not"* — applied to the one place a factorial read
would otherwise smuggle it past, which is the marginal."""


class FactorLevel(StrictModel):
    """One level of one factor, and what the subjects at that level measured together.

    ``value`` is the MARGINAL — pooled over every cell every subject at this level scored, not a
    mean of their means, so a subject that measured twice as many cells carries twice the weight it
    earned. ``None`` where the factor is not poolable, or where a level holds no scored cell; a
    surface renders that as absent rather than as zero."""

    level: str
    subjects: list[str]
    estimate: Estimate | None
    n_cells: int


class FactorReading(StrictModel):
    """One factor the selection varies on, with its levels — the axis half of a factorial read.

    Factors are DISCOVERED, never declared: a key that every subject answers identically is not a
    factor, it is a constant, and the operator should not have to name what the roster already
    shows. Discovery spans the dataset each subject ran on and the resolved config it ran under,
    which are two keyspaces and one question.

    Whether the ``value`` column may be pooled is a property of the METRIC against the roster
    rather than of this factor: see :data:`_POOLABLE_UNITS`. Where it may not, the levels and their
    membership stay intact — grouping is always honest, only the aggregate is not — every
    ``value`` is null and ``note`` says why, so a surface can still lay the grid out.

    ``confounded_with`` is the one that decides whether a marginal may be BELIEVED, and it is why
    this is a reading rather than a group-by. A roster assembled from campaigns that already ran is
    observational, not a designed grid: nothing balanced it, so two factors can cut the subjects
    into the identical partition and their marginals are then the same number wearing two names.
    Measured, on five banked campaigns: ``agent.model`` split 292.2s against 58.5s and was aliased
    exactly by ``dataset``, so the "slower model" was the harbor bank. Naming the alias is the
    whole defence — a surface can gray the column, and a reader who fixes one of the pair gets an
    honest contrast on the other."""

    key: str
    kind: Literal["dataset", "config", "prompt_field"]
    levels: list[FactorLevel]
    confounded_with: list[str]
    note: str


class FactorCell(StrictModel):
    """One cell of a 2-D projection — every subject sharing a (row, column) coordinate, pooled.

    Served rather than left to the browser for the reason every other number here is: a cell
    holding three subjects IS an aggregate, and a surface that averaged them would re-answer under
    its own guess at the weighting (``webapp/CLAUDE.md`` § Scoring authority)."""

    row: str
    col: str
    subjects: list[str]
    estimate: Estimate | None
    n_cells: int


class FactorGridReading(StrictModel):
    """The 2-D face of the factor cube that the reader asked for.

    A face rather than the cube, permanently. A third factor does not need a third visual
    dimension; it needs a decision about what happens to it, and there are exactly two — it is
    MARGINALISED (pooled into the values here) or it is FIXED (dropped from the selection). Both
    leave a flat grid, so five factors cost the same surface as two and no display dimension is
    ever added — which is also why a fourth factor raises no new question. ``marginalised`` names
    what was collapsed, because a cell silently pooling over an axis the reader forgot about is the
    one way this panel could mislead.

    A projection is REQUESTED rather than served for every pair: a roster varying on fifteen keys
    holds 105 of them, and the reader is looking at one."""

    row_key: str
    col_key: str
    # Occupied coordinates only: an empty cell is the absence of a run, never a row.
    cells: list[FactorCell]
    marginalised: list[str]
    note: str


_DATASET_FACTOR = "dataset"
_UNSET_LEVEL = "(unset)"


def levels_by_subject(
    rows: list[SubjectReading], configs: Mapping[str, dict[str, str]]
) -> dict[str, dict[str, str]]:
    """A key only some subjects carry stays, at `_UNSET_LEVEL` for the rest: a missing param is a finding."""
    names: dict[str, set[str]] = {}
    for row in rows:
        names.setdefault(row.cycle.dataset_hash, set()).add(row.cycle.dataset_name or _UNSET_LEVEL)
    candidates: dict[str, dict[str, str]] = {}
    for row in rows:
        bank = row.cycle.dataset_hash
        flat = {_DATASET_FACTOR: f"{' · '.join(sorted(names[bank]))} @{bank[:8]}"}
        flat.update(configs.get(row.key) or {})
        candidates[row.key] = flat

    keys = {k for flat in candidates.values() for k in flat}
    varying = sorted(
        k for k in keys if len({flat.get(k, _UNSET_LEVEL) for flat in candidates.values()}) > 1
    )
    return {
        key: {k: flat.get(k, _UNSET_LEVEL) for k in varying} for key, flat in candidates.items()
    }


def _pool_note(rows: list[SubjectReading], spec: MetricSpec) -> str:
    """``""`` where the selection pools: one bank (or a unit any bank shares) AND one θ scale."""
    if spec.unit not in _POOLABLE_UNITS and len({r.cycle.dataset_hash for r in rows}) > 1:
        return (
            f"{spec.axis_label} is measured per dataset, and this selection spans more than one — "
            "the levels and their membership are read as usual, but pooling them would average "
            "answers to different questions. Fix the dataset factor, or read a metric in seconds, "
            "dollars or tokens, which mean the same thing on any bank."
        )
    return scale_refusal(spec, (scale for r in rows for scale in r.scales.values()))


def _pool(
    members: list[str], by_key: Mapping[str, SubjectReading], note: str, spec: MetricSpec
) -> Estimate | None:
    """Pools cells, never subject means; keyed `subject|cell` so one cell id on two datasets stays two readings."""
    return merge_cells(
        {
            f"{s}|{cell}": v
            for s in members
            for cell, v in (by_key[s].values if s in by_key else {}).items()
        }
        if not note
        else {},
        spec,
        {},
    )


def factors(
    rows: list[SubjectReading],
    levels: Mapping[str, dict[str, str]],
    spec: MetricSpec,
) -> list[FactorReading]:
    note = _pool_note(rows, spec)
    by_key = {r.key: r for r in rows}
    keys = sorted({k for lv in levels.values() for k in lv})

    partitions: dict[str, frozenset[frozenset[str]]] = {}
    for key in keys:
        buckets: dict[str, set[str]] = {}
        for subject, subject_levels in levels.items():
            buckets.setdefault(subject_levels[key], set()).add(subject)
        partitions[key] = frozenset(frozenset(v) for v in buckets.values())

    out: list[FactorReading] = []
    for key in keys:
        grouped: dict[str, list[str]] = {}
        for subject, subject_levels in levels.items():
            grouped.setdefault(subject_levels[key], []).append(subject)
        readings: list[FactorLevel] = []
        for level in sorted(grouped):
            members = sorted(grouped[level])
            estimate = _pool(members, by_key, note, spec)
            readings.append(
                FactorLevel(
                    level=level,
                    subjects=members,
                    estimate=estimate,
                    n_cells=0 if estimate is None or estimate.n is None else estimate.n,
                )
            )
        out.append(
            FactorReading(
                key=key,
                kind=(
                    "dataset"
                    if key == _DATASET_FACTOR
                    else "config"
                    if "." in key
                    else "prompt_field"
                ),
                levels=readings,
                confounded_with=sorted(
                    other for other in keys if other != key and partitions[other] == partitions[key]
                ),
                note=note,
            )
        )
    # Separable first: the order served is the order a grid axis is offered in.
    return sorted(out, key=lambda factor: len(factor.confounded_with))


def grid_reading(
    rows: list[SubjectReading],
    levels: Mapping[str, dict[str, str]],
    spec: MetricSpec,
    axes: tuple[str, str],
) -> FactorGridReading:
    row_key, col_key = axes
    if row_key == col_key:
        raise BadRequestError(
            f"{row_key!r} cannot be both axes of a grid — only its diagonal could hold a subject. "
            "Name two different factors."
        )
    keys = sorted({k for lv in levels.values() for k in lv})
    for key in axes:
        if key not in keys:
            raise BadRequestError(
                f"{key!r} is not a factor of this selection: every subject answers it the same "
                "way, so it is a constant with one column and cannot be an axis. Varying here: "
                f"{', '.join(keys) or 'nothing'}."
            )
    note = _pool_note(rows, spec)
    by_key = {r.key: r for r in rows}
    grouped: dict[tuple[str, str], list[str]] = {}
    for subject, subject_levels in levels.items():
        grouped.setdefault((subject_levels[row_key], subject_levels[col_key]), []).append(subject)

    cells: list[FactorCell] = []
    for coord in sorted(grouped):
        members = sorted(grouped[coord])
        estimate = _pool(members, by_key, note, spec)

        cells.append(
            FactorCell(
                row=coord[0],
                col=coord[1],
                subjects=members,
                estimate=estimate,
                n_cells=0 if estimate is None or estimate.n is None else estimate.n,
            )
        )
    return FactorGridReading(
        row_key=row_key,
        col_key=col_key,
        cells=cells,
        marginalised=[k for k in keys if k not in axes],
        note=note,
    )
