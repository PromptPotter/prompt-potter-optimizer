"""A follower reads the host's exhibit and acts on none of it (`promptpotter/application/account.py`)."""

import asyncio
import dataclasses
from pathlib import Path
from typing import NamedTuple

import pytest
from factories import workspace
from offline_world import Router
from world import World

from edges.factories import minted_inner_tree
from edges.security_world import _command, _who
from promptpotter.application import account, cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_addressing import followed_cycle
from promptpotter.application.datasets.draft_campaign import new_draft
from promptpotter.application.exhibit import exhibit_stores
from promptpotter.application.hierarchy_listing import entries_version
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import (
    CampaignPipelineParams,
    CycleDashboardParams,
    CycleEventsParams,
    HierarchyParams,
    HierarchySubtreeParams,
)
from promptpotter.application.served_dashboard import served_dashboard
from promptpotter.config import settings as settings_mod
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.command_events import WORKSPACE_SUBJECT, CommandAckRecord, KeptRefusal
from promptpotter.domain.command_kinds import CommandKind, Door, NextAct
from promptpotter.domain.command_payloads import (
    ArchiveCampaignPayload,
    DeleteCampaignPayload,
    DeleteCyclePayload,
    MintCampaignPayload,
    PauseCyclePayload,
    SetCampaignLabelPayload,
)
from promptpotter.domain.cycle_paths import CycleHop, encode_cycle_path
from promptpotter.domain.hierarchy import HierarchyCampaign, HierarchyCycle, entries_under
from promptpotter.domain.phases import RunPhase
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.domain.refusal import Refusal
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.identity import (
    CAMPAIGN_CREATE_CAP,
    CAMPAIGN_RUN_CAP,
    OWNER_COMMAND_CAPABILITIES,
    default_identity,
)

pytestmark = pytest.mark.usefixtures("served_home")


class _Exhibit(NamedTuple):
    hop: CycleHop
    follower: Stores


@pytest.fixture
def exhibit(monkeypatch: pytest.MonkeyPatch, offline: Router, tmp_path: Path) -> _Exhibit:
    """A campaign in the declared host's account, named the exhibit, and a stranger's empty account."""
    monkeypatch.setattr(settings_mod.settings, "HOST_ADMIN_EMAIL", "host@x.com")
    host = workspace(default_identity(tenant_id="host-1"))
    UserStore(host.base_dir).save(
        User(user_id="host-1", tenant_id="host-1", email="host@x.com", created_at="2026-01-01")
    )
    hop = asyncio.run(World(host, offline, tmp_path).minted())
    monkeypatch.setattr(settings_mod.settings, "EXHIBIT_CAMPAIGN", hop.campaign_id)
    stranger = dataclasses.replace(_who("guest-1"), capabilities=OWNER_COMMAND_CAPABILITIES)
    return _Exhibit(hop, workspace(stranger))


async def test_a_follower_reads_the_hosts_exhibit_and_acts_on_none_of_it(
    exhibit: _Exhibit, monkeypatch: pytest.MonkeyPatch
) -> None:
    # It draws what its follow pick named: an account with nothing launched follows the exhibit; a
    # blocked one, one with its switch off, or one on a box naming none reads none of it.
    hop, follower = exhibit
    followed = followed_cycle(follower)
    assert followed.hop == hop and followed.said is not None, "a new account followed no exhibit"
    drawn = HierarchySubtreeParams(address=hop.campaign_id).answer(Caller(follower))
    assert hop.cycle_id in drawn.model_dump_json(), "a follower could not draw the host's exhibit"
    assert CampaignPipelineParams(campaign_id=hop.campaign_id).answer(Caller(follower)).connector
    for act in (
        SetCampaignLabelPayload(campaign_id=hop.campaign_id, label="mine"),
        ArchiveCampaignPayload(campaign_id=hop.campaign_id),
        DeleteCampaignPayload(campaign_id=hop.campaign_id),
        DeleteCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id),
        PauseCyclePayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id),
    ):
        with pytest.raises(NotFoundError):
            await CommandDispatcher(follower).dispatch(CommandCall(act, door=Door.HOST))
    assert not follower.campaigns.list_campaign_ids(), "an act on the exhibit landed somewhere"
    blocked = dataclasses.replace(follower, identity=dataclasses.replace(follower.identity, access_state="blocked"))
    off = account.UserSettings(demo_mode_enabled=False)
    await asyncio.to_thread(account.set_user_settings, follower, off)
    for reader in (blocked, follower):
        with pytest.raises(NotFoundError):
            HierarchySubtreeParams(address=hop.campaign_id).answer(Caller(reader))
    for reader, named in ((blocked, hop.campaign_id), (follower, hop.campaign_id), (follower, "")):
        monkeypatch.setattr(settings_mod.settings, "EXHIBIT_CAMPAIGN", named)
        followed = followed_cycle(reader)
        assert followed.hop is None and followed.said is not None, "it followed no exhibit, unsaid"


