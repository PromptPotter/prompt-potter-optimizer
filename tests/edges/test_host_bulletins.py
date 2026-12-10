"""Only the host posts a bulletin, and an account's dismissals are its own
(`promptpotter/infrastructure/identity/bulletin_board.py`)."""

import asyncio
import uuid

import pytest
from factories import fact_root, workspace
from pydantic import SecretStr

from edges.security_world import _bearer, _minted, _sent, _TokenBox, _uploader
from promptpotter.application import account, bulletins
from promptpotter.application.account import account_of, blocked_emails, put_account_key
from promptpotter.application.browser_sign_in import claim_box
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.domain.command_kinds import CommandKind, Door
from promptpotter.domain.command_payloads import (
    BlockEmailPayload,
    CommandPayload,
    DeleteAccountPayload,
    DismissBulletinPayload,
    PostBulletinPayload,
    UnblockEmailPayload,
    WithdrawBulletinPayload,
)
from promptpotter.domain.cycle_paths import WorkspaceDir
from promptpotter.domain.job import CampaignLaunch
from promptpotter.infrastructure.identity.bulletin_board import read_board
from promptpotter.infrastructure.identity.grants import IdentityPaths, grant_principal, list_grants
from promptpotter.infrastructure.identity.oidc import OIDCSessionStore
from promptpotter.infrastructure.identity.tokens import account_tokens as account_tokens_of
from promptpotter.infrastructure.identity.tokens import mint_token
from promptpotter.infrastructure.outbound import filed_notices
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import count_accounts
from promptpotter.shared.errors import ConflictError, NotFoundError, PayloadInvalidError
from promptpotter.shared.identity import CAMPAIGN_STEP_CAP, TERMINAL_IDENTITY_ID

pytestmark = pytest.mark.usefixtures("served_home")


async def _filed(stores: Stores, payload: CommandPayload, door: Door = Door.API) -> None:
    await CommandDispatcher(stores).dispatch(CommandCall(payload, uuid.uuid4().hex, door=door))


async def test_only_the_host_posts_a_bulletin_and_a_dismissal_is_its_accounts_alone() -> None:
    host, ada, bo = workspace(), _uploader("ada"), _uploader("bo")
    board = IdentityPaths(fact_root().projects_root).bulletins
    with pytest.raises(PayloadInvalidError) as refused:
        await _filed(ada, PostBulletinPayload(text="a wipe at noon", pops_up=True))
    assert refused.value.code == "bulletin_posted_by_host" and not board.exists(), "a guest posted"
    await _filed(host, PostBulletinPayload(text="a wipe at noon", pops_up=True), Door.TERMINAL)
    (posted,) = bulletins.account_bulletins(bo).bulletins
    for _ in range(2):
        await _filed(ada, DismissBulletinPayload(bulletin_id=posted.id))
    with pytest.raises(NotFoundError):
        await _filed(bo, DismissBulletinPayload(bulletin_id="never-posted"))
    read = {
        who: [(b.pops_up, b.dismissed) for b in bulletins.account_bulletins(stores).bulletins]
        for who, stores in (("host", host), ("ada", ada), ("bo", bo))
    }
    assert read == {"host": [(True, False)], "ada": [(True, True)], "bo": [(True, False)]}, read
    assert read_board(board).dismissed == {"ada": (posted.id,)}, "a dismissal was kept twice"
    # Withdrawn by the host alone, the bulletin leaves every account and takes its dismissals.
    withdrawn = WithdrawBulletinPayload(bulletin_id=posted.id)
    with pytest.raises(PayloadInvalidError):
        await _filed(ada, withdrawn)
    with pytest.raises(NotFoundError):
        await _filed(host, WithdrawBulletinPayload(bulletin_id="never-posted"), Door.TERMINAL)
    await _filed(host, withdrawn, Door.TERMINAL)
    assert not bulletins.account_bulletins(bo).bulletins, "a withdrawn bulletin still stands"
    assert read_board(board).dismissed == {}, "a withdrawn bulletin's dismissal was kept"


@pytest.mark.usefixtures("offline")
async def test_the_hosts_administration_is_filed_at_its_terminal_alone_never_at_the_api() -> None:
    host, ada = workspace(), _uploader("ada")
    blocked = BlockEmailPayload(email="eve@x.com")
    for stores, door in ((ada, Door.TERMINAL), (host, Door.API)):
        with pytest.raises(PayloadInvalidError) as refused:
            await _filed(stores, blocked, door)
        assert refused.value.code == "administered_by_host" and not blocked_emails(fact_root())
    await _filed(host, blocked, Door.TERMINAL)
    assert blocked_emails(fact_root()) == ["eve@x.com"]
    await _filed(host, UnblockEmailPayload(email="eve@x.com"), Door.TERMINAL)
    assert blocked_emails(fact_root()) == []


