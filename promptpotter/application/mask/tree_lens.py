from collections import Counter
from collections.abc import Callable
from typing import cast

from promptpotter.application.mask.divergence import (
    Verdict,
    find_divergences,
    make_abort_verdict,
    replay_verdict,
    reranked,
)
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.mask.record import MaskReading, MaskRecord
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Eliminator
from promptpotter.domain.bench import BENCH_COLUMN_INFO
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Lens, Subject, lens_part
from promptpotter.domain.hierarchy import (
    CandidateFacts,
    CycleDeep,
    HierarchyCampaign,
    HierarchyCandidate,
    HierarchyCycle,
    HierarchyEntry,
    HierarchyRound,
    LensFork,
    LensShift,
    LineageDivergence,
    RankMove,
    entries_under,
    lens_top,
    map_entries,
    rank_moves,
)
from promptpotter.domain.origin_panel import LineRate
from promptpotter.domain.paired_reading import ArmName
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.infrastructure.store.stores import Stores, resolve_cycle_path
from promptpotter.shared.errors import BadRequestError

FITNESS = BENCH_COLUMN_INFO["fitness"].unit


def _abort_suppress(variant: str) -> frozenset[str]:
    """Read per call: the member table completes at a declared step, never at import."""
    variants = {
        name: gates
        for member in NODE_MEMBERS.table.values()
        if member.kind is NodeKind.ELIMINATOR
        for name, gates in cast("Eliminator", member).abort_lenses.items()
    }
    if variant not in variants:
        raise BadRequestError(f"Unknown abort lens: {variant!r} (expected one of {sorted(variants)})")
    return variants[variant]


def _mask_records(
    stores: Stores, root: HierarchyCampaign, samples: frozenset[int] | None, lens: Lens | None, *, with_replay: bool
) -> dict[CyclePath, MaskRecord]:
    """One per campaign, keyed by a cycle's PATH: one inner campaign id sits in several sibling inner trees."""
    out: dict[CyclePath, MaskRecord] = {}
    seen: set[tuple[CyclePath, str]] = set()
    for cycle in entries_under(root):
        if not isinstance(cycle, HierarchyCycle):
            continue
        path = Subject.parse_address(cycle.address).path
        if (campaign := (path[:-1], path[-1].campaign_id)) in seen:
            continue
        seen.add(campaign)
        leaf_store, leaf = resolve_cycle_path(stores, path)
        out[path] = load_mask_record(leaf_store, leaf.campaign_id, samples, lens=lens, with_replay=with_replay)
    return out


def _composite(c: HierarchyCandidate) -> float | None:
    own = c.facts.reading.own
    return None if own is None or own.composite is None else own.composite.value


def _ranks(values: dict[str, float]) -> dict[str, int]:
    """Each value's place from the top; equal values share one, so a tie puts nobody under another."""
    descending = sorted(values.values(), reverse=True)
    return {address: descending.index(v) + 1 for address, v in values.items()}


def _rank_moves(
    kids: list[HierarchyCandidate], electable: set[str]
) -> tuple[dict[str, RankMove | None], LensShift | None]:
    """Each candidate's own move, and the shift's two firsts, each among the *electable* a fork may name."""
    by_composite = _ranks({k.address: v for k in kids if (v := _composite(k)) is not None})
    by_lens = _ranks({k.address: v for k in kids if (v := k.facts.lens_value) is not None})
    moves = {k.address: _move(by_composite.get(k.address), by_lens.get(k.address)) for k in kids}
    if not by_lens:
        return moves, None
    live = {k.address: k.label for k in kids if k.tag("superseded") is None}
    top_composite = min((a for a in by_composite if a in electable), key=by_composite.__getitem__, default=None)
    # The top by its own composite keeps its place while the lens ranks nobody above it.
    top_lens = min((a for a in by_lens if a in electable), key=lambda a: (by_lens[a], a != top_composite), default=None)
    changed = None not in (top_composite, top_lens) and top_composite != top_lens
    tally = Counter(moves[a] for a in live)
    return moves, LensShift(
        top=lens_top(live.get(top_composite or ""), live.get(top_lens or ""), changed=changed), moves=rank_moves(tally)
    )


_MOVE: dict[int, RankMove] = {-1: "up", 0: "unchanged", 1: "down"}


def _move(before: int | None, after: int | None) -> RankMove | None:
    return None if before is None or after is None else _MOVE[(after > before) - (after < before)]


