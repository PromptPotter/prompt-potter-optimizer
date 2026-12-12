"""The edge tier's fixtures: each edge's network and home, and the runs several of its files read."""

import asyncio
import contextvars
import threading
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any, override

import pytest
from factories import fact_root, samples, workspace
from fastapi import BackgroundTasks, Request
from fastapi.testclient import TestClient
from offline_run import DATASET
from offline_world import NOT_A_KEY, PROVIDER_KEYS, Router
from rules.spend_values import _CELLS
from world import Shared, World, minted_now, shared_run

from edges.archive_world import _Displaced, _OriginForks, _remembered_at
from edges.factories import declaration_of
from edges.identity_world import _account_dataset, _DeclaredLaunch, _MintedRoot, _opened
from edges.security_world import _attached_alike, _HeldCycle, _host_tenant, _HostTenant, _SignUp, _TokenBox, _writer
from edges.spend_world import (
    _DUEL_CAMPAIGN,
    _WEB,
    _account_stores,
    _at,
    _budgeted,
    _Duel,
    _FreeFence,
    _other,
    _sent_on,
    _share_of,
    _SharedCeiling,
)
from promptpotter import connectors
from promptpotter.application import free_tier
from promptpotter.application.account import account_of, registered_or_default_identity
from promptpotter.application.commands.launching import job_act
from promptpotter.application.initialization.wiring import bind_resolution
from promptpotter.application.jobs import quota
from promptpotter.application.jobs.launcher import admission
from promptpotter.application.jobs.launcher.opening import Opening
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.application.scoring.closed_rounds import closed_round
from promptpotter.config import settings as settings_mod
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import Optimize
from promptpotter.domain.cycle_paths import CycleDir, CycleHop
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.layer_fold import UNBOUNDED
from promptpotter.domain.money_admit import LaunchAsk
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.records.run_phase import RunPhaseRecord
from promptpotter.domain.scoring import Scorer
from promptpotter.domain.spend import Budget, HeldBudget
from promptpotter.infrastructure.identity.accounts import IdentityBundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.identity.oidc import (
    GoogleProviderClient,
    JWKSCache,
    OIDCProviderConfig,
    OIDCSessionStore,
    ProviderConfigBundle,
    ProviderIdentity,
)
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import ArmOf, CampaignWalks
from promptpotter.infrastructure.store.dataset_access import DEFINITION_FILE
from promptpotter.infrastructure.store.io import write_yaml
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User
from promptpotter.main import app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.presentation.api.routers import auth
from promptpotter.shared.errors import PotterError


@pytest.fixture(autouse=True)
def edge(refused_network: None, own_home: None) -> None:
    """An edge sends only what it asked `offline` for, and lands in a data root of its own."""


@pytest.fixture(scope="session")
def origin_forks(tmp_path_factory: pytest.TempPathFactory, line: Shared) -> Shared:
    """`line` steered at round 1 off its crown twice, its origin unmodified then edited, run once
    for the session (~0.8 s on `line`'s): each fact adopts its own copy."""

    async def act(world: World) -> _OriginForks:
        (hop, scorer), stores = line.made, world.stores
        branch = closed_round(stores, hop, 1, scorer, moment=None)
        assert branch is not None
        key = branch.election.ended_on
        bank = stores.tenant_datasets.labelled(DATASET)
        assert bank is not None
        before = _remembered_at(stores, ArmOf(CampaignWalks(stores.campaigns, hop.campaign_id), ruler_version=0), bank)
        # Round 0 each: the facts read the origin's walk off round 1's crown, never a later round's.
        one = Budget(rounds=0)
        unmodified = await world.fork(hop, 1, candidate_id=str(key), start=CycleStart(), budget=one)
        # An edited origin re-measures, so the fork walks answers no cycle before it walked.
        [(node, prompt)] = list(branch.arms[key].individual.prompts.items())[:1]
        field, text = next(iter(prompt.fields.items()))
        edited = {node: prompt.model_copy(update={"fields": {**prompt.fields, field: f"{text} Anew."}})}
        start = CycleStart(origin_prompts=edited)
        steered = await world.fork(hop, 1, candidate_id=str(key), start=start, budget=one)
        paid = {cell.facts.answer for cell in branch.rows(key)}
        return _OriginForks(hop, scorer, key, paid, before, unmodified.hop, steered.hop)

    return shared_run(tmp_path_factory, act, on=line)


