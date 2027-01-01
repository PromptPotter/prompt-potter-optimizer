"""The acts on an account: what it sets on itself, its keys and tokens, the host's acts on others, the bulletins."""

import shlex

from promptpotter.application import account, account_holdings, bulletins
from promptpotter.application.commands.dispatcher import Dispatched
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
from promptpotter.infrastructure.identity.grants import IdentityPaths, grant_principal, revoke_principal, set_blocked
from promptpotter.infrastructure.identity.outbound import notify_operator
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.errors import OperatorInputError
from promptpotter.shared.identity import (
    CAMPAIGN_CAP_BY_NAME,
    acting_principal,
    capabilities_from_names,
    default_identity,
)


def set_user_settings(dispatched: Dispatched[SetUserSettingsPayload]) -> account.UserSettings:
    sent = account.UserSettings(demo_mode_enabled=dispatched.payload.demo_mode_enabled)
    account_holdings.account_of(stores := dispatched.dispatcher.stores)
    return account.set_user_settings(stores, sent)


def accept_terms(dispatched: Dispatched[AcceptTermsPayload]) -> account.TermsConsent:
    account.require_live_terms(dispatched.payload.version)
    account_holdings.account_of(stores := dispatched.dispatcher.stores)
    return account.accept_terms(stores)


def set_api_key(dispatched: Dispatched[SetApiKeyPayload]) -> account_holdings.AccountKey:
    """Its row is not `retry_keyed`: its secret joins no id, so no retry is answered as it."""
    stores, sent = dispatched.dispatcher.stores, dispatched.payload
    return account_holdings.set_account_key(stores, sent.key, sent.secret, default=sent.default)


def remove_api_key(dispatched: Dispatched[RemoveApiKeyPayload]) -> account_holdings.RemovedKey:
    return account_holdings.remove_account_key(dispatched.dispatcher.stores, dispatched.payload.key)


def mint_api_token(dispatched: Dispatched[MintApiTokenPayload]) -> account.MintedToken:
    """Its row is not `retry_keyed`: its answer is the text's one copy."""
    stores, payload = dispatched.dispatcher.stores, dispatched.payload
    scopes = account.token_scopes(stores, payload.scopes)
    account_holdings.account_of(stores)
    return account.mint_token(stores, payload.name, scopes)


def revoke_api_token(dispatched: Dispatched[RevokeApiTokenPayload]) -> None:
    account.revoke_token(dispatched.dispatcher.stores, dispatched.payload.token_id)


def _host_acts[P: CommandPayload](dispatched: Dispatched[P]) -> str:
    """The host's act, refused any other (filed, and ended `rejected`); its audit's actor is the door it came
    through."""
    account.require_host(dispatched.dispatcher.stores, dispatched.door)
    return f"door:{dispatched.door.value}"


def _identity[P: CommandPayload](dispatched: Dispatched[P]) -> IdentityPaths:
    return IdentityPaths(dispatched.dispatcher.stores.shared_root)


def block_email(dispatched: Dispatched[BlockEmailPayload]) -> None:
    actor = _host_acts(dispatched)
    set_blocked(_identity(dispatched), dispatched.payload.email, blocked=True, actor=actor)


def unblock_email(dispatched: Dispatched[UnblockEmailPayload]) -> None:
    actor = _host_acts(dispatched)
    set_blocked(_identity(dispatched), dispatched.payload.email, blocked=False, actor=actor)


def grant_delegation(dispatched: Dispatched[GrantDelegationPayload]) -> None:
    actor, payload, stores = _host_acts(dispatched), dispatched.payload, dispatched.dispatcher.stores
    caps = capabilities_from_names(payload.capabilities.split(","))
    if not caps:
        raise OperatorInputError(f"Name at least one capability ({', '.join(sorted(CAMPAIGN_CAP_BY_NAME))}).")
    # A delegate stands on its delegator's account, so the host's is opened first where nobody has.
    host = account_holdings.account_of(build_stores(default_identity(), root=stores.root))
    paths = _identity(dispatched)
    grant_principal(paths, payload.user_id, delegated_by_user_id=host.user_id, capabilities=caps, actor=actor)


def revoke_delegation(dispatched: Dispatched[RevokeDelegationPayload]) -> None:
    actor = _host_acts(dispatched)
    revoke_principal(_identity(dispatched), dispatched.payload.user_id, actor=actor)


def delete_account(dispatched: Dispatched[DeleteAccountPayload]) -> account_holdings.AccountDeleted:
    """The host's act on any account, or an account's own at the API on itself alone. Its row is not `retry_keyed`: a
    retry finds no account."""
    user_id = dispatched.payload.user_id
    stores = dispatched.dispatcher.stores
    own = acting_principal(stores.identity).id
    if dispatched.door is not Door.API or user_id != own:
        return account_holdings.delete_account(stores.root, user_id, actor=_host_acts(dispatched))
    deleted = account_holdings.delete_account(stores.root, user_id, actor=f"self:{own}")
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
    projects_root, sent = dispatched.dispatcher.stores.shared_root, dispatched.payload
    account_holdings.set_coupon(projects_root, sent.user_id, sent.budget, afresh=sent.afresh)


def post_bulletin(dispatched: Dispatched[PostBulletinPayload]) -> None:
    payload = dispatched.payload
    bulletins.post_bulletin(dispatched.dispatcher.stores, text=payload.text, pops_up=payload.pops_up)


def withdraw_bulletin(dispatched: Dispatched[WithdrawBulletinPayload]) -> None:
    bulletins.withdraw_bulletin(dispatched.dispatcher.stores, dispatched.payload.bulletin_id)


def dismiss_bulletin(dispatched: Dispatched[DismissBulletinPayload]) -> None:
    bulletins.dismiss_bulletin(dispatched.dispatcher.stores, dispatched.payload.bulletin_id)
