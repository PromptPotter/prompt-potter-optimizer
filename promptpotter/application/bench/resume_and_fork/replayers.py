"""Where a resume's re-derived decisions (`domain/records/decision.py::Replayed`) part from the ledger's."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any, NamedTuple

from promptpotter.domain.records.decision import DecisionRecord, ReplayContext, Replayed
from promptpotter.domain.results import RoundResult


class ReplayMismatch(NamedTuple):
    """Evidence, not a departure point: where a branch stops carrying over is a *divergence*."""

    round_num: int
    kind: str
    recorded_outcome: Any
    current_outcome: Any
    inputs: dict[str, Any]
    # `Replayed.stands_on` of `current_outcome`: the one-step counterfactual's arm.
    stands_on: str | None


def _iter_mismatches(ctx: ReplayContext) -> Iterator[ReplayMismatch]:
    for rec in ctx.decisions:
        if not isinstance(rec.inputs, Replayed):
            continue
        current = rec.inputs.replay(ctx)
        if current != rec.outcome:
            yield ReplayMismatch(
                round_num=ctx.round_data.round,
                kind=rec.kind,
                recorded_outcome=rec.outcome,
                current_outcome=current,
                inputs=rec.inputs.model_dump(mode="json"),
                stands_on=rec.inputs.stands_on(current),
            )


def replay_all_mismatches(
    round_data: RoundResult,
    decisions: list[DecisionRecord],
) -> list[ReplayMismatch]:
    return list(_iter_mismatches(ReplayContext(round_data, decisions)))
