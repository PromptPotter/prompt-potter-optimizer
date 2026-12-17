"""A supersede (`application/hierarchy_subtree.py`, `domain/hierarchy.py`): a fork's line displacing
its parent's, and what its tree serves."""

import asyncio
from typing import Any

import pytest
from factories import fact_root, filed, filed_under
from world import Shared, World, shared_run

from edges.archive_world import _listed
from edges.factories import archive_row, run_holding
from promptpotter.application import hierarchy_listing
from promptpotter.application import hierarchy_subtree as tree_reads
from promptpotter.application.bench.fork import cut_operator_fork, fork_edge
from promptpotter.application.bench.line import line_spans
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_reads import feed_versions, open_family_ray
from promptpotter.application.hierarchy_subtree import _Build, hierarchy_subtree
from promptpotter.application.jobs.launcher.opening import deletable_stubs, supersede_parent
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import HierarchyParams, HierarchySubtreeParams
from promptpotter.application.scoring.closed_rounds import closed_rounds
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain.command_kinds import MINT_FRESH, Door
from promptpotter.domain.command_payloads import ForkCyclePayload, StartRunPayload
from promptpotter.domain.cycle_index import supersede_walk
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import CYCLE_FACTS
from promptpotter.domain.hierarchy import (
    HierarchyCampaign,
    HierarchyCandidate,
    HierarchyCycle,
    HierarchyRound,
    entries_under,
)
from promptpotter.domain.paired_reading import RoundArm
from promptpotter.domain.phases import PauseCause, StopReason
from promptpotter.domain.records.lineage import CutRead
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.domain.records.rounds import ArmRecord
from promptpotter.domain.records.run_phase import Running, RunPhaseRecord
from promptpotter.domain.refusal import RefusalError
from promptpotter.infrastructure.store import read_model
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, resolve_dataset
from promptpotter.shared.errors import ConflictError


