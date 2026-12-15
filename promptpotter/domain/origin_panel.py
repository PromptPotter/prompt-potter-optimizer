from collections.abc import Collection, Iterable, Mapping, Sequence
from enum import StrEnum
from typing import NamedTuple

from pydantic import Field

from promptpotter.domain.arms import ArmState, Measured, walked_short
from promptpotter.domain.cell_fold import measured_cells
from promptpotter.domain.paired_reading import (
    ArmName,
    MeasurandUnit,
    PairedReading,
    ReadingState,
    UnreadPair,
    UnreadState,
)
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.worded import Worded


class PanelTrigger(StrEnum):
    """Why an arm off the line is read on the origin panel, a monitor no election reads."""

    N_MIN = "n_min"


class PanelTriggerInfo(NamedTuple):
    label: str
    detail: str


PANEL_TRIGGER_INFO: Worded[PanelTrigger, PanelTriggerInfo] = Worded(
    {
        PanelTrigger.N_MIN: PanelTriggerInfo(
            "triggered",
            "A proposal off the best-so-far line that walked its whole draw on at least the panel's minimum "
            "cells: it is read on the origin panel as a monitor, and no election reads it.",
        )
    }
)
assert PANEL_TRIGGER_INFO.keys() == set(PanelTrigger)


def panel_trigger(arm: ArmState, rows: CellSheet, n_min: int) -> PanelTrigger | None:
    """Why the origin panel reads *arm*, a proposal walked to its draw's end, off its draw's *rows*."""
    if (
        not isinstance(arm, Measured)
        or walked_short(arm)
        or not arm.role.is_proposal
        or len(measured_cells(rows)) < n_min
    ):
        return None
    return PanelTrigger.N_MIN


class TriggeredReading(FrozenModel):
    """Fired once, re-read every round the panel reads: a later cut or lost election takes none back."""

    trigger: PanelTrigger
    reading: PairedReading = Field(description="The arm (`b`) over C0 (`a`) on the origin panel.")


class OverlapReading(FrozenModel):
    """The best-so-far line on the ORIGIN PANEL: each pick paired with C0 on one set of cells, off
    what the archive holds (it buys none). A monitor: a round's advance is its election's (`Election.advance`)."""

    # :func:`origin_panel`, by sample slot, ascending; empty where no pass was sent.
    positions: tuple[int, ...]
    lead: PairedReading = Field(description="The standing pick (`b`) over C0 (`a`) on the origin panel.")
    earlier: tuple[PairedReading, ...] = Field(description="Each earlier pick over C0 on the panel, oldest first.")
    triggered: tuple[TriggeredReading, ...] = Field(description="Arms off the line a trigger fired for.")

    @classmethod
    def unpaired(cls, state: UnreadState) -> OverlapReading:
        return cls(positions=(), lead=UnreadPair(state=state), earlier=(), triggered=())


class LineRate(FrozenModel):
    """One member of the best-so-far line as an overlap reading holds it."""

    arm: ArmName
    rate: float = Field(description="Its level over the panel cells it and C0 both scored.")
    unit: MeasurandUnit = Field(description="The unit `rate` reads in: its headline's.")
    n: int = Field(description="How many of the panel's cells it holds scoreable.")


def overlap_line(overlap: OverlapReading) -> list[LineRate]:
    """C0 is on the lead's reading of it, before any pick on the first triggered one's."""
    anchor = next(
        (
            reading
            for reading in (overlap.lead, *(t.reading for t in overlap.triggered))
            if reading.state is ReadingState.READ
        ),
        None,
    )
    if anchor is None or anchor.a.address.arm is None:
        return []
    head = anchor.headline
    origin = LineRate(arm=anchor.a.address.arm, rate=head.rate_a, unit=head.measurand.unit, n=anchor.a.n)
    return [origin, *_read_b_rates((*overlap.earlier, overlap.lead))]


def newest_line(panels: Iterable[OverlapReading]) -> OverlapReading | None:
    """The first of *panels*, newest first, whose line holds a member: the panel a line is served on."""
    return next((panel for panel in panels if overlap_line(panel)), None)


def _read_b_rates(readings: Iterable[PairedReading]) -> list[LineRate]:
    """Member `b`'s rate in each read pairing that names its arm."""
    return [
        LineRate(arm=arm, rate=read.headline.rate_b, unit=read.headline.measurand.unit, n=read.b.n)
        for read in readings
        if read.state is ReadingState.READ and (arm := read.b.address.arm) is not None
    ]


def triggered_rates(overlap: OverlapReading) -> list[LineRate]:
    return _read_b_rates(t.reading for t in overlap.triggered)


def line_by_individual(overlap: OverlapReading | None) -> dict[str, LineRate]:
    """Only members holding the WHOLE panel: a rate over a shorter denominator sat a different exam."""
    if overlap is None:
        return {}
    whole = len(overlap.positions)
    rates = (*triggered_rates(overlap), *overlap_line(overlap))
    return {r.arm.key: r for r in rates if r.n == whole}


def origin_panel(
    origin_cells: Sequence[int],
    *,
    line_cells: Collection[int],
    poolable: Collection[int],
    benchmark_of: Mapping[int, str | None],
    size: int,
) -> list[int]:
    """*origin_cells* are the origin's own ROUND's in walk order, so the next draw walks them first and the panel
    costs no top-up there; a resumed round rebuilds it off the same banked rows."""
    by_benchmark: dict[str | None, list[int]] = {}
    pool = set(poolable)
    for sid in (sid for sid in dict.fromkeys(origin_cells) if sid in pool):
        by_benchmark.setdefault(benchmark_of[sid], []).append(sid)
    sat = set(by_benchmark)
    for sid in sorted(set(line_cells) & set(poolable)):
        if benchmark_of[sid] not in sat:
            by_benchmark.setdefault(benchmark_of[sid], []).append(sid)
    return sorted(sid for cells in by_benchmark.values() for sid in cells[:size])
