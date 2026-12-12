"""The acts on an account: what it sets on itself, its keys and tokens, the host's acts on others, the bulletins."""

import asyncio

from promptpotter.application import account, bulletins
from promptpotter.application.account import AccountKey, AccountTokens, MintedToken, RemovedKey
from promptpotter.application.commands.dispatcher import Dispatched, Handled, Replaying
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


def set_user_settings(dispatched: Dispatched[SetUserSettingsPayload]) -> account.UserSettings:
    sent = account.UserSettings(demo_mode_enabled=dispatched.payload.demo_mode_enabled)
    return account.set_user_settings(dispatched.dispatcher.stores, sent)


async def settings_set(replaying: Replaying[SetUserSettingsPayload]) -> account.UserSettings:
    # Its key names this payload, so the first act set exactly these.
    return account.UserSettings(demo_mode_enabled=replaying.payload.demo_mode_enabled)


def accept_terms(dispatched: Dispatched[AcceptTermsPayload]) -> account.TermsConsent:
    return account.accept_terms(dispatched.dispatcher.stores, dispatched.payload.version)


async def terms_accepted(replaying: Replaying[AcceptTermsPayload]) -> account.TermsConsent:
    # One consent line per act: a retry writes none.
    return account.TermsConsent(terms_version=TERMS_VERSION, terms_accepted_version=replaying.payload.version)


def set_api_key(dispatched: Dispatched[SetApiKeyPayload]) -> AccountKey:
    """Its row is not `retry_keyed`: no retry is answered as it, so it replays nothing."""
    payload = dispatched.payload
    return account.put_account_key(dispatched.dispatcher.stores, payload.provider, payload.secret)


def remove_api_key(dispatched: Dispatched[RemoveApiKeyPayload]) -> RemovedKey:
    return account.remove_account_key(dispatched.dispatcher.stores, dispatched.payload.provider)


async def key_removed(replaying: Replaying[RemoveApiKeyPayload]) -> RemovedKey:
    # Its key names this payload, so the first act emptied exactly this slot.
    return RemovedKey(provider=replaying.payload.provider)


def mint_api_token(dispatched: Dispatched[MintApiTokenPayload]) -> MintedToken:
    """Its row is not `retry_keyed`: its answer is the text's one copy, so it replays nothing."""
    payload = dispatched.payload
    return account.mint_token(dispatched.dispatcher.stores, payload.name, payload.scopes)


def list_api_tokens(dispatched: Dispatched[ListApiTokensPayload]) -> AccountTokens:
    return account.account_tokens(dispatched.dispatcher.stores)


async def tokens_listed(replaying: Replaying[ListApiTokensPayload]) -> AccountTokens:
    # A listing acts on nothing, so a retry lists again.
    return await asyncio.to_thread(account.account_tokens, replaying.stores)


def revoke_api_token(dispatched: Dispatched[RevokeApiTokenPayload]) -> None:
    account.revoke_token(dispatched.dispatcher.stores, dispatched.payload.token_id)


def _host_acts[P: CommandPayload](dispatched: Dispatched[P]) -> str:
    """The host's act, refused any other (filed, and ended `rejected`); its audit's actor is the door it came
    through."""
    account.require_host(dispatched.dispatcher.stores, dispatched.door)
    return f"door:{dispatched.door.value}"


def block_email(dispatched: Dispatched[BlockEmailPayload]) -> None:
    actor = _host_acts(dispatched)
    account.block_email(dispatched.dispatcher.stores.root, dispatched.payload.email, actor=actor)


def unblock_email(dispatched: Dispatched[UnblockEmailPayload]) -> None:
    actor = _host_acts(dispatched)
    account.unblock_email(dispatched.dispatcher.stores.root, dispatched.payload.email, actor=actor)


def grant_delegation(dispatched: Dispatched[GrantDelegationPayload]) -> None:
    actor, payload, stores = _host_acts(dispatched), dispatched.payload, dispatched.dispatcher.stores
    caps = capabilities_from_names(payload.capabilities.split(","))
    if not caps:
        raise OperatorInputError(f"Name at least one capability ({', '.join(sorted(CAMPAIGN_CAP_BY_NAME))}).")
    delegator = host_user_id(stores.shared_root)
    if delegator is None:
        raise OperatorInputError("No host account to delegate from: sign in once first.", code="host_unsigned")
    account.grant(stores.root, payload.user_id, delegator=delegator, capabilities=caps, actor=actor)


def revoke_delegation(dispatched: Dispatched[RevokeDelegationPayload]) -> None:
    actor = _host_acts(dispatched)
    account.revoke_grant(dispatched.dispatcher.stores.root, dispatched.payload.user_id, actor=actor)


def delete_account(dispatched: Dispatched[DeleteAccountPayload]) -> Handled[None]:
    """The host's act on any account, or an account's own at the API on itself alone."""
    user_id = dispatched.payload.user_id
    stores = dispatched.dispatcher.stores
    own, projects_root = acting_principal(stores.identity).id, stores.shared_root
    if dispatched.door is not Door.API or user_id != own:
        account.delete_account(projects_root, user_id, actor=_host_acts(dispatched))
        return Handled(None)
    account.delete_account(projects_root, user_id, actor=f"self:{own}")
    # Its own trail went with it, so the box's log is where the erasure is read.
    notify_operator(f"Account {user_id} deleted itself.", ring=False, root=stores.root)
    return Handled(None, erases_filing=True)


def set_coupon(dispatched: Dispatched[SetCouponPayload]) -> None:
    _host_acts(dispatched)
    payload = dispatched.payload
    account.set_coupon(dispatched.dispatcher.stores.shared_root, payload.user_id, payload.budget, afresh=payload.afresh)


def post_bulletin(dispatched: Dispatched[PostBulletinPayload]) -> None:
    payload = dispatched.payload
    bulletins.post_bulletin(dispatched.dispatcher.stores, text=payload.text, pops_up=payload.pops_up)


def withdraw_bulletin(dispatched: Dispatched[WithdrawBulletinPayload]) -> None:
    bulletins.withdraw_bulletin(dispatched.dispatcher.stores, dispatched.payload.bulletin_id)


def dismiss_bulletin(dispatched: Dispatched[DismissBulletinPayload]) -> None:
    bulletins.dismiss_bulletin(dispatched.dispatcher.stores, dispatched.payload.bulletin_id)
