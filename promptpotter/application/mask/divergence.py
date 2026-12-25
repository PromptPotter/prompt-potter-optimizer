from collections import defaultdict
from collections.abc import Callable, Mapping, Sequence
from typing import Any, NamedTuple

from pydantic import Field

from promptpotter.application.mask.record import MaskCycle, MaskReading, MaskRecord, MaskRound
from promptpotter.domain.arm_reading import order_floor
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.records.decision import DecisionRecord, ReplayContext, Replayed
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import FrozenModel


class VerdictOutcome(FrozenModel):
    """``alternative_candidate_id`` names the one-step counterfactual only where it was MEASURED, else ``None``."""

    diverged: bool
    alternative_candidate_id: str | None = None


Verdict = Callable[[MaskRound], VerdictOutcome]


class Divergence(FrozenModel):
    cycle_id: str
    round: int
    alternative_candidate_id: str | None = None


class DivergenceResult(FrozenModel):
    """``divergences`` are the markers; ``divergent`` the dimmed ``(cycle_id, round)`` STRICTLY after each, and every
    round of ``forked_after``: the cycles forked after an ancestor's parting, closed rounds or none."""

    divergences: list[Divergence] = Field(default_factory=list)
    divergent: list[tuple[str, int]] = Field(default_factory=list)
    forked_after: list[str] = Field(default_factory=list)


class MaskedElection(NamedTuple):
    """``winner_key`` ``None`` is "the parent held", a real outcome; no parent reading is ``decidable`` False."""

    decidable: bool
    winner_key: ArmKey | None


class ScenarioStep(NamedTuple):
    round: int
    scenario_key: ArmKey
    recorded_key: ArmKey


def masked_election(rnd: MaskRound, parent: MaskReading | None) -> MaskedElection:
    """The arm that beats *parent* highest on the part the round's election was read on, the first walked on a tie."""
    if parent is None:
        return MaskedElection(decidable=False, winner_key=None)
    best = order_floor(parent.elected)
    leader: ArmKey | None = None
    for c in rnd.candidates:
        if c.is_eligible and c.reading is not None and order_floor(c.reading.elected) > best:
            best, leader = order_floor(c.reading.elected), c.key
    return MaskedElection(decidable=True, winner_key=leader)


def reranked(rnd: MaskRound) -> VerdictOutcome:
    """A sample mask's verdict: no decision was taken on a subset, so it re-ranks the round on the subset's levels."""
    # A round read against no parent (round 0's origin) is undecidable, so it never parts.
    recorded_winner = next((c.key for c in rnd.candidates if c.is_selected), None)
    election = masked_election(rnd, rnd.parent)
    diverged = election.decidable and election.winner_key != recorded_winner
    return VerdictOutcome(diverged=diverged, alternative_candidate_id=election.winner_key if diverged else None)


class ReplayMismatch(FrozenModel):
    """Evidence, not a departure point: where a branch stops carrying over is a *divergence*."""

    round_num: int
    kind: str
    recorded_outcome: Any
    current_outcome: Any
    inputs: dict[str, Any]
    # `Replayed.stands_on` of `current_outcome`: the one-step counterfactual's arm.
    stands_on: str | None


def replay_all_mismatches(
    round_data: Round, decisions: list[DecisionRecord], line: Sequence[Round], made_initial: frozenset[str]
) -> list[ReplayMismatch]:
    ctx = ReplayContext(round_data, decisions, tuple(line), made_initial)
    return [
        ReplayMismatch(
            round_num=round_data.round,
            kind=rec.kind,
            recorded_outcome=rec.outcome,
            current_outcome=current,
            inputs=rec.inputs.model_dump(mode="json"),
            stands_on=rec.inputs.stands_on(current),
        )
        for rec in decisions
        if isinstance(rec.inputs, Replayed) and (current := rec.inputs.replay(ctx)) != rec.outcome
    ]


def _identity(rd: Round, current: Mapping[str, str]) -> list[ReplayMismatch]:
    """Asked PER ROUND so an edit to the optimizer forks from where it bites."""
    recorded = rd.closed_state.prompt_hashes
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


def replay_verdict(record: MaskRecord, sink: list[ReplayMismatch]) -> Verdict:
    """THE validity check, a resume's, ``ab``'s and an evaluator lens's alike: a round stands while the optimizer that
    produced it is the one its cycle loads and every decision it recorded re-derives off its rows, beside its cycle's
    whole line, as *record* graded them."""
    replays = {c.cycle_id: (c.replay, [r.round_data for r in c.rounds]) for c in record.cycles}

    def verdict(rnd: MaskRound) -> VerdictOutcome:
        (loaded, line), rd = replays[rnd.cycle_id], rnd.round_data
        assert loaded is not None, "a replayed record names what each cycle loads"
        found = [
            *_identity(rd, loaded.prompt_hashes),
            *replay_all_mismatches(rd, rnd.decisions, line, loaded.made_initial),
        ]
        sink.extend(found)
        alternative = next((m.stands_on for m in found if m.stands_on is not None and m.stands_on in rd.proposed), None)
        return VerdictOutcome(diverged=bool(found), alternative_candidate_id=alternative)

    return verdict


def make_abort_verdict(suppress: frozenset[str]) -> Verdict:
    """Suppressing a contributor that DID fire is record-computable; ADDING one needs the ``p_best`` stream."""

    # Round 0's plan holds no eliminator, so its origin carries no contributor.
    def verdict(rnd: MaskRound) -> VerdictOutcome:
        fired = any(c.abort in suppress for c in rnd.candidates)
        return VerdictOutcome(diverged=fired)

    return verdict


def scenario_spine(cycle: MaskCycle) -> list[ScenarioStep]:
    """ENDS on the round the two readings part: past it the run stands on a parent nothing measured."""
    rounds = sorted(cycle.rounds, key=lambda r: r.round)
    first = rounds[0] if rounds else None
    origin = next((c for c in first.candidates if c.reading), None) if first else None
    if origin is None or first is None:
        return []
    standing = origin
    steps = [ScenarioStep(first.round, origin.key, origin.key)]
    for rnd in rounds[1:]:
        by_key = {c.key: c for c in rnd.candidates}
        election = masked_election(rnd, standing.reading)
        elected = by_key.get(election.winner_key) if election.winner_key else None
        # An undecidable round and one that HELD both carry the parent forward: neither is a parting.
        scenario_winner = elected if elected is not None else standing
        crowned = next((c for c in rnd.candidates if c.is_selected), None)
        recorded = crowned if crowned is not None else standing
        steps.append(ScenarioStep(rnd.round, scenario_winner.key, recorded.key))
        if scenario_winner.key != recorded.key:
            break
        standing = scenario_winner
    return steps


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
    for rnd in sorted(cycle.rounds, key=lambda r: r.round):
        if div_round is None:
            outcome = verdict(rnd)
            if outcome.diverged:
                div_round = rnd.round
                divergences.append(
                    Divergence(
                        cycle_id=cycle.cycle_id,
                        round=rnd.round,
                        alternative_candidate_id=outcome.alternative_candidate_id,
                    )
                )
        else:
            divergent.append((cycle.cycle_id, rnd.round))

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
