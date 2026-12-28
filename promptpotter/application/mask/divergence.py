from collections import defaultdict
from collections.abc import Callable
from typing import Any

from pydantic import Field

from promptpotter.application.mask.record import MaskCycle, MaskRecord
from promptpotter.domain.arms import arm_elimination
from promptpotter.domain.records.decision import ReplayContext, Replayed
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel


class Divergence(FrozenModel):
    """``alternative_candidate_id`` names the one-step counterfactual only where it was MEASURED, else ``None``."""

    cycle_id: str
    round: int
    alternative_candidate_id: str | None = None


# Where a cycle's round would have gone another way, ``None`` where it stands.
Verdict = Callable[[MaskCycle, Round], Divergence | None]


class DivergenceResult(FrozenModel):
    """``divergences`` are the markers; ``divergent`` the dimmed ``(cycle_id, round)`` STRICTLY after each, and every
    round of ``forked_after``: the cycles forked after an ancestor's parting, closed rounds or none."""

    divergences: list[Divergence] = Field(default_factory=list)
    divergent: list[tuple[str, int]] = Field(default_factory=list)
    forked_after: list[str] = Field(default_factory=list)


class ReplayMismatch(FrozenModel):
    """Evidence, not a departure point: where a branch stops carrying over is a *divergence*."""

    round_num: int
    kind: str
    recorded_outcome: Any
    current_outcome: Any
    inputs: dict[str, Any]
    # `Replayed.stands_on` of `current_outcome`: the one-step counterfactual's arm.
    stands_on: str | None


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


def replay_verdict(sink: list[ReplayMismatch]) -> Verdict:
    def verdict(cycle: MaskCycle, rd: Round) -> Divergence | None:
        found = replay_mismatches(cycle, rd)
        sink.extend(found)
        if not found:
            return None
        return Divergence(cycle_id=cycle.cycle_id, round=rd.round, alternative_candidate_id=measured_instead(found, rd))

    return verdict


def make_abort_verdict(suppress: frozenset[str]) -> Verdict:
    """Suppressing a contributor that DID fire is record-computable; ADDING one needs the ``p_best`` stream."""

    def verdict(cycle: MaskCycle, rd: Round) -> Divergence | None:
        # The gate it names, never inferred from the cut kind, which cannot tell a collapse from an ε cut.
        fired = (e.context.get("gate") for arm in rd.proposed.values() if (e := arm_elimination(arm)) is not None)
        return Divergence(cycle_id=cycle.cycle_id, round=rd.round) if any(g in suppress for g in fired) else None

    return verdict


def find_divergences(record: MaskRecord, verdict: Verdict) -> DivergenceResult:
    children: dict[str, list[MaskCycle]] = defaultdict(list)
    ids = {c.cycle_id for c in record.cycles}
    for c in record.cycles:
        if c.parent_cycle_id and c.parent_cycle_id in ids:
            children[c.parent_cycle_id].append(c)
    roots = [c for c in record.cycles if not c.parent_cycle_id or c.parent_cycle_id not in ids]

    divergences: list[Divergence] = []
    divergent: list[tuple[str, int]] = []
    forked_after: list[str] = []
    for root in sorted(roots, key=lambda c: c.cycle_id):
        _walk(root, children, verdict, divergences, divergent, forked_after)
    return DivergenceResult(divergences=divergences, divergent=divergent, forked_after=forked_after)


def _walk(
    cycle: MaskCycle,
    children: dict[str, list[MaskCycle]],
    verdict: Verdict,
    divergences: list[Divergence],
    divergent: list[tuple[str, int]],
    forked_after: list[str],
) -> None:
    div_round: int | None = None
    for rnd in cycle.rounds:
        if div_round is not None:
            divergent.append((cycle.cycle_id, rnd.round))
        elif (parted := verdict(cycle, rnd)) is not None:
            div_round = rnd.round
            divergences.append(parted)

    for child in sorted(children.get(cycle.cycle_id, []), key=lambda c: c.cycle_id):
        rooted_after = div_round is not None and child.cut_round is not None and child.cut_round > div_round
        if rooted_after:
            _mark_subtree_divergent(child, children, divergent, forked_after)
        else:
            # An unknown root round lands here too: it cannot be proven counterfactual.
            _walk(child, children, verdict, divergences, divergent, forked_after)


def _mark_subtree_divergent(
    cycle: MaskCycle, children: dict[str, list[MaskCycle]], divergent: list[tuple[str, int]], forked_after: list[str]
) -> None:
    forked_after.append(cycle.cycle_id)
    for rnd in cycle.rounds:
        divergent.append((cycle.cycle_id, rnd.round))
    for child in children.get(cycle.cycle_id, []):
        _mark_subtree_divergent(child, children, divergent, forked_after)
