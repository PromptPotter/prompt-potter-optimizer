"""A subject's read version moves once per write, whoever observes it
(`promptpotter/application/cycle_reads.py`)."""

import asyncio
import json
import os
import threading
from pathlib import Path

import pytest
from factories import LAUNCHED_DATASET, fact_root, installed_family
from fastapi import Response
from offline_world import Router
from world import World

from edges.factories import box_workspace, minted_inner_tree
from edges.security_world import _held_slot, _HeldCycle, _who
from promptpotter.application import cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.machine_status import machine_version
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import short_form
from promptpotter.domain.command_payloads import SetCampaignLabelPayload
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import RunPhase
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE, resolve_dataset
from promptpotter.infrastructure.store.io import rmtree_robust
from promptpotter.infrastructure.store.layout import campaigns_root_dir_for
from promptpotter.infrastructure.store.session_pointer import save_active_pointer, swap_pointer
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.presentation.api.routers import commands as commands_api
from promptpotter.shared.identity import IdentityContext, TenantId, UserId

pytestmark = pytest.mark.usefixtures("served_home")


def test_a_host_and_its_delegate_read_one_version_of_each_subject(tmp_path: Path) -> None:
    # Each serves the other's view of the machine (the queue, the refusals, `sees_all`): a version
    # counted from a view moves on every feed tick of either tab, so every ack waits on a re-read.
    host = IdentityContext(user_id=UserId("ada"), tenant_id=TenantId("ada"), host=True)
    delegate = IdentityContext(user_id=UserId("ada"), tenant_id=TenantId("ada"), claims={"principal": "sub-1"})
    readers = [build_stores(who, root=fact_root(), install_datasets_root=tmp_path) for who in (host, delegate)]
    registry, _, _ = _held_slot(tmp_path)
    ws = box_workspace(tmp_path)
    registry.request_slot(user_id="ada", principal_id="ada", workspace=ws, holder=CampaignLaunch("ds1", slot="machine"))
    stood = {cycle_reads.feed_versions(s, registry)["machine"] for s in (*readers, *readers)}
    assert len(stood) == 1, "a host and its delegate counted one unmoved machine apart"
    [before] = stood
    registry.request_slot(
        user_id="ada", principal_id="sub-1", workspace=ws, holder=CampaignLaunch("ds2", slot="machine")
    )
    moved = {cycle_reads.feed_versions(s, registry)["machine"] for s in (*readers, *readers)}
    assert moved == {before.model_copy(update={"n": before.n + 1})}, (
        "one write did not move every reader of the machine to one next version"
    )


def _in_tree(stores: Stores, offline: Router, tmp_path: Path) -> tuple[CycleHop, Path, str]:
    """A campaign whose cycle holds an inner tree: the hop, the inner tree, its feed subject."""
    hop = asyncio.run(World(stores, offline, tmp_path).minted())
    inner_dir = minted_inner_tree(stores, hop.campaign_id, hop.cycle_id).projects_root
    return hop, inner_dir, f"store:{hop.campaign_id}::{hop.cycle_id}"