@pytest.fixture(scope="module")
def paused_cut(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """A campaign paused after its origin with a fork cut off it and not yet taken, run once for
    the module (~0.4 s): each fact adopts its own copy."""

    async def act(world: World) -> tuple[CycleHop, CycleHop]:
        # Paused before its first round, so the fewest rows its cut needs.
        paused = (await world.campaign(rounds=2, rows=24, step_rounds=0)).hop
        asked = ForkCyclePayload(campaign_id=paused.campaign_id, cycle_id=paused.cycle_id, round=1, keep_rounds=True)
        return paused, cut_operator_fork(world.stores, asked, CutRead(candidate=None, rows={}, rounds=None))

    return shared_run(tmp_path_factory, act)


@pytest.mark.usefixtures("optimizing_memory")
def test_a_forks_own_ledger_displaces_its_parents_prefix_once(world: World, displaced: Shared) -> None:
    ran = world.adopt(displaced)
    store, (parent, fork, before) = ran.stores.campaigns, displaced.made
    on_parent = store.standing_rounds(parent, moment=None)
    on_fork = store.standing_rounds(fork, moment=None)
    own = {(r.round, r.arm) for r in ran.records(fork) if isinstance(r, ArmRecord)}
    assert sorted(on_parent.arms) == before, "the fork's rounds displaced its parent's own"
    assert {a for a in on_fork.arms if a[0] < 2} == {a for a in before if a[0] < 2}, (
        "the fork does not continue its parent's rounds below its cut"
    )
    assert {a for a in on_fork.arms if a[0] >= 2} == own and own, (
        "a parent round stood beside the fork's own, or the fork's own stood twice"
    )
    assert {r: k for r, k in on_fork.crowns.items() if r < 2} == {r: k for r, k in on_parent.crowns.items() if r < 2}, (
        "the fork re-crowned its parent's prefix"
    )


# A fork's line is its parent's below the cut: its bars lead with those candidates, and its Spend
# figure bills the chain its dashboard folds (its own appends alone read $0 as a rebase starts).
@pytest.mark.usefixtures("optimizing_memory")
def test_a_forks_served_line_leads_with_its_parents_rounds_and_bills_their_chain(displaced: Shared) -> None:
    parent, fork, _ = displaced.made
    with displaced.reading() as stores:
        tree = hierarchy_subtree(stores, Subject(fork.campaign_id).address, None, None, moment=None)
        dash = served_dashboard(stores, fork)
    cycles = {e.address: e for e in entries_under(tree) if isinstance(e, HierarchyCycle)}
    below = [
        c.address
        for rnd in cycles[Subject.of((parent,)).address].children
        if isinstance(rnd, HierarchyRound) and rnd.facts.round < 2
        for c in rnd.children
    ]
    fork_entry = cycles[Subject.of((fork,)).address]
    own = {c.address for rnd in fork_entry.children if isinstance(rnd, HierarchyRound) for c in rnd.children}
    assert isinstance(dash, ServedDashboard), "guard"
    line = [a.address for a in dash.line]
    assert below and sorted(line[: len(below)]) == sorted(below), (
        "the fork's line does not lead with its parent's candidates below the cut"
    )
    assert own and set(line[len(below) :]) == own, (
        "the fork's line past its cut is not the candidates its own cycle ran"
    )
    on_fork = fork_entry.facts
    # Tokens, exactly: the offline world bills no USD.
    assert dash.spend_by_round.rounds[:2] == [0, 1] and dash.spend_metered.billed_tokens > 0, (
        "guard: the prefix billed nothing, so no bill below tells the chain apart"
    )
    assert on_fork.spend.billed_tokens == dash.spend_metered.billed_tokens, (
        "the fork's Spend figure is not the bill its dashboard folds beside it"
    )


# A superseded cycle's line is what its tree still stands on: the tail its fork retired is the
# tree's to draw, and its CANDIDATES figure counts that same line.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_superseded_cycles_line_serves_only_the_arms_its_tree_stands_on(
    displaced: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    parent = displaced.made.parent
    built = 0
    real = _Build.campaign

    def counted(*args: Any, **kwargs: Any) -> HierarchyCampaign:
        nonlocal built
        built += 1
        return real(*args, **kwargs)

    with displaced.reading() as stores:
        tree = hierarchy_subtree(stores, Subject(parent.campaign_id).address, None, None, moment=None)
        monkeypatch.setattr(_Build, "campaign", counted)
        dash = served_dashboard(stores, parent)
    assert built == 0, "a dashboard read builds its campaign's tree"
    retired = {
        e.address for e in entries_under(tree) if isinstance(e, HierarchyCandidate) and e.tag("superseded") is not None
    }
    assert isinstance(dash, ServedDashboard) and retired, "guard: the fork retired no parent arm"
    line = {a.address for a in dash.line}
    assert line and not line & retired, "the line serves an arm its tree retired"
    scored = sum(1 for a in dash.line if a.reading.role.is_proposal and a.reading.own is not None)
    assert dash.line_count.value == str(scored), "CANDIDATES counts arms the line does not serve"


# One name per cycle: a root is its dataset, and the sidebar's group reads that same label.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_campaigns_root_label_is_the_label_its_root_cycle_serves(displaced: Shared) -> None:
    parent = displaced.made.parent
    with displaced.reading() as stores:
        tree = hierarchy_subtree(stores, Subject(parent.campaign_id).address, None, None, moment=None)
    assert isinstance(tree, HierarchyCampaign)
    cycles = {e.address: e for e in entries_under(tree) if isinstance(e, HierarchyCycle)}
    root = cycles[tree.facts.root]
    assert len(cycles) > 1, "guard: the campaign holds no fork to name apart"
    dataset = root.tag("dataset")
    assert dataset is not None and root.label == dataset.value, "a root is not named its dataset"
    assert tree.facts.root_label == root.label, "the sidebar names the root apart from its tree"
    assert all(c.label != root.label for a, c in cycles.items() if a != root.address), "a fork wears its root's name"


# A fork replays its prefix: its REPLAYED figure counts the line's arms holding a replayed cell.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_forks_replayed_figure_counts_the_line_arms_carrying_a_replayed_cell(displaced: Shared) -> None:
    with displaced.reading() as stores:
        dash = served_dashboard(stores, displaced.made.fork)
    assert isinstance(dash, ServedDashboard)
    replayed = sum(1 for a in dash.line if a.reading.samples.cached)
    assert replayed, "guard: the fork replayed no cell its line carries"
    assert dash.line_replayed.value == f"{replayed} of {len(dash.line)}", (
        "REPLAYED counts arms other than the line's replayed ones"
    )


# Pure over the standing line: a cut hangs from the newest crown below it, round 0 its origin's.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_line_stands_on_its_origin_until_an_election_crowns_another(world: World, displaced: Shared) -> None:
    ran = world.adopt(displaced)
    standing = ran.stores.campaigns.standing_rounds(displaced.made.parent, moment=None)
    crowns = standing.crowns
    assert len(crowns) > 1, "guard: the line crowned past its origin"
    for cut_round in range(max(standing.rounds) + 2):
        below = max(r for r in crowns if r < max(cut_round, 1))
        assert fork_edge(standing, cut_round, None) == RoundArm(round=below, arm=crowns[below]), (
            f"a cut at {cut_round} stands on another candidate than the newest crown below it"
        )


def test_a_fork_of_a_line_that_never_walked_its_origin_is_refused_cutting_nothing(world: World) -> None:
    hop = asyncio.run(world.minted())
    cycles = world.stores.campaigns.cycle_dir(hop).parent
    with pytest.raises(ConflictError, match="measured no origin") as refused:
        asyncio.run(world.fork(hop, 0))
    assert refused.value.next_acts == (MINT_FRESH,), "the refusal names no fresh mint"
    assert [p.name for p in cycles.iterdir()] == [hop.cycle_id], "a refused fork cut a cycle"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_steps_silence_is_the_familys_wherever_a_window_cuts_the_ray(world: World, displaced: Shared) -> None:
    ran = world.adopt(displaced)

    def gaps(limit: int) -> dict[str, float]:
        ray = open_family_ray(ran.stores, (displaced.made.fork,), limit=limit, before=None)
        return {step.address: step.facts.gap_before_s for step in ray.window().steps}

    whole = gaps(10_000)
    assert len(whole) > 2, "guard"
    for limit in (1, 2, len(whole) - 1):
        windowed = gaps(limit)
        assert len(windowed) == limit and {s: whole[s] for s in windowed} == windowed, (
            f"a {limit}-step window re-measured the silence before its first step"
        )


# A holder declares its own stop.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_supersede_ends_its_parent_only_where_no_producer_holds_it(world: World, paused_cut: Shared) -> None:
    stores, (parent, fork) = world.adopt(paused_cut).stores, paused_cut.made

    def ended() -> StopReason | None:
        return stores.campaigns.read(parent, CYCLE_FACTS, moment=None).stop_reason

    assert ended() is None, "guard: the cut's parent stands paused"
    # Held as a launched run holds it, by its started job's claim.
    producer = run_holding(stores, parent)
    supersede_parent(stores, fork)
    assert ended() is None, "a supersede ended its parent under the producer running it"
    JobRegistry.attach(stores.jobs_dir).release(producer)
    supersede_parent(stores, fork)
    assert ended() is StopReason.REBASED, "a superseded parent no producer holds runs on"


# The hierarchy reads the line the supersede moved, and the bench chip its line's archive rows.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_superseded_campaigns_line_bench_and_stand_are_its_forks(world: World, displaced: Shared) -> None:
    stores, fork = world.adopt(displaced).stores, displaced.made.fork
    listed = _listed(stores, fork.campaign_id)
    assert listed.facts.live_cycle == Subject.of((fork,)).address, (
        "the campaign's line stayed on the cycle a supersede retired"
    )
    [line_cycle] = [c for c in listed.children if c.address == listed.facts.live_cycle]
    assert line_cycle.facts.standing is not None, "guard"
    assert all(c.facts.bench is None for c in listed.children if c is not line_cycle), (
        "the bench graded a cycle that does not hold the line"
    )
    assert [r for r in listed.figures if r.key == "bench"] == [r for r in line_cycle.figures if r.key == "bench"], (
        "the campaign's bench is not its line's"
    )
    picked = line_cycle.facts.standing.selection
    assert picked is not None, "guard"
    # The fork's pick may be a round of the prefix it reads: it stands on the cycle owning that round.
    subtree = hierarchy_subtree(stores, listed.address, None, None, moment=None)
    line_stood = [
        e
        for cycle in entries_under(subtree)
        if isinstance(cycle, HierarchyCycle)
        for rnd in cycle.children
        if isinstance(rnd, HierarchyRound)
        for e in rnd.children
        if e.facts.stands
    ]
    assert [(e.facts.reading.arm.round, e.facts.reading.arm.key) for e in line_stood] == [(picked.round, picked.key)], (
        "the subtree stands a candidate other than the one the line's index selected"
    )
    assert line_cycle.facts.standing.changes == line_stood[0].facts.reading.changes_description, (
        "the cycle's standing names another pick's change than the candidate it stands"
    )


# The bench chip grades archive rows, so a regrade at rest must answer the next ask with a body.
@pytest.mark.usefixtures("optimizing_memory")
def test_an_archive_write_moves_the_subtrees_validator_and_the_feeds_store_version(
    world: World, displaced: Shared
) -> None:
    stores = world.adopt(displaced).stores
    address = _listed(stores, displaced.made.fork.campaign_id).address
    validator = HierarchySubtreeParams(address=address).validated(Caller(stores)).version
    feed_jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    fed = feed_versions(stores, feed_jobs)["store:"]
    filed(stores.archive, [archive_row("q_regraded", predicted="p")], filed_under(dataset_hash="regradeds"))
    assert HierarchySubtreeParams(address=address).validated(Caller(stores)).version != validator, (
        "an archive write left the subtree's validator standing: its BENCH chip goes stale behind a 304"
    )
    moved = feed_versions(stores, feed_jobs)["store:"]
    assert moved.process == fed.process and moved.n > fed.n, (
        "the feed's store version did not move forward on an archive write"
    )
    assert feed_versions(stores, feed_jobs)["store:"] == moved, "an unmoved store moved its version"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_subtrees_validator_stands_while_another_campaign_of_its_store_appends(
    world: World, displaced: Shared
) -> None:
    # A tree re-asked on every append of its store rebuilds behind each other run's beat.
    adopted, (_, mounted, _) = world.adopt(displaced), displaced.made
    stores, elsewhere = adopted.stores, asyncio.run(adopted.minted())
    address = _listed(stores, mounted.campaign_id).address
    validator = HierarchySubtreeParams(address=address).validated(Caller(stores)).version
    stores.campaigns.append(elsewhere, PricedKeyRecord(priced_key="elsewhere"))
    assert HierarchySubtreeParams(address=address).validated(Caller(stores)).version == validator, (
        "another campaign's append moved the mounted subtree's validator"
    )
    stores.campaigns.append(mounted, PricedKeyRecord(priced_key="here"))
    assert HierarchySubtreeParams(address=address).validated(Caller(stores)).version != validator, (
        "its own append left it standing"
    )


def test_a_hand_edit_to_an_authored_definition_moves_the_hierarchy_and_the_feed(
    world: World, displaced: Shared
) -> None:
    # An authored tier has no writer: no stamp moves, so its version is the definition's own stat.
    stores = world.adopt(displaced).stores
    campaign = stores.campaigns.load_campaign(displaced.made.fork.campaign_id)
    assert campaign is not None
    definition = resolve_dataset(stores, campaign.dataset_name).directory / DEFINITION_FILE
    feed_jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    etag, fed = (HierarchyParams().validated(Caller(stores)).version, feed_versions(stores, feed_jobs)["store:"])
    with definition.open("a", encoding="utf-8") as hand:
        hand.write("\n# an operator's hand edit\n")
    assert HierarchyParams().validated(Caller(stores)).version != etag, (
        "a hand edit to the definition left the hierarchy's ETag standing: a 304 serves its old card"
    )
    assert feed_versions(stores, feed_jobs)["store:"].n > fed.n, (
        "a hand edit to the definition left the account feed's store version standing"
    )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_running_parents_pause_landing_after_its_supersede_keeps_it_superseded(
    world: World, paused_cut: Shared
) -> None:
    # The fork files its parent's pause for the loop, then supersedes it: the pause lands last.
    stores, (parent, fork) = world.adopt(paused_cut).stores, paused_cut.made
    supersede_parent(stores, fork)
    stores.campaigns.append(parent, RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.INTERRUPT))
    index = stores.campaigns.load(parent, moment=None)
    assert index is not None and index.superseded_by == fork.cycle_id, (
        "the parent's own pause erased its supersede: the line still reads as the parent's"
    )


