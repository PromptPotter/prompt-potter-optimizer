from collections.abc import Iterable
from enum import StrEnum

from pydantic import Field, computed_field

from promptpotter.domain.arms import ArmState, Measured, walked_short
from promptpotter.domain.bank import Sample
from promptpotter.domain.paired_reading import ArmName, Estimate, PairedReading, ReadingState, UnreadPair, UnreadState
from promptpotter.domain.scoring import CellSheet, measured_cells
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.worded import Worded, Wording


class PanelTrigger(StrEnum):
    """Why an arm off the line is read on the origin panel, a monitor no election reads."""

    N_MIN = "n_min"


PANEL_TRIGGER_INFO: Worded[PanelTrigger, Wording] = Worded(
    {
        PanelTrigger.N_MIN: Wording(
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
        or len(measured_cells(rows, rows.part("fitness"))) < n_min
    ):
        return None
    return PanelTrigger.N_MIN


class TriggeredReading(FrozenModel):
    """Fired once, re-read every round the panel reads: a later cut or lost election takes none back."""

    trigger: PanelTrigger
    reading: PairedReading = Field(description="The arm (`b`) over C0 (`a`) on the origin panel.")


class LineRate(FrozenModel):
    """One member of the best-so-far line as an overlap reading holds it."""

    arm: ArmName
    level: Estimate = Field(description="Over the cells it and C0 both scored; its `n` is those it holds scoreable.")


class TriggeredRate(LineRate):
    """A triggered arm's level, on every cell of the panel."""

    trigger: PanelTrigger


class OverlapReading(FrozenModel):
    """The best-so-far line on the ORIGIN PANEL: each pick paired with C0 on one set of cells, every
    member topped up to the whole set. A monitor: a round's advance is its election's (`Election.advance`)."""

    # Cut once by the origin's round (:func:`origin_panel`), by sample slot, ascending: every later round files the
    # same; empty where the panel holds no cell.
    positions: tuple[int, ...]
    lead: PairedReading = Field(description="The standing pick (`b`) over C0 (`a`) on the origin panel.")
    earlier: tuple[PairedReading, ...] = Field(description="Each earlier pick over C0 on the panel, oldest first.")
    triggered: tuple[TriggeredReading, ...] = Field(
        description="Arms off the line a trigger fired for, that hold the whole panel."
    )

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: each triggered arm that holds the whole panel, at its level there."
    )
    @property
    def triggered_rates(self) -> tuple[TriggeredRate, ...]:
        return tuple(
            TriggeredRate(arm=rate.arm, level=rate.level, trigger=t.trigger)
            for t in self.triggered
            for rate in _read_b_rates((t.reading,))
            if rate.level.n == len(self.positions)
        )

    @classmethod
    def unpaired(cls, state: UnreadState) -> OverlapReading:
        return cls(positions=(), lead=UnreadPair(state=state), earlier=(), triggered=())

    @staticmethod
    def unasked(panel_cells: int) -> UnreadState:
        """Why a pick nobody has read on the panel is unread: its pass is off (`origin_panel_cells` 0) or to come."""
        return ReadingState.NOT_ASKED if panel_cells else ReadingState.NOT_TURNED_ON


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
    level = Estimate.unbanded(head.rate_a, n=anchor.a.n, unit=head.measurand.unit)
    return [LineRate(arm=anchor.a.address.arm, level=level), *_read_b_rates((*overlap.earlier, overlap.lead))]


def _read_b_rates(readings: Iterable[PairedReading]) -> list[LineRate]:
    """Member `b`'s rate in each read pairing that names its arm."""
    return [
        LineRate(arm=arm, level=Estimate.unbanded(read.headline.rate_b, n=read.b.n, unit=read.headline.measurand.unit))
        for read in readings
        if read.state is ReadingState.READ and (arm := read.b.address.arm) is not None
    ]


def line_by_individual(overlap: OverlapReading | None) -> dict[str, LineRate]:
    """Only members holding the WHOLE panel: a rate over a shorter denominator sat a different exam."""
    if overlap is None:
        return {}
    whole = len(overlap.positions)
    rates = (*overlap.triggered_rates, *overlap_line(overlap))
    return {r.arm.key: r for r in rates if r.level.n == whole}


def origin_panel(origin_cells: Iterable[Sample], *, size: int) -> tuple[int, ...]:
    """The first *size* of each benchmark's *origin_cells*, which are the origin's own ROUND's in walk order. A draw that
    walks them again tops up nothing; one that takes unread rows first has each pick buy the whole panel. A benchmark
    that round did not sit is on no panel: C0 has no reading there to stand a pick against."""
    by_benchmark: dict[str | None, list[int]] = {}
    for sample in origin_cells:
        by_benchmark.setdefault(sample.measured_dataset, []).append(sample.id)
    return tuple(sorted(sid for cells in by_benchmark.values() for sid in cells[:size]))
