"""Values the scoring rules (and edges) share: a pair read on a panel."""

from collections.abc import Sequence
from dataclasses import replace
from typing import Any

from factories import parts_under, sheet

from promptpotter.application.scoring.paired import MemberRows, RoundPairs
from promptpotter.domain.bank import Sample
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.paired_reading import CellSetName, Measurand, MeasurandKind, MemberAddress, PairedReading
from promptpotter.domain.scoring import GradedCell
from promptpotter.shared.measurement_context import RoleScope


def member_rows(
    individual: str,
    rows: Sequence[GradedCell],
    bank: Sequence[Sample],
    *,
    evaluator_id: str = "s",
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
        sheet=sheet((row.filed(replace(row.facts, sample_key=key_of[int(row.key)])) for row in rows), evaluator_id),
        bought=0,
        cut=False,
        scope=scope,
        instrument_id=instrument_id,
        dataset_hash=dataset_hash,
        cell_set_id=cell_set_id,
    )


_H2H_FORMULA = "env_reward"


def _read_pair(a: MemberRows, b: MemberRows, panel: list[Sample], **asked: Any) -> PairedReading:
    hit = Measurand(kind=MeasurandKind.GRADE, key="hit", parts=parts_under("hit", "s"), binary=True, unit="rate")
    read_under: dict[str, Any] = {
        "cell_set": CellSetName.REFERENCE_CELLS,
        "cells": [s.key for s in panel],
        "measurands": [hit],
    }
    pairs = RoundPairs(path=(), instrument_id="i", dataset_hash="d", measurands=())
    return pairs.read(a, b, **(read_under | asked))


_PAIRS = RoundPairs(
    path=(CycleHop(campaign_id="camp", cycle_id="cyc"),),
    instrument_id="bank",
    dataset_hash="ds",
    measurands=(
        Measurand(kind=MeasurandKind.GRADE, key="fitness", parts=parts_under("fitness"), binary=True, unit="rate"),
    ),
)