async def test_an_accounts_deletion_drops_every_survivor_row_it_owns_its_dismissals_with_them() -> None:
    # A row left behind keeps a deleted account's door open (a bearer, a sign-in, a delegate) or
    # carries what it owned into whoever next signs in under its id.
    host, ada, paths = workspace(), _uploader("ada"), IdentityPaths(fact_root().projects_root)
    for opened in (host, ada):
        await asyncio.to_thread(account_of, opened)
    put_account_key(ada, "openai", SecretStr("sk-ada-0123456789"))
    mint_token(paths.tokens, user_id="ada", name="t", scopes=frozenset({CAMPAIGN_STEP_CAP}))
    grant_principal(
        paths.grants, sub_principal_user_id="ada-bot", delegated_by_user_id="ada",
        capabilities=frozenset({CAMPAIGN_STEP_CAP}), note="", actor="host",
        audit_path=paths.grants_audit,
    )  # fmt: skip
    OIDCSessionStore(paths.sessions_dir).create(
        user_id="ada", tenant_id="ada", issuer="i", subject="s", email=None, provider="google"
    )
    await _filed(host, PostBulletinPayload(text="a wipe at noon"), Door.TERMINAL)
    (posted,) = bulletins.account_bulletins(ada).bulletins
    await _filed(ada, DismissBulletinPayload(bulletin_id=posted.id))
    deleted = DeleteAccountPayload(user_id="ada")
    for stores, door in ((ada, Door.TERMINAL), (host, Door.API)):
        with pytest.raises(PayloadInvalidError):
            await _filed(stores, deleted, door)
    with pytest.raises(ConflictError) as refused:
        await _filed(host, DeleteAccountPayload(user_id=TERMINAL_IDENTITY_ID), Door.TERMINAL)
    assert refused.value.code == "host_undeletable"
    registry = JobRegistry.attach(fact_root().jobs_dir)
    asked = await asyncio.to_thread(
        registry.create, user_id="ada", principal_id="ada", workspace=WorkspaceDir(ada.base_dir),
        hop=None, holder=CampaignLaunch("ds1", slot="machine"),
    )  # fmt: skip
    with pytest.raises(ConflictError) as running:
        await _filed(host, deleted, Door.TERMINAL)
    assert running.value.code == "account_running" and ada.base_dir.is_dir()
    await asyncio.to_thread(registry.release, asked.job_id)
    await _filed(host, deleted, Door.TERMINAL)
    left = {
        "tree": ada.base_dir.exists(),
        "tokens": bool(account_tokens_of(paths.tokens, "ada")),
        "grants": bool(list_grants(paths.grants)),
        "sign-ins": any(paths.sessions_dir.glob("*.json")),
        "dismissals": bool(read_board(paths.bulletins).dismissed),
    }
    assert not any(left.values()), f"a deleted account left {left}"


async def test_an_account_deletes_itself_at_the_api_and_no_other() -> None:
    # Erasure on request: an account presses its own deletion, never another's.
    ada, bo, host = _uploader("ada"), _uploader("bo"), workspace()
    for opened in (ada, bo, host):
        await asyncio.to_thread(account_of, opened)
    offered = {
        stores.identity.user_id: account.me(stores, account.account_read(stores), configured=())
        for stores in (ada, host)
    }
    assert {who: read.deletable for who, read in offered.items()} == {"ada": True, TERMINAL_IDENTITY_ID: False}, (
        "the host's Profile offered the deletion it is refused"
    )
    with pytest.raises(PayloadInvalidError) as refused:
        await _filed(ada, DeleteAccountPayload(user_id="bo"), Door.API)
    assert refused.value.code == "administered_by_host" and bo.base_dir.is_dir()
    await _filed(ada, DeleteAccountPayload(user_id="ada"), Door.API)
    assert count_accounts(fact_root().projects_root) == 2, "an account's own deletion left it"
    assert not ada.base_dir.exists(), "its own deletion's filing re-made the erased tree"
    told = [n.text for n in filed_notices(fact_root()) if n.about == ""]
    assert told == ["Account ada deleted itself."], f"the operator read {told}"


@pytest.mark.usefixtures("offline")
async def test_the_hosts_claim_carries_the_terminals_dismissals_to_the_host() -> None:
    terminal = workspace()
    await _filed(terminal, PostBulletinPayload(text="a wipe at noon", pops_up=True), Door.TERMINAL)
    (posted,) = bulletins.account_bulletins(terminal).bulletins
    await _filed(terminal, DismissBulletinPayload(bulletin_id=posted.id), Door.TERMINAL)
    claimed = await asyncio.to_thread(claim_box, fact_root(), user_id="owner-9", email=None)
    assert claimed is None
    assert read_board(IdentityPaths(fact_root().projects_root).bulletins).dismissed == {"owner-9": (posted.id,)}


async def test_an_account_reads_its_bulletins_at_the_api_and_only_its_session_dismisses_one(
    token_box: _TokenBox,
) -> None:
    await _filed(workspace(), PostBulletinPayload(text="a wipe at noon"), Door.TERMINAL)
    bearer = _bearer(_minted(token_box.browser, "step", "run", "create")["secret"])
    for client in (token_box.browser, bearer):
        (row,) = client.get("/api/v1/auth/bulletins").json()["bulletins"]
        assert (row["text"], row["dismissed"]) == ("a wipe at noon", False), row
    posted = {"bulletin_id": row["id"]}
    assert _sent(bearer, CommandKind.DISMISS_BULLETIN, posted).status_code == 404, "a token dismissed"
    assert _sent(token_box.browser, CommandKind.POST_BULLETIN, {"text": "x"}).status_code == 422
    assert _sent(token_box.browser, CommandKind.DISMISS_BULLETIN, posted).status_code == 202
    (row,) = bearer.get("/api/v1/auth/bulletins").json()["bulletins"]
    assert row["dismissed"], "the session's dismissal was not its account's"