@pytest.fixture(scope="session")
def line(tmp_path_factory: pytest.TempPathFactory) -> Shared:
    """Potter's two rounds on 32 rows, run once for the session (~1.5 s): each fact takes
    `world.adopt(line)`, its own copy, at ~25 ms."""

    async def act(world: World) -> tuple[CycleHop, Scorer]:
        ran = await world.campaign(rounds=2, rows=32)
        return ran.hop, ran.session.scoring.scorer

    return shared_run(tmp_path_factory, act)


@pytest.fixture(scope="session")
def displaced(tmp_path_factory: pytest.TempPathFactory, line: Shared) -> Shared:
    """`line` (`parent`) forked at round 2 through the `fork_cycle` door (`fork`), its rounds 2
    and 3 its own; run once for the session (~0.9 s on `line`'s): each fact adopts its own copy."""

    async def act(world: World) -> _Displaced:
        parent, _ = line.made
        before = sorted(world.stores.campaigns.standing_rounds(parent, moment=None).arms)
        # Two rounds past `line`'s, so a fork of the fork cut at 3 displaces one (`family_tree`).
        fork = (await world.fork(parent, 2, keep_rounds=True, budget=Budget(rounds=3))).hop
        return _Displaced(parent, fork, before)

    return shared_run(tmp_path_factory, act, on=line)


@pytest.fixture
def run_bound(tmp_path: Path) -> Iterator[None]:
    with scoped(ledger=CycleEventLog(tmp_path / "bound.jsonl")), scoped(round=1):
        yield


@pytest.fixture
def shared_ceiling(built_stores: Stores) -> _SharedCeiling:
    """The jobs dir every reader attaches to, with room for every fork, and launches on it."""
    shared = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 4)
    payer = account_of(built_stores)

    def bill(at: CycleHop, usd: float) -> None:
        _sent_on(built_stores, CycleEventLog.open(CycleDir(built_stores.campaigns.cycle_dir(at))), usd)

    def launch(fork: CycleHop, usd: float | None) -> tuple[Any, HeldBudget]:
        # Past the door's concurrent-cycles quota, which refuses the third sibling a fact holds: its slot and claim as
        # the door files them (`admission.py::request_jobs`), its money through `admit_job`, which a fact spies on.
        job = shared.request_slot(
            user_id=payer.user_id,
            principal_id=payer.user_id,
            workspace=built_stores.campaigns.workspace,
            holder=CampaignLaunch("ds1", slot="machine"),
            hop=fork,
        )
        built_stores.charges.file_claim(job.job_id, built_stores.campaigns.ledger(fork), Budget())
        try:
            with shared.admission_gate():
                at = _at(built_stores, fork)
                ask = LaunchAsk(at, at.campaign, Budget(usd=usd), _CELLS, requested=Budget(usd=usd))
                held = admission.admit_job(ask, Opening.of(built_stores, job.job_id))
        except PotterError as exc:
            shared.release(job.job_id, exc)
            raise
        return job, held

    def share(minted_root: HeldBudget) -> float | None:
        job = shared.get(minted_root.job_id)
        assert job is not None
        return _share_of(built_stores, job).usd

    return _SharedCeiling(shared, launch, share, bill)


