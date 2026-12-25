"""A queued launch acts at its turn only while its account, token and grant still hold it
(`promptpotter/infrastructure/identity/grants.py`)."""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple, cast

import pytest
from factories import fact_root, workspace
from fastapi.testclient import TestClient
from offline_run import DATASET, campaign_config, stated
from offline_world import Router
from world import World

from edges.factories import box_workspace
from edges.security_world import _promoted, _sent, _SignUp, _TokenBox
from promptpotter.application import account, worker
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import StopOutcome
from promptpotter.infrastructure.identity.accounts import (
    IdentityBundle,
    derive_user_id,
    identity_of_asker,
    identity_of_carrier,
)
from promptpotter.infrastructure.identity.grants import IdentityPaths, block_email, grant_principal, revoke_principal
from promptpotter.infrastructure.identity.tokens import mint_token, revoke_token
from promptpotter.infrastructure.producer_lock import retire_producer
from promptpotter.infrastructure.store.account_spend import account_bill
from promptpotter.infrastructure.store.io import make_workspace, write_bytes, write_json
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.user_store import User, UserStore
from promptpotter.main import app
from promptpotter.shared.errors import UnauthorizedError
from promptpotter.shared.identity import (
    CAMPAIGN_CREATE_CAP,
    CAMPAIGN_RUN_CAP,
    CAMPAIGN_STEP_CAP,
    Asker,
    Carrier,
    IdentityContext,
    acting_principal,
    default_identity,
)


def _owned(paths: IdentityPaths, user_id: str, email: str | None = None) -> None:
    """*user_id*'s account, opened, its email `{user_id}@x.com` unless named."""
    make_workspace(tenant_workspace(paths.projects_root, user_id))
    UserStore(tenant_workspace(paths.projects_root, user_id)).save(
        User(user_id=user_id, tenant_id=user_id, email=email or f"{user_id}@x.com", created_at="2026")
    )


def _granted(paths: IdentityPaths, *capabilities: str, by: str = "owner-9", to: str = "writer-1") -> None:
    """*to*'s grant, as `grant-delegation` leaves it."""
    grant_principal(
        paths.grants, sub_principal_user_id=to, delegated_by_user_id=by,
        capabilities=frozenset(capabilities), note="", actor="h", audit_path=paths.grants_audit,
    )  # fmt: skip


def _ungranted(paths: IdentityPaths) -> None:
    revoke_principal(paths.grants, sub_principal_user_id="writer-1", actor="h", audit_path=paths.grants_audit)


def _blocked(paths: IdentityPaths, email: str) -> None:
    block_email(paths.blocklist, email, actor="h", audit_path=paths.blocklist_audit)


class _FullBox(NamedTuple):
    """The token box's one-place machine, its place another account's, so a campaign its writer
    asks for queues; each ask a freed slot promotes is kept, and acted here."""

    box: _TokenBox
    net: Router
    asks: list[str]
    asked: dict[str, Any]

    async def acts(
        self, tenant: str, cut: Callable[[IdentityPaths], object], by: TestClient | None = None
    ) -> tuple[StopOutcome | None, str | None, bool]:
        """A campaign queued in *tenant* by *by* (the writer's browser unless named), acted once
        *cut* ran and its slot freed: how its process ended, the refusal filed for its job, and
        whether it sent, billed or minted anything."""
        stores = workspace(account.registered_or_default_identity(fact_root(), tenant))

        def moved() -> tuple[object, ...]:
            sent, minted = self.net.backend.sent, stores.campaigns.list_campaign_ids()
            return len(sent), len(self.net.llm.sent), account_bill(stores.charges), minted

        machine = cast(JobRegistry, app.state.job_registry)
        held = await asyncio.to_thread(
            machine.request_slot, user_id="eve-id", principal_id="eve-id",
            workspace=box_workspace(self.box.paths.root), holder=CampaignLaunch("ds1", slot="machine"),
        )  # fmt: skip
        pressed = _sent(by or self.box.browser, CommandKind.MINT_CAMPAIGN, self.asked)
        assert pressed.status_code == 200, pressed.text
        (queued,) = machine.list_queued()
        before = moved()
        cut(self.box.paths)
        await asyncio.to_thread(machine.release, held.job_id)
        assert self.asks.pop() == queued.job_id, "guard: the freed slot promoted another launch"
        # The promoter exits before its promoted process takes the job: the job's own process takes it all the same.
        retire_producer(fact_root().jobs_dir)
        outcome = await worker.work(queued.job_id, fact_root())
        filed = machine.refusal(machine.known(queued.job_id))
        return outcome, None if filed is None else filed.code, moved() != before