def test_a_reads_version_moves_with_the_kinds_its_reader_files(exhibit: _Exhibit) -> None:
    # A grant moves no store, yet every offer the read serves: no 304 serves another reader's acts.
    hop, follower = exhibit
    host = workspace(default_identity(tenant_id="host-1"))
    followed = CycleDashboardParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
    assert entries_version([followed.stores(Caller(follower))]) != entries_version([host])
    jobs = JobRegistry.attach(host.jobs_dir)
    granted = dataclasses.replace(
        host, identity=dataclasses.replace(host.identity, capabilities=frozenset({CAMPAIGN_RUN_CAP}))
    )
    assert entries_version([granted]) != entries_version([host]), "a grant left the ETag standing"
    before = cycle_reads.feed_versions(host, jobs, "store:")
    after = cycle_reads.feed_versions(granted, jobs, "store:")
    assert before.keys() == after.keys()
    assert all(after[s].n > before[s].n for s in before), "a grant moved no feed version"
    assert cycle_reads.feed_versions(host, jobs, "store:") == before, "one reader's walk moved another's"


async def test_a_reader_is_offered_only_the_acts_its_capabilities_file(
    exhibit: _Exhibit, world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The gate and the offer are one rule: the follower reads with no capability, the host with all.
    # The run stands where a verb is offered (held, then gone with its definition readable), then
    # where it asks nothing (its definition unread): its own refusal stands for every reader.
    follower = exhibit.follower
    host = workspace(default_identity(tenant_id="host-1"))
    hosting = World(host, world.net, world.scratch)

    def offered(hop: CycleHop, stand: str, verb: str | None) -> None:
        monkeypatch.setattr(settings_mod.settings, "EXHIBIT_CAMPAIGN", hop.campaign_id)
        if stand == "unread":
            dataset = host.campaigns.campaign(hop.campaign_id).dataset_name
            definition = host.tenant_datasets.dataset_dir(dataset) / DEFINITION_FILE
            write_yaml(definition, {"pipeline": {"connector": "moved"}})
        phase = RunPhase.RUNNING if stand == "held" else RunPhase.DETACHED
        assert host.campaigns.run_state(hop).run_phase is phase
        cycle = CycleDashboardParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
        for reader, kinds in ((follower, []), (host, list(CommandKind))):
            tree = HierarchySubtreeParams(address=hop.campaign_id).answer(Caller(reader))
            listed = HierarchyParams(campaign=hop.campaign_id).answer(Caller(reader)).entries
            admissions = [
                *(e.state.admission for e in entries_under(tree) if isinstance(e, HierarchyCycle)),
                *(e.state.admission for e in listed if isinstance(e, HierarchyCampaign)),
                served_dashboard(cycle.stores(Caller(reader)), hop).admission,
            ]
            assert len(admissions) == 3
            assert isinstance(tree, HierarchyCampaign)
            assert tree.facts.deep is not None and tree.facts.deep.filable == kinds, (
                "a reader was offered a kind its gate refuses"
            )
            for admission in admissions:
                refused = admission.refusal
                if verb is None:
                    assert refused is not None and refused.code == "definition_unread", (
                        "a refusal asking its reader nothing was read as another's"
                    )
                elif kinds:
                    assert (admission.offers, refused) == (verb, None), stand
                else:
                    assert admission.offers is None, f"a reader with no capability was offered {verb}"
                    assert refused is not None and refused.code == "read_only", refused

    async with hosting.walking() as held:
        await asyncio.to_thread(offered, held, "held", "pause")
    async with hosting.vanished() as gone:
        pass
    for stand, verb in (("gone", "start"), ("unread", None)):
        await asyncio.to_thread(offered, gone, stand, verb)


def test_a_scoped_reader_of_a_command_is_offered_only_the_acts_its_scope_files() -> None:
    owner = workspace(dataclasses.replace(_who("owner-1"), capabilities=OWNER_COMMAND_CAPABILITIES))
    refused = _command(MintCampaignPayload(dataset_name="d"), "2026-01-01T00:00:00Z", WORKSPACE_SUBJECT)
    owner.commands.append(refused)
    past = NextAct(kind=CommandKind.START_RUN, field="mode.from_round", value=2)
    owner.commands.append(
        CommandAckRecord(
            command_id=refused.command_id,
            status="rejected",
            refusal=KeptRefusal(
                http_status=409, refusal=Refusal(code="command_rejected", message="m", details={}, next_acts=(past,))
            ),
        )
    )
    scoped = workspace(dataclasses.replace(_who("owner-1"), capabilities=frozenset({CAMPAIGN_CREATE_CAP})))
    for reader, acts in ((owner, [past]), (scoped, [])):
        read = read_command(reader, JobRegistry.attach(reader.jobs_dir), refused.command_id)
        assert list(read.next_acts) == acts, "a reader was offered an act its scope refuses"


@pytest.mark.usefixtures("offline")
def test_a_follower_descends_only_into_the_exhibits_own_inner_runs(
    exhibit: _Exhibit, offline: Router, tmp_path: Path
) -> None:
    # The inner tree key is flat: a chain naming a private host cycle under the exhibit spliced its run in.
    hop, follower = exhibit
    host = workspace(default_identity(tenant_id="host-1"))
    private = asyncio.run(World(host, offline, tmp_path / "private").minted())
    inner = CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0")
    for outer in (hop, private):
        minted_inner_tree(host, outer.campaign_id, outer.cycle_id)
        inner_tree(host, (outer,)).campaigns.mint_cycle(inner)

    def viewed(*descend: CycleHop) -> object:
        return CycleDashboardParams(
            campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, descend=encode_cycle_path(descend)
        ).viewed(Caller(follower))

    assert viewed(inner), "a follower could not open the exhibit's own inner run"
    with pytest.raises(NotFoundError):
        viewed(private, inner)


def test_an_l4_inner_tree_sends_draw_its_owners_book_and_keys() -> None:
    # Placement: the inner tree's wallet files sit in the OWNER's tree, never under the inner tree's.
    host = workspace(default_identity(tenant_id="host-1"))
    host.campaigns.mint_cycle(outer := CycleHop(campaign_id="outerds__20260101-000000", cycle_id="outer-cycle-0"))
    inner = inner_tree(host, (outer,))
    assert inner.base_dir != host.base_dir
    for book in ("charges", "api_keys", "grant"):
        owned = getattr(host, book).path
        assert getattr(inner, book).path == owned
        assert owned.is_relative_to(host.account_dir)


async def test_a_followers_live_tail_ends_at_the_tick_its_switch_goes_off(exhibit: _Exhibit) -> None:
    hop, follower = exhibit
    frames = CycleEventsParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id).answer(Caller(follower))
    await anext(frames)  # the snapshot, read off the host's stores
    off = account.UserSettings(demo_mode_enabled=False)
    await asyncio.to_thread(account.set_user_settings, follower, off)
    with pytest.raises(StopAsyncIteration):
        await asyncio.wait_for(anext(frames), timeout=5)


