"""A token is kept as its hash, served once, and acts only within its scopes
(`promptpotter/infrastructure/identity/tokens.py`)."""

import dataclasses
import hashlib
import json
import uuid
from pathlib import Path
from typing import Any, cast

import pytest
from factories import fact_root
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

from edges.security_world import _bearer, _minted, _sent, _SignUp, _TokenBox
from promptpotter.application import account, cycle_reads
from promptpotter.application.caller import Caller
from promptpotter.config import settings as settings_mod
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.job import LaunchCommand
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.identity import bulletin_board
from promptpotter.infrastructure.identity.accounts import IdentityBundle, build_identity_bundle, identity_of_carrier
from promptpotter.infrastructure.identity.bulletin_board import read_board
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    block_email,
    grant_principal,
    list_blocked,
    list_grants,
    revoke_principal,
    unblock_email,
)
from promptpotter.infrastructure.identity.tokens import MAX_LIVE_TOKENS, drop_account, mint_token, token_of
from promptpotter.infrastructure.store.io import write_json
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.infrastructure.store.wallet_store import ChargeBook, GrantStore
from promptpotter.main import app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.shared.errors import PayloadInvalidError
from promptpotter.shared.identity import CAMPAIGN_CAP_BY_NAME, CAMPAIGN_STEP_CAP, Asker, Carrier

pytestmark = pytest.mark.usefixtures("served_home")


def test_a_token_is_kept_as_its_hash_and_served_once_and_never_outranks_its_account(token_box: _TokenBox) -> None:
    paths, _, writer, browser = token_box
    minted = _minted(browser, "step", "run")
    secret = minted["secret"]
    assert secret.startswith("pp_") and secret not in paths.tokens.read_text(), "a token's text was kept at rest"
    listed = browser.post(
        f"/api/v1/commands/{CommandKind.LIST_API_TOKENS}", json={}, headers={"Idempotency-Key": uuid.uuid4().hex}
    )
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
        (every, CommandKind.LIST_API_TOKENS, {}),
        (every, CommandKind.REVOKE_API_TOKEN, {"token_id": "x"}),
        (every, CommandKind.SET_API_KEY, {"provider": "openai", "secret": "sk-x"}),
        (every, CommandKind.ACCEPT_TERMS, {"version": TERMS_VERSION}),
        (every, CommandKind.SET_USER_SETTINGS, preferences),
    ):
        assert _sent(bearer, kind, payload).status_code == 404, f"a bearer pressed {kind}"
    owned = _sent(token_box.browser, CommandKind.SET_USER_SETTINGS, preferences)
    assert owned.status_code == 200, "the account's own session was refused its own act"


@pytest.mark.usefixtures("offline")
def test_a_command_a_bearer_filed_reads_back_under_its_token(token_box: _TokenBox) -> None:
    minted = _minted(token_box.browser, "create")
    read = []
    for client in (_bearer(minted["secret"]), token_box.browser):
        command_id = uuid.uuid4().hex
        filed = client.post(
            f"/api/v1/commands/{CommandKind.OPEN_DATASET_DRAFT}",
            json={"dataset_name": "email-tagging"},
            headers={"Idempotency-Key": command_id, "Command-Id": command_id},
        )
        assert filed.status_code == 200, filed.text
        read.append(token_box.browser.get(f"/api/v1/commands/{command_id}").json()["token_id"])
    assert read == [minted["token"]["id"], None], "a bearer's act read as its account's own"


@pytest.mark.usefixtures("offline")
def test_a_malformed_draft_name_is_refused_at_the_payload(token_box: _TokenBox) -> None:
    # A name the mint would refuse never reaches the store as a draft's.
    for name in ("../email-tagging", "Email Tagging", "email-tagging/"):
        sent = _sent(token_box.browser, CommandKind.OPEN_DATASET_DRAFT, {"dataset_name": name})
        assert sent.status_code == 422, f"{name!r} opened a draft: {sent.status_code}"


def test_a_mint_past_an_accounts_live_tokens_is_refused_naming_the_revoke(token_box: _TokenBox) -> None:
    live = [_minted(token_box.browser, "step") for _ in range(MAX_LIVE_TOKENS)]
    past = _sent(token_box.browser, CommandKind.MINT_API_TOKEN, {"name": "ci", "scopes": ["step"]})
    assert past.json()["code"] == "tokens_full", "an account minted past its live tokens"
    assert {act.get("kind") for act in past.json()["next_acts"]} == {"revoke-api-token"}
    revoked = _sent(token_box.browser, CommandKind.REVOKE_API_TOKEN, {"token_id": live[0]["token"]["id"]})
    assert revoked.status_code == 202, revoked.text
    _minted(token_box.browser, "step")


