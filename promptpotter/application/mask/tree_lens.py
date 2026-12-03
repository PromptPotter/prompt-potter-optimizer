from __future__ import annotations

from collections import Counter
from typing import cast

from promptpotter.application.mask.divergence import (
    Verdict,
    find_divergences,
    make_abort_verdict,
    make_scoring_verdict,
)
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.mask.record import MaskReading, MaskRecord
from promptpotter.application.optimizer_contract import NODE_MEMBERS, Eliminator
from promptpotter.domain.arm_reading import DISPLAY_METRIC_INFO
from promptpotter.domain.cycle_paths import CycleHop, CyclePath, Lens, Subject
from promptpotter.domain.hierarchy import (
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
)
from promptpotter.domain.origin_panel import LineRate
from promptpotter.domain.paired_reading import ArmName
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.infrastructure.store.stores import Stores, resolve_cycle_path
from promptpotter.shared.errors import BadRequestError

FITNESS = DISPLAY_METRIC_INFO["fitness"].unit


def _abort_suppress(variant: str) -> frozenset[str]:
    """Read per call: the member table completes at a declared step, never at import."""
    variants = {
        name: gates
        for member in NODE_MEMBERS.table.values()
        if member.kind is NodeKind.ELIMINATOR
        for name, gates in cast("Eliminator", member).abort_lenses.items()
    }
    if variant not in variants:
        raise BadRequestError(
            f"Unknown abort lens: {variant!r} (expected one of {sorted(variants)})"
        )
    return variants[variant]


def _mask_records(
    stores: Stores, root: HierarchyCampaign, samples: frozenset[int] | None, lens: Lens | None
) -> dict[CyclePath, MaskRecord]:
    """One per campaign, keyed by a cycle's PATH: one inner campaign id sits in several sibling sandboxes."""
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
        out[path] = load_mask_record(leaf_store, leaf.campaign_id, samples, lens=lens)
    return out


def _composite(c: HierarchyCandidate) -> float | None:
    own = c.facts.reading.own
    return None if own is None or own.composite is None else own.composite.value


def _ranks(values: dict[str, float]) -> dict[str, int]:
    return {
        address: i + 1
        for i, (address, _) in enumerate(sorted(values.items(), key=lambda kv: (-kv[1], kv[0])))
    }


def _rank_moves(
    kids: list[HierarchyCandidate],
) -> tuple[dict[str, RankMove | None], LensShift | None]:
    by_composite = _ranks({k.address: v for k in kids if (v := _composite(k)) is not None})
    by_lens = _ranks({k.address: v for k in kids if (v := k.facts.lens_value) is not None})
    moves = {k.address: _move(by_composite.get(k.address), by_lens.get(k.address)) for k in kids}
    if not by_lens:
        return moves, None
    live = {k.address: k.label for k in kids if k.tag("superseded") is None}
    top_composite, top_lens = (
        min(r, key=r.__getitem__, default=None) for r in (by_composite, by_lens)
    )
    changed = None not in (top_composite, top_lens) and top_composite != top_lens
    tally = Counter(moves[a] for a in live)
    return moves, LensShift(
        top_changed=changed,
        top=lens_top(live.get(top_composite or ""), live.get(top_lens or ""), changed=changed),
        moved_up=tally["up"],
        moved_down=tally["down"],
        unchanged=tally["unchanged"],
    )


_MOVE: dict[int, RankMove] = {-1: "up", 0: "unchanged", 1: "down"}


def _move(before: int | None, after: int | None) -> RankMove | None:
    return None if before is None or after is None else _MOVE[(after > before) - (after < before)]


