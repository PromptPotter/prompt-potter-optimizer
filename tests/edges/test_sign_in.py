"""A sign-in is honoured only where it started and only where the account's trail records it, its notice is filed
without its address, and the host's first takes the terminal's account
(`promptpotter/presentation/api/routers/auth.py`, `promptpotter/infrastructure/identity/oidc.py`)."""

import asyncio
import base64
import json
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple, override

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from factories import fact_root, workspace
from fastapi import BackgroundTasks, FastAPI, Request
from offline_world import Router
from world import World

from edges.factories import run_holding
from promptpotter.application import account, browser_sign_in
from promptpotter.application.browser_sign_in import claim_box
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.job import ScoringPass
from promptpotter.infrastructure.identity.accounts import IdentityBundle, host_user_id, identity_of_session
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.identity.oidc import (
    GOOGLE_ISSUER,
    GoogleProviderClient,
    JWKSCache,
    OIDCProviderConfig,
    OIDCSessionStore,
    ProviderConfigBundle,
    ProviderIdentity,
    SessionData,
)
from promptpotter.infrastructure.outbound import filed_notices
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_json, write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.presentation.api.routers import auth
from promptpotter.shared.identity import IdentityContext
from promptpotter.shared.measurement_context import MeasurementRole


def minted_dataset(stores: Stores, campaign: Campaign) -> None:
    """The definition *campaign* was minted from, naming the connector it froze: every run and
    pass on it reads it first (`admission.py::refuse_campaign`)."""
    write_yaml(
        stores.tenant_datasets.dataset_dir(campaign.dataset_name) / DEFINITION_FILE,
        {"pipeline": {"connector": campaign.connector}},
    )


@pytest.mark.usefixtures("offline")
def test_the_hosts_first_sign_in_takes_the_terminals_account_in_one_act_or_asks_again(
    monkeypatch: pytest.MonkeyPatch, offline: Router, tmp_path: Path
) -> None:
    # Refused while both directories stand, a run holds a cycle there or a pass is registered on one (bl4.B4).
    monkeypatch.setattr(settings_mod.settings, "HOST_ADMIN_EMAIL", "owner-9@x.com")
    projects = fact_root().projects_root
    terminal = workspace()
    UserStore(terminal.campaigns.workspace).save(
        User(user_id="default", tenant_id="default", created_at="2026-01-01T00:00:00Z")
    )
    live = asyncio.run(World(terminal, offline, tmp_path).minted())
    producer = run_holding(terminal, live)
    (projects / "owner-9").mkdir(parents=True)

    def claim() -> str | None:
        with claim_box(fact_root(), user_id="owner-9", email="owner-9@x.com") as refused:
            return refused

    assert claim() is not None and (projects / "default").is_dir(), "a claim merged two accounts"
    (projects / "owner-9").rmdir()
    assert claim() is not None and (projects / "default").is_dir(), "a claim moved a live run"
    JobRegistry.attach(terminal.jobs_dir).release(producer)
    minted_dataset(terminal, terminal.campaigns.campaign(live.campaign_id))
    scoring = request_jobs(
        stores=terminal,
        job_registry=JobRegistry(terminal.jobs_dir, capacity=1),
        holder=ScoringPass(MeasurementRole.BENCH),
        hop=live,
    )
    assert claim() is not None and (projects / "default").is_dir(), "a claim moved a tree a pass scores"
    JobRegistry.attach(terminal.jobs_dir).release(scoring.jobs[0].job_id)
    assert host_user_id(projects) is None, "a refused claim named a host"
    assert claim() is None and (projects / "owner-9" / "campaigns" / live.campaign_id).is_dir()
    assert host_user_id(projects) == "owner-9", "the claimed account is not the declared host"


def _cookies(response: Any) -> dict[str, str]:
    return {
        name: value.split(";", 1)[0]
        for name, _, value in (header.partition("=") for header in response.headers.getlist("set-cookie"))
    }


class _Oidc(NamedTuple):
    projects: Path
    paths: IdentityPaths
    sessions: OIDCSessionStore
    bundle: IdentityBundle
    browser: Callable[[dict[str, str]], Request]


@pytest.fixture
def oidc() -> _Oidc:
    """Google sign-in under the fact's home, its provider redeeming every code as Ada."""
    projects = fact_root().projects_root

    class Answering(GoogleProviderClient):
        @override
        async def exchange_code(self, *, code: str, nonce: str) -> ProviderIdentity:
            return ProviderIdentity(
                issuer="https://accounts.example", subject="s1", email="Ada@x.com", provider="google"
            )

    paths = IdentityPaths(fact_root().projects_root)
    sessions = OIDCSessionStore(paths.sessions_dir)
    google = OIDCProviderConfig(client_id="c", client_secret="the-old-secret", redirect_uri="https://r")
    write_json(paths.provider_config, {"google": google.model_dump(mode="json")})
    bundle = IdentityBundle(
        paths=paths,
        config=ProviderConfigBundle(google=google, github=None),
        session_store=sessions,
        jwks_cache=JWKSCache(),
        clients={"google": Answering(google, JWKSCache())},
    )
    app = FastAPI()
    app.state.root, app.state.identity_bundle = fact_root(), bundle

    def browser(cookies: dict[str, str]) -> Request:
        held = "; ".join(f"{name}={value}" for name, value in cookies.items())
        return Request(
            {
                "type": "http",
                "app": app,
                "scheme": "https",
                "server": ("testserver", 443),
                "path": "/auth/callback/google",
                "query_string": b"state=st&code=co",
                "headers": [(b"cookie", held.encode())] if held else [],
            }
        )

    return _Oidc(projects, paths, sessions, bundle, browser)


