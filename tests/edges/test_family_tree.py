"""A family tree's reads (`application/hierarchy_subtree.py`), and an origin the gate halted,
resumed past it."""

import asyncio
from typing import NamedTuple

import pytest
from offline_world import FakeBackend
from world import Shared, World, shared_run

from promptpotter.application.cycle_addressing import cycle_target
from promptpotter.application.hierarchy_subtree import hierarchy_subtree
from promptpotter.application.mask.divergence import VerdictOutcome, find_divergences
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.mask.record import MaskRound
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.hierarchy import HierarchyCycle, HierarchyEntry, entries_under
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phases import StopReason
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import OpenAt
from promptpotter.infrastructure.store.read_model import Moment
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.presentation.cli import main as cli_main
from promptpotter.presentation.cli.commands import measure


def _cycle_of(hop: CycleHop) -> str:
    return Subject.of((hop,)).address


class _Family(NamedTuple):
    stores: Stores
    hops: dict[str, CycleHop]
    tree: HierarchyEntry


# A trunk; a rewind fork of it cut at 2 (kid) and one of the kid cut at 3 (grand); a steer off a
# round-1 arm the trunk never crowned. Every fact on it only reads.
@pytest.fixture(scope="module")
def family_tree(tmp_path_factory: pytest.TempPathFactory, displaced: Shared) -> _Family:
    """`displaced`'s parent as the trunk and its fork as the kid, a rewind fork of the kid and a
    steer off an uncrowned arm, its origin only, run once for the module (~1.1 s on `displaced`'s):
    facts read it."""

    async def act(world: World) -> dict[str, CycleHop]:
        trunk, kid = displaced.made.parent, displaced.made.fork
        one = Budget(rounds=1)
        grand = (await world.fork(kid, 3, keep_rounds=True, budget=one)).hop
        stood = world.stores.campaigns.standing_rounds(trunk, moment=None)
        uncrowned = next(k for k in stood.rounds[1].arms if k != stood.crowns[1])
        steered = (await world.fork(trunk, 1, candidate_id=uncrowned, budget=Budget(rounds=0))).hop
        return {"trunk": trunk, "kid": kid, "grand": grand, "steered": steered}

    shared = shared_run(tmp_path_factory, act, on=displaced)
    with shared.reading() as stores, scoped(memory=OpenAt()):
        hops = shared.made
        tree = hierarchy_subtree(stores, Subject(hops["trunk"].campaign_id).address, None, None, moment=None)
        return _Family(stores, hops, tree)


def _owned(stores: Stores, hop: CycleHop, moment: Moment | None = None) -> dict[int, tuple[CycleHop, ArmKey | None]]:
    """By round, the cycle owning it and what that cycle crowned there, as *hop* stood at *moment*:
    off each cycle's own ledger and mint record, never the subtree."""
    stood = stores.campaigns.standing_rounds(hop, moment=moment)
    index = stores.campaigns.load(hop, moment=None)
    assert index is not None
    cut = index.cut_round or 0
    own = {k: (hop, stood.crowns.get(k)) for k in stood.rounds if k >= cut}
    if not cut or index.parent_cycle_id is None or index.forked_at_offset is None:
        return own
    parent = hop.model_copy(update={"cycle_id": index.parent_cycle_id})
    at_cut = Moment(stores.campaigns.ledger(parent), index.forked_at_offset - 1)
    return {k: v for k, v in _owned(stores, parent, at_cut).items() if k < cut} | own


class _Fork(NamedTuple):
    hop: CycleHop
    parent: str
    cut: int | None


def _forks(family: _Family) -> dict[str, _Fork]:
    """Each fork of the trunk's family by cycle, off its mint record: its parent and its cut (None
    for a steer, which lifts no round)."""
    out = {}
    for name, hop in family.hops.items():
        index = family.stores.campaigns.load(hop, moment=None)
        assert index is not None
        if name != "l4" and index.parent_cycle_id is not None:
            out[hop.cycle_id] = _Fork(hop, index.parent_cycle_id, index.cut_round)
    return out


# A lifted round keeps the crown its parent elected, and a parting dims every fork whose parent stood
# past it at its start (a rewind's below its cut, a steer's through its arm's round), the fork's forks with it.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_campaign_named_alone_answers_its_live_leaf_and_a_named_cycle_its_own(family_tree: _Family) -> None:
    # `dashboard`, `set-limits` and `resume` take `--campaign X` through this one door: a forked
    # campaign named alone is the cycle its line stands on, never a refusal to pick one.
    stores, hops = family_tree.stores, family_tree.hops
    named = {
        name: cycle_target(stores, hops["trunk"].campaign_id, cycle)
        for name, cycle in (("alone", ""), ("trunk", hops["trunk"].cycle_id))
    }
    assert named == {"alone": hops["grand"], "trunk": hops["trunk"]}, (
        "a campaign named alone missed its live leaf, or a named retired cycle was not its own"
    )