async def test_a_revoked_token_or_one_of_a_revoked_sub_principal_acts_on_nothing_and_its_stream_ends(
    token_box: _TokenBox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A token revoked, and one minted while its account was its own: the grant read after it is
    # what the bearer stands on. Either stream ends within a tick.
    bundle = cast(IdentityBundle, app.state.identity_bundle)
    monkeypatch.setattr(cycle_reads, "_FEED_TICK_S", 0)

    def revoke(minted: dict[str, Any]) -> None:
        revoked = _sent(token_box.browser, CommandKind.REVOKE_API_TOKEN, {"token_id": minted["token"]["id"]})
        assert revoked.status_code == 202, revoked.text

    def ungrant(_: dict[str, Any]) -> None:
        grant_principal(
            token_box.paths.grants,
            sub_principal_user_id=token_box.writer.user_id,
            delegated_by_user_id="",
            capabilities=frozenset(),
            note="revoked",
            actor="host",
            audit_path=token_box.paths.grants_audit,
        )

    for cut_off, scope, kind, payload, status in (
        (revoke, "step", None, None, 401),
        (ungrant, "create", CommandKind.OPEN_DATASET_DRAFT, {"dataset_name": "email-tagging"}, 404),
    ):
        minted = _minted(token_box.browser, scope)
        carrier = Carrier("bearer", minted["secret"])
        opened = identity_of_carrier(carrier, bundle)
        assert opened is not None
        feed = cycle_reads.feed_frames(Caller(build_stores(opened, root=fact_root()), signing=bundle, carrier=carrier))
        await anext(feed)
        cut_off(minted)
        bearer = _bearer(minted["secret"])
        acted = bearer.get("/api/v1/auth/me") if kind is None else _sent(bearer, kind, payload or {})
        assert acted.status_code == status, f"a token {cut_off.__name__}d still acted"
        left = [frame async for frame in feed]
        assert len(left) < 8, f"a token {cut_off.__name__}d kept its stream past its tick"


def test_a_grants_file_that_does_not_load_or_a_grant_onto_no_account_holds_no_campaign_rung(
    token_box: _TokenBox,
) -> None:
    # A DENIED sub-principal under a truncated file, then a grant onto an account never opened.
    paths, _, writer, browser = token_box

    def granted(by: str) -> None:
        write_json(paths.grants, {"grants": {writer.user_id: {"delegated_by": by, "capabilities": [], "note": ""}}})

    def campaign_rungs() -> list[str]:
        me = browser.get("/api/v1/auth/me")
        held = me.json().get("capabilities", []) if me.status_code == 200 else []
        return [cap for cap in held if cap.startswith("campaign.")]

    granted("")
    paths.grants.write_bytes(paths.grants.read_bytes()[:20])
    assert campaign_rungs() == [], "a grants file that did not load let a denied grant act"
    granted("never-opened")
    assert campaign_rungs() == [], "a grant onto no standing account acted"


def test_a_tokens_row_that_does_not_load_refuses_its_own_bearer_alone_and_a_rewrite_keeps_it(
    token_box: _TokenBox,
) -> None:
    torn, whole = (_minted(token_box.browser, "step") for _ in range(2))
    rows = json.loads(token_box.paths.tokens.read_text())["tokens"]
    (digest,) = [d for d, row in rows.items() if row["id"] == torn["token"]["id"]]
    rows[digest] = {**rows[digest], "scopes": ["admin"]}
    write_json(token_box.paths.tokens, {"tokens": rows})
    for secret, status in ((whole["secret"], 200), (torn["secret"], 401)):
        assert _bearer(secret).get("/api/v1/auth/me").status_code == status, (
            "one torn token row decided another bearer's answer"
        )
    _minted(token_box.browser, "step")
    kept = json.loads(token_box.paths.tokens.read_text())["tokens"][digest]
    assert kept == rows[digest], "a rewrite dropped or changed a row that does not load"


def test_an_identity_document_the_base_wrote_loads_and_an_edit_and_its_undo_restore_its_bytes(tmp_path: Path) -> None:
    # Who an account is survives every build: each document as x24's landing (2026-12-04) wrote it.
    at, secret, digest = "2026-12-01T00:00:00Z", "pp_" + "p" * 43, hashlib.sha256(b"pp_" + b"p" * 43).hexdigest()
    caps = [CAMPAIGN_STEP_CAP]
    paths, grant = IdentityPaths(tmp_path / "projects"), GrantStore(tmp_path / "account")
    token = {"id": "t1", "user_id": "u1", "name": "ci", "scopes": caps, "created_at": at, "revoked_at": None}
    base = {
        grant.path: {"face": {"usd": 5.0, "tokens": 1000}, "granted_at": at},
        paths.grants: {"grants": {"sub": {"delegated_by": "owner", "capabilities": caps, "note": "n"}}},
        paths.blocklist: {"emails": ["a@x.io"]},
        paths.tokens: {"tokens": {digest: token}},
        paths.bulletins: {
            "bulletins": [{"id": "b1", "posted_at": at, "text": "hi", "pops_up": True}],
            "dismissed": {"u1": ["b1"]},
        },
    }
    for path, held in base.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(held, indent=2), encoding="utf-8")
    coupon, bearer = grant.load(), token_of(paths.tokens, secret)
    assert coupon is not None and coupon.granted_at == at, "a base coupon grant did not load"
    assert list_grants(paths.grants)["sub"].delegated_by == "owner", "a base grant did not load"
    assert list_blocked(paths.blocklist) == ["a@x.io"], "a base block did not load"
    assert bearer is not None and bearer.id == "t1", "a base token no longer names its bearer"
    assert read_board(paths.bulletins).dismissed == {"u1": ("b1",)}, "a base dismissal did not load"
    log = tmp_path / "audit.jsonl"
    ChargeBook(tmp_path / "account").grant(Budget(usd=5.0, tokens=1000), afresh=False, opened_at="2000")
    grant_principal(paths.grants, sub_principal_user_id="sub2", delegated_by_user_id="owner", capabilities=frozenset(), note="", actor="op", audit_path=log)  # fmt: skip
    revoke_principal(paths.grants, sub_principal_user_id="sub2", actor="op", audit_path=log)
    block_email(paths.blocklist, "b@x.io", actor="op", audit_path=log)
    unblock_email(paths.blocklist, "b@x.io", actor="op", audit_path=log)
    mint_token(paths.tokens, user_id="u2", name="ci", scopes=frozenset(caps))
    drop_account(paths.tokens, "u2")
    posted = bulletin_board.post(paths.bulletins, text="x", pops_up=False)
    bulletin_board.withdraw(paths.bulletins, bulletin_id=posted.id)
    for path, held in base.items():
        assert path.read_text(encoding="utf-8") == json.dumps(held, indent=2), f"{path.name} moved its bytes"


