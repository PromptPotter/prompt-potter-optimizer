"""The acts on an account: what it sets on itself, its keys and tokens, the host's acts on others, the bulletins."""

import shlex

from promptpotter.application import account, bulletins
from promptpotter.application.account import AccountDeleted, AccountKey, MintedToken, RemovedKey
from promptpotter.application.commands.dispatcher import Dispatched, Replaying
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import (
    AcceptTermsPayload,
    BlockEmailPayload,
    CommandPayload,
    DeleteAccountPayload,
    DismissBulletinPayload,
    GrantDelegationPayload,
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


def delete_account(dispatched: Dispatched[DeleteAccountPayload]) -> AccountDeleted:
    """The host's act on any account, or an account's own at the API on itself alone. Its row is not `retry_keyed`: a
    retry finds no account."""
    user_id = dispatched.payload.user_id
    stores = dispatched.dispatcher.stores
    own = acting_principal(stores.identity).id
    if dispatched.door is not Door.API or user_id != own:
        return account.delete_account(stores.root, user_id, actor=_host_acts(dispatched))
    deleted = account.delete_account(stores.root, user_id, actor=f"self:{own}")
    # Its own trail went with it, so the box's log is where the erasure is read. The copies `deploy-linux/update.sh` takes
    # (`COPY`) stand beside the data root, where the app writes nothing.
    notify_operator(
        f"Account {user_id} deleted itself. Kept: {deleted.kept}\n"
        "Copies `update.sh` took of the data root may still hold its files, until later updates remove them. This takes "
        f"the files out of every copy now:\nsudo find {shlex.quote(str(stores.root.home))}.before-update* "
        f"-type d -name {user_id} -prune -exec rm -rf {{}} +",
        ring=False,
        root=stores.root,
    )
    return deleted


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
