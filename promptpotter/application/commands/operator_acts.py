from __future__ import annotations

from dataclasses import replace

from promptpotter.application import account
from promptpotter.application.commands.dispatcher import Applier, Dispatched
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    BlockEmailPayload,
    CommandPayload,
    DeleteAccountPayload,
    GrantDelegationPayload,
    RevokeDelegationPayload,
    SetCouponPayload,
    UnblockEmailPayload,
)
from promptpotter.infrastructure.identity.accounts import host_user_id
from promptpotter.infrastructure.outbound import notify_operator
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.identity import (
    CAMPAIGN_CAP_BY_NAME,
    acting_principal,
    capabilities_from_names,
)


def _host_acts[P: CommandPayload](dispatched: Dispatched[P]) -> str:
    """The host's act, refused any other; its audit's actor is the door it came through."""
    account.require_host(dispatched.dispatcher.stores, dispatched.door)
    return f"door:{dispatched.door.value}"


async def block_email(dispatched: Dispatched[BlockEmailPayload]) -> Applier[object]:
    actor, email = _host_acts(dispatched), dispatched.payload.email
    return Applier.blocking(
        lambda: account.block_email(dispatched.dispatcher.stores.root, email, actor=actor)
    )


async def unblock_email(dispatched: Dispatched[UnblockEmailPayload]) -> Applier[object]:
    actor, email = _host_acts(dispatched), dispatched.payload.email
    return Applier.blocking(
        lambda: account.unblock_email(dispatched.dispatcher.stores.root, email, actor=actor)
    )


async def grant_delegation(dispatched: Dispatched[GrantDelegationPayload]) -> Applier[object]:
    actor, payload = _host_acts(dispatched), dispatched.payload
    caps = capabilities_from_names(payload.capabilities.split(","))
    if not caps:
        raise OperatorInputError(
            f"Name at least one capability ({', '.join(sorted(CAMPAIGN_CAP_BY_NAME))})."
        )

    def apply() -> None:
        stores = dispatched.dispatcher.stores
        delegator = host_user_id(stores.shared_root)
        if delegator is None:
            raise OperatorInputError(
                "No host account to delegate from: sign in once first.", code="host_unsigned"
            )
        account.grant(
            stores.root, payload.user_id, delegator=delegator, capabilities=caps, actor=actor
        )

    return Applier.blocking(apply)


async def revoke_delegation(dispatched: Dispatched[RevokeDelegationPayload]) -> Applier[object]:
    actor, user_id = _host_acts(dispatched), dispatched.payload.user_id
    return Applier.blocking(
        lambda: account.revoke_grant(dispatched.dispatcher.stores.root, user_id, actor=actor)
    )


async def delete_account(dispatched: Dispatched[DeleteAccountPayload]) -> Applier[object]:
    """The host's act on any account, or an account's own at the API on itself alone."""
    user_id = dispatched.payload.user_id
    stores = dispatched.dispatcher.stores
    own, projects_root = acting_principal(stores.identity).id, stores.shared_root
    if dispatched.door is not Door.API or user_id != own:
        actor = _host_acts(dispatched)
        return Applier.blocking(lambda: account.delete_account(projects_root, user_id, actor=actor))

    def erased() -> object:
        deleted = account.delete_account(projects_root, user_id, actor=f"self:{own}")
        # Its own trail went with it, so the box's log is where the erasure is read.
        notify_operator(f"Account {user_id} deleted itself.", ring=False, root=stores.root)
        return deleted

    return replace(Applier.blocking(erased), erases_filing=True)


async def set_coupon(dispatched: Dispatched[SetCouponPayload]) -> Applier[object]:
    _host_acts(dispatched)
    payload = dispatched.payload
    return Applier.blocking(
        lambda: account.set_coupon(
            dispatched.dispatcher.stores.shared_root,
            payload.user_id,
            payload.budget,
            afresh=payload.afresh,
        )
    )