@pytest.fixture
def free_fence() -> _FreeFence:
    """A web account's fence on the box's keys and on its own key, and a check-in laid under it."""
    user = User(user_id="sub-9", tenant_id="sub-9", created_at="2026-01-01")
    boxed = free_tier.free_fence(
        _account_stores(issuer=_WEB, user=_other(user, "boxed"), spent=None),
        connectors.CONNECTORS.get("termnorm"),
        None,
    )
    keyed = free_tier.free_fence(
        _account_stores(issuer=_WEB, user=_other(user, "keyed"), spent=None, own_key="openrouter"),
        connectors.CONNECTORS.get("termnorm"),
        None,
    )
    assert boxed is not None and keyed is not None and boxed.task and keyed.task, (
        "a backend's cells, paid by the box whatever the account holds, left the tier's fence"
    )
    oss = "openai/gpt-oss-20b:nitro"
    config = _budgeted(Budget(usd=UNBOUNDED))
    schema = parse_pipeline_response(
        {
            "nodes": {
                "llm_only": {
                    "config": {"model": oss},
                    "optimizer": {
                        "param_keys": ["reasoning_effort"],
                        "observation_mappings": [{"pipeline_key": "answer", "is_llm": True}],
                    },
                }
            },
            "pipelines": {"default": ["llm_only"]},
        }
    )
    layered = config.overlaid(*free_tier.free_tier_layers(schema, boxed))
    return _FreeFence(boxed, keyed, oss, config, schema, layered)


@pytest.fixture
def duel(monkeypatch: pytest.MonkeyPatch) -> _Duel:
    """The host's `duel` dataset on a 60-row bank with no bench split; each arm's process exits at once."""
    monkeypatch.setenv(PROVIDER_KEYS[0], NOT_A_KEY)
    stores = workspace(registered_or_default_identity(fact_root()))
    definition = stores.tenant_datasets.dataset_dir("duel") / DEFINITION_FILE
    pipeline = {
        "connector": "termnorm",
        "nodes": {"llm_only": {"config": {"provider": "groq", "model": "openai/gpt-oss-120b"}}},
    }
    write_yaml(definition, {"pipeline": pipeline, "campaign": _DUEL_CAMPAIGN})
    bank = Bank.of(samples(60, "TRUE"))
    stores.tenant_datasets.put_bank(bank)
    stores.tenant_datasets.relabel("duel", bank.dataset_hash)
    detached: list[CycleHop] = []
    ends: list[StopReason] = []

    async def arm(job_id: str) -> None:
        async with Opening.of(stores, job_id) as opening, job_act()(opening) as session:
            detached.append(session.hop)
            stop = RunPhaseRecord.stop(ends.pop(0) if ends else StopReason.ROUNDS_BUDGET)
            await asyncio.to_thread(stores.campaigns.declare_stop, session.hop, stop)

    def ran_elsewhere(_registry: JobRegistry, job_id: str) -> bool:
        """The arm's own process, acted and exited: its cycle minted, its stop filed, its slot handed back."""
        process = threading.Thread(target=contextvars.copy_context().run, args=(asyncio.run, arm(job_id)))
        process.start()
        process.join()
        return True

    monkeypatch.setattr(JobRegistry, "start", ran_elsewhere)
    return _Duel(stores, definition, pipeline, detached, ends)


@pytest.fixture
def account_bound(built_stores: Stores) -> Iterator[None]:
    with scoped(account=built_stores):
        yield


@pytest.fixture
def declared_launch(built_stores: Stores, offline: Router) -> _DeclaredLaunch:  # noqa: ARG001 -- its door reads the backend
    # A session on the account's `decl` dataset, declared through the door every campaign takes.
    rows_30 = samples(30, "TRUE", query="claim ")
    _account_dataset(built_stores, "decl", rows_30)
    opened, door = _opened(built_stores, "decl")
    (solve,) = opened.pipeline_read.declared_schema().prompt_nodes()
    return _DeclaredLaunch(opened, rows_30, solve, door, declaration_of(opened, door, Optimize()))


@pytest.fixture
def minted_root(built_stores: Stores, declared_launch: _DeclaredLaunch) -> _MintedRoot:
    # The door's campaign as the mint every entry takes lands it, its session bound to the root and
    # scoring as its launch's run init sets it (`initialization/open_cycle.py`).
    opened, _, _, door, _ = declared_launch
    (minted,) = asyncio.run(minted_now(opened, door))
    campaign = built_stores.campaigns.load_campaign(minted.hop.campaign_id)
    assert campaign is not None, "the mint stored no campaign"
    root = opened.bound(campaign.root_cycle)
    bound = bind_resolution(root, cycle_config(built_stores, campaign.root_cycle))
    assert bound.drawn is not None, "the mint drew no partition"
    return _MintedRoot(bound, campaign)


