"""Served reads (`served_dashboard.py`, `cycle_reads.py`, `evidence/`): what a dashboard, a stream
and a view serve off what the world ran."""

import asyncio
import dataclasses
import json
import math
from collections.abc import AsyncIterator
from datetime import date
from typing import Any

import pytest
from factories import fact_root, workspace
from pydantic import ValidationError
from world import Shared, World, shared_run

from edges.archive_world import _listed
from promptpotter.application import hierarchy_subtree as hierarchy_subtree_module
from promptpotter.application import served_dashboard as dashboard_module
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_reads import cycle_event_frames, feed_versions, stamped_frames
from promptpotter.application.datasets.ingest import ingest_draft
from promptpotter.application.evidence.comparison import ComparabilityReason, comparability, replicates
from promptpotter.application.evidence.grid import levels_by_subject
from promptpotter.application.evidence.read import select_evidence
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.application.hierarchy_listing import list_hierarchy
from promptpotter.application.hierarchy_subtree import hierarchy_subtree
from promptpotter.application.jobs.reaper import reclaim_orphan_inner_trees
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.library import LibraryAuthored, LibrarySnippet, library
from promptpotter.application.maintenance.storage_report import workspace_storage
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.origin_listing import list_origins
from promptpotter.application.pipeline_responses import resolve_pipeline_at
from promptpotter.application.read_params import (
    CycleDashboardParams,
    CycleEventsParams,
    DatasetCellsParams,
    EvidenceParams,
    ReadParams,
)
from promptpotter.application.served_dashboard import ServedDashboard, served_dashboard
from promptpotter.domain import arms as arms_module
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import EditDraftCampaignPayload
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import RECORD_ROUNDS
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.hierarchy import HierarchyCandidate, HierarchyCycle, entries_under
from promptpotter.domain.opt_search_point import SnippetVersion
from promptpotter.domain.prompt_block import Authored, PromptPart, Snippet
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.domain.records.run_phase import Running, RunPhaseRecord
from promptpotter.domain.spend import Budget
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.account_packs import bank_into_account_pack
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.layout import CycleLayout, inner_trees_dir
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.identity import default_identity


class _Level(StrictModel):
    value: float


async def _one_nan() -> AsyncIterator[StrictModel]:
    yield _Level(value=math.nan)


# A browser's `JSON.parse` refuses `NaN`, and the client drops a frame it cannot parse.
async def test_a_stream_frame_writes_a_nan_as_every_answer_does() -> None:
    raw = await anext(stamped_frames(_one_nan(), "c"))
    assert json.loads(raw, parse_constant=str) == {"value": None, "contract": "c"}, raw


# 1. A bar's overlap rides its line row, read on the sample set the dashboard read pins