# A process that dies between a fork's mint and its take leaves the fork minted, its parent not
# superseded: the tree names it, the sweep keeps it, and the take ends the state.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_fork_minted_and_never_taken_is_named_by_its_tree_and_never_swept(world: World, paused_cut: Shared) -> None:
    stores, (parent, fork) = world.adopt(paused_cut).stores, paused_cut.made

    def untaken() -> tuple[bool, bool]:
        subtree = hierarchy_subtree(stores, _listed(stores, parent.campaign_id).address, None, None, moment=None)
        address = Subject.of((fork,)).address
        [entry] = [e for e in entries_under(subtree) if isinstance(e, HierarchyCycle) and e.address == address]
        return entry.tag("untaken") is not None, fork in deletable_stubs(stores, parent)

    assert untaken() == (True, False), "a fork its parent never named superseded read as a sweepable stub"
    supersede_parent(stores, fork)
    assert untaken() == (False, True), "a taken fork still read untaken"


# A start on the cycle a supersede retired would run its line twice, paid: no read offers one,
# and the launch door refuses it, naming the fork the line runs on.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_superseded_cycle_offers_no_start_and_its_launch_door_refuses_one(world: World, displaced: Shared) -> None:
    stores, parent, fork = world.adopt(displaced).stores, displaced.made.parent, displaced.made.fork
    listed = _listed(stores, fork.campaign_id)
    [retired] = [c for c in listed.children if c.address == Subject.of((parent,)).address]
    admission = retired.state.admission
    assert admission.offers is None and admission.refusal is not None, (
        "the retired cycle's run control offers a start beside the fork its line runs on"
    )
    assert fork.cycle_id in admission.refusal.message, "the refusal names no fork"
    start = StartRunPayload(campaign_id=parent.campaign_id, cycle_id=parent.cycle_id)

    async def launch() -> object:
        call = CommandCall(start, door=Door.TERMINAL, here=True)
        return (await CommandDispatcher(stores).dispatch(call)).result

    with pytest.raises(RefusalError, match=fork.cycle_id):
        asyncio.run(launch())