class _Overlay:
    def __init__(
        self, records: dict[CyclePath, MaskRecord], verdict_on: Callable[[MaskRecord], Verdict], *, sampled: bool
    ):
        self.sampled = sampled
        self.diverged: dict[tuple[CyclePath, int], LineageDivergence] = {}
        self.readings: dict[tuple[CyclePath, int, str], MaskReading | None] = {}
        self.electable: set[tuple[CyclePath, int, str]] = set()
        # Presence is what serves a `lens_value`: an `abort:` lens and a bare sample mask name none.
        self.criteria = {path: record.criterion for path, record in records.items()}
        self.kept: set[CyclePath] = set()
        dimmed: set[tuple[CyclePath, int]] = set()
        forked_after: set[CyclePath] = set()
        for path, record in records.items():
            owner, campaign_id = path[:-1], path[-1].campaign_id
            result = find_divergences(record, verdict_on(record))
            for d in result.divergences:
                cycle = (*owner, CycleHop(campaign_id=campaign_id, cycle_id=d.cycle_id))
                alt = d.alternative_candidate_id
                at = Subject.of(cycle)._replace(round=d.round, candidate_id=alt or "")
                self.diverged[(cycle, d.round)] = LineageDivergence(alternative=alt and at.address)
            dimmed.update(
                ((*owner, CycleHop(campaign_id=campaign_id, cycle_id=cid)), rnd) for cid, rnd in result.divergent
            )
            forked_after.update(
                (*owner, CycleHop(campaign_id=campaign_id, cycle_id=cid)) for cid in result.forked_after
            )
            for cyc in record.cycles:
                cycle = (*owner, CycleHop(campaign_id=campaign_id, cycle_id=cyc.cycle_id))
                self.criteria.setdefault(cycle, record.criterion)
                if cyc.kept:
                    self.kept.add(cycle)
                for rnd_rec in cyc.rounds:
                    for cand in rnd_rec.candidates:
                        self.readings[(cycle, rnd_rec.round, cand.key)] = cand.reading
                        if cand.is_eligible:
                            self.electable.add((cycle, rnd_rec.round, cand.key))
        self.dimmed: frozenset[tuple[CyclePath, int]] = frozenset(dimmed)
        # A line forked after an ancestor's parting parts on no round of its own: its fork is that ancestor's.
        self.forked_after: frozenset[CyclePath] = frozenset(forked_after)
        # Each candidate's lensed facts, stamped by its cycle, taken by the map when it reaches it.
        self._stamped: dict[str, CandidateFacts] = {}

    def __call__(self, entry: HierarchyEntry) -> dict[str, object]:
        """The lens's fields on *entry*: a cycle stamps its own candidates' before the map reaches them."""
        if isinstance(entry, HierarchyCandidate):
            return {"facts": self._stamped.pop(entry.address)}
        if not isinstance(entry, HierarchyCycle):
            return {}
        path, deep = Subject.parse_address(entry.address).path, entry.facts.deep
        assert deep is not None, "a lens reads the subtree, which serves every cycle deep"
        # The cycle's own candidates, never an inner campaign's under them.
        read = {
            c.address: self._candidate(path, c)
            for rnd in entry.children
            if isinstance(rnd, HierarchyRound)
            for c in rnd.children
        }
        # Ranked here, not in the build: the lens values exist only once this fold stamps them.
        arms = {a: c.facts.reading.arm for a, c in read.items()}
        electable = {a for a, arm in arms.items() if (path, arm.round, arm.key) in self.electable}
        moves, shift = _rank_moves(list(read.values()), electable)
        parted = [r for p, r in (*self.diverged, *self.dimmed) if p == path]
        cut = min(parted) if parted else entry.facts.rounds_closed + 1
        criterion = self.criteria.get(path)
        # The press forks a root cycle on the full bank: none on an inner run's (never pressed), under a sample
        # mask (the subset chose the cut) or where the fork is refused the rounds it keeps (`launching.py::fork_lay`).
        hop = path[0] if len(path) == 1 and path in self.kept and not self.sampled else None
        part = None if criterion is None else lens_part(criterion)
        fork = None if path in self.forked_after else LensFork.at(cut, parts=bool(parted), hop=hop, lensed=part)
        self._stamped |= {a: c.facts.model_copy(update={"lens_rank_move": moves[a]}) for a, c in read.items()}
        return {
            "facts": entry.facts.model_copy(
                update={
                    "deep": CycleDeep(
                        lens_criterion=criterion,
                        lens_shift=shift,
                        lens_fork=fork,
                        origin=deep.origin,
                        from_candidate=deep.from_candidate,
                        rests_on=deep.rests_on,
                        unreadable_inner=deep.unreadable_inner,
                    )
                }
            )
        }

    def _candidate(self, cycle: CyclePath, c: HierarchyCandidate) -> HierarchyCandidate:
        arm = c.facts.reading.arm
        key = (cycle, arm.round)
        reading = self.readings.get((*key, arm.key))
        lensed = self.criteria.get(cycle) is not None
        return c.model_copy(
            update={
                "facts": c.facts.model_copy(
                    update={
                        # On the crowned candidate: the winner is who the lens would have replaced.
                        "divergence": self.diverged.get(key) if c.facts.reading.election.selected else None,
                        "divergent": key in self.dimmed,
                        "lens_value": reading.composite if reading and lensed else None,
                    }
                )
            }
        )


def subset_rate(arm: ArmName, reading: MaskReading | None, n: int) -> LineRate | None:
    """An arm's rate on a pinned *n*-sample subset: one read over part of it sat a different exam, so has none."""
    if reading is None or reading.n_scored != n or reading.fitness is None:
        return None
    return LineRate(arm=arm, rate=reading.fitness, unit=FITNESS, n=n)


def read_samples(lens: Lens | None, samples: frozenset[int] | None) -> frozenset[int] | None:
    """The sample mask a lens reads under: an abort lens reads the firing log, so the full set."""
    return None if lens is not None and lens.kind == "abort" else samples


def lensed(
    stores: Stores, root: HierarchyCampaign, lens: Lens | None, samples: frozenset[int] | None
) -> HierarchyCampaign:
    """The subtree as the request's lens and sample mask read it."""
    samples = read_samples(lens, samples)
    aborts = make_abort_verdict(_abort_suppress(lens.body)) if lens is not None and lens.kind == "abort" else None
    # An evaluator lens over every sample is asked what the launch laying it is asked.
    replays = aborts is None and samples is None

    def verdict_on(record: MaskRecord) -> Verdict:
        return aborts or (replay_verdict(record, []) if replays else reranked)

    records = _mask_records(stores, root, samples, lens, with_replay=replays)
    out = map_entries(root, _Overlay(records, verdict_on, sampled=samples is not None))
    assert isinstance(out, HierarchyCampaign)
    return out