@pytest.fixture
def served_home(monkeypatch: pytest.MonkeyPatch) -> None:
    """The app serves this fact's data root, as its lifespan's landing hands it (`main.py::lifespan`)."""
    monkeypatch.setattr(app.state, "root", fact_root(), raising=False)


@pytest.fixture
def served_api(served_home: None) -> TestClient:  # noqa: ARG001 -- the client reads the home the app serves
    """A client on the app serving this fact's data root: a fact that opens one asks for it."""
    return TestClient(app)


@pytest.fixture
def sign_up(served_home: None, monkeypatch: pytest.MonkeyPatch) -> _SignUp:  # noqa: ARG001 -- it signs in at the app
    """The fence's other half: an open sign-up through Google, under a ceiling of two accounts."""
    home = fact_root().home
    monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", "on")
    monkeypatch.setattr(settings_mod.settings, "MAX_ACCOUNTS", 2)
    monkeypatch.setattr(settings_mod.settings, "HOST_ADMIN_EMAIL", "root@x.com")
    projects = fact_root().projects_root

    class Answering(GoogleProviderClient):
        @override
        async def exchange_code(self, *, code: str, nonce: str) -> ProviderIdentity:
            return ProviderIdentity(
                issuer="https://accounts.example", subject=code, email=f"{code}@x.com", provider="google"
            )

    paths = IdentityPaths(fact_root().projects_root)
    google = OIDCProviderConfig(client_id="c", client_secret="s", redirect_uri="https://r")
    bundle = IdentityBundle(
        paths=paths,
        config=ProviderConfigBundle(google=google, github=None),
        session_store=OIDCSessionStore(paths.sessions_dir),
        jwks_cache=JWKSCache(),
        clients={"google": Answering(google, JWKSCache())},
    )
    monkeypatch.setattr(app.state, "identity_bundle", bundle, raising=False)

    async def sign_in(who: str) -> tuple[str, str | None]:
        flow = f"{auth.OAUTH_FLOW_COOKIE_NAME}=google.st.n".encode()
        request = Request(
            {
                "type": "http",
                "app": app,
                "scheme": "https",
                "server": ("testserver", 443),
                "path": "/auth/callback/google",
                "query_string": f"state=st&code={who}".encode(),
                "headers": [(b"cookie", flow)],
            }
        )
        answer = await auth.callback(request, BackgroundTasks(), "google")
        session = next(
            (
                value.split(";", 1)[0]
                for name, _, value in (h.partition("=") for h in answer.headers.getlist("set-cookie"))
                if name == SESSION_COOKIE_NAME and value.split(";", 1)[0] not in ('""', "")
            ),
            None,
        )
        return answer.headers["location"], session

    return _SignUp(home, projects, paths, bundle, sign_in)


@pytest.fixture
def held_cycle(built_stores: Stores, world: World, ran_24: Shared) -> _HeldCycle:
    """A campaign's run cycle, and the check every hold of it must pass."""
    campaigns = built_stores.campaigns
    world.adopt(ran_24)
    hop = ran_24.made
    cycle_dir = campaigns.cycle_dir(hop)

    def attached_alike() -> None:
        _attached_alike(built_stores, hop)

    return _HeldCycle(hop, cycle_dir, attached_alike)


@pytest.fixture
def host_tenant() -> _HostTenant:
    """A fresh account in the terminal's home, the in-process host session on it, and an upload."""
    return _host_tenant(f"host-{uuid.uuid4().hex[:8]}")


@pytest.fixture
def token_box(sign_up: _SignUp, monkeypatch: pytest.MonkeyPatch) -> _TokenBox:
    """A signed-in writer's browser on a server holding its job registry, its rate buckets full."""
    _, _, paths, bundle, _ = sign_up
    monkeypatch.setattr(settings_mod.settings, "MAX_ACCOUNTS", 100)
    monkeypatch.setattr(quota, "_rate_buckets", {})
    monkeypatch.setattr(
        app.state, "job_registry", JobRegistry(fact_root().jobs_dir, capacity=lambda _: 1), raising=False
    )
    session_id, writer = _writer(bundle)
    return _TokenBox(paths, session_id, writer, TestClient(app, cookies={SESSION_COOKIE_NAME: session_id}))
