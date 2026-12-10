"""A delegate acts in its delegator's tenant on its grant alone (`promptpotter/infrastructure/identity/grants.py`)."""

import asyncio
import dataclasses
import functools
import json
import os
import shutil
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest
from factories import fact_root, workspace

from edges.security_world import _command, _delegate_of, _session_of, _who
from promptpotter.application import account
from promptpotter.application.command_reading import read_command
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.config.paths import install_datasets_root
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.command_events import WORKSPACE_SUBJECT
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    CancelPayload,
    CancelQueuedRunPayload,
    MintCampaignPayload,
    OpenDatasetDraftPayload,
)
from promptpotter.domain.job import CampaignLaunch
from promptpotter.infrastructure.identity.accounts import IdentityBundle, build_identity_bundle, identity_of_session
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    block_email,
    check_blocklist,
    grant_principal,
    list_grants,
    read_grant,
    revoke_principal,
    unblock_email,
)
from promptpotter.infrastructure.identity.oidc import load_provider_config
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import USER_FILE, User, UserStore
from promptpotter.shared.errors import FileUnreadableError, NotFoundError
from promptpotter.shared.identity import (
    ACCOUNT_KEYS_CAP,
    CAMPAIGN_BUDGET_CAP,
    CAMPAIGN_CREATE_CAP,
    CAMPAIGN_RUN_CAP,
    CAMPAIGN_STEP_CAP,
    OWNER_COMMAND_CAPABILITIES,
    acting_principal,
)

pytestmark = pytest.mark.usefixtures("served_home")


class _Delegation(NamedTuple):
    grant_paths: IdentityPaths
    grants: Path
    audit: Path
    signed_in: IdentityBundle
    grant: Callable[[str, str, frozenset[str]], None]


@pytest.fixture
def delegation(tmp_path: Path) -> _Delegation:
    """The identity files under *tmp_path*, the sign-in reading them, and owner-9's grant."""
    grant_paths = IdentityPaths(tmp_path / "projects")
    grants, audit = grant_paths.grants, grant_paths.grants_audit
    signed_in = build_identity_bundle(grant_paths)

    def grant(sub: str, by: str, caps: frozenset[str]) -> None:
        grant_principal(
            grants,
            sub_principal_user_id=sub,
            delegated_by_user_id=by,
            capabilities=caps,
            note="claude",
            actor="owner-9",
            audit_path=audit,
        )

    return _Delegation(grant_paths, grants, audit, signed_in, grant)