class _ReplayedError(Exception):
    pass


def test_ab_names_a_campaign_by_its_live_leaf(family_tree: _Family, monkeypatch: pytest.MonkeyPatch) -> None:
    # `ab --campaign X` replays the cycle the line stands on, as every verb addressing one does.
    trunk, opened = family_tree.hops["trunk"], []

    def replayed(_stores: object, cycle: object) -> None:
        opened.append(cycle)
        raise _ReplayedError

    monkeypatch.setattr(measure, "open_diagnostic", replayed)
    args = cli_main._PARSER.parse_args(["ab", "--campaign", trunk.campaign_id])
    args.stores = family_tree.stores
    with pytest.raises(_ReplayedError):
        asyncio.run(measure.cmd_ab(args))
    grand = family_tree.stores.campaigns.campaign_cycle(family_tree.hops["grand"])
    assert opened == [grand], "ab replayed the campaign's root, not the cycle its line stands on"


def test_the_mask_reads_the_lines_the_subtree_reads(family_tree: _Family) -> None:
    stores, trunk, grand = family_tree.stores, family_tree.hops["trunk"], family_tree.hops["grand"]
    mask = load_mask_record(stores, trunk.campaign_id, lens=None)
    crowned = {
        c.cycle_id: {r.round: next((m.key for m in r.candidates if m.is_selected), None) for r in c.rounds}
        for c in mask.cycles
    }
    assert crowned[grand.cycle_id] == {k: c for k, (_, c) in _owned(stores, grand).items()}, (
        "the mask crowns a lifted round other than where its parent elected it"
    )
    forks, cycles = _forks(family_tree), {e.address: e for e in entries_under(family_tree.tree)}

    def started(fork: _Fork) -> int:
        """The trunk round the line of *fork* stood below at its start, off the subtree's hang of each fork."""
        if fork.parent != trunk.cycle_id:
            return started(forks[fork.parent])
        hung = cycles[_cycle_of(fork.hop)]
        assert isinstance(hung, HierarchyCycle) and hung.facts.deep is not None
        assert hung.facts.deep.from_candidate is not None
        steered_at = Subject.parse_address(hung.facts.deep.from_candidate).round
        assert steered_at is not None
        return steered_at + 1 if fork.cut is None else fork.cut

    for parting in (0, 1, 2):

        def parts(rnd: MaskRound, at: int = parting) -> VerdictOutcome:
            return VerdictOutcome(diverged=(rnd.cycle_id, rnd.round) == (trunk.cycle_id, at))

        parted = find_divergences(mask, parts)
        dimmed = {(trunk.cycle_id, k) for k in _owned(stores, trunk) if k > parting} | {
            (cid, k) for cid, f in forks.items() if started(f) > parting for k in _owned(stores, f.hop)
        }
        assert sorted(parted.divergent) == sorted(dimmed), (
            f"a parting at {parting} dims a fork whose parent stood at or below it, or spares one past it"
        )


async def test_a_strict_gate_halts_an_origin_whose_misses_are_out_of_form(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(FakeBackend.SKILL, None, 5)
    ran = await world.campaign(origin_gate="strict", rounds=0, rows=24, formless=True)
    end = ran.result.end
    assert end.reason is StopReason.ORIGIN_GATE and "out of form" in (end.detail or ""), end


async def test_a_strict_gate_halts_an_origin_with_none_right(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(FakeBackend.SKILL, None, 0)
    # Rows enough that the origin's cells hold six of one label, the fewest the test separates on.
    ran = await world.campaign(origin_gate="strict", rounds=0, rows=60)
    assert ran.result.end.reason is StopReason.ORIGIN_GATE, f"it ended {ran.result.end}"


async def test_an_origin_with_none_wrong_warns_at_round_0_and_never_halts(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(FakeBackend.SKILL, None, 10)
    ran = await world.campaign(origin_gate="strict", rounds=0, rows=24)
    assert ran.result.end.reason is StopReason.ROUNDS_BUDGET, f"it ended {ran.result.end}"
    index = world.stores.campaigns.load(ran.hop, moment=None)
    assert index is not None
    said = index.rounds[0].health.origin
    assert said is not None and said.tone == "warn", "an origin with no headroom said nothing"