# A pin on a cycle a fork retired is restored through the line its row serves: one walk reads the
# relation for the store, the listing and the tree, so no two of them name a different live cycle.
@pytest.mark.usefixtures("optimizing_memory")
def test_one_walk_reads_a_supersede_line_for_the_store_the_listing_and_the_tree(
    world: World, displaced: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    stores, parent, fork = world.adopt(displaced).stores, displaced.made.parent, displaced.made.fork
    walked: list[str] = []

    def spy(cycle_id: str, index_of: Any) -> Any:
        walked.append(cycle_id)
        return supersede_walk(cycle_id, index_of)

    for reader in (read_model, hierarchy_listing, tree_reads):
        monkeypatch.setattr(reader, "supersede_walk", spy)
    live = Subject.of((fork,)).address
    assert stores.campaigns.live_cycle(parent) == fork and walked, "the store walked the line beside the one def"
    del walked[:]
    listed = _listed(stores, fork.campaign_id)
    assert walked, "the listing walked the line beside the one def"
    assert {c.address: c.facts.line_live for c in listed.children} == {
        Subject.of((parent,)).address: live,
        live: live,
    }, "a retired cycle's row does not name the cycle its line runs on"
    del walked[:]
    hierarchy_subtree(stores, listed.address, None, None, moment=None)
    assert parent.cycle_id in walked, "the tree read a cycle's supersede forks beside the one def"


# The held-out area's width is the line's spend: each cycle the line ran through is read once,
# oldest first, cut where its fork cut; a parent whose line a launch took back is no part of it.
@pytest.mark.usefixtures("optimizing_memory")
def test_the_line_ending_at_a_cycle_reads_each_superseded_cycle_once_and_stops_where_a_launch_took_it_back(
    world: World,
) -> None:
    ran = asyncio.run(world.campaign(rounds=2, rows=24, step_rounds=0))
    stores, scorer, root = world.stores, ran.session.scoring.scorer, ran.hop

    def superseding(parent: CycleHop) -> CycleHop:
        asked = ForkCyclePayload(campaign_id=parent.campaign_id, cycle_id=parent.cycle_id, round=1, keep_rounds=True)
        fork = cut_operator_fork(stores, asked, CutRead(candidate=None, rows={}, rounds=None))
        supersede_parent(stores, fork)
        return fork

    first = superseding(root)
    second = superseding(first)
    assert stores.campaigns.run_state(root).runs_on == first.cycle_id, "a superseded cycle runs on no fork"
    spans = line_spans(stores, scorer, second)
    assert [s.cut_round for s in spans] == [None, 1, 1], "the line is not its three cycles, oldest first, each cut"
    each = [closed_rounds(stores, hop, scorer, moment=None) for hop in (root, first, second)]
    assert [s.rounds for s in spans] == each, "a span reads another cycle's rounds"
    stores.campaigns.append(first, RunPhaseRecord(state=Running()))
    assert stores.campaigns.run_state(first).runs_on is None, "guard: a launch took the line back"
    assert [s.cut_round for s in line_spans(stores, scorer, second)] == [1], (
        "the line runs through a parent whose launch took it back"
    )