class _SignedIn(NamedTuple):
    request: Request
    set_by_sign_in: dict[str, str]
    session: SessionData
    identity: IdentityContext
    stores: Stores


@pytest.fixture
async def ada_signed_in(oidc: _Oidc) -> _SignedIn:
    """Ada signed in through her browser's own flow, her terms accepted."""
    _, _, sessions, bundle, browser = oidc
    request = browser({auth.OAUTH_FLOW_COOKIE_NAME: "google.st.n"})
    welcomed = await auth.callback(request, BackgroundTasks(), "google")
    set_by_sign_in = _cookies(welcomed)
    assert set_by_sign_in[auth.OAUTH_FLOW_COOKIE_NAME] in ('""', ""), "a used flow stayed replayable"
    session = sessions.read(set_by_sign_in[SESSION_COOKIE_NAME])
    assert session is not None
    identity = identity_of_session(session, bundle)
    stores = workspace(identity)
    account.accept_terms(stores, TERMS_VERSION)
    return _SignedIn(request, set_by_sign_in, session, identity, stores)


async def test_a_callback_is_honoured_only_in_the_browser_that_started_its_flow(offline: Router, oidc: _Oidc) -> None:
    # Login CSRF, and an id token naming several audiences signs in only where we are its party (`azp`). The real
    # Google client behind the callback, its token endpoint and JWKS the world's.
    _, paths, _, bundle, browser = oidc
    assert bundle.config.google is not None
    bundle.clients = {"google": GoogleProviderClient(bundle.config.google, bundle.jwks_cache)}
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    numbers = key.public_key().public_numbers()

    def b64(raw: bytes) -> str:
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

    def word(n: int) -> str:
        return b64(n.to_bytes((n.bit_length() + 7) // 8, "big"))

    jwk = {"kty": "RSA", "kid": "k", "n": word(numbers.n), "e": word(numbers.e)}
    offline.token_endpoints["www.googleapis.com/oauth2/v3/certs"] = (200, {"keys": [jwk]})
    ours = {auth.OAUTH_FLOW_COOKIE_NAME: "google.st.n"}
    for started, azp, signed_in, why in (
        ({}, "c", False, "a callback with no flow of this browser's behind it signed someone in"),
        ({auth.OAUTH_FLOW_COOKIE_NAME: "google.other.n"}, "c", False, "another flow's state signed this browser in"),
        ({auth.OAUTH_FLOW_COOKIE_NAME: "github.st.n"}, "c", False, "a flow started at one provider closed at another"),
        (ours, "other", False, "a token minted for another party signed this browser in"),
        (ours, "c", True, "guard: a token minted for us signed no one in"),
    ):
        claims: dict[str, object] = {"iss": GOOGLE_ISSUER, "aud": ["c", "other"], "azp": azp}
        claims |= {"sub": "s1", "exp": int(time.time()) + 600, "nonce": "n"}
        head = b64(json.dumps({"alg": "RS256", "kid": "k"}).encode())
        body = f"{head}.{b64(json.dumps(claims).encode())}"
        signature = key.sign(body.encode(), padding.PKCS1v15(), hashes.SHA256())
        offline.token_endpoints["oauth2.googleapis.com/token"] = (200, {"id_token": f"{body}.{b64(signature)}"})
        answer = await auth.callback(browser(started), BackgroundTasks(), "google")
        assert (SESSION_COOKIE_NAME in _cookies(answer)) is signed_in, why
        assert paths.sessions_dir.exists() is signed_in, f"{why}: a refused flow left a session"


async def test_an_arrivals_notice_is_filed_under_its_account_and_holds_no_address(oidc: _Oidc) -> None:
    # A privacy loss: the notice log outlives the account, so an address filed in it would outlive the deletion.
    ring = BackgroundTasks()
    await auth.callback(oidc.browser({auth.OAUTH_FLOW_COOKIE_NAME: "google.st.n"}), ring, "google")
    await ring()
    filed = filed_notices(fact_root())
    assert filed[-1].about and not [notice.text for notice in filed if "@" in notice.text], filed


async def test_a_sign_in_the_trail_cannot_record_is_refused_and_leaves_no_session(
    monkeypatch: pytest.MonkeyPatch, oidc: _Oidc, ada_signed_in: _SignedIn
) -> None:
    paths, request = oidc.paths, ada_signed_in.request

    def unrecordable(_: object, **__: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(browser_sign_in, "sign_in", unrecordable)
    open_sessions = sorted(paths.sessions_dir.iterdir())
    unrecorded = await auth.callback(request, BackgroundTasks(), "google")
    assert SESSION_COOKIE_NAME not in _cookies(unrecorded), "a sign-in the trail could not record went through"
    assert sorted(paths.sessions_dir.iterdir()) == open_sessions, "a refused sign-in left a session"
