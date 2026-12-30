import math
from collections.abc import Iterator
from functools import partial
from typing import NamedTuple

from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.arms import ArmState, GeneMatch
from promptpotter.domain.cycle_paths import ArmKey, CycleHop, CyclePath
from promptpotter.domain.cycle_state import CycleState
from promptpotter.domain.hierarchy import UnreadableEntry
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.round import Election, Round
from promptpotter.infrastructure.store.read_model import Moment
from promptpotter.infrastructure.store.stores import Stores, inner_tree, resolve_cycle_path
from promptpotter.shared.clock import epoch_seconds

# A cost bound, never a caller's dial: inner trees nest re-entrantly, so an unbounded walk is unbounded on disk.
MAX_CYCLE_DEPTH = 3


class FamilyCycle(NamedTuple):
    store: Stores
    path: CyclePath
    depth: int = 0
    # When its first and its last line were filed, as its index says; unknown, it may hold any row.
    first_at: float = -math.inf
    last_at: float = math.inf


class Family(NamedTuple):
    """A cycle, then the inner runs under it, each level's in turn."""

    cycles: list[FamilyCycle]
    unreadable: list[UnreadableEntry]


def iter_family_cycles(stores: Stores, path: CyclePath) -> Family:
    """An inner campaign that does not read is named beside the cycles that do, as the tree read names it."""
    family = Family([FamilyCycle(resolve_cycle_path(stores, path)[0], path)], [])
    # Each cycle's inner runs join the end of the list walked.
    for cycle in family.cycles:
        if cycle.depth == MAX_CYCLE_DEPTH:
            continue
        tree = inner_tree(cycle.store, cycle.path[-1:])
        walk = tree.campaigns.walk_campaigns(None, lifecycle="all")
        for inner in walk.readable:
            held = walk.read(inner.campaign_id, partial(tree.campaigns.campaign_cycles, inner.campaign_id))
            for hop, index in held or ():
                first, last = epoch_seconds(index.created_at), epoch_seconds(index.updated_at)
                at = (-math.inf if first is None else first, math.inf if last is None else last)
                family.cycles.append(FamilyCycle(tree, (*cycle.path, hop), cycle.depth + 1, *at))
        family.unreadable.extend(walk.entries())
    return family


def family_campaigns(
    stores: Stores, campaign_ids: list[str], depth: int = MAX_CYCLE_DEPTH
) -> Iterator[tuple[Stores, list[str]]]:
    """*campaign_ids* and every campaign in the inner trees under them, each by its directory: no ledger is folded."""
    if campaign_ids:
        yield stores, campaign_ids
    for hop in (h for cid in campaign_ids if depth for h in stores.campaigns.campaign_cycle_hops(cid)):
        tree = inner_tree(stores, (hop,))
        yield from family_campaigns(tree, tree.campaigns.list_campaign_ids(), depth - 1)


class CycleArm(NamedTuple):
    """An arm its round PROPOSED, read: a reference a round re-read is no arm of that round."""

    round: int
    key: ArmKey
    state: ArmState
    reading: ArmReading
    # Its gene sources as its round's proposal filed them; `None` where it filed none (unread).
    gene_sources: list[GeneMatch] | None


class CycleRoundsRead(NamedTuple):
    arms: list[CycleArm]
    # Every round it holds a record of, by its election: `None` for one that elected nothing.
    rounds: dict[int, Election | None]
    # Each reference by (round, key): the candidate its first record names it re-reading.
    rereads: dict[tuple[int, ArmKey], RoundArm]
    # The first round its own ledger entered, a fork's from its mint: one it states below that, it
    # re-elected (a rebase restates the round it hangs from), never ran.
    entered: int | None


def read_cycle(stores: Stores, hop: CycleHop, *, moment: Moment | None) -> CycleRoundsRead:
    """One cycle's own record: its arms in round and position order, read, and each round's election."""
    return stores.campaigns.state(hop, _rounds_read, moment=moment)


def _rounds_read(state: CycleState) -> CycleRoundsRead:
    standing = state.record_rounds()

    def election_of(rnd: int) -> Election | None:
        if (election := standing.elections.get(rnd)) is not None:
            return election
        held = standing.rounds.get(rnd)
        return None if held is None else held.election

    arms: list[CycleArm] = []
    rereads: dict[tuple[int, ArmKey], RoundArm] = {}
    walked = [(n, key, arm) for n, held in sorted(standing.held.items()) for key, arm in held.arms.items()]
    for rnd, key, held in sorted(
        walked, key=lambda at: (at[0], 0 if at[2].state.position is None else at[2].state.position.idx)
    ):
        if not held.state.role.is_proposal:
            if (position := held.state.position) is not None:
                rereads[rnd, key] = RoundArm(round=position.round, arm=key)
            continue
        states = {k: at.state for k, at in standing.held[rnd].arms.items()}
        reading = Round.read_arm(rnd, key, states, fold=held.fold, caught=len(held.caught), election=election_of(rnd))
        arms.append(CycleArm(rnd, key, held.state, reading, standing.at(rnd).sources.get(key)))
    numbers = sorted({rnd for rnd, _, _ in walked} | set(standing.rounds))
    return CycleRoundsRead(arms, {rnd: election_of(rnd) for rnd in numbers}, rereads, standing.entered)


CycleState.parts += (_rounds_read,)
