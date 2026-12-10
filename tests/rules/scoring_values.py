"""Values the scoring rules (and edges) share: a pair read on a panel, a line's reading, the panels."""

import dataclasses
from collections.abc import Sequence
from dataclasses import replace
from typing import Any, NamedTuple

from factories import election, measurement, pipeline_schema, samples, scorer_of, sheet

from promptpotter.application.scoring.paired import MemberRows, RoundPairs, grade_measurands
from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.origin_panel import (
    NotSeparatedStall,
    OverlapReading,
    PanelTrigger,
    RoundEnding,
    TriggeredReading,
    round_advance,
)
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    CellSetName,
    Measurand,
    MeasurandKind,
    MemberAddress,
    PairedReading,
)
from promptpotter.domain.pipeline_schema import PipelineNode
from promptpotter.domain.round import Election
from promptpotter.domain.scoring import GradedCell
from promptpotter.shared.measurement_context import RoleScope


def member_rows(
    individual: str,
    rows: Sequence[GradedCell],
    bank: Sequence[Sample],
    *,
    scorer_id: str = "s",
    address: MemberAddress | None = None,
    scope: RoleScope = RoleScope.DECISION,
    instrument_id: str = "i",
    dataset_hash: str | None = "d",
    cell_set_id: str | None = None,
) -> MemberRows:
    """*rows* keyed by slot, each re-keyed onto its *bank* sample."""
    key_of = {s.id: s.key for s in bank}
    return MemberRows(
        address=MemberAddress(
            path=(CycleHop(campaign_id="camp", cycle_id="cyc"),), individual_id=individual, arm=None, pass_role=None
        )
        if address is None
        else address,
        sheet=sheet((row.filed(replace(row.facts, sample_key=key_of[int(row.key)])) for row in rows), scorer_id),
        bought=0,
        cut=False,
        scope=scope,
        instrument_id=instrument_id,
        dataset_hash=dataset_hash,
        cell_set_id=cell_set_id,
    )


_H2H_FORMULA = "env_reward"


def _objective(cell: GradedCell) -> float:
    assert cell.grade.objective is not None, f"cell {cell.key} carries no grade"
    return cell.grade.objective


def _read_pair(a: MemberRows, b: MemberRows, panel: list[Sample], **asked: Any) -> PairedReading:
    hit = Measurand(kind=MeasurandKind.GRADE, key="hit", scorer_id="s", binary=True, unit="rate")
    read_under: dict[str, Any] = {
        "cell_set": CellSetName.ORIGIN_PANEL,
        "cells": [s.key for s in panel],
        "measurands": [hit],
    }
    pairs = RoundPairs(path=(), instrument_id="i", dataset_hash="d", measurands=())
    return pairs.read(a, b, **(read_under | asked))


_LLM_ONLY = pipeline_schema(nodes=[PipelineNode(name="llm_only", tunes_llm=False)])


_PAIRS = RoundPairs(
    path=(CycleHop(campaign_id="camp", cycle_id="cyc"),),
    instrument_id="bank",
    dataset_hash="ds",
    measurands=(Measurand(kind=MeasurandKind.GRADE, key="fitness", scorer_id="test", binary=True, unit="rate"),),
)


def _line_read(
    improved: bool,
    *picks: tuple[str, Sequence[float | None]],
    c0: Sequence[float | None],
    ids: dict[str, str] | None = None,
    triggered: Sequence[tuple[str, Sequence[float | None]]] = (),
    not_separated: NotSeparatedStall = "counts",
) -> LineRead:
    """A crown moves the line onto itself; a round crowning none here holds its parent."""
    bank = samples(len(c0), "t")
    hop = CycleHop(campaign_id="camp", cycle_id="cyc")

    def member(label: str, grades: Sequence[float | None]) -> MemberRows:
        rnd = int(label[1:].split(".")[0])
        arm = ArmName(key=ArmKey((ids or {}).get(label, label.lower())), round=rnd, label=label)
        return member_rows(
            arm.key,
            [
                measurement(i, g) if g is not None else measurement(i, None, error_category="SERVER")
                for i, g in enumerate(grades)
            ],
            bank,
            scope=RoleScope.REPORT,
            address=MemberAddress(path=(hop,), individual_id=arm.key, arm=arm, pass_role=None),
        )

    def read(label: str, grades: Sequence[float | None], under: tuple[str, Sequence[float | None]]) -> PairedReading:
        return _read_pair(
            member(*under),
            member(label, grades),
            bank,
            measurands=grade_measurands(dataclasses.replace(scorer_of(per_cell="0.6 * fitness"), id="s")),
        )

    origin = ("C0", c0)
    readings = [read(label, grades, origin) for label, grades in picks]
    panel = OverlapReading(
        positions=tuple(range(len(c0))),
        lead=readings[-1],
        earlier=tuple(readings[:-1]),
        triggered=tuple(
            TriggeredReading(trigger=PanelTrigger.N_MIN, reading=read(label, grades, origin))
            for label, grades in triggered
        ),
        vs_previous_pick=read(*picks[-1], picks[-2]) if len(picks) >= 2 else None,
    )
    if not improved:
        return LineRead(panel, election())
    # The crown's pairing: the last pick over the one adopted before it, or C0.
    crown = read(*picks[-1], picks[-2] if len(picks) >= 2 else origin)
    pick = member(*picks[-1]).address.individual_id
    stall = round_advance(RoundEnding.CROWNED, crown).stall(not_separated)
    return LineRead(panel, election(pick, vs_reference={ArmKey(pick): crown}, stall=stall))


class LineRead(NamedTuple):
    """The line on the origin panel, and the election of the round that read it."""

    panel: OverlapReading
    election: Election


# Eight panel cells C0 misses and one it takes: a pick clean on all nine clears zero over it.
_C0_PANEL: Sequence[float | None] = [0.0] * 8 + [1.0]


_CLEAN_PANEL: Sequence[float | None] = [1.0] * 9


_TIED_PANEL: Sequence[float | None] = [1.0, 0.0] + [0.0] * 6 + [1.0]
