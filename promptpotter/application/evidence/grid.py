from __future__ import annotations

from collections.abc import Mapping
from typing import Literal

from promptpotter.application.evidence.metric_catalogue import MetricSpec, merge_cells, scale_refusal
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.domain.paired_reading import Estimate, MeasurandUnit
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.errors import BadRequestError

_POOLABLE_UNITS: frozenset[MeasurandUnit] = frozenset({"seconds", "usd", "tokens", "rounds"})
"""Units meaning the same on any bank: a second pools across datasets; a score or θ on two banks answers two
questions, so its marginal would be a number about no exam anyone sat."""


class FactorLevel(StrictModel):
    """One factor level: its marginal pools every member's cells (never means); None unpoolable or unscored."""

    level: str
    subjects: list[str]
    estimate: Estimate | None
    n_cells: int | None


class FactorReading(StrictModel):
    """A discovered varying factor; `confounded_with` names factors cutting the identical partition (same marginal)."""

    key: str
    kind: Literal["dataset", "config", "prompt_field"]
    levels: list[FactorLevel]
    confounded_with: list[str]
    note: str


class FactorCell(StrictModel):
    """Every subject at one (row, column) coordinate, pooled here so no surface re-weights an aggregate."""

    row: str
    col: str
    subjects: list[str]
    estimate: Estimate | None
    n_cells: int | None


class FactorGridReading(StrictModel):
    """The requested 2-D face of the factor cube; `marginalised` names every factor pooled into its cells."""

    row_key: str
    col_key: str
    # Occupied coordinates only: an empty cell is the absence of a run, never a row.
    cells: list[FactorCell]
    marginalised: list[str]
    note: str


_DATASET_FACTOR = "dataset"
_UNSET_LEVEL = "(unset)"


def levels_by_subject(rows: list[SubjectReading], configs: Mapping[str, dict[str, str]]) -> dict[str, dict[str, str]]:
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
    varying = sorted(k for k in keys if len({flat.get(k, _UNSET_LEVEL) for flat in candidates.values()}) > 1)
    return {key: {k: flat.get(k, _UNSET_LEVEL) for k in varying} for key, flat in candidates.items()}


def _pool_note(rows: list[SubjectReading], spec: MetricSpec) -> str:
    """``""`` where the selection pools: one bank (or a unit any bank shares) AND one θ scale."""
    if spec.unit not in _POOLABLE_UNITS and len({r.cycle.dataset_hash for r in rows}) > 1:
        return (
            f"{spec.axis_label} is measured per dataset, and this selection spans more than one — the levels and their "
            "membership are read as usual, but pooling them would average answers to different questions. Fix the "
            "dataset factor, or read a metric in seconds, dollars or tokens, which mean the same thing on any bank."
        )
    return scale_refusal(spec, (scale for r in rows for scale in r.scales.values()))


def _pool(
    members: list[str], by_key: Mapping[str, SubjectReading], note: str, spec: MetricSpec
) -> tuple[Estimate | None, int | None]:
    """Pools cells, never subject means, keyed `subject|cell` so one cell id on two datasets stays two readings;
    the count is the cells read, refused or not; `None` where none was."""
    cells = {f"{s}|{cell}": v for s in members for cell, v in (by_key[s].values if s in by_key else {}).items()}
    return merge_cells({} if note else cells, spec, {}), len(cells) or None


def factors(rows: list[SubjectReading], levels: Mapping[str, dict[str, str]], spec: MetricSpec) -> list[FactorReading]:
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
            estimate, n_cells = _pool(members, by_key, note, spec)
            readings.append(FactorLevel(level=level, subjects=members, estimate=estimate, n_cells=n_cells))
        out.append(
            FactorReading(
                key=key,
                kind=("dataset" if key == _DATASET_FACTOR else "config" if "." in key else "prompt_field"),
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
    rows: list[SubjectReading], levels: Mapping[str, dict[str, str]], spec: MetricSpec, axes: tuple[str, str]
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
                f"{key!r} is not a factor of this selection: every subject answers it the same way, so it is a "
                f"constant with one column and cannot be an axis. Varying here: {', '.join(keys) or 'nothing'}."
            )
    note = _pool_note(rows, spec)
    by_key = {r.key: r for r in rows}
    grouped: dict[tuple[str, str], list[str]] = {}
    for subject, subject_levels in levels.items():
        grouped.setdefault((subject_levels[row_key], subject_levels[col_key]), []).append(subject)

    cells: list[FactorCell] = []
    for coord in sorted(grouped):
        members = sorted(grouped[coord])
        estimate, n_cells = _pool(members, by_key, note, spec)
        cells.append(FactorCell(row=coord[0], col=coord[1], subjects=members, estimate=estimate, n_cells=n_cells))
    return FactorGridReading(
        row_key=row_key, col_key=col_key, cells=cells, marginalised=[k for k in keys if k not in axes], note=note
    )
