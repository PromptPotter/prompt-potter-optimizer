"""A delegate acts in its delegator's tenant on its grant alone (`promptpotter/infrastructure/identity/grants.py`)."""

import functools
import hashlib
import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from edges.security_world import _session_of
from promptpotter.application import account
from promptpotter.config import settings as settings_mod
from promptpotter.infrastructure.identity.accounts import IdentityBundle, build_identity_bundle, identity_of_session
from promptpotter.infrastructure.identity.bulletin_board import read_board
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    block_email,
    check_blocklist,
    grant_principal,
    list_blocked,
    list_grants,
    read_grant,
    revoke_principal,
    unblock_email,
)
from promptpotter.infrastructure.identity.oidc import load_provider_config
from promptpotter.infrastructure.identity.tokens import token_of
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import USER_FILE, User, UserStore
from promptpotter.infrastructure.store.wallet_store import GrantStore
from promptpotter.shared.errors import FileUnreadableError
from promptpotter.shared.identity import (
    ACCOUNT_KEYS_CAP,
    CAMPAIGN_BUDGET_CAP,
    CAMPAIGN_STEP_CAP,
    OWNER_COMMAND_CAPABILITIES,
    acting_principal,
)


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
    # The read walks one level, so a delegator granted as a sub-principal, or a delegate granting
    # onward, would chain its delegates past the owner set (bl4.B8): never filed.
    for sub, by in (("sub-2", "sub-1"), ("owner-9", "boss-1"), ("owner-9", "owner-9")):
        with pytest.raises(ValueError):
            grant(sub, by, frozenset({CAMPAIGN_STEP_CAP}))
        assert read_grant(grants, sub) is None, f"{sub} by {by} was granted"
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


def test_an_identity_file_that_does_not_validate_admits_nobody_and_no_edit_overwrites_it(
    delegation: _Delegation, tmp_path: Path
) -> None:
    # The grants refuse whoever signs in, the blocklist blocks everyone (empty is not absent), and
    # the provider config refuses to load without its secret in the refusal: the box's fault.
    paths, grants, audit, signed_in, grant = delegation
    blocks = paths.blocklist
    # Who an account is survives every build: each document as x24's landing (2026-12-04) wrote it loads.
    at, secret, digest = "2026-12-01T00:00:00Z", "pp_" + "p" * 43, hashlib.sha256(b"pp_" + b"p" * 43).hexdigest()
    coupon = GrantStore(tmp_path / "account")
    token = {"id": "t1", "user_id": "u1", "name": "ci", "scopes": [CAMPAIGN_STEP_CAP], "created_at": at, "revoked_at": None}  # fmt: skip
    base = {
        coupon.path: {"face": {"usd": 5.0, "tokens": 1000}, "granted_at": at},
        grants: {"grants": {"sub": {"delegated_by": "owner", "capabilities": [CAMPAIGN_STEP_CAP], "note": "n"}}},
        blocks: {"emails": ["a@x.io"]},
        paths.tokens: {"tokens": {digest: token}},
        paths.bulletins: {
            "bulletins": [{"id": "b1", "posted_at": at, "text": "hi", "pops_up": True}],
            "dismissed": {"u1": ["b1"]},
        },
    }
    for path, held in base.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(held, indent=2), encoding="utf-8")
    loaded, bearer = coupon.load(), token_of(paths.tokens, secret)
    assert loaded is not None and loaded.granted_at == at, "a base coupon grant did not load"
    assert list_grants(grants)["sub"].delegated_by == "owner", "a base grant did not load"
    assert list_blocked(blocks) == ["a@x.io"], "a base block did not load"
    assert bearer is not None and bearer.id == "t1", "a base token no longer names its bearer"
    assert read_board(paths.bulletins).dismissed == {"u1": ("b1",)}, "a base dismissal did not load"
    # A grant onto no standing account holds no rung, and nor does one under a grants file cut mid-write.
    assert identity_of_session(_session_of("sub"), signed_in).capabilities == frozenset(), (
        "a grant onto no standing account acted"
    )
    grants.write_bytes(grants.read_bytes()[:20])
    with pytest.raises(FileUnreadableError):
        identity_of_session(_session_of("sub"), signed_in)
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
    client = {"client_id": "c", "client_secret": ["the-secret"], "redirect_uri": "r"}
    configs: tuple[dict[str, Any], ...] = ({"google": client}, {"okta": {}})
    for config in configs:
        write_json(paths.provider_config, config)
        with pytest.raises(FileUnreadableError) as refused:
            load_provider_config(paths.provider_config)
        assert "the-secret" not in str(refused.value), "an oidc.json refusal leaked the secret"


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
