"""The acts on an account: what it sets on itself, its keys and tokens, the host's acts on others, the bulletins."""

from __future__ import annotations

import asyncio
from dataclasses import replace

from promptpotter.application import account, bulletins
from promptpotter.application.account import AccountKey, AccountTokens, MintedToken, RemovedKey
from promptpotter.application.commands.dispatcher import Applier, Dispatched, Replaying
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    AcceptTermsPayload,
    BlockEmailPayload,
    CommandPayload,
    DeleteAccountPayload,
    DismissBulletinPayload,
    GrantDelegationPayload,
    ListApiTokensPayload,
    MintApiTokenPayload,
    PostBulletinPayload,
    RemoveApiKeyPayload,
    RevokeApiTokenPayload,
    RevokeDelegationPayload,
    SetApiKeyPayload,
    SetCouponPayload,
    SetUserSettingsPayload,
    UnblockEmailPayload,
    WithdrawBulletinPayload,
)
from promptpotter.infrastructure.identity.accounts import host_user_id
from promptpotter.infrastructure.outbound import notify_operator
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.identity import CAMPAIGN_CAP_BY_NAME, acting_principal, capabilities_from_names


async def set_user_settings(dispatched: Dispatched[SetUserSettingsPayload]) -> Applier[account.UserSettings]:
    stores = dispatched.dispatcher.stores
    sent = account.UserSettings(demo_mode_enabled=dispatched.payload.demo_mode_enabled)
    return Applier.blocking(lambda: account.set_user_settings(stores, sent))


async def settings_set(replaying: Replaying[SetUserSettingsPayload]) -> account.UserSettings:
    # Its key names this payload, so the first act set exactly these.
    return account.UserSettings(demo_mode_enabled=replaying.payload.demo_mode_enabled)


async def accept_terms(dispatched: Dispatched[AcceptTermsPayload]) -> Applier[account.TermsConsent]:
    stores, version = dispatched.dispatcher.stores, dispatched.payload.version
    return Applier.blocking(lambda: account.accept_terms(stores, version))


async def terms_accepted(replaying: Replaying[AcceptTermsPayload]) -> account.TermsConsent:
    # One consent line per act: a retry writes none.
    version = replaying.payload.version
    return account.TermsConsent(terms_version=TERMS_VERSION, terms_accepted_version=version)


async def set_api_key(dispatched: Dispatched[SetApiKeyPayload]) -> Applier[AccountKey]:
    """Its payload is `unmatched`: no retry is answered as it, so it replays nothing."""
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    return Applier.blocking(lambda: account.put_account_key(stores, payload.provider, payload.secret))


async def remove_api_key(dispatched: Dispatched[RemoveApiKeyPayload]) -> Applier[RemovedKey]:
    stores, provider = dispatched.dispatcher.stores, dispatched.payload.provider
    return Applier.blocking(lambda: account.remove_account_key(stores, provider))


async def key_removed(replaying: Replaying[RemoveApiKeyPayload]) -> RemovedKey:
    # Its key names this payload, so the first act emptied exactly this slot.
    return RemovedKey(provider=replaying.payload.provider)


async def mint_api_token(dispatched: Dispatched[MintApiTokenPayload]) -> Applier[MintedToken]:
    """Its payload is `unmatched`: its answer is the text's one copy, so it replays nothing."""
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    return Applier.blocking(lambda: account.mint_token(stores, payload.name, payload.scopes))


async def list_api_tokens(dispatched: Dispatched[ListApiTokensPayload]) -> Applier[AccountTokens]:
    stores = dispatched.dispatcher.stores
    return Applier.blocking(lambda: account.account_tokens(stores))


async def tokens_listed(replaying: Replaying[ListApiTokensPayload]) -> AccountTokens:
    # A listing acts on nothing, so a retry lists again.
    return await asyncio.to_thread(account.account_tokens, replaying.stores)


async def revoke_api_token(dispatched: Dispatched[RevokeApiTokenPayload]) -> Applier[object]:
    stores, token_id = dispatched.dispatcher.stores, dispatched.payload.token_id
    return Applier.blocking(lambda: account.revoke_token(stores, token_id))


def _host_acts[P: CommandPayload](dispatched: Dispatched[P]) -> str:
    """The host's act, refused any other; its audit's actor is the door it came through."""
    account.require_host(dispatched.dispatcher.stores, dispatched.door)
    return f"door:{dispatched.door.value}"


async def block_email(dispatched: Dispatched[BlockEmailPayload]) -> Applier[object]:
    actor, email = _host_acts(dispatched), dispatched.payload.email
    return Applier.blocking(lambda: account.block_email(dispatched.dispatcher.stores.root, email, actor=actor))


async def unblock_email(dispatched: Dispatched[UnblockEmailPayload]) -> Applier[object]:
    actor, email = _host_acts(dispatched), dispatched.payload.email
    return Applier.blocking(lambda: account.unblock_email(dispatched.dispatcher.stores.root, email, actor=actor))


async def grant_delegation(dispatched: Dispatched[GrantDelegationPayload]) -> Applier[object]:
    actor, payload = _host_acts(dispatched), dispatched.payload
    caps = capabilities_from_names(payload.capabilities.split(","))
    if not caps:
        raise OperatorInputError(f"Name at least one capability ({', '.join(sorted(CAMPAIGN_CAP_BY_NAME))}).")

    def apply() -> None:
        stores = dispatched.dispatcher.stores
        delegator = host_user_id(stores.shared_root)
        if delegator is None:
            raise OperatorInputError("No host account to delegate from: sign in once first.", code="host_unsigned")
        account.grant(stores.root, payload.user_id, delegator=delegator, capabilities=caps, actor=actor)

    return Applier.blocking(apply)


async def revoke_delegation(dispatched: Dispatched[RevokeDelegationPayload]) -> Applier[object]:
    actor, user_id = _host_acts(dispatched), dispatched.payload.user_id
    return Applier.blocking(lambda: account.revoke_grant(dispatched.dispatcher.stores.root, user_id, actor=actor))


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
            dispatched.dispatcher.stores.shared_root, payload.user_id, payload.budget, afresh=payload.afresh
        )
    )


async def post_bulletin(dispatched: Dispatched[PostBulletinPayload]) -> Applier[object]:
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    return Applier.blocking(lambda: bulletins.post_bulletin(stores, text=payload.text, pops_up=payload.pops_up))


async def withdraw_bulletin(dispatched: Dispatched[WithdrawBulletinPayload]) -> Applier[object]:
    stores, bulletin_id = dispatched.dispatcher.stores, dispatched.payload.bulletin_id
    return Applier.blocking(lambda: bulletins.withdraw_bulletin(stores, bulletin_id))


async def dismiss_bulletin(dispatched: Dispatched[DismissBulletinPayload]) -> Applier[object]:
    stores, bulletin_id = dispatched.dispatcher.stores, dispatched.payload.bulletin_id
    return Applier.blocking(lambda: bulletins.dismiss_bulletin(stores, bulletin_id))
