"""Helpers several security edge files share: an account's identity, a minted campaign, a held slot,
a command filed, a bearer's token."""

import base64
import dataclasses
import json
import subprocess
import sys
import uuid
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import Any, NamedTuple, cast

import pytest
from factories import fact_root, workspace
from fastapi.testclient import TestClient
from offline_world import Router
from world import World

from promptpotter.application import account, worker
from promptpotter.application.bench.fork import cut_operator_fork
from promptpotter.application.caller import Caller
from promptpotter.application.host_surface import CallTool, HostSession
from promptpotter.application.jobs import spawning
from promptpotter.application.jobs.launcher.opening import destroying, supersede_parent
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import jobs_dir
from promptpotter.config.settings import CODE_REVISION
from promptpotter.domain.command_events import CommandRecord
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.command_payloads import CommandPayload, ForkCyclePayload
from promptpotter.domain.cycle_paths import CycleHop, WorkspaceDir
from promptpotter.domain.job import CampaignLaunch, Job
from promptpotter.domain.records.box import JobAdopted
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.infrastructure.holders import BoxLog
from promptpotter.infrastructure.identity.accounts import IdentityBundle, identity_of_session
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.identity.oidc import SessionData
from promptpotter.infrastructure.run_state import derive_run_state
from promptpotter.infrastructure.store.command_log import Controls, PauseAsk
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.main import app
from promptpotter.shared.identity import (
    CAMPAIGN_RUN_CAP,
    OWNER_COMMAND_CAPABILITIES,
    SYSTEM_PRINCIPAL,
    IdentityContext,
    TenantId,
    UserId,
    acting_principal,
)


def _uploader(user_id: str) -> Stores:
    return workspace(dataclasses.replace(_who(user_id), capabilities=OWNER_COMMAND_CAPABILITIES))


def _tree(stores: Stores) -> list[Path]:
    return sorted(Path(stores.base_dir).rglob("*"))


def _who(user_id: str) -> IdentityContext:
    return IdentityContext(user_id=UserId(user_id), tenant_id=TenantId(user_id))


class _HeldSlot(NamedTuple):
    registry: JobRegistry
    ada_hop: CycleHop
    held: Job


def _held_slot(tmp_path: Path) -> _HeldSlot:
    """A one-place machine whose place ada's campaign holds."""
    registry = JobRegistry(fact_root().jobs_dir, capacity=lambda _live: 1)
    ada_hop = CycleHop(campaign_id="camp-ada", cycle_id="cycle_ada")
    held = registry.create(
        user_id="ada-id",
        principal_id="ada-id",
        workspace=WorkspaceDir(tmp_path),
        hop=ada_hop,
        holder=CampaignLaunch("ds1", slot="machine"),
    )
    return _HeldSlot(registry, ada_hop, held)


def _producer_died(registry: JobRegistry, job_id: str) -> None:
    """*job_id*'s producer gone, unreleased: as a process that adopted it and was killed leaves it."""
    BoxLog(registry.jobs_dir).append(JobAdopted(job_id=job_id, producer_id="1-dead", code_revision=CODE_REVISION))