@pytest.fixture
async def full_box(token_box: _TokenBox, offline: Router, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _FullBox:
    """~2 s once a fact: owner-9's account and writer-1's (its session's email), each a campaign."""
    for user_id, email in (("owner-9", None), ("writer-1", token_box.writer.email)):
        _owned(token_box.paths, user_id, email)
        await World(
            workspace(account.registered_or_default_identity(fact_root(), user_id)), offline, tmp_path / user_id
        ).minted()
    config = stated(campaign_config("potter", 0, bench_trigger="at_end"))
    asked = {
        "dataset_name": DATASET,
        "campaign_config": config.model_dump(mode="json", exclude_unset=True),
        "step_rounds": 1,
    }
    return _FullBox(token_box, offline, _promoted(monkeypatch), asked)


async def test_a_delegates_queued_launch_is_refused_once_its_grant_no_longer_holds_it(full_box: _FullBox) -> None:
    # A row is what befell its grant before its slot freed; the last does not load, and says so.
    _owned(paths := full_box.box.paths, "owner-8")
    denied = {"delegated_by": "", "capabilities": [CAMPAIGN_CREATE_CAP], "note": ""}
    for became, cut, code in (
        ("gone", _ungranted, "not_found"),
        ("narrowed", lambda paths: _granted(paths, CAMPAIGN_STEP_CAP), "not_found"),
        ("another's", lambda paths: _granted(paths, CAMPAIGN_CREATE_CAP, by="owner-8"), "not_found"),
        ("denied", lambda paths: write_json(paths.grants, {"grants": {"writer-1": denied}}), "not_found"),
        ("torn", lambda paths: write_bytes(paths.grants, b""), "stored_config_invalid"),
    ):  # fmt: skip
        _granted(paths, CAMPAIGN_CREATE_CAP)
        acted = await full_box.acts("owner-9", cut)
        assert acted == (StopOutcome.FAILED, code, False), f"its grant {became}, it ended {acted}"


async def test_an_asker_reads_at_its_turn_as_its_door_reads_it(
    sign_up: _SignUp, token_box: _TokenBox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The host, an owner and a delegate granted before its first sign-in (which opens no row of its
    # own) read as their sessions do; then a right granted since applies, a token revoked since
    # refuses, and the terminal's reads no grant or block.
    paths, bundle = token_box.paths, cast(IdentityBundle, app.state.identity_bundle)

    async def signed(who: str) -> IdentityContext:
        _, session = await sign_up.sign_in(who)
        came = None if session is None else identity_of_carrier(Carrier("cookie", session), bundle)
        assert came is not None, f"guard: {who} signed in to no session"
        return came

    def read(who: IdentityContext) -> tuple[object, ...]:
        principal = acting_principal(who).id
        return who.user_id, who.tenant_id, principal, who.capabilities, who.access_state, who.host

    host, owner = await signed("root"), await signed("owner")
    delegate_id = derive_user_id("https://accounts.example", "dele")
    _granted(paths, CAMPAIGN_CREATE_CAP, by=owner.user_id, to=delegate_id)
    delegate = await signed("dele")
    own_row = UserStore(tenant_workspace(paths.projects_root, delegate_id)).load()
    assert own_row is None and host.host, "guard: not the host, an owner and a rowless delegate"
    for came in (host, owner, delegate):
        at_turn = identity_of_asker(Asker.of(came), Door.API, paths)
        assert read(at_turn) == read(came), f"{acting_principal(came).id} moved by its turn"
    _granted(paths, CAMPAIGN_CREATE_CAP, CAMPAIGN_RUN_CAP, by=owner.user_id, to=delegate_id)
    grown = identity_of_asker(Asker.of(delegate), Door.API, paths).capabilities - delegate.capabilities
    assert grown == frozenset({CAMPAIGN_RUN_CAP}), "a right granted since did not apply"
    scopes = frozenset({CAMPAIGN_CREATE_CAP})
    _, token = mint_token(paths.tokens, user_id=owner.user_id, name="ci", scopes=scopes)
    bearer = Asker(owner.user_id, "bearer", token.id)
    assert identity_of_asker(bearer, Door.API, paths).capabilities == scopes, "a token outgrew its scopes"
    assert revoke_token(paths.tokens, user_id=owner.user_id, token_id=token.id)
    with pytest.raises(UnauthorizedError) as refused:
        identity_of_asker(bearer, Door.API, paths)
    assert refused.value.code == "token_revoked", "a token revoked since still acted"

    def turn(asker: Asker, door: Door) -> tuple[str, str] | str:
        """What *asker*'s act reads at its turn through *door*: its tenant and access, or its refusal's code."""
        try:
            came = identity_of_asker(asker, door, paths)
        except UnauthorizedError as refusal:
            return refusal.code
        return came.tenant_id, came.access_state

    def auth(signing: str) -> Callable[[], None]:
        return lambda: monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", signing)

    # A row is who asked, through which door, what befell before its turn, and what its turn reads: a blocklist that
    # does not load blocks everyone, a delegate stands on its owner's access, and an asker with no sign-in acts
    # through the API only while its auth is off (the terminal and the host are the box's own).
    _owned(paths, "writer-1", token_box.writer.email)
    unsigned, writer = Asker("eve-id", None, None), Asker("writer-1", "cookie", None)
    for befell, asker, door, cut, reads in (
        ("blocked", Asker.of(owner), Door.API, lambda: _blocked(paths, "owner@x.com"), (owner.tenant_id, "blocked")),
        ("the list torn", Asker.of(owner), Door.API, lambda: write_bytes(paths.blocklist, b""), (owner.tenant_id, "blocked")),
        ("its owner blocked", Asker.of(delegate), Door.API, lambda: _blocked(paths, "owner@x.com"), (owner.tenant_id, "blocked")),
        ("a delegate now", writer, Door.API, lambda: _granted(paths, CAMPAIGN_CREATE_CAP, by=owner.user_id), (owner.tenant_id, "active")),
        ("auth on", unsigned, Door.API, auth("on"), "sign_in_required"),
        ("auth off", unsigned, Door.API, auth("off"), ("eve-id", "active")),
        ("auth on", unsigned, Door.TERMINAL, auth("on"), ("eve-id", "active")),
        ("auth on", unsigned, Door.HOST, auth("on"), ("eve-id", "active")),
    ):  # fmt: skip
        paths.blocklist.unlink(missing_ok=True)
        cut()
        assert turn(asker, door) == reads, f"{befell} through {door}: its turn read {turn(asker, door)}"
    for torn in (paths.grants, paths.blocklist):
        write_bytes(torn, b"")
    terminal = default_identity("writer-1")
    assert identity_of_asker(Asker.of(terminal), Door.TERMINAL, paths) == terminal, "a grant was read for it"
