from collections import defaultdict
from typing import Any

from promptpotter.application.mask.record import MaskCycle
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel


class Divergence(FrozenModel):
    """``alternative_candidate_id`` names the one-step counterfactual only where it was MEASURED, else ``None``."""

    cycle_id: str
    round: int
    alternative_candidate_id: str | None = None


class ReplayMismatch(FrozenModel):
    """Evidence, not a departure point: where a branch stops carrying over is a *divergence*."""

    round_num: int
    kind: str
    recorded_outcome: Any
    current_outcome: Any
    inputs: dict[str, Any]
    # `Replayed.stands_on` of `current_outcome`: the one-step counterfactual's arm.
    stands_on: str | None


class DivergenceResult(FrozenModel):
    """``divergences`` are the markers, ``mismatches`` what each re-derived elsewhere; ``divergent`` the dimmed
    ``(cycle_id, round)`` STRICTLY after each, and every round of ``forked_after``: the cycles forked after an
    ancestor's parting, closed rounds or none."""

    mismatches: list[ReplayMismatch]
    divergences: list[Divergence]
    divergent: list[tuple[str, int]]
    forked_after: list[str]


def replay_all_mismatches(ctx: ReplayContext) -> list[ReplayMismatch]:
    return [
        ReplayMismatch(
            round_num=ctx.round_data.round,
            kind=rec.kind,
            recorded_outcome=rec.outcome,
            current_outcome=current,
            inputs=rec.inputs.model_dump(mode="json"),
            stands_on=rec.inputs.stands_on(current),
        )
        for rec in ctx.decisions
        if isinstance(rec.inputs, Replayed) and (current := rec.inputs.replay(ctx)) != rec.outcome
    ]


def measured_instead(found: list[ReplayMismatch], rd: Round) -> str | None:
    """The arm of *rd* its decisions as re-derived stand on, where one of *found* names one it measured."""
    return next((m.stands_on for m in found if m.stands_on is not None and m.stands_on in rd.proposed), None)


def _identity(cycle: MaskCycle, rd: Round) -> list[ReplayMismatch]:
    """Asked PER ROUND so an edit to the optimizer forks from where it bites."""
    recorded, current = rd.closed_state.prompt_hashes, cycle.prompt_hashes
    moved = sorted(n for n, h in recorded.items() if current.get(n) != h)
    if not moved:
        return []
    return [
        ReplayMismatch(
            round_num=rd.round,
            kind=f"optimizer_identity:{','.join(moved)}",
            recorded_outcome={n: recorded[n] for n in moved},
            current_outcome={n: current.get(n) for n in moved},
            inputs={"nodes": moved},
            stands_on=None,
        )
    ]


def replay_mismatches(cycle: MaskCycle, rd: Round) -> list[ReplayMismatch]:
    """THE validity check, a resume's, ``ab``'s and an evaluator lens's alike: a round stands while the optimizer that
    produced it is the one its cycle loads and every decision it recorded re-derives off its rows, beside its cycle's
    whole line, as the record graded them."""
    return [*_identity(cycle, rd), *replay_all_mismatches(cycle.context(rd))]


def find_divergences(record: list[MaskCycle]) -> DivergenceResult:
    children: dict[str, list[MaskCycle]] = defaultdict(list)
    ids = {c.cycle_id for c in record}
    for c in record:
        if c.parent_cycle_id and c.parent_cycle_id in ids:
            children[c.parent_cycle_id].append(c)
    roots = [c for c in record if not c.parent_cycle_id or c.parent_cycle_id not in ids]

    mismatches: list[ReplayMismatch] = []
    divergences: list[Divergence] = []
    divergent: list[tuple[str, int]] = []
    forked_after: list[str] = []

    def walk(cycle: MaskCycle, *, after: bool) -> None:
        if after:
            forked_after.append(cycle.cycle_id)
        div_round: int | None = None
        for rnd in cycle.rounds:
            if after or div_round is not None:
                divergent.append((cycle.cycle_id, rnd.round))
            elif found := replay_mismatches(cycle, rnd):
                div_round = rnd.round
                mismatches.extend(found)
                instead = measured_instead(found, rnd)
                divergences.append(
                    Divergence(cycle_id=cycle.cycle_id, round=rnd.round, alternative_candidate_id=instead)
                )
        for child in sorted(children.get(cycle.cycle_id, []), key=lambda c: c.cycle_id):
            # An unknown root round cannot be proven counterfactual.
            rooted_after = div_round is not None and child.cut_round is not None and child.cut_round > div_round
            walk(child, after=after or rooted_after)

    for root in sorted(roots, key=lambda c: c.cycle_id):
        walk(root, after=False)
    return DivergenceResult(
        mismatches=mismatches, divergences=divergences, divergent=divergent, forked_after=forked_after
    )