# A follower's Account reaches one campaign: the exhibit's reads stand on it alone.


def test_a_followers_exhibit_reads_the_exhibit_and_nothing_else_of_the_host(
    exhibit: _Exhibit, offline: Router, tmp_path: Path
) -> None:
    # The host's drafts, its other campaigns and their appends are not the exhibit's: a follower
    # neither lists nor loads them, and none moves what its reads stand on.
    hop, follower = exhibit
    host = workspace(default_identity(tenant_id="host-1"))
    other = asyncio.run(World(host, offline, tmp_path / "other").minted())
    shown = exhibit_stores(follower)
    assert shown is not None
    assert shown.campaigns.list_campaign_ids() == [hop.campaign_id], "a follower listed another"
    with pytest.raises(NotFoundError):
        shown.campaigns.campaign(other.campaign_id)
    cycle = CycleDashboardParams(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
    validator = cycle.validated(Caller(follower)).version
    drafted = new_draft(slug="x", basis=DatasetBasis(dataset="x"), n_samples=1, sample_preview=[], headers=[])
    host.drafts.write_draft(drafted)
    assert cycle.validated(Caller(follower)).version == validator, "the host's draft moved it"
    jobs = JobRegistry.attach(follower.jobs_dir)
    fed = cycle_reads.feed_versions(follower, jobs, "store:")["store:exhibit"]
    host.campaigns.append(other, PricedKeyRecord(priced_key="elsewhere"))
    assert cycle_reads.feed_versions(follower, jobs, "store:")["store:exhibit"] == fed, (
        "another host campaign's append moved the exhibit's subject"
    )
    host.campaigns.append(hop, PricedKeyRecord(priced_key="here"))
    moved = cycle_reads.feed_versions(follower, jobs, "store:")["store:exhibit"]
    assert moved.n > fed.n, "the exhibit's own append left its subject standing"
