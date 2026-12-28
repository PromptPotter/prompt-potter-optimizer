import math
from collections import Counter, defaultdict

from promptpotter.application.mask.record import SpineCycle
from promptpotter.domain.arms import is_leader_eligible
from promptpotter.domain.fork import ForkDecline

# UCB1's regret-optimal constant for rewards in [0, 1]; NOT a knob: one rewind costs a cycle.
UCB_EXPLORATION_C: float = math.sqrt(2)

NodeKey = tuple[str, int]
"""A logical tree node: ``(cycle_id, round)`` — the cycle that FIRST produced it."""


def _lineages(spine: list[SpineCycle]) -> dict[NodeKey, list[NodeKey]]:
    """Each node of the forest, itself first, then its ancestors up to its root."""
    parents: dict[NodeKey, NodeKey | None] = {}
    for cycle in spine:
        rounds, above = sorted(cycle.level_by_round), None
        if cycle.parent_cycle_id is not None and (cut := cycle.cut_round) is not None:
            rounds = [r for r in rounds if r >= cut]
            # A fork at offset 0 is a sibling: nothing above it.
            above = (cycle.parent_cycle_id, cut - 1) if cut > 0 else None
        for rnd in rounds:
            parents[cycle.cycle_id, rnd] = (cycle.cycle_id, rnd - 1) if rnd > rounds[0] else above

    def line(node: NodeKey) -> list[NodeKey]:
        held, cur = [node], parents[node]
        while cur in parents and cur not in held:
            held.append(cur)
            cur = parents[cur]
        return held

    return {node: line(node) for node in parents}


def select_branch_round(
    spine: list[SpineCycle], *, cycle_id: str, current_round: int, origin_id: str, changing: bool
) -> int | ForkDecline:
    """The node a fork stands on (current or an ancestor, in this cycle's coordinates), else why none may:
    never on an arm that may not lead (`is_leader_eligible`). A change-less fork stands only on a promoted
    individual the line does not stand on now, else it replays."""
    lineages = _lineages(spine)
    levels = {(c.cycle_id, rnd): level for c in spine for rnd, level in c.level_by_round.items()}
    # Each over the subtree rooted at its node, across every fork.
    visits = Counter(a for line in lineages.values() for a in line)
    valued_below: defaultdict[NodeKey, list[float]] = defaultdict(list)
    for key, line in lineages.items():
        if (level := levels[key]) is not None:
            for a in line:
                valued_below[a].append(level)
    qs = {key: sum(held) / len(held) for key, held in valued_below.items()}
    node: NodeKey = (cycle_id, current_round)
    picks = {(c.cycle_id, rnd): pick for c in spine for rnd, pick in c.pick_by_round.items()}
    if node not in picks:
        return ForkDecline.NO_PICK
    stale = {origin_id, picks[node].individual.id}
    levelled = [a for a in lineages.get(node, []) if a in qs and a in picks]
    if not levelled:
        return ForkDecline.NO_LEVEL
    valued = [a for a in levelled if is_leader_eligible(picks[a])]
    if not valued:
        return ForkDecline.ONLY_CUT
    candidates = [a for a in valued if changing or picks[a].individual.id not in stale]
    if not candidates:
        return ForkDecline.NOTHING_NEW

    # A level sums fitness lifts, so it is bounded by no unit, and UCB1 assumes [0, 1]: the forest's
    # span maps onto it, affine in any unit; a one-level forest collapses to pure exploration.
    lo, hi = min(qs.values()), max(qs.values())
    span = hi - lo

    def _ucb(key: NodeKey) -> float:
        q = (qs[key] - lo) / span if span > 0 else 0.0
        above = lineages[key][:2][-1]
        return q + UCB_EXPLORATION_C * math.sqrt(math.log(max(visits[above], 2)) / visits[key])

    best = max(candidates, key=_ucb)
    return best[1]
