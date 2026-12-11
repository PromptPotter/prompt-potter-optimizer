"""A queued launch acts at its turn only while its account, token and grant still hold it
(`promptpotter/infrastructure/identity/grants.py`)."""

import asyncio
import functools
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple, cast

import pytest
from factories import fact_root, workspace
from fastapi.testclient import TestClient
from offline_run import DATASET, campaign_config, stated
from offline_world import Router
from world import World

from edges.security_world import _bearer, _minted, _promoted, _sent, _SignUp, _TokenBox
from promptpotter.application import account, worker
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config import settings as settings_mod
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.job import CampaignLaunch
from promptpotter.domain.phases import StopOutcome
from promptpotter.infrastructure.identity.accounts import (
    IdentityBundle,
    account_identity,
    derive_user_id,
    identity_of_asker,
    identity_of_carrier,
)
from promptpotter.infrastructure.identity.grants import IdentityPaths, block_email, grant_principal, revoke_principal
from promptpotter.infrastructure.identity.tokens import mint_token, revoke_token
from promptpotter.infrastructure.store.account_spend import account_bill
from promptpotter.infrastructure.store.io import write_bytes, write_json
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.stores import build_stores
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

pytestmark = pytest.mark.usefixtures("served_home")


def _owned(paths: IdentityPaths, user_id: str, email: str | None = None) -> None:
    """*user_id*'s account, opened, its email `{user_id}@x.com` unless named."""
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
            workspace=WorkspaceDir(self.box.paths.root), holder=CampaignLaunch("ds1", slot="machine"),
        )  # fmt: skip
        pressed = _sent(by or self.box.browser, CommandKind.MINT_CAMPAIGN, self.asked)
        assert pressed.status_code == 200, pressed.text
        (queued,) = machine.list_queued()
        before = moved()
        cut(self.box.paths)
        await asyncio.to_thread(machine.release, held.job_id)
        assert self.asks.pop() == queued.job_id, "guard: the freed slot promoted another launch"
        outcome = await worker.work(queued.job_id)
        filed = machine.refusal(queued.job_id)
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


async def test_a_delegates_queued_launch_whose_grant_grew_while_it_waited_runs(full_box: _FullBox) -> None:
    _granted(full_box.box.paths, CAMPAIGN_CREATE_CAP)
    acted = await full_box.acts("owner-9", lambda paths: _granted(paths, CAMPAIGN_CREATE_CAP, CAMPAIGN_RUN_CAP))
    assert acted == (StopOutcome.SUCCESS, None, True), f"a delegate still granted ended {acted}"


async def test_a_queued_launch_is_refused_once_its_account_or_token_no_longer_holds_it(full_box: _FullBox) -> None:
    # A row is the tenant it queued in, by which door, and what befell its account there; a
    # blocklist that does not load blocks everyone.
    paths, browser = full_box.box.paths, full_box.box.browser
    token = _minted(browser, "create", "run")
    revoked = functools.partial(revoke_token, user_id="writer-1", token_id=token["token"]["id"])
    for tenant, by, befell, cut, code in (
        ("writer-1", browser, "blocked", lambda paths: _blocked(paths, "writer@x.com"), "not_found"),
        ("writer-1", browser, "the list torn", lambda paths: write_bytes(paths.blocklist, b""), "not_found"),
        ("writer-1", browser, "a delegate now", lambda paths: _granted(paths, CAMPAIGN_CREATE_CAP), "not_found"),
        ("owner-9", browser, "its owner blocked", lambda paths: _blocked(paths, "owner-9@x.com"), "not_found"),
        ("writer-1", _bearer(token["secret"]), "its token revoked", lambda paths: revoked(paths.tokens), "token_revoked"),
    ):  # fmt: skip
        paths.blocklist.unlink(missing_ok=True)
        _ungranted(paths)
        if tenant == "owner-9":
            _granted(paths, CAMPAIGN_CREATE_CAP)
        acted = await full_box.acts(tenant, cut, by)
        assert acted == (StopOutcome.FAILED, code, False), f"{befell}, it ended {acted}"


async def test_an_asker_reads_at_its_turn_as_its_door_reads_it(sign_up: _SignUp, token_box: _TokenBox) -> None:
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
    for torn in (paths.grants, paths.blocklist):
        write_bytes(torn, b"")
    terminal = default_identity("writer-1")
    assert identity_of_asker(Asker.of(terminal), Door.TERMINAL, paths) == terminal, "a grant was read for it"


def test_a_launch_asked_with_no_sign_in_acts_at_its_turn_only_where_its_door_still_admits_one(
    token_box: _TokenBox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A row is the door it was asked through, whether the API's auth is off at its turn, and
    # whether it acts there as the tenant it names (the terminal is the box's own).
    unsigned = Asker("eve-id", None, None)
    for door, signing, acts in (
        (Door.API, "on", False),
        (Door.API, "off", True),
        (Door.TERMINAL, "on", True),
        (Door.HOST, "on", True),
    ):
        monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", signing)
        try:
            acted = identity_of_asker(unsigned, door, token_box.paths) == default_identity("eve-id")
        except UnauthorizedError:
            acted = False
        assert acted is acts, f"asked through {door} with auth {signing}, it acted: {acted}"


def test_a_delegates_token_dies_with_its_grant(token_box: _TokenBox) -> None:
    paths = token_box.paths
    _owned(paths, "owner-9")
    _granted(paths, CAMPAIGN_STEP_CAP)
    delegate = account_identity(token_box.writer, paths)
    assert acting_principal(delegate).id != delegate.user_id, "guard: not a delegate"
    secret = account.mint_token(build_stores(delegate, root=fact_root()), "ci", ["step"]).secret

    def tenant() -> object:
        me = _bearer(secret).get("/api/v1/auth/me")
        return me.json().get("tenant_id") if me.status_code == 200 else me.status_code

    assert tenant() == "owner-9", "a delegate's token did not act in its delegator's account"
    _ungranted(paths)
    assert tenant() != "owner-9", "a delegate's token outlived its grant in its delegator's account"