def test_a_filed_command_answers_its_result_when_a_store_vanishes_under_its_ack(
    built_stores: Stores, offline: Router, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A 500 for an applied write is a press filed again: the double-filing the ack exists to close.
    hop, inner_dir, subject = _in_tree(built_stores, offline, tmp_path)
    route = next(r for r in commands_api.commands_router.routes if r.name == "rename-campaign")  # type: ignore[attr-defined]
    payload = SetCampaignLabelPayload(campaign_id=hop.campaign_id, label="renamed")
    scandir = os.scandir
    inner_campaigns = short_form(campaigns_root_dir_for(WorkspaceDir(inner_dir / str(built_stores.tenant_id))))

    deleted: list[bool] = []

    def deleted_under_the_walk(path: str = ".") -> object:
        # The inner tree goes between the walk finding it and listing it, once: the delete lists it too.
        if short_form(path) == inner_campaigns and not deleted:
            deleted.append(True)
            rmtree_robust(inner_dir)
        return scandir(path)

    response = Response()
    with monkeypatch.context() as m:
        m.setattr(os, "scandir", deleted_under_the_walk)
        answer = asyncio.run(
            route.endpoint(  # type: ignore[attr-defined]
                response=response,
                job_registry=JobRegistry(tmp_path / "jobs", capacity=lambda _live: 1),
                caller=Caller.holding(built_stores),
                payload=payload,
                key="rename-once",
            )
        )
    assert not inner_dir.exists(), "guard: the inner tree vanished under the walk"
    assert answer is not None, "a filed command answered nothing"
    assert built_stores.campaigns.campaign(hop.campaign_id).label == "renamed", "guard: filed"
    said = json.loads(response.headers[cycle_reads.FEED_VERSIONS_HEADER])
    assert subject not in said, "the ack named an inner tree the walk found gone"


@pytest.mark.usefixtures("optimizing_memory")
def test_a_queued_start_moves_the_read_its_start_control_gates_on(built_stores: Stores, held_cycle: _HeldCycle) -> None:
    # A press is pressable again once its ack settles: only if the read it gates on stood past the
    # write: a queued launch moves the store its run phase is read from, and reads as queued there.
    hop = held_cycle.hop
    registry = JobRegistry(built_stores.jobs_dir, capacity=lambda _live: 0)
    gated = "store:"
    before = cycle_reads.feed_versions(built_stores, registry, gated)[gated]
    (queued,) = request_jobs(
        stores=built_stores, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine"), hop=hop
    ).jobs
    assert queued.queued, "guard: the machine is full"
    after = cycle_reads.feed_versions(built_stores, registry, gated)[gated]
    assert after.n > before.n, "a queued launch left the store its Start control reads unmoved"
    assert built_stores.campaigns.run_state(hop).run_phase is RunPhase.QUEUED, (
        "the read past a queued launch still reads the run as startable"
    )


def test_a_deleted_campaigns_subjects_leave_the_count(built_stores: Stores, offline: Router, tmp_path: Path) -> None:
    hop, inner_dir, subject = _in_tree(built_stores, offline, tmp_path)
    jobs = JobRegistry(tmp_path / "jobs", capacity=lambda _live: 1)
    assert subject in cycle_reads.feed_versions(built_stores, jobs), "guard"
    rmtree_robust(inner_dir)
    rmtree_robust(built_stores.campaigns.campaign_root_dir(hop.campaign_id))
    assert subject not in cycle_reads.feed_versions(built_stores, jobs), "guard"
    counted = {s for owned in cycle_reads._OWNED.values() for _, s in owned.held}
    assert subject not in counted, "a deleted campaign's subject stays counted for the process's life"


def test_one_write_moves_a_subject_once_however_its_observers_interleave(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A reader holding stats from before the write, counted after one holding stats from after it,
    # labels the older stats newer: the feed then sends two moves, and every mounted read re-asks.
    stores = build_stores(_who("ada-id"), root=fact_root(), install_datasets_root=tmp_path)
    registry, _, _ = _held_slot(tmp_path)
    before = cycle_reads.feed_versions(stores, registry, "machine")["machine"]
    taken, go = threading.Event(), threading.Event()
    real_stats = machine_version
    owned = next(o for k, o in cycle_reads._OWNED.items() if k.startswith(str(registry.jobs_dir)))
    lock = owned.lock

    def paused(*args: object, **kwargs: object) -> tuple[object, ...]:
        stats = real_stats(*args, **kwargs)  # type: ignore[arg-type]
        if threading.current_thread() is not threading.main_thread() and not taken.is_set():
            taken.set()
            go.wait()
        return stats

    class Announcing:
        """The second observer reaching the count releases the first, wherever that one stands."""

        def __enter__(self) -> None:
            if threading.current_thread() is threading.main_thread():
                go.set()
            lock.acquire()

        def __exit__(self, *_: object) -> None:
            lock.release()

    monkeypatch.setattr(cycle_reads, "machine_version", paused)
    monkeypatch.setattr(owned, "lock", Announcing())
    first: list[cycle_reads.FeedVersion] = []
    observer = threading.Thread(
        target=lambda: first.append(cycle_reads.feed_versions(stores, registry, "machine")["machine"])
    )
    observer.start()
    taken.wait()
    registry.request_slot(
        user_id="ada-id",
        principal_id="ada-id",
        workspace=box_workspace(tmp_path),
        holder=CampaignLaunch("ds2", slot="machine"),
    )
    second = cycle_reads.feed_versions(stores, registry, "machine")["machine"]
    observer.join()
    settled = cycle_reads.feed_versions(stores, registry, "machine")["machine"]
    assert [v.n for v in (*first, second, settled)] == [before.n, before.n + 1, before.n + 1], (
        "one write moved the machine twice: an observer's older stats were counted as newer"
    )


@pytest.mark.usefixtures("optimizing_memory", "offline")
def test_clearing_the_active_pointer_moves_the_accounts_feed_version(
    built_stores: Stores, held_cycle: _HeldCycle, tmp_path: Path
) -> None:
    # The pointer is the account's state: a clear no stamp marks serves the cleared target on.
    jobs = JobRegistry(tmp_path / "feed" / "jobs", capacity=lambda _live: 1)
    save_active_pointer(built_stores.base_dir, held_cycle.hop)
    pointed = cycle_reads.feed_versions(built_stores, jobs, "account")["account"]
    swap_pointer(built_stores.base_dir, held_cycle.hop, None)
    assert cycle_reads.feed_versions(built_stores, jobs, "account")["account"].n > pointed.n, (
        "clearing the active pointer left the account's feed version standing"
    )


def test_a_hand_edit_to_a_definition_no_campaign_names_moves_the_feed_its_picker_stands_on(
    built_stores: Stores, tmp_path: Path
) -> None:
    # An authored tier has no writer and this definition no campaign (one a campaign names moves `store:`,
    # `test_supersede.py`'s fact): the dataset picker's read stands on `account`, which is all that can re-ask it.
    installed_family(built_stores)
    assert not built_stores.campaigns.list_campaign_ids(), "guard: no campaign names it"
    jobs = JobRegistry(tmp_path / "feed" / "jobs", capacity=lambda _live: 1)
    stood = cycle_reads.feed_versions(built_stores, jobs, "account")["account"]
    assert cycle_reads.feed_versions(built_stores, jobs, "account")["account"] == stood, "an unmoved account moved"
    with (resolve_dataset(built_stores, LAUNCHED_DATASET).directory / DEFINITION_FILE).open(
        "a", encoding="utf-8"
    ) as hand:
        hand.write("\n# an operator's hand edit\n")
    assert cycle_reads.feed_versions(built_stores, jobs, "account")["account"].n > stood.n, (
        "a hand edit to an offered definition left the feed its picker stands on unmoved"
    )