def test_a_delegate_acts_in_its_delegators_tenant_on_its_grant_clamped_to_the_owner_set(
    delegation: _Delegation, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Read at sign-in, never at the grant: a hand-edited over-grant, the account's keys (bl4.B6),
    # a grant naming no delegator, a revoked one, a blocked delegator (bl4.B7), and the host's
    # delegate, which is not the host (bl4.B1).
    grant_paths, grants, audit, signed_in, grant = delegation
    monkeypatch.setattr(settings_mod.settings, "HOST_ADMIN_EMAIL", "owner-9@x.com")
    UserStore(tenant_workspace(grant_paths.projects_root, "owner-9")).save(
        User(user_id="owner-9", tenant_id="owner-9", email="owner-9@x.com", created_at="2026")
    )
    grant("sub-1", "owner-9", frozenset({CAMPAIGN_STEP_CAP, "admin.super", "datasets.read"}))
    grant("sub-keys", "owner-9", frozenset({CAMPAIGN_BUDGET_CAP, ACCOUNT_KEYS_CAP}))
    grant("sub-3", "owner-9", frozenset({CAMPAIGN_STEP_CAP}))
    assert revoke_principal(grants, sub_principal_user_id="sub-3", actor="owner-9", audit_path=audit)
    unowned = {"delegated_by": "", "capabilities": ["campaign.run"], "note": ""}
    write_json(grants, {"grants": {**json.loads(grants.read_text())["grants"], "sub-2": unowned}})

    def signed(who: str) -> tuple[str, str, frozenset[str], bool]:
        ident = identity_of_session(_session_of(who), signed_in)
        return acting_principal(ident).id, str(ident.tenant_id), ident.capabilities, ident.host

    step = frozenset({CAMPAIGN_STEP_CAP})
    for who, read in (
        ("sub-1", ("sub-1", "owner-9", step, False)),
        ("sub-keys", ("sub-keys", "owner-9", frozenset({CAMPAIGN_BUDGET_CAP}), False)),
        ("sub-2", ("sub-2", "sub-2", frozenset(), False)),
        ("sub-3", ("sub-3", "sub-3", OWNER_COMMAND_CAPABILITIES, False)),
        ("owner-9", ("owner-9", "owner-9", OWNER_COMMAND_CAPABILITIES, True)),
    ):
        assert signed(who) == read, f"{who} signed in as {signed(who)}"
    block_email(grant_paths.blocklist, "owner-9@x.com", actor="h", audit_path=grant_paths.blocklist_audit)
    cut_off = identity_of_session(_session_of("sub-1"), signed_in)
    assert (cut_off.access_state, cut_off.capabilities) == ("blocked", frozenset()), (
        "a blocked delegator's delegate still acted"
    )


def test_a_grant_that_would_chain_or_name_its_own_delegator_is_refused(delegation: _Delegation) -> None:
    # The read walks one level, so a delegator granted as a sub-principal, or a delegate granting
    # onward, would chain its delegates past the owner set (bl4.B8).
    _, grants, _, _, grant = delegation
    grant("sub-1", "owner-9", frozenset({CAMPAIGN_STEP_CAP}))
    for sub, by in (("sub-2", "sub-1"), ("owner-9", "boss-1"), ("owner-9", "owner-9")):
        with pytest.raises(ValueError):
            grant(sub, by, frozenset({CAMPAIGN_STEP_CAP}))
        assert read_grant(grants, sub) is None, f"{sub} by {by} was granted"


def test_an_identity_file_that_does_not_validate_admits_nobody_and_no_edit_overwrites_it(
    delegation: _Delegation,
) -> None:
    # The grants refuse whoever signs in, the blocklist blocks everyone (empty is not absent), and
    # the provider config refuses to load without its secret in the refusal: the box's fault.
    paths, grants, audit, signed_in, grant = delegation
    blocks = paths.blocklist
    write_json(grants, {"grants": {"sub-boss": {"capabilities": ["campaign.run"]}}})
    for torn in (b"", b'{"emails": "ada@x.com"}'):
        blocks.write_bytes(torn)
        assert check_blocklist(blocks, "anyone@x.com"), f"{torn!r} admitted"
    edits: tuple[tuple[Path, Callable[[], object]], ...] = (
        (grants, lambda: identity_of_session(_session_of("sub-boss"), signed_in)),
        (grants, lambda: list_grants(grants)),
        (grants, lambda: grant("sub-y", "owner-9", frozenset({CAMPAIGN_STEP_CAP}))),
        (grants, lambda: revoke_principal(grants, sub_principal_user_id="s", actor="o", audit_path=audit)),
        *((blocks, functools.partial(edit, blocks, "eve@x.com", actor="o", audit_path=paths.blocklist_audit)) for edit in (block_email, unblock_email)),
    )  # fmt: skip
    for held, edit in edits:
        was = held.read_bytes()
        with pytest.raises(FileUnreadableError) as invalid:
            edit()
        assert invalid.value.http_status == 500, "an invalid identity file read as the caller's"
        assert held.read_bytes() == was, "an edit overwrote an invalid identity file"
    secret = {"client_id": "c", "client_secret": ["the-secret"], "redirect_uri": "r"}
    configs: tuple[dict[str, Any], ...] = ({"google": secret}, {"okta": {}})
    for config in configs:
        write_json(paths.provider_config, config)
        with pytest.raises(FileUnreadableError) as refused:
            load_provider_config(paths.provider_config)
        assert "the-secret" not in str(refused.value), "an oidc.json refusal leaked the secret"


async def test_a_delegate_withdraws_only_its_own_queued_launch_never_its_owners(built_stores: Stores) -> None:
    owner = built_stores
    delegate = _delegate_of(owner)
    # A full box: every launch takes a place in line.
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 0)
    (owners,) = (
        await asyncio.to_thread(
            request_jobs, stores=owner, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine")
        )
    ).jobs
    (delegates,) = (
        await asyncio.to_thread(
            request_jobs, stores=delegate, job_registry=registry, holder=CampaignLaunch("ds1", slot="machine")
        )
    ).jobs
    assert owners.queued and delegates.queued
    assert owners.user_id == delegates.user_id, "one account: the quota key cannot tell them apart"

    async def withdraw(stores: Stores, job_id: str) -> None:
        await CommandDispatcher(stores, job_registry=registry).dispatch(
            CommandCall(CancelQueuedRunPayload(job_id=job_id), f"cancel-{job_id}", door=Door.HOST)
        )

    with pytest.raises(NotFoundError):
        await withdraw(delegate, owners.job_id)
    still = registry.get(owners.job_id)
    assert still is not None and still.queued, "the owner's launch was withdrawn"
    await withdraw(delegate, delegates.job_id)
    gone = registry.get(delegates.job_id)
    assert gone is not None and gone.released, "a delegate could not leave its place"


def test_a_delegate_accepts_terms_for_itself_and_leaves_its_delegators_standing(built_stores: Stores) -> None:
    # Consent is the acting principal's (bl4.B5).
    owner = built_stores
    delegate = _delegate_of(owner)

    def accepted(stores: Stores) -> str | None:
        read = account.me(stores, account.account_read(stores), configured=())
        return read.terms_accepted_version

    account.accept_terms(owner, TERMS_VERSION)
    assert accepted(owner) == TERMS_VERSION and accepted(delegate) is None, (
        "a delegate stood on its delegator's acceptance"
    )
    account.accept_terms(delegate, TERMS_VERSION)
    assert accepted(delegate) == TERMS_VERSION
    assert accepted(owner) == TERMS_VERSION, "a delegate's accept overwrote its delegator's"