def _promoted(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Each job a promotion starts a process for, that process taking its job at once."""
    asks: list[str] = []

    def start(job_id: str, **_log: object) -> subprocess.Popen[bytes]:
        asks.append(job_id)
        # The child's own line, in bytes: a text-mode stdout writes `\r\n` on Windows.
        said = f"import sys; sys.stdout.buffer.write({spawning._ADOPTED!r})"
        return subprocess.Popen([sys.executable, "-c", said], stdout=subprocess.PIPE)

    monkeypatch.setattr(spawning, "start", start)
    monkeypatch.setattr(worker, "tell_spawner", lambda: None)
    return asks


class _SignUp(NamedTuple):
    home: Path
    projects: Path
    paths: IdentityPaths
    bundle: IdentityBundle
    sign_in: Callable[[str], Awaitable[tuple[str, str | None]]]


def _writer(bundle: IdentityBundle) -> tuple[str, IdentityContext]:
    """A fresh account's signed-in session, and the identity it acts as."""
    session_id, session_data = bundle.session_store.create(
        user_id="writer-1",
        tenant_id="writer-1",
        issuer="https://accounts.example",
        subject="writer-1",
        email="writer@x.com",
        provider="google",
    )
    return session_id, identity_of_session(session_data, bundle)


def _session_of(user_id: str) -> SessionData:
    return SessionData(
        user_id=user_id,
        tenant_id=user_id,
        issuer="iss",
        subject="sub",
        email=f"{user_id}@x.com",
        provider="google",
        created_at=0,
        expires_at=9_999_999_999,
    )


def _delegate_of(owner: Stores) -> Stores:
    """The owner's workspace as its delegate `sub-1`, granted campaign.run, acts in it."""
    return dataclasses.replace(
        owner,
        identity=dataclasses.replace(
            owner.identity, claims={"principal": "sub-1"}, capabilities=frozenset({CAMPAIGN_RUN_CAP})
        ),
    )


# A producer no process holds: a command filed by it lost its filer.
_GONE_FILER = "a-filer-long-gone"


def _command(payload: CommandPayload, at: str, subject: str) -> CommandRecord:
    return CommandRecord(
        command_id=f"{subject}@{at}",
        kind=payload.kind,
        payload=payload,
        idempotency_key=f"{subject}@{at}",
        act_digest=f"{subject}@{at}",
        issued_by=SYSTEM_PRINCIPAL,
        subject=subject,
        filer=_GONE_FILER,
        timestamp=at,
    )


async def _mint(stores: Stores, offline: Router, tmp_path: Path) -> CycleHop:
    """A campaign minted into *stores* by the world's real mint, no round run."""
    return await World(stores, offline, tmp_path / "world").minted()


class _HeldCycle(NamedTuple):
    hop: CycleHop
    cycle_dir: Path
    attached_alike: Callable[[], None]


def _attached_alike(stores: Stores, hop: CycleHop) -> None:
    # Attachment reads no command: a standing pause moves it for no cycle, held, claimed or free.
    asked = Controls(pauses=(PauseAsk("pause", acting_principal(stores.identity), "now", "job"),))
    held = stores.campaigns.run_state(hop).producer.attached
    cycle_dir, jobs, claimer = stores.campaigns.cycle_dir(hop), stores.jobs_dir, stores.campaigns.claimer(hop)
    assert (
        derive_run_state(cycle_dir, hop, Controls(), jobs, claimer).producer.attached
        is held
        is derive_run_state(cycle_dir, hop, asked, jobs, claimer).producer.attached
    )


def _destroyed(stores: Stores, jobs: JobRegistry, campaign_id: str) -> None:
    """Every destroyer's guard, asked of each of the campaign's cycles under the admission gate:
    the door alone, so its caller asserts what it refuses."""
    with destroying(stores, jobs, campaign_id):
        pass


_V091_KEY = "f61d4c9329e8295a"


def _stamped(root: Root, key: str) -> None:
    stamp = {"key": key, "version": "0.9.1", "at": "2026-12-01T00:00:00Z", "said": []}
    jobs = jobs_dir(root.projects_root)
    jobs.mkdir(parents=True, exist_ok=True)
    (jobs / ".landed-schema").write_text(json.dumps(stamp), encoding="utf-8")


def _forked(stores: Stores, parent: CycleHop) -> CycleHop:
    """A fork stub of *parent* at its round 1, cut by the operator's fork door and not yet run."""
    asked = ForkCyclePayload(campaign_id=parent.campaign_id, cycle_id=parent.cycle_id, round=1, keep_rounds=True)
    fork = cut_operator_fork(stores, asked, CycleStart())
    supersede_parent(stores, fork)
    return fork


class _HostTenant(NamedTuple):
    tenant: str
    caller: Caller
    session: HostSession
    answered: Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]]
    keyed: Callable[[dict[str, Any]], dict[str, Any]]
    upload: dict[str, str]


def _host_tenant(tenant: str) -> _HostTenant:
    caller = Caller.holding(workspace(account.registered_or_default_identity(fact_root(), tenant)))
    session = HostSession(caller)

    async def answered(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return cast(dict[str, Any], (await session.answer(CallTool(name, arguments))).value)

    def keyed(arguments: dict[str, Any]) -> dict[str, Any]:
        return {**arguments, "idempotency_key": uuid.uuid4().hex}

    blob = base64.b64encode(b"question,answer\n2+2,4\n3+3,6\n1+1,2\n").decode()
    upload = {"blob": blob, "filename": "sums.csv"}
    return _HostTenant(tenant, caller, session, answered, keyed, upload)


def _minted(browser: TestClient, *scopes: str) -> dict[str, Any]:
    answer = browser.post(
        f"/api/v1/commands/{CommandKind.MINT_API_TOKEN}",
        json={"name": "ci", "scopes": list(scopes)},
        headers={"Idempotency-Key": uuid.uuid4().hex},
    )
    assert answer.status_code == 200, answer.text
    return cast(dict[str, Any], answer.json())


class _TokenBox(NamedTuple):
    paths: IdentityPaths
    session_id: str
    writer: IdentityContext
    browser: TestClient


def _bearer(secret: str) -> TestClient:
    return TestClient(app, headers={"Authorization": f"Bearer {secret}"})


def _sent(client: TestClient, kind: CommandKind, payload: dict[str, Any]) -> Any:
    return client.post(f"/api/v1/commands/{kind}", json=payload, headers={"Idempotency-Key": uuid.uuid4().hex})
