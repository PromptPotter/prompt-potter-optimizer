"""A caller is refused at the dispatcher's gate whatever its door, when it lacks the rung or the door its kind
is filed at (`promptpotter/application/commands/dispatcher.py::CommandDispatcher.open`)."""

import asyncio
import dataclasses

import pytest
from factories import fact_root, priced, workspace
from pydantic import SecretStr

from edges.factories import minted_inner_tree
from edges.security_world import _command, _HostTenant, _tree, _uploader, _who
from promptpotter.application.account import account_of, blocked_emails, delete_account, sign_in
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.application.embedded_run import host_dispatcher
from promptpotter.application.host_surface import CallTool, HostSession
from promptpotter.domain.command_events import WORKSPACE_SUBJECT
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    BlockEmailPayload,
    CancelPayload,
    DeleteAccountPayload,
    MintCampaignPayload,
    SetApiKeyPayload,
    SetUserSettingsPayload,
)
from promptpotter.domain.records.money import Hold
from promptpotter.domain.spend import Budget
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.errors import BadRequestError, NotFoundError, PayloadInvalidError
from promptpotter.shared.identity import CAMPAIGN_RUN_CAP, OWNER_COMMAND_CAPABILITIES


async def test_a_caller_without_the_rung_is_refused_at_the_dispatchers_gate_whatever_the_door(
    host_tenant: _HostTenant,
) -> None:
    # A host session serves the stdio door and the HTTP one alike; nothing of its upload is kept.
    _, caller, _, _, keyed, upload = host_tenant
    stores = caller.stores
    unranked = dataclasses.replace(stores.identity, capabilities=frozenset())
    session = HostSession(Caller.holding(dataclasses.replace(stores, identity=unranked)))
    before = await asyncio.to_thread(_tree, stores)
    with pytest.raises(NotFoundError):
        await session.answer(CallTool("ingest-upload", keyed(upload)))
    assert await asyncio.to_thread(_tree, stores) == before, "a refused upload was kept"
    # A cancel needs the rung of the kind it cancels: a delegate holding another is refused, never told it exists.
    owner = workspace(_who("owner-1"))
    minted = _command(MintCampaignPayload(dataset_name="d"), "2026-01-01T00:00:00Z", WORKSPACE_SUBJECT)
    owner.commands.append(minted)

    def delegate(held: str) -> Stores:
        acting = {"principal": "delegate-1", "delegated_by": "owner-1"}
        return workspace(dataclasses.replace(_who("owner-1"), claims=acting, capabilities=frozenset({held})))

    cancel = CommandCall(CancelPayload(command_id=minted.command_id), door=Door.API)
    host, ada = workspace(), _uploader("ada")
    held_from_hosts = SetApiKeyPayload(provider="openrouter", secret=SecretStr("sk-host-aaaa"))
    for row, sender, call, refused, code in (
        ("a host's kind its press keeps from hosts", await host_dispatcher(host), CommandCall(held_from_hosts, door=Door.HOST), BadRequestError, None),
        ("the host's administration at the API", CommandDispatcher(host), CommandCall(BlockEmailPayload(email="eve@x.com"), door=Door.API), PayloadInvalidError, "administered_by_host"),
        ("an account deleting another at the API", CommandDispatcher(ada), CommandCall(DeleteAccountPayload(user_id="bo"), door=Door.API), PayloadInvalidError, "administered_by_host"),
        ("a delegate's cancel past its rung", CommandDispatcher(delegate(CAMPAIGN_RUN_CAP)), cancel, NotFoundError, None),
    ):  # fmt: skip
        with pytest.raises(refused) as raised:
            await sender.dispatch(call)
        assert code in (None, raised.value.code), f"{row}: refused as {raised.value.code}"
    assert not host.api_keys.load() and not blocked_emails(fact_root()), "a refused act landed"
    await CommandDispatcher(delegate(minted.kind.capability)).dispatch(cancel)


async def test_a_call_in_flight_across_its_accounts_erase_re_makes_nothing() -> None:
    # A privacy loss: the retry of a keyed command filed the erased account's directory and log again, or its part of an
    # inner tree outlived it.
    ada = dataclasses.replace(_who("ada"), capabilities=OWNER_COMMAND_CAPABILITIES)
    stores = build_stores(ada, root=fact_root())
    await asyncio.to_thread(sign_in, stores, device=None)
    inner = await asyncio.to_thread(minted_inner_tree, stores, "outer__000001", "c0")
    call = CommandCall(SetUserSettingsPayload(demo_mode_enabled=True), idempotency_key="k", door=Door.API)
    await CommandDispatcher(stores).dispatch(call)
    await asyncio.to_thread(delete_account, stores.root, "ada", actor="host")
    with pytest.raises(NotFoundError):
        await CommandDispatcher(stores).dispatch(call)
    with pytest.raises(NotFoundError):
        await asyncio.to_thread(account_of, stores)
    assert not stores.base_dir.exists(), "an erased account stands again"
    assert not inner.projects_root.exists(), "an erased account's inner runs stayed"


def test_a_sign_ins_next_account_opens_on_what_the_coupon_had_paid_for_its_last() -> None:
    # Money nobody gets back: the coupon read full again, or the first deletion's draw counted twice by the second.
    stores = build_stores(_who("person-1"), root=fact_root())
    sign_in(stores, device=None)
    for call, cost in (("billed", 0.2), ("unpriced", None)):
        stores.charges.file(Hold.account(call, Budget(usd=0.1, tokens=5), parent=None))
        stores.charges.settle(call, "host", [(priced(cost), 5)])
    paid = stores.charges.folded.coupon_spent
    assert (paid.used_usd, paid.unreported_usd, paid.used_tokens) == (0.2, 0.1, 10)
    for _ in range(2):
        delete_account(stores.root, "person-1", actor="host")
        sign_in(stores, device=None)
        assert stores.charges.folded.coupon_spent == paid, "a deletion moved what the coupon paid"