def test_concurrent_account_edits_and_an_acceptance_all_survive(built_stores: Stores) -> None:
    # Each edit reads and replaces the account under its write lock; the acceptance is appended.
    user = account.account_of(built_stores)
    edits = 40

    def bump() -> None:
        for _ in range(edits):
            built_stores.users.update(
                lambda held: held.model_copy(update={"max_campaigns_per_day": held.max_campaigns_per_day + 1})
            )

    racers = [threading.Thread(target=bump) for _ in range(2)]
    for racer in racers:
        racer.start()
    account.accept_terms(built_stores, TERMS_VERSION)
    account.set_user_settings(built_stores, account.UserSettings(demo_mode_enabled=False))
    for racer in racers:
        racer.join()
    held = account.account_of(built_stores)
    assert held.max_campaigns_per_day == user.max_campaigns_per_day + 2 * edits, "an edit was lost"
    assert not held.demo_mode_enabled, "a preference was lost to a concurrent edit"
    read = account.me(built_stores, held, configured=())
    assert read.terms_accepted_version == TERMS_VERSION, "an acceptance was lost to an edit"


def test_a_survivors_write_reaches_the_disk_before_it_returns(
    built_stores: Stores, monkeypatch: pytest.MonkeyPatch
) -> None:
    opened: dict[int, Path] = {}
    synced: list[Path] = []
    real_open, real_fsync = os.open, os.fsync

    def open_(path: str | os.PathLike[str], *how: Any, **at: Any) -> int:
        fd = real_open(path, *how, **at)
        opened[fd] = Path(path)
        return fd

    def fsync(fd: int) -> None:
        synced.append(opened[fd])
        real_fsync(fd)

    with monkeypatch.context() as spied:
        spied.setattr(os, "open", open_)
        spied.setattr(os, "fsync", fsync)
        account.account_of(built_stores)
        user_file = built_stores.base_dir / USER_FILE
        # Windows opens no directory to sync (`io.py::_sync_dir`): the replace is its last fsync.
        replaced, *directory = synced[-1 - (sys.platform != "win32") :]
        assert replaced.suffix == ".tmp" and os.path.samefile(replaced.parent, user_file.parent), (
            f"an account's write was not synced before its replace: {synced}"
        )
        assert all(os.path.samefile(one, user_file.parent) for one in directory), (
            f"an account's directory was not synced after its replace: {synced}"
        )
        synced.clear()
        write_json(built_stores.base_dir / "run.json", {})
        assert synced == [], "run data paid a sync"


@pytest.mark.usefixtures("offline")
async def test_whoever_reads_an_account_follows_a_command_filed_in_it_and_no_other_account_does() -> None:
    # A delegate's Start is followed by its owner reopening the draft, so the reading is tenancy's.
    delegate = dataclasses.replace(
        _who("owner-1"),
        claims={"principal": "delegate-1", "delegated_by": "owner-1"},
        capabilities=frozenset({CAMPAIGN_CREATE_CAP}),
    )
    filing = workspace(delegate)
    shutil.copytree(install_datasets_root() / "email-tagging", filing.install_datasets_root / "email-tagging")
    filed = await CommandDispatcher(filing).dispatch(
        CommandCall(OpenDatasetDraftPayload(dataset_name="email-tagging"), door=Door.API)
    )
    command_id = filed.accepted.command_id
    owner = workspace(_who("owner-1"))
    assert read_command(owner, JobRegistry.attach(owner.jobs_dir), command_id).status == "completed", (
        "an owner could not follow a command its delegate filed in its account"
    )
    stranger = workspace(_who("stranger-1"))
    with pytest.raises(NotFoundError):
        read_command(stranger, JobRegistry.attach(stranger.jobs_dir), command_id)


async def test_a_delegate_cannot_cancel_a_command_it_could_not_have_filed() -> None:
    owner = workspace(_who("owner-1"))
    minted = _command(MintCampaignPayload(dataset_name="d"), "2026-01-01T00:00:00Z", WORKSPACE_SUBJECT)
    owner.commands.append(minted)
    for held, refused in ((CAMPAIGN_RUN_CAP, True), (minted.kind.capability, False)):
        delegate = dataclasses.replace(
            _who("owner-1"),
            claims={"principal": "delegate-1", "delegated_by": "owner-1"},
            capabilities=frozenset({held}),
        )
        cancelling = CommandDispatcher(workspace(delegate)).dispatch(
            CommandCall(CancelPayload(command_id=minted.command_id), door=Door.API)
        )
        if refused:
            with pytest.raises(NotFoundError):
                await cancelling
        else:
            await cancelling
