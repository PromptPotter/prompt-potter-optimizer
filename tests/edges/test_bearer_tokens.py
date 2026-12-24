"""A token is kept as its hash, served once, and acts only within its scopes
(`promptpotter/infrastructure/identity/tokens.py`)."""

import dataclasses
import functools
from typing import Any, cast

import pytest
from factories import fact_root
from fastapi.testclient import TestClient

from edges.security_world import _bearer, _minted, _sent, _SignUp, _TokenBox
from promptpotter.application import account, cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.config import settings as settings_mod
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.infrastructure.identity.accounts import IdentityBundle, account_identity, identity_of_carrier
from promptpotter.infrastructure.identity.grants import grant_principal, revoke_principal
from promptpotter.infrastructure.identity.tokens import mint_token
from promptpotter.infrastructure.store.io import make_workspace
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.main import app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.identity import CAMPAIGN_CAP_BY_NAME, CAMPAIGN_STEP_CAP, Carrier, acting_principal


def test_a_token_is_kept_as_its_hash_and_served_once_and_never_outranks_its_account(token_box: _TokenBox) -> None:
    paths, _, writer, browser = token_box
    minted = _minted(browser, "step", "run")
    secret = minted["secret"]
    assert secret.startswith("pp_") and secret not in paths.tokens.read_text(), "a token's text was kept at rest"
    listed = browser.get("/api/v1/auth/api-tokens")
    assert secret not in listed.text, "a listing served a token's text again"
    assert [t["scopes"] for t in listed.json()["tokens"]] == [["run", "step"]]
    narrowed = dataclasses.replace(writer, capabilities=frozenset({CAMPAIGN_STEP_CAP}))
    with pytest.raises(PayloadInvalidError) as unheld:
        account.mint_token(build_stores(narrowed, root=fact_root()), "wide", ["step", "run"])
    assert unheld.value.code == "token_scope_unheld", "a mint outranked its account"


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
        (every, CommandKind.SET_API_KEY, {"provider": "openai", "secret": "sk-x"}),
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
        minted = account.mint_token(build_stores(delegate, root=fact_root()), "ci", ["step"]).model_dump()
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


async def test_a_hosts_token_is_refused_auth_on_or_off_and_two_credentials_at_once_are_refused(
    sign_up: _SignUp, token_box: _TokenBox, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, host_session = await sign_up.sign_in("root")
    assert host_session is not None
    host_browser = TestClient(app, cookies={SESSION_COOKIE_NAME: host_session})
    refused_mint = _sent(host_browser, CommandKind.MINT_API_TOKEN, {"name": "ci", "scopes": ["step"]})
    assert refused_mint.json()["code"] == "host_bearer_refused", "the host minted a token"
    # One minted past the door, as a row a store held before the mint refused: still refused.
    host_token, _ = mint_token(
        token_box.paths.tokens,
        user_id=cast(dict[str, str], host_browser.get("/api/v1/auth/me").json())["user_id"],
        name="ci",
        scopes=frozenset({CAMPAIGN_STEP_CAP}),
    )
    for auth_mode in ("on", "off"):
        monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", auth_mode)
        refused = _bearer(host_token).get("/api/v1/auth/me")
        assert (refused.status_code, refused.json()["code"]) == (401, "host_bearer_refused"), (
            f"a host's bearer was let in with auth {auth_mode}"
        )
    monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", "on")
    doubled = TestClient(
        app,
        cookies={SESSION_COOKIE_NAME: token_box.session_id},
        headers={"Authorization": f"Bearer {_minted(token_box.browser, 'step')['secret']}"},
    ).get("/api/v1/auth/me")
    assert (doubled.status_code, doubled.json()["code"]) == (401, "credentials_doubled")