class _Overlay:
    def __init__(
        self,
        records: dict[CyclePath, MaskRecord],
        verdict: Verdict,
    ):
        self.diverged: dict[tuple[CyclePath, int], LineageDivergence] = {}
        self.readings: dict[tuple[CyclePath, int, str], MaskReading | None] = {}
        # Presence is what serves a `lens_value`: an `abort:` lens and a bare sample mask name none.
        self.criteria = {path: record.criterion for path, record in records.items()}
        dimmed: set[tuple[CyclePath, int]] = set()
        for path, record in records.items():
            sandbox, campaign_id = path[:-1], path[-1].campaign_id
            result = find_divergences(record, verdict)
            for d in result.divergences:
                cycle = (*sandbox, CycleHop(campaign_id=campaign_id, cycle_id=d.cycle_id))
                alt = d.alternative_candidate_id
                at = Subject.of(cycle)._replace(round=d.round, candidate_id=alt or "")
                self.diverged[(cycle, d.round)] = LineageDivergence(alternative=alt and at.address)
            dimmed.update(
                ((*sandbox, CycleHop(campaign_id=campaign_id, cycle_id=cid)), rnd)
                for cid, rnd in result.divergent
            )
            for cyc in record.cycles:
                cycle = (*sandbox, CycleHop(campaign_id=campaign_id, cycle_id=cyc.cycle_id))
                self.criteria.setdefault(cycle, record.criterion)
                for rnd_rec in cyc.rounds:
                    for cand in rnd_rec.candidates:
                        self.readings[(cycle, rnd_rec.round, cand.key)] = cand.reading
        self.dimmed: frozenset[tuple[CyclePath, int]] = frozenset(dimmed)

    def apply(self, entry: HierarchyEntry) -> HierarchyEntry:
        if not isinstance(entry, HierarchyCycle):
            return entry.model_copy(update={"children": [self.apply(c) for c in entry.children]})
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
        moves, shift = _rank_moves(list(read.values()))
        parted = [r for p, r in (*self.diverged, *self.dimmed) if p == path]
        fork = (
            LensFork.at(min(parted), parts=True)
            if parted
            else LensFork.at(entry.facts.rounds_closed + 1, parts=False)
        )
        moved = {
            address: c.model_copy(
                update={"facts": c.facts.model_copy(update={"lens_rank_move": moves[address]})}
            )
            for address, c in read.items()
        }
        return entry.model_copy(
            update={
                "children": [
                    rnd.model_copy(update={"children": [moved[c.address] for c in rnd.children]})
                    if isinstance(rnd, HierarchyRound)
                    else self.apply(rnd)
                    for rnd in entry.children
                ],
                "facts": entry.facts.model_copy(
                    update={
                        "deep": CycleDeep(
                            lens_criterion=self.criteria.get(path),
                            lens_shift=shift,
                            lens_fork=fork,
                            origin=deep.origin,
                            from_candidate=deep.from_candidate,
                        )
                    }
                ),
            }
        )

    def _candidate(self, cycle: CyclePath, c: HierarchyCandidate) -> HierarchyCandidate:
        arm = c.facts.reading.arm
        key = (cycle, arm.round)
        reading = self.readings.get((*key, arm.key))
        lensed = self.criteria.get(cycle) is not None
        return c.model_copy(
            update={
                "children": [self.apply(k) for k in c.children],
                "facts": c.facts.model_copy(
                    update={
                        # On the crowned candidate: the winner is who the lens would have replaced.
                        "divergence": self.diverged.get(key)
                        if c.facts.reading.election.selected
                        else None,
                        "divergent": key in self.dimmed,
                        "lens_value": reading.composite_fitness if reading and lensed else None,
                    }
                ),
            }
        )


def subset_rate(arm: ArmName, reading: MaskReading | None, n: int) -> LineRate | None:
    """An arm's rate on a pinned subset of *n* samples: one over part of it sat a different
    exam, so short of the whole it has none."""
    if reading is None or reading.n_scored != n or reading.fitness is None:
        return None
    return LineRate(arm=arm, rate=reading.fitness, unit=FITNESS, n=n)


def read_samples(lens: Lens | None, samples: frozenset[int] | None) -> frozenset[int] | None:
    """The sample mask a lens reads under: an abort lens reads the firing log, so the full set."""
    return None if lens is not None and lens.kind == "abort" else samples


def lensed(
    stores: Stores,
    root: HierarchyCampaign,
    lens: Lens | None,
    samples: frozenset[int] | None,
) -> HierarchyCampaign:
    """The subtree as the request's lens and sample mask read it."""
    samples = read_samples(lens, samples)
    verdict = (
        make_abort_verdict(_abort_suppress(lens.body))
        if lens is not None and lens.kind == "abort"
        else make_scoring_verdict()
    )
    out = _Overlay(_mask_records(stores, root, samples, lens), verdict).apply(root)
    assert isinstance(out, HierarchyCampaign)
    return out
