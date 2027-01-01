"""A token is kept as its hash, served once, and acts only within its scopes
(`promptpotter/infrastructure/identity/tokens.py`)."""

import functools
from typing import Any, cast

import pytest
from factories import fact_root

from edges.security_world import _bearer, _minted, _sent, _TokenBox
from promptpotter.application import account, cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.infrastructure.identity.accounts import IdentityBundle, account_identity, identity_of_carrier
from promptpotter.infrastructure.identity.grants import grant_principal, revoke_principal
from promptpotter.infrastructure.identity.user_store import User, UserStore
from promptpotter.infrastructure.store.io import make_workspace
from promptpotter.infrastructure.store.root import tenant_workspace
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.main import app
from promptpotter.shared.identity import CAMPAIGN_CAP_BY_NAME, CAMPAIGN_STEP_CAP, Carrier, acting_principal


@pytest.mark.usefixtures("offline")
def test_a_bearer_reads_as_its_account_and_commands_only_within_its_scopes(token_box: _TokenBox) -> None:
    # A row is a door a bearer is refused as absent: past its scopes, and its account's tokens,
    # keys, terms or preferences whatever its scopes name, those acts being the account's session's.
    draft, preferences = {"dataset_name": "email-tagging"}, {"demo_mode_enabled": False}
    creating = _bearer(_minted(token_box.browser, "create")["secret"])
    stepping = _bearer(_minted(token_box.browser, "step")["secret"])
    every = _bearer(_minted(token_box.browser, *CAMPAIGN_CAP_BY_NAME)["secret"])
    me = creating.get("/api/v1/auth/me")
    assert me.status_code == 200 and me.json()["user_id"] == token_box.writer.user_id, (
        "a bearer read as some other account"
    )
    assert _sent(creating, CommandKind.OPEN_DATASET_DRAFT, draft).status_code == 200, (
        "a bearer was refused a command its scope names"
    )
    for bearer, kind, payload in (
        (stepping, CommandKind.OPEN_DATASET_DRAFT, draft),
        (every, CommandKind.MINT_API_TOKEN, {"name": "again", "scopes": ["step"]}),
        (every, CommandKind.REVOKE_API_TOKEN, {"token_id": "x"}),
        (every, CommandKind.SET_API_KEY, {"key": "openai", "secret": "sk-x"}),
        (every, CommandKind.ACCEPT_TERMS, {"version": TERMS_VERSION}),
        (every, CommandKind.SET_USER_SETTINGS, preferences),
    ):
        assert _sent(bearer, kind, payload).status_code == 404, f"a bearer pressed {kind}"
    assert every.get("/api/v1/auth/api-tokens").status_code == 404, "a bearer read its account's tokens"
    owned = _sent(token_box.browser, CommandKind.SET_USER_SETTINGS, preferences)
    assert owned.status_code == 200, "the account's own session was refused its own act"


async def test_a_revoked_token_or_one_of_a_revoked_sub_principal_acts_on_nothing_and_its_stream_ends(
    token_box: _TokenBox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A token revoked, one minted while its account was its own, and one minted while it acted in its
    # delegator's: the grant read after it is what the bearer stands on. Each stream ends within a tick.
    bundle = cast(IdentityBundle, app.state.identity_bundle)
    paths, writer = token_box.paths, token_box.writer
    monkeypatch.setattr(cycle_reads, "_FEED_FLOOR_S", 0)

    def tenant_of(acted: Any) -> object:
        return acted.json().get("tenant_id") if acted.status_code == 200 else acted.status_code

    def revoke(minted: dict[str, Any]) -> None:
        revoked = _sent(token_box.browser, CommandKind.REVOKE_API_TOKEN, {"token_id": minted["token"]["id"]})
        assert revoked.status_code == 202, revoked.text

    def ungrant(_: dict[str, Any]) -> None:
        grant_principal(
            paths.grants,
            sub_principal_user_id=writer.user_id,
            delegated_by_user_id="",
            capabilities=frozenset(),
            note="revoked",
            actor="host",
            audit_path=paths.grants_audit,
        )

    def ungrant_delegate(_: dict[str, Any]) -> None:
        revoke_principal(paths.grants, sub_principal_user_id=writer.user_id, actor="h", audit_path=paths.grants_audit)

    def delegated(_: str) -> dict[str, Any]:
        make_workspace(tenant_workspace(paths.projects_root, "owner-9"))
        UserStore(tenant_workspace(paths.projects_root, "owner-9")).save(
            User(user_id="owner-9", tenant_id="owner-9", email="owner-9@x.com", created_at="2026")
        )
        grant_principal(
            paths.grants,
            sub_principal_user_id=writer.user_id,
            delegated_by_user_id="owner-9",
            capabilities=frozenset({CAMPAIGN_STEP_CAP}),
            note="",
            actor="h",
            audit_path=paths.grants_audit,
        )
        delegate = account_identity(writer, paths)
        assert acting_principal(delegate).id != delegate.user_id, "guard: not a delegate"
        theirs = build_stores(delegate, root=fact_root())
        minted = account.mint_token(theirs, "ci", account.token_scopes(theirs, ["step"])).model_dump()
        assert tenant_of(_bearer(minted["secret"]).get("/api/v1/auth/me")) == "owner-9", (
            "a delegate's token did not act in its delegator's account"
        )
        return minted

    own = functools.partial(_minted, token_box.browser)
    for cut_off, mint, scope, kind, payload, acted_as in (
        (revoke, own, "step", None, None, 401),
        (ungrant, own, "create", CommandKind.OPEN_DATASET_DRAFT, {"dataset_name": "email-tagging"}, 404),
        # Its grant gone, a delegate's token reads as its own account, as its session does.
        (ungrant_delegate, delegated, "step", None, None, "writer-1"),
    ):
        minted = mint(scope)
        carrier = Carrier("bearer", minted["secret"])
        opened = identity_of_carrier(carrier, bundle)
        assert opened is not None
        feed = cycle_reads.feed_frames(Caller(build_stores(opened, root=fact_root()), signing=bundle, carrier=carrier))
        await anext(feed)
        cut_off(minted)
        bearer = _bearer(minted["secret"])
        acted = bearer.get("/api/v1/auth/me") if kind is None else _sent(bearer, kind, payload or {})
        assert tenant_of(acted) == acted_as, f"a token {cut_off.__name__}d still acted: {tenant_of(acted)}"
        left = [frame async for frame in feed]
        assert len(left) < 8, f"a token {cut_off.__name__}d kept its stream past its tick"
