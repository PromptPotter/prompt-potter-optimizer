from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.arms import ArmState, GeneMatch
from promptpotter.domain.cycle_index import CycleIndex
from promptpotter.domain.cycle_paths import CycleHop, CyclePath
from promptpotter.domain.cycle_state import BENCH_READINGS, RECORD_ROUNDS, VERIFY_LEDGER
from promptpotter.domain.origin_panel import line_by_individual
from promptpotter.domain.paired_reading import ArmKey, RoundArm
from promptpotter.domain.round import Election, Round
from promptpotter.infrastructure.store.campaign_store import UnreadableCampaign
from promptpotter.infrastructure.store.read_model import Moment
from promptpotter.infrastructure.store.stores import Stores, inner_tree, resolve_cycle_path
from promptpotter.shared.errors import FileUnreadableError

# A cost bound, never a caller's dial: inner trees nest re-entrantly, so an unbounded walk is unbounded on disk.
MAX_CYCLE_DEPTH = 3


class FamilyCycle(NamedTuple):
    store: Stores
    path: CyclePath
    # Not `index`: a NamedTuple field by that name shadows `tuple.index`.
    manifest: CycleIndex | None
    inner: bool
    depth: int = 0

    @property
    def created_at(self) -> str:
        return "" if self.manifest is None else self.manifest.created_at


class Family(NamedTuple):
    cycles: list[FamilyCycle]
    unreadable: list[UnreadableCampaign]


class _Reads:
    """Per-walk and thrown away: a memo outliving the request serves a round that has closed."""

    def __init__(self) -> None:
        self._cycles: dict[tuple[Path, str], list[tuple[CycleHop, CycleIndex]]] = {}
        # Keyed on the full identity: a cycle_id is a content hash, so campaigns and inner cells repeat it.
        self.seen: set[tuple[Path, str, str]] = set()
        self.unreadable: list[UnreadableCampaign] = []

    def cycles(self, stores: Stores, campaign_id: str) -> list[tuple[CycleHop, CycleIndex]]:
        if (key := (stores.base_dir, campaign_id)) not in self._cycles:
            self._cycles[key] = stores.campaigns.campaign_cycles(campaign_id)
        return self._cycles[key]


def _child_cycles(stores: Stores, path: CyclePath, reads: _Reads) -> list[FamilyCycle]:
    leaf = path[-1]
    reads.seen.add((stores.base_dir, leaf.campaign_id, leaf.cycle_id))
    out: list[FamilyCycle] = []
    for hop, index in reads.cycles(stores, leaf.campaign_id):
        if index.parent_cycle_id != leaf.cycle_id:
            continue
        if (key := (stores.base_dir, hop.campaign_id, hop.cycle_id)) in reads.seen:
            continue
        reads.seen.add(key)
        out.append(FamilyCycle(store=stores, path=(*path[:-1], hop), manifest=index, inner=False))

    tree = inner_tree(stores, (leaf,))
    walk = tree.campaigns.walk_campaigns(None, lifecycle="all")
    reads.unreadable += walk.unreadable
    for campaign in walk.readable:
        try:
            listed = reads.cycles(tree, campaign.campaign_id)
        except FileUnreadableError as exc:
            reads.unreadable.append(UnreadableCampaign(campaign.campaign_id, exc))
            continue
        for hop, index in listed:
            if index.parent_cycle_id:
                continue
            if (key := (tree.base_dir, hop.campaign_id, hop.cycle_id)) in reads.seen:
                continue
            reads.seen.add(key)
            out.append(FamilyCycle(store=tree, path=(*path, hop), manifest=index, inner=True))
    return out


def iter_family_cycles(stores: Stores, path: CyclePath) -> Family:
    """An inner campaign that does not read is named beside the cycles that do, as the tree read names it."""
    reads = _Reads()
    root_store, _ = resolve_cycle_path(stores, path)
    root = FamilyCycle(
        store=root_store, path=path, manifest=root_store.campaigns.load(path[-1], moment=None), inner=False
    )
    out = [root]
    frontier = [root]
    while frontier:
        level: list[FamilyCycle] = []
        for cycle in frontier:
            for child in _child_cycles(cycle.store, cycle.path, reads):
                depth = len(child.path) - len(path)
                if depth > MAX_CYCLE_DEPTH:
                    continue
                level.append(child._replace(depth=depth))
        # Stable order: the time-ray's ETag must hold across identical requests.
        level.sort(key=lambda c: (c.created_at, c.path[-1].campaign_id, c.path[-1].cycle_id))
        out.extend(level)
        frontier = level
    return Family(out, reads.unreadable)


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
    # Each `parent`-role arm by (round, key): the candidate its first record names it re-reading.
    rereads: dict[tuple[int, ArmKey], RoundArm]
    # The first round its own ledger entered, a fork's from its mint: one it states below that, it
    # re-elected (a rebase restates the round it hangs from), never ran.
    entered: int | None


def read_cycle(stores: Stores, hop: CycleHop, *, moment: Moment | None) -> CycleRoundsRead:
    """One cycle's own record: its arms in round and position order, read, and each round's election."""
    standing = stores.campaigns.read(hop, RECORD_ROUNDS, moment=moment)
    closes = [standing.rounds[r] for r in sorted(standing.rounds, reverse=True)]
    line = line_by_individual(closes[0].origin_panel if closes else None)
    # A replay reads no verify: the verdict a fresh read banks is the head's, never the moment's.
    verify = (
        {}
        if moment is not None
        else {key: read for key, (_, read) in stores.campaigns.read(hop, VERIFY_LEDGER).graded.items()}
    )
    bench = stores.campaigns.read(hop, BENCH_READINGS, moment=moment)

    def election_of(rnd: int) -> Election | None:
        if (election := standing.elections.get(rnd)) is not None:
            return election
        held = standing.rounds.get(rnd)
        return None if held is None else held.election

    arms: list[CycleArm] = []
    rereads: dict[tuple[int, ArmKey], RoundArm] = {}
    for (rnd, key), held in sorted(
        standing.arms.items(),
        key=lambda kv: (kv[0][0], 0 if kv[1].state.position is None else kv[1].state.position.idx),
    ):
        if not held.state.role.is_proposal:
            if (position := held.state.position) is not None:
                rereads[rnd, key] = RoundArm(round=position.round, arm=key)
            continue
        reading = Round.read_arm(
            rnd, key, held.state, fold=held.fold, caught=len(held.caught), election=election_of(rnd)
        )
        arms.append(
            CycleArm(
                rnd,
                key,
                held.state,
                reading.on_line(line).model_copy(update={"verify": verify.get(key), "bench": bench.get((rnd, key))}),
                standing.gene_sources.get((rnd, key)),
            )
        )
    numbers = sorted({rnd for rnd, _ in standing.arms} | set(standing.rounds))
    return CycleRoundsRead(arms, {rnd: election_of(rnd) for rnd in numbers}, rereads, standing.entered)
