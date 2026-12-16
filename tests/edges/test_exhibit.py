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
from edges.security_world import _who
from promptpotter.application import account, cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.cycle_addressing import followed_cycle
from promptpotter.application.datasets.draft_campaign import new_draft
from promptpotter.application.exhibit import exhibit_stores
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import CampaignPipelineParams, CycleDashboardParams, HierarchySubtreeParams
from promptpotter.config import settings as settings_mod
from promptpotter.domain.checkin_draft import DatasetBasis
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    ArchiveCampaignPayload,
    DeleteCampaignPayload,
    DeleteCyclePayload,
    PauseCyclePayload,
    SetCampaignLabelPayload,
)
from promptpotter.domain.cycle_paths import CycleHop, encode_cycle_path
from promptpotter.domain.records.money import PricedKeyRecord
from promptpotter.infrastructure.store.stores import Stores, inner_tree
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.shared.errors import NotFoundError
from promptpotter.shared.identity import OWNER_COMMAND_CAPABILITIES, default_identity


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
    # The inner tree key is flat: a descend naming a private host cycle under the exhibit splices none of it in.
    inner = CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0")
    for outer in (hop, other):
        minted_inner_tree(host, outer.campaign_id, outer.cycle_id)
        inner_tree(host, (outer,)).campaigns.mint_cycle(inner)

    def viewed(*descend: CycleHop) -> object:
        return CycleDashboardParams(
            campaign_id=hop.campaign_id, cycle_id=hop.cycle_id, descend=encode_cycle_path(descend)
        ).viewed(Caller(follower))

    assert viewed(inner), "guard: a follower could not open the exhibit's own inner run"
    with pytest.raises(NotFoundError):
        viewed(other, inner)
