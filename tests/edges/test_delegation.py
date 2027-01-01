"""A delegate acts in its delegator's tenant on its grant alone (`promptpotter/infrastructure/identity/grants.py`)."""

import functools
import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from edges.security_world import _session_of
from promptpotter.infrastructure.identity.accounts import IdentityBundle, build_identity_bundle, identity_of_session
from promptpotter.infrastructure.identity.bulletin_board import read_board
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    check_blocklist,
    grant_principal,
    list_blocked,
    list_grants,
    read_grant,
    revoke_principal,
    set_blocked,
)
from promptpotter.infrastructure.identity.oidc import load_provider_config
from promptpotter.infrastructure.identity.tokens import token_of
from promptpotter.infrastructure.identity.user_store import User, UserStore
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.root import tenant_workspace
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
    signed_in: IdentityBundle
    grant: Callable[[str, str, frozenset[str]], None]


@pytest.fixture
def delegation(tmp_path: Path) -> _Delegation:
    """The identity files under *tmp_path*, the sign-in reading them, and owner-9's grant."""
    grant_paths = IdentityPaths(tmp_path / "projects")

    def grant(sub: str, by: str, caps: frozenset[str]) -> None:
        grant_principal(grant_paths, sub, delegated_by_user_id=by, capabilities=caps, actor="owner-9")

    return _Delegation(grant_paths, build_identity_bundle(grant_paths), grant)


def test_a_delegate_acts_in_its_delegators_tenant_on_its_grant_clamped_to_the_owner_set(
    delegation: _Delegation,
) -> None:
    # Read at sign-in, never at the grant: a hand-edited over-grant, the account's keys (bl4.B6),
    # a grant naming no delegator, a revoked one, a blocked delegator (bl4.B7), and the host's
    # delegate, which is not the host (bl4.B1).
    grant_paths, signed_in, grant = delegation
    grants = grant_paths.grants
    UserStore(tenant_workspace(grant_paths.projects_root, "default")).save(
        User(user_id="default", tenant_id="default", email="default@x.com", created_at="2026")
    )
    grant("sub-1", "default", frozenset({CAMPAIGN_STEP_CAP, "admin.super", "datasets.read"}))
    grant("sub-keys", "default", frozenset({CAMPAIGN_BUDGET_CAP, ACCOUNT_KEYS_CAP}))
    grant("sub-3", "default", frozenset({CAMPAIGN_STEP_CAP}))
    assert revoke_principal(grant_paths, "sub-3", actor="owner-9")
    # The read walks one level, so a delegator granted as a sub-principal, or a delegate granting
    # onward, would chain its delegates past the owner set (bl4.B8): never filed.
    for sub, by in (("sub-2", "sub-1"), ("default", "boss-1"), ("default", "default")):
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
        ("sub-1", ("sub-1", "default", step, False)),
        ("sub-keys", ("sub-keys", "default", frozenset({CAMPAIGN_BUDGET_CAP}), False)),
        ("sub-2", ("sub-2", "sub-2", frozenset(), False)),
        ("sub-3", ("sub-3", "sub-3", OWNER_COMMAND_CAPABILITIES, False)),
        ("default", ("default", "default", OWNER_COMMAND_CAPABILITIES, True)),
    ):
        assert signed(who) == read, f"{who} signed in as {signed(who)}"
    set_blocked(grant_paths, "default@x.com", blocked=True, actor="h")
    cut_off = identity_of_session(_session_of("sub-1"), signed_in)
    assert (cut_off.access_state, cut_off.capabilities) == ("blocked", frozenset()), (
        "a blocked delegator's delegate still acted"
    )


def test_an_identity_file_that_does_not_validate_admits_nobody_and_no_edit_overwrites_it(
    delegation: _Delegation,
) -> None:
    # The grants refuse whoever signs in, the blocklist blocks everyone (empty is not absent), and
    # the provider config refuses to load without its secret in the refusal: the box's fault.
    paths, signed_in, grant = delegation
    grants, blocks = paths.grants, paths.blocklist
    # Who an account is survives every build: each document as x24's landing (2026-12-04) wrote it loads.
    at, secret, digest = "2026-12-01T00:00:00Z", "pp_" + "p" * 43, hashlib.sha256(b"pp_" + b"p" * 43).hexdigest()
    token = {"id": "t1", "user_id": "u1", "name": "ci", "scopes": [CAMPAIGN_STEP_CAP], "created_at": at, "revoked_at": None}  # fmt: skip
    base = {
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
    bearer = token_of(paths.tokens, secret)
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
        (grants, lambda: revoke_principal(paths, "s", actor="o")),
        *((blocks, functools.partial(set_blocked, paths, "eve@x.com", blocked=b, actor="o")) for b in (True, False)),
    )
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
