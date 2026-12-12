"""A sign-in is honoured only where it started, and the account's trail holds its acts in order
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

from edges.factories import minted_inner_tree, run_holding
from edges.security_world import _command
from promptpotter.application import account, browser_sign_in, health
from promptpotter.application.browser_sign_in import claim_box
from promptpotter.application.jobs.launcher.admission import request_jobs
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.connectors import termnorm
from promptpotter.domain.campaign import Campaign
from promptpotter.domain.command_events import WORKSPACE_SUBJECT
from promptpotter.domain.command_payloads import MintCampaignPayload, StartRunPayload
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.job import ScoringPass
from promptpotter.domain.phases import PauseCause, StopReason
from promptpotter.domain.records.run_phase import RunPhaseRecord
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
from promptpotter.infrastructure.store.account_spend import workspace_bank
from promptpotter.infrastructure.store.account_trail import RUN_STOPPED, TrailLine
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_json, write_yaml
from promptpotter.infrastructure.store.layout import CampaignLayout
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores, inner_tree
from promptpotter.infrastructure.store.user_store import CONSENT_FILE, User, UserStore
from promptpotter.main import app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.presentation.api.routers import auth
from promptpotter.shared.identity import IdentityContext, TenantId, UserId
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
    # Refused while both directories stand or a run holds a cycle there (bl4.B4).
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
        return claim_box(fact_root(), user_id="owner-9", email="owner-9@x.com")

    assert claim() is not None and (projects / "default").is_dir(), "a claim merged two accounts"
    (projects / "owner-9").rmdir()
    assert claim() is not None and (projects / "default").is_dir(), "a claim moved a live run"
    JobRegistry.attach(terminal.jobs_dir).release(producer)
    assert host_user_id(projects) is None, "a refused claim named a host"
    assert claim() is None and (projects / "owner-9" / "campaigns" / live.campaign_id).is_dir()
    assert host_user_id(projects) == "owner-9", "the claimed account is not the declared host"


@pytest.mark.usefixtures("offline")
def test_a_pass_registered_on_a_terminal_cycle_refuses_the_hosts_claim(offline: Router, tmp_path: Path) -> None:
    projects = fact_root().projects_root
    terminal = workspace()
    scored = asyncio.run(World(terminal, offline, tmp_path).minted())
    minted_dataset(terminal, terminal.campaigns.campaign(scored.campaign_id))
    request_jobs(
        stores=terminal,
        job_registry=JobRegistry(terminal.jobs_dir, capacity=lambda _live: 1),
        holder=ScoringPass(MeasurementRole.BENCH),
        hop=scored,
    )
    assert claim_box(fact_root(), user_id="owner-9", email=None) is not None, (
        "the host's claim moved a tree a registered pass scores"
    )
    assert (projects / "default" / "campaigns" / scored.campaign_id).is_dir()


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


async def test_a_callback_is_honoured_only_in_the_browser_that_started_its_flow(oidc: _Oidc) -> None:
    # Login CSRF.
    _, paths, _, _, browser = oidc
    for started, why in (
        ({}, "a callback with no flow of this browser's behind it signed someone in"),
        ({auth.OAUTH_FLOW_COOKIE_NAME: "google.other.n"}, "another flow's state signed this browser in"),
        ({auth.OAUTH_FLOW_COOKIE_NAME: "github.st.n"}, "a flow started at one provider closed at another"),
    ):
        refused_flow = await auth.callback(browser(started), BackgroundTasks(), "google")
        assert SESSION_COOKIE_NAME not in _cookies(refused_flow), why
    assert not paths.sessions_dir.exists(), "a refused flow left a session"


async def test_an_id_token_naming_several_audiences_signs_in_only_where_we_are_its_party(
    offline: Router, oidc: _Oidc
) -> None:
    # The real Google client behind the callback, its token endpoint and JWKS the world's.
    _, _, _, bundle, browser = oidc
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
    for azp, signed_in in (("other", False), ("c", True)):
        claims: dict[str, object] = {"iss": GOOGLE_ISSUER, "aud": ["c", "other"], "azp": azp}
        claims |= {"sub": "s1", "exp": int(time.time()) + 600, "nonce": "n"}
        head = b64(json.dumps({"alg": "RS256", "kid": "k"}).encode())
        body = f"{head}.{b64(json.dumps(claims).encode())}"
        signature = key.sign(body.encode(), padding.PKCS1v15(), hashes.SHA256())
        token = {"id_token": f"{body}.{b64(signature)}"}
        offline.token_endpoints["oauth2.googleapis.com/token"] = (200, token)
        answer = await auth.callback(browser({auth.OAUTH_FLOW_COOKIE_NAME: "google.st.n"}), BackgroundTasks(), "google")
        assert (SESSION_COOKIE_NAME in _cookies(answer)) is signed_in, f"azp {azp}"


async def test_a_health_check_tells_no_secret_and_never_tells_an_unaddressed_backend_broken(
    offline: Router, oidc: _Oidc, monkeypatch: pytest.MonkeyPatch
) -> None:
    # It asks the provider to redeem a code it never issued: its refusal's own words carry the
    # secret's fate. A box deployed green with its backend unaddressed: the roster dropped it unsaid.
    monkeypatch.setattr(termnorm.env_block, "ENDPOINTS", {})
    offline.token_endpoints["oauth2.googleapis.com/token"] = (
        401,
        {"error": "invalid_client", "error_description": "secret is invalid"},
    )
    checked = {c.probe.name: c for c in await health.check(Root.at(oidc.projects.parent))}
    told = health.notice(checked["signin:google"])
    assert told is not None, "guard: a refusing provider is noticed"
    assert "the-old-secret" not in told and "secret is invalid" not in told
    backend = checked["backend:termnorm"]
    assert backend.reading.state == "unverified", "an unaddressed backend went unsaid"
    assert backend.change is None and health.notice(backend) is None, (
        "an unaddressed backend was recorded or told as broken"
    )


@pytest.mark.usefixtures("offline")
async def test_an_accounts_trail_holds_its_sign_in_consent_and_commands_in_time_order(
    ada_signed_in: _SignedIn, offline: Router, tmp_path: Path
) -> None:
    _, _, _, identity, stores = ada_signed_in
    # One before every account event and one after, on two subjects: only a merge by time places both.
    trail_hop = await World(stores, offline, tmp_path).minted()
    stores.commands.append(
        _command(
            StartRunPayload(campaign_id=trail_hop.campaign_id, cycle_id=trail_hop.cycle_id),
            "2000-01-01T00:00:00Z",
            stores.campaigns.subject(trail_hop).key,
        ),
        _command(MintCampaignPayload(dataset_name="d"), "2999-01-01T00:00:00Z", WORKSPACE_SUBJECT),
    )
    # A third subject, off the workspace tree: a cycle of the campaign's inner tree.
    inner_dir = minted_inner_tree(stores, trail_hop.campaign_id, trail_hop.cycle_id).projects_root
    (inner_hop,) = inner_tree(stores, (trail_hop,)).campaigns.cycle_hops()
    inner_subject = Subject.of((trail_hop, inner_hop)).key
    inner_run = StartRunPayload(campaign_id=inner_hop.campaign_id, cycle_id=inner_hop.cycle_id)
    stores.commands.append(_command(inner_run, "1999-01-01T00:00:00Z", inner_subject))
    # Each filing's filer is gone and none ended, so each reads as the log folds it: cancelled.
    inner_line = ("start-run cancelled", f"{trail_hop.campaign_id}>{inner_hop.campaign_id}/{inner_hop.cycle_id}")
    trail = account.tenant_trail(stores)
    assert trail.lines[0][1:3] == inner_line, "what was asked in a campaign's inner tree left no line"
    assert [(line.what, line.subject) for line in trail.lines[1:]] == [
        ("start-run cancelled", f"{trail_hop.campaign_id}/{trail_hop.cycle_id}"),
        ("account_created", ""),
        ("signed_in", "google"),
        ("terms_accepted", TERMS_VERSION),
        ("mint-campaign cancelled", ""),
    ], "an account event left no line or left two, or the merge lost the order"
    ada = stores.users.load()
    assert ada is not None
    assert trail.lines[2].at == ada.created_at, (
        "one fact carries two times: the account file says one and its record another"
    )
    assert {line.actor for line in trail.lines[2:5]} == trail.own == {str(identity.user_id)}
    for keep_results in (True, False):
        stores.campaigns.delete_campaign(trail_hop.campaign_id, keep_results=keep_results)
        assert account.tenant_trail(stores).lines == trail.lines, (
            "a deleted campaign took its commands with it, or told them twice"
        )
    assert not inner_dir.exists()


async def test_a_deleted_inner_trees_run_stop_is_banked_at_its_cycles_address_in_its_own_words(
    built_stores: Stores, offline: Router, tmp_path: Path
) -> None:
    # The bank files each inner campaign inside its owner cycle, never the inner tree's directory
    # name, and the trail words the banked stop as it worded the live one.
    stores = built_stores
    owner = await World(stores, offline, tmp_path).minted()
    inner_dir = minted_inner_tree(stores, owner.campaign_id, owner.cycle_id).projects_root
    inner = inner_tree(stores, (owner,)).campaigns
    (inner_hop,) = inner.cycle_hops()
    inner.append(inner_hop, RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.COMMAND, detail="the operator"))

    def stops() -> list[TrailLine]:
        return [line for line in account.tenant_trail(stores).lines if line.what == RUN_STOPPED]

    live = stops()
    assert len(live) == 1, "vacuous — the inner cycle's stop left no trail line"
    stores.campaigns.delete_campaign(owner.campaign_id, keep_results=False)
    assert not inner_dir.exists() and stops() == live, (
        "a deleted inner tree's run stop moved its address or its words when banked"
    )
    banked = workspace_bank(stores.campaigns.workspace).subjects
    assert Subject(inner_hop.campaign_id, inside=(owner,)) in banked, (
        "the inner tree was banked at another address than its inner campaign inside its owner"
    )


def test_a_delegate_acts_for_its_owner_under_its_own_id_in_the_owners_workspace(ada_signed_in: _SignedIn) -> None:
    # Bob's own account opens on whichever request comes first.
    identity = ada_signed_in.identity
    bob = IdentityContext(user_id=UserId("bob-id"), tenant_id=TenantId("bob-id"), email="bob@x.com", provider="google")
    assert account.arrive(workspace(bob), device=None).opened
    assert not account.arrive(workspace(bob), device=None).opened
    for_ada = IdentityContext(
        user_id=identity.user_id,
        tenant_id=identity.tenant_id,
        email="bob@x.com",
        provider="google",
        claims={"principal": "bob-id"},
    )
    account.sign_in(workspace(for_ada), device=None)
    delegated = account.tenant_trail(workspace(for_ada)).lines
    assert [line.actor for line in delegated if line.what == "signed_in"] == [str(identity.user_id), "bob-id"], (
        "what a delegate did in this workspace is not told apart from what its owner did"
    )


@pytest.mark.usefixtures("offline")
def test_an_unreadable_file_costs_the_trail_survey_only_what_it_holds(
    oidc: _Oidc, ada_signed_in: _SignedIn, offline: Router, tmp_path: Path
) -> None:
    # A torn consent file costs its one account; a torn manifest costs its campaign's dataset name.
    projects, stores = oidc.projects, ada_signed_in.stores
    bob = IdentityContext(user_id=UserId("bob-id"), tenant_id=TenantId("bob-id"), email="bob@x.com", provider="google")
    account.arrive(workspace(bob), device=None)
    hops = [asyncio.run(World(stores, offline, tmp_path / f"world-{n}").minted()) for n in range(2)]
    bob_consent = workspace(bob).base_dir / CONSENT_FILE
    bob_consent.write_bytes(bob_consent.read_bytes() + b"{not a row\n")
    for hop in hops:
        run = StartRunPayload(campaign_id=hop.campaign_id, cycle_id=hop.cycle_id)
        stores.commands.append(_command(run, "2001-01-01T00:00:00Z", stores.campaigns.subject(hop).key))
    torn, whole = hops
    CampaignLayout(stores.campaigns.campaign_root_dir(torn.campaign_id)).manifest.write_bytes(b"{not a manifest")
    surveyed, unreadable = account.trails_since(Root.at(projects.parent), 0.0)
    assert unreadable == ["bob@x.com"], "an unreadable file cost the wrong account, or none"
    [ada_trail] = [trail for trail in surveyed if trail.who == "Ada@x.com"]
    assert {line.subject for line in ada_trail.trail.lines} >= {f"{hop.campaign_id}/{hop.cycle_id}" for hop in hops}, (
        "an unreadable manifest hid its campaign's lines, or its neighbour's"
    )
    assert set(ada_trail.datasets) == {whole.campaign_id}, "an unreadable manifest named a dataset"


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


async def test_a_session_file_that_signs_nobody_in_leaves_the_disk(oidc: _Oidc, ada_signed_in: _SignedIn) -> None:
    # One that does not validate at its read; one expired, of one who never returns, at the next
    # sign-in of anyone.
    _, paths, sessions, _, _ = oidc
    _, set_by_sign_in, session, _, _ = ada_signed_in
    held_session = set_by_sign_in[SESSION_COOKIE_NAME]
    invalid = paths.sessions_dir / f"{held_session}.json"
    write_json(invalid, {"user_id": session.user_id})
    assert sessions.read(held_session) is None, "an invalid session file signed someone in"
    lapsed = paths.sessions_dir / "never-returns.json"
    write_json(lapsed, session.model_copy(update={"expires_at": 1}).model_dump(mode="json"))
    kept = session.model_dump(include={"user_id", "tenant_id", "issuer", "subject", "email"})
    sessions.create(**kept, provider=session.provider)
    assert not invalid.exists() and not lapsed.exists(), "a dead session kept its email on disk"


def _box_refusals() -> list[str]:
    box = build_stores(account.registered_or_default_identity(fact_root()), root=fact_root())
    return [line.subject for line in account.tenant_trail(box).lines if line.what == "request_refused"]


async def _provider_error_callback(query: bytes, flow: bytes) -> str:
    request = Request(
        {
            "type": "http",
            "app": app,
            "scheme": "https",
            "server": ("testserver", 443),
            "path": "/auth/callback/google",
            "query_string": query,
            "headers": [(b"cookie", flow)] if flow else [],
        }
    )
    return (await auth.callback(request, BackgroundTasks(), "google")).headers["location"]


@pytest.mark.usefixtures("sign_up")
async def test_a_provider_error_files_one_refusal_in_fixed_words_only_on_a_live_flow() -> None:
    # A stranger's `?error=` writes nothing of the box's trail.
    flow = f"{auth.OAUTH_FLOW_COOKIE_NAME}=google.st.n".encode()
    before = _box_refusals()
    for query, held in (
        (b"error=access_denied", b""),
        (b"error=access_denied&state=st", b""),
        (b"error=access_denied&state=forged", flow),
    ):
        assert await _provider_error_callback(query, held) != "/?auth_error=provider_returned_error"
    assert _box_refusals() == before, "a stranger's ?error= wrote the box's trail"
    for error, word in (("access_denied", "access_denied"), ("<b>pwned</b>", "unrecognized_error")):
        before = _box_refusals()
        answer = await _provider_error_callback(f"error={error}&state=st".encode(), flow)
        assert answer == "/?auth_error=provider_returned_error"
        filed = _box_refusals()[len(before) :]
        assert len(filed) == 1 and word in filed[0] and "pwned" not in filed[0], filed