@pytest.mark.usefixtures("token_box")
def test_a_bearer_and_a_delegate_resolve_on_the_install_their_bundle_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # An install off the default data root: its accounts, not the default's, are who a bearer is.
    install = IdentityPaths(tmp_path / "elsewhere" / "projects")
    monkeypatch.setattr(app.state, "identity_bundle", build_identity_bundle(install))
    for who in ("owner-2", "sub-2"):
        UserStore(tenant_workspace(install.projects_root, who)).save(
            User(user_id=who, tenant_id=who, email=f"{who}@x.com", created_at="2026")
        )
    tokens = {who: mint_token(install.tokens, user_id=who, name="ci", scopes=frozenset({CAMPAIGN_STEP_CAP}))[0] for who in ("owner-2", "sub-2")}  # fmt: skip
    write_json(install.grants, {"grants": {"sub-2": {"delegated_by": "owner-2", "capabilities": [CAMPAIGN_STEP_CAP], "note": ""}}})  # fmt: skip
    for who, tenant in (("owner-2", "owner-2"), ("sub-2", "owner-2")):
        me = _bearer(tokens[who]).get("/api/v1/auth/me")
        assert (me.status_code, me.json().get("tenant_id")) == (200, tenant), (
            f"{who}'s bearer read another install's accounts"
        )
        assert CAMPAIGN_STEP_CAP in me.json()["capabilities"], f"{who} lost its grant"


def test_no_launchs_box_line_holds_the_credential_its_caller_came_by(token_box: _TokenBox) -> None:
    secret = _minted(token_box.browser, "step")["secret"]
    bundle = cast(IdentityBundle, app.state.identity_bundle)
    on_disk: TypeAdapter[LaunchCommand] = TypeAdapter(LaunchCommand)
    for carrier in (Carrier("bearer", secret), Carrier("cookie", token_box.session_id)):
        identity = identity_of_carrier(carrier, bundle)
        assert identity is not None and identity.carried_by == carrier.kind
        filed = on_disk.dump_json(LaunchCommand("c", Asker.of(identity), Door.API)).decode()
        assert carrier.key not in filed, f"a launch's box line carried its caller's {carrier.kind}"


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