@pytest.fixture(scope="module")
def panel_line(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """Potter's one round on 32 rows, run once for the module (~1.5 s): its facts read in place,
    and § 7's fork adopts its own copy (~25 ms)."""

    async def act(world: World) -> CycleHop:
        return (await world.campaign(rounds=1, rows=32)).hop

    return shared_run(tmp_path_factory, act)


def _line(stores: Stores, hop: CycleHop, samples: frozenset[int] | None, series: str | None = None) -> ServedDashboard:
    dash = served_dashboard(stores, hop, samples=samples, series=series)
    assert isinstance(dash, ServedDashboard), dash
    return dash


def _halves(dash: ServedDashboard) -> tuple[frozenset[int], frozenset[int]]:
    assert dash.overlap_line is not None, "guard: no arm read on the origin panel"
    panel = sorted(dash.overlap_line.positions)
    return frozenset(panel[: len(panel) // 2]), frozenset(panel[len(panel) // 2 :])


def test_a_dashboard_serves_an_arm_a_rate_only_on_a_set_it_answered_whole(panel_line: Shared) -> None:
    hop = panel_line.made
    with panel_line.reading() as stores:
        dash = _line(stores, hop, None)
        assert all(a.overlap == a.reading.on_origin_panel for a in dash.line), "unpinned"
        unmeasured = _line(stores, hop, frozenset({10_000})).line
        assert all(a.overlap is None for a in unmeasured), "an unmeasured set served a rate"


def test_a_pinned_poll_that_holds_its_series_folds_no_mask(panel_line: Shared, monkeypatch: pytest.MonkeyPatch) -> None:
    hop = panel_line.made
    folds: list[frozenset[int]] = []

    def counted(stores: Stores, campaign_id: str, samples: frozenset[int], **kw: Any) -> Any:
        folds.append(samples)
        return load_mask_record(stores, campaign_id, samples, **kw)

    monkeypatch.setattr(dashboard_module, "load_mask_record", counted)
    with panel_line.reading() as stores:
        pinned, other = _halves(_line(stores, hop, None))
        sent = _line(stores, hop, pinned)
        assert folds == [pinned], "the line sent read its subset once"
        assert any(a.overlap is not None and a.overlap.n == len(pinned) for a in sent.line)
        held = _line(stores, hop, pinned, sent.series_version)
        assert held.series_held and folds == [pinned], "a held series folded the mask"
        moved = _line(stores, hop, other, sent.series_version)
        assert moved.series_version != sent.series_version, "another set kept the version"
        assert not moved.series_held and folds == [pinned, other]


# 2. A launch's readout opens with what it runs on, at every door (x14-term)


def test_a_launched_cycles_readout_opens_with_what_it_runs_on(ran_24: Shared) -> None:
    hop = ran_24.made
    with ran_24.reading() as stores:
        readout = CycleLayout(stores.campaigns.cycle_dir(hop)).readout
        said = "\n".join(readout.read_text(encoding="utf-8").splitlines()[:5])
    assert "(24 queries)" in said and hop.campaign_id in said, (
        f"the readout opened without the launch's dataset and campaign: {said}"
    )


async def test_a_campaigns_rows_serve_each_axis_and_its_nodes_lock(world: World) -> None:
    hop = await world.minted()
    served = resolve_pipeline_at(world.stores, hop.campaign_id, "")
    for node, rows in served.node_config_schema.items():
        for row in rows:
            if row.kind in ("model", "enum"):
                assert row.axis and row.axis[0].value == str(row.value), (node, row.key)
        lockable = [r for r in rows if r.lockable and r.kind != "description"]
        reach = served.reach[node]
        assert reach.lockable == len(lockable), node
        assert reach.params_locked == (bool(lockable) and not any(r.movable_by for r in lockable))


# 3. A prompt edit banks the snippet versions it supersedes, at each door that sets one


def _seeded(stores: Stores) -> LibrarySnippet:
    """A snippet of the account's own pack, as its library serves it."""
    made = Authored(
        kind="authored", author="t", date=date(2026, 1, 1), experiment="t", version=1, supersedes=None, notes=None
    )
    seed = Snippet(text="Be brief.", suits=frozenset({PromptPart.PERSONA}), tags=(), provenance=made)
    bank_into_account_pack(stores.block_packs, seed)
    return next(s for s in library(stores.block_packs).snippets if s.text == seed.text)


def _versions_of(stores: Stores, parent: LibrarySnippet) -> list[str]:
    return [
        s.text
        for s in library(stores.block_packs).snippets
        if isinstance(s.provenance, LibraryAuthored) and s.provenance.supersedes == parent.id
    ]


@pytest.mark.usefixtures("offline")
async def test_a_draft_prompt_edit_banks_the_version_it_supersedes(built_stores: Stores) -> None:
    # One act: the edited prompt lands on the draft and its snippet's next version in the library.
    landed = await ingest_draft(stores=built_stores, blob=b"q,a\nx,1\n", filename="up.csv")
    parent = _seeded(built_stores)
    text = parent.text + " Edited."
    patch = EditDraftPatch(
        origin_prompts={"llm_only": {"persona": f"Lead. {text}"}},
        snippet_versions=[SnippetVersion(supersedes=parent.id, text=text)],
    )
    edit = EditDraftCampaignPayload(draft_id=landed.draft_id, patch=patch)
    await CommandDispatcher(built_stores).dispatch(CommandCall(edit, door=Door.HOST))
    assert _versions_of(built_stores, parent) == [text], "the edit banked no version of its snippet"
    with pytest.raises(ValidationError):
        EditDraftPatch(snippet_versions=[SnippetVersion(supersedes=parent.id, text="unsent")])


async def test_a_steer_forks_prompt_edit_banks_the_version_it_supersedes(world: World, panel_line: Shared) -> None:
    # The fork's start carries its edit's versions as a draft's patch does, under the same check.
    adopted, hop = world.adopt(panel_line), panel_line.made
    parent = _seeded(adopted.stores)
    text = parent.text + " Edited."
    stood = adopted.stores.campaigns.standing_rounds(hop, moment=None).arms
    key = next(k for (r, k) in stood if r == 1)
    [(node, prompt)] = list(stood[(1, key)].state.individual.prompts.items())[:1]
    field, was = next(iter(prompt.fields.items()))
    edited = {node: prompt.model_copy(update={"fields": {**prompt.fields, field: f"{was} {text}"}})}
    versions = [SnippetVersion(supersedes=parent.id, text=text)]
    start = CycleStart(origin_prompts=edited, snippet_versions=versions)
    await adopted.fork(hop, 1, candidate_id=str(key), start=start, budget=Budget(rounds=0))
    banked = _versions_of(adopted.stores, parent)
    assert banked == [text], "the fork banked no version of its snippet"
    with pytest.raises(ValidationError):
        CycleStart(snippet_versions=versions)


# 4. A cycle stream's snapshot carries the served dashboard, and a record frame no body


async def test_a_campaign_whose_manifest_is_unreadable_is_a_row_of_every_listing_beside_its_neighbours(
    world: World,
) -> None:
    # Skipped into a log, a torn manifest hid its campaign from every door: its spend stood, its row nowhere.
    kept, torn = await world.minted(), await world.minted()
    stores = world.stores
    (stores.campaigns.campaign_root_dir(torn.campaign_id) / "campaign.json").write_text("{", encoding="utf-8")
    listing = list_hierarchy(
        stores, inside=(), dataset=None, lifecycle="active", campaign_id=None, attached_only=False, depth=0
    )
    assert [u.campaign_id for u in listing.unreadable] == [torn.campaign_id], "the listing dropped it"
    assert [e.address for e in listing.entries] == [Subject(kept.campaign_id).address], "it hid its neighbour"
    assert [u.campaign_id for u in list_origins(stores).unreadable] == [torn.campaign_id], "the origins dropped it"
    assert [c.campaign_id for c in stores.campaigns.list_campaigns(lifecycle="all")] == [kept.campaign_id]


async def test_a_cycle_streams_snapshot_serves_the_dashboard_and_a_record_frame_none(world: World) -> None:
    # the snapshot parks the tail past its fold, so the record appended after it is the next frame
    hop = await world.minted()
    caller = Caller(world.stores)
    params = CycleEventsParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
    frames = cycle_event_frames(caller, params.viewed(caller))
    try:
        snapshot = await anext(frames)
        world.stores.campaigns.append(hop, PricedKeyRecord(priced_key="after"))
        record = await anext(frames)
    finally:
        await frames.aclose()
    assert snapshot.kind == "stream_snapshot" and isinstance(snapshot.payload, ServedDashboard)
    assert record.kind == "priced_key" and record.payload is None, record
    assert record.sequence == snapshot.sequence, "the frame the snapshot parked on"


# 5. A line's standing is folded once, and every reader reads that


@pytest.mark.usefixtures("optimizing_memory")
def test_a_parent_resumed_past_its_supersede_reads_live_in_the_listing_and_the_tree(
    world: World, displaced: Shared
) -> None:
    # The line's latest launch wins: a resumed parent is the live leaf again, at every reader.
    stores, parent = world.adopt(displaced).stores, displaced.made.parent
    stores.campaigns.append(parent, RunPhaseRecord(state=Running()))
    at = Subject.of((parent,)).address
    listed = _listed(stores, parent.campaign_id)
    [cycle] = [c for c in listed.children if c.address == at]
    assert cycle.tag("superseded") is None, "the listing reads a resumed parent retired"
    tree = hierarchy_subtree(stores, listed.address, None, None, moment=None)
    retired = [
        e.address
        for e in entries_under(tree)
        if isinstance(e, HierarchyCandidate) and e.address.startswith(at)
        if e.tag("superseded") is not None
    ]
    assert not retired, f"the tree reads a resumed parent's candidates retired: {retired}"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_subtree_read_folds_descent_once_per_read_never_per_candidate(
    displaced: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Per candidate, every candidate was sorted again: O(n² log n) per poll of a live tree.
    folds = 0
    real = hierarchy_subtree_module.measured_before

    def counted(*args: Any, **kwargs: Any) -> Any:
        nonlocal folds
        folds += 1
        return real(*args, **kwargs)

    monkeypatch.setattr(hierarchy_subtree_module, "measured_before", counted)
    with displaced.reading() as stores:
        tree = hierarchy_subtree(stores, Subject(displaced.made.parent.campaign_id).address, None, None, moment=None)
    candidates = sum(isinstance(e, HierarchyCandidate) for e in entries_under(tree))
    cycles = sum(isinstance(e, HierarchyCycle) for e in entries_under(tree))
    assert candidates > 2 * cycles, "guard: too few candidates to tell a fold per candidate"
    assert folds <= 2 * cycles, f"{folds} descent folds over {candidates} candidates"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_subtree_read_serves_each_arms_gene_sources_off_its_proposal_line_and_matches_none(
    displaced: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Matched per read, a source moved with whoever polled and each poll re-ran the matcher over every text.
    def matched(*_: object, **__: object) -> Any:
        raise AssertionError("the subtree read built a matcher")

    monkeypatch.setattr(arms_module, "SequenceMatcher", matched)
    with displaced.reading() as stores:
        tree = hierarchy_subtree(stores, Subject(displaced.made.parent.campaign_id).address, None, None, moment=None)
        filed = stores.campaigns.read(displaced.made.parent, RECORD_ROUNDS, moment=None).gene_sources
    descended = [
        e for e in entries_under(tree) if isinstance(e, HierarchyCandidate) and e.facts.descends_from is not None
    ]
    assert descended and filed, "guard: no candidate descends, or no proposal filed its arms' sources"
    unread = [e.address for e in descended if e.facts.gene_sources is None]
    assert not unread, f"candidates whose proposal filed their sources read unread: {unread}"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_lines_head_to_head_row_counts_the_lines_rounds(displaced: Shared) -> None:
    # A superseded root's rounds are a prefix: the row the contrast prints reads the line's.
    fork = displaced.made.fork
    with displaced.reading() as stores:
        evidence = select_evidence(stores, subjects=[Subject(fork.campaign_id)])
        line = stores.campaigns.standing_rounds(fork, moment=None).rounds
    assert evidence.head_to_head is not None, "guard"
    [row] = evidence.head_to_head.rows
    assert row.rounds == len(line) - 1, f"the row counts {row.rounds} of the line's {len(line) - 1}"


# 6. Two subjects compare when they measured the same bank


@pytest.mark.usefixtures("optimizing_memory")
def test_subjects_compare_on_the_bank_they_measured_never_its_name(line: Shared) -> None:
    # Two names on one bank read `datasets_differ`, so `evidence <dataset>` refused its own pool.
    hop, _ = line.made
    with line.reading() as stores:
        [read] = select_evidence(stores, subjects=[Subject(hop.campaign_id)]).subjects

    def twin(**moved: object) -> SubjectReading:
        return read.model_copy(update={"key": "twin", **moved})

    campaign_of = {read.key: hop.campaign_id, "twin": "twin"}

    alone = comparability([read]).reason
    cases: list[tuple[dict[str, object], ComparabilityReason, int, bool]] = [
        # moved on the twin -> the selection's reason, its replicate arms, a dataset factor
        ({"cycle": read.cycle.model_copy(update={"dataset_name": "relabelled"})}, alone, 1, False),
        ({"cycle": read.cycle.model_copy(update={"dataset_hash": "another-bank"})}, "datasets_differ", 0, True),
        ({"models": {"n": "another-model"}}, alone, 0, False),
    ]
    for moved, reason, n_replicates, factor in cases:
        rows = [read, twin(**moved)]
        assert comparability(rows).reason == reason, f"{moved}: {comparability(rows).reason}"
        assert len(replicates(rows, campaign_of)) == n_replicates, f"{moved}: {replicates(rows, campaign_of)}"
        levels = levels_by_subject(rows, {})
        assert ("dataset" in levels[read.key]) == factor, f"{moved}: {levels}"


# 7. The Candidates card prints served rows: what it marks is the server's word, never its count


@pytest.mark.usefixtures("optimizing_memory")
def test_a_sample_every_measuring_round_measured_is_served_in_every_round(displaced: Shared) -> None:
    # The picker underlined a sample by comparing its count with the rounds' own, client-side.
    with displaced.reading() as stores:
        dash = served_dashboard(stores, displaced.made.fork)
    assert isinstance(dash, ServedDashboard)
    coverage = dash.sample_coverage
    of = coverage.measuring_rounds
    assert of > 1 and any(s.rounds == of for s in coverage.samples), "guard: no sample is in every round"
    for s in coverage.samples:
        assert s.in_every_round == (s.rounds == of), f"sample {s.sample_id}: {s.rounds}/{of}"


# 8. A view's version is its campaign's stamp


@pytest.mark.usefixtures("optimizing_memory")
def test_a_campaigns_views_stand_while_another_campaign_of_its_store_appends(world: World, displaced: Shared) -> None:
    # A view keyed on its whole store re-reads its cycle behind every other run's beat.
    adopted, (_, mounted, _) = world.adopt(displaced), displaced.made
    stores, elsewhere = adopted.stores, asyncio.run(adopted.minted())
    caller, campaign = Caller(stores), stores.campaigns.campaign(mounted.campaign_id)
    views: dict[str, ReadParams] = {
        "evidence": EvidenceParams(subject=[f"campaign:{mounted.campaign_id}"]),
        "cells": DatasetCellsParams(name=campaign.dataset_name, scope="campaign", campaign_id=mounted.campaign_id),
        "dashboard": CycleDashboardParams(campaign_id=mounted.campaign_id, cycle_id=mounted.cycle_id),
    }
    held = {name: view.validated(caller).version for name, view in views.items()}
    stores.campaigns.append(elsewhere, PricedKeyRecord(priced_key="elsewhere"))
    assert {n: v.validated(caller).version for n, v in views.items()} == held, (
        "another campaign's append moved a view of the mounted one"
    )
    stores.campaigns.append(mounted, PricedKeyRecord(priced_key="here"))
    stood = [n for n, v in views.items() if v.validated(caller).version == held[n]]
    assert stood == [], f"its own append left {stood} standing"


def test_an_unmoved_store_is_never_walked_for_its_inner_trees(
    world: World, displaced: Shared, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Every feed tick of every signed-in tab walked each campaign's cycles to find its inner trees.
    stores, mounted = world.adopt(displaced).stores, displaced.made[1]
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    fed = feed_versions(stores, jobs)
    walks: list[CampaignStore] = []
    real = CampaignStore.cycle_hops

    def walked(store: CampaignStore) -> list[CycleHop]:
        walks.append(store)
        return real(store)

    monkeypatch.setattr(CampaignStore, "cycle_hops", walked)
    assert feed_versions(stores, jobs) == fed, "guard: the store stood"
    assert walks == [], f"an unmoved store was walked {len(walks)} times"
    stores.campaigns.append(mounted, PricedKeyRecord(priced_key="here"))
    assert feed_versions(stores, jobs)["store:"].n > fed["store:"].n, "guard: the store moved"
    assert len(walks) == 1, "a moved store was not walked again for its inner trees"


def test_a_coupon_grant_moves_the_account_a_drafts_start_refusal_reads(world: World) -> None:
    # A draft's Start refusal reads the wallet: an account version it misses serves the old refusal.
    stores = world.stores
    jobs = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    fed = feed_versions(stores, jobs, "account")["account"]
    stores.charges.grant(Budget(usd=5.0), afresh=True, opened_at="2026-01-01T00:00:00Z")
    assert feed_versions(stores, jobs, "account")["account"].n > fed.n, (
        "a coupon grant left the account version a draft's Start refusal stands on"
    )


@pytest.mark.usefixtures("optimizing_memory")
def test_a_cycles_last_moment_is_its_newest_record(world: World, displaced: Shared) -> None:
    # The validator moved on a priced key, the body's `last_at` did not: a fresh read said stale.
    stores, mounted = world.adopt(displaced).stores, displaced.made[1]
    newest = PricedKeyRecord(priced_key="here")
    stores.campaigns.append(mounted, newest)
    listed = _listed(stores, mounted.campaign_id)
    [cycle] = [c for c in listed.children if c.address == Subject.of((mounted,)).address]
    assert (cycle.span.last_at, listed.span.last_at) == (newest.timestamp, newest.timestamp), (
        "a cycle's last moment is not its newest record's"
    )


# 9. An inner tree whose name spells no owner is a typed row the host's storage report lists


def test_an_inner_tree_whose_name_spells_no_owner_is_kept_and_listed_to_the_host_alone() -> None:
    # It names no account, so no tenant's report can observe it: the host's lists it, every other's
    # field is unknown (null), and the reclaim, which cannot prove it orphaned, keeps it.
    host = workspace(default_identity(tenant_id="host"))
    tree = inner_trees_dir(host.shared_root) / "unowned"
    (tree / "host").mkdir(parents=True)
    (tree / "host" / "held.bin").write_bytes(b"x" * 1000)
    size = sum(p.stat().st_size for p in tree.rglob("*") if p.is_file())
    for reclaimed in (False, True):
        if reclaimed:
            assert reclaim_orphan_inner_trees(host.root) == []
        listed = workspace_storage(host).unowned_inner_trees or []
        assert [(s.key, s.bytes) for s in listed] == [("unowned", size)], "the host's report missed the unowned tree"
    other = workspace(dataclasses.replace(default_identity(tenant_id="ada"), host=False))
    assert workspace_storage(other).unowned_inner_trees is None, "an account observed it"


# 10. A round's arm is addressed on the cycle that ran it


# A fork rewound below its cut re-runs the rounds its parent ran there: the dashboard's line
# addresses them as the fork's own, as the tree lists them, never on the parent below the cut.
@pytest.mark.usefixtures("optimizing_memory")
def test_a_fork_rewound_below_its_cut_addresses_the_rounds_it_reran_as_its_own(world: World, displaced: Shared) -> None:
    ran = world.adopt(displaced)
    _, fork, _ = displaced.made
    asyncio.run(ran.resume(fork, from_round=0))
    dash = served_dashboard(ran.stores, fork)
    assert isinstance(dash, ServedDashboard), "guard"
    own = Subject.of((fork,)).address
    reran = [a.address for a in dash.line if Subject.parse_address(a.address).round == 1]
    assert reran and all(a.startswith(own) for a in reran), (
        "a round the fork re-ran below its cut is addressed on its parent, so off its line"
    )
