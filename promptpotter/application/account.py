"""What an account is: its arrival, sign-in, terms and settings, its tokens, and the host's grants and blocks.

It takes an `Account` and knows no campaign, job or charge; what an account has here is `account_holdings.py`'s. Each
fact is stamped ONCE and written to the account's consent trail before ``user.json``, so no account exists without
its record; a write that fails between the two repeats the record on the retry, which reads as the same fact twice and
never as one missing. A terms acceptance is its consent line alone (`user_store.py::UserStore.accepted_terms`).
"""

import time
from collections.abc import Iterable
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import Field

from promptpotter.application.release_notice import ReleaseNotice, held_release
from promptpotter.config.settings import TERMS_VERSION, auth_is_open, settings
from promptpotter.domain.command_kinds import CommandKind, Door, NextAct, filable
from promptpotter.domain.said import Tone
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.visit_device import Device
from promptpotter.infrastructure.identity import accounts, tokens
from promptpotter.infrastructure.identity import grants as grant_files
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    PrincipalGrant,
    grant_principal,
    list_grants,
    revoke_principal,
)
from promptpotter.infrastructure.identity.user_store import Account, ConsentEvent, ConsentLine, User, count_accounts
from promptpotter.infrastructure.store.lines import asked_at_once
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import (
    ConflictError,
    ForbiddenError,
    NotFoundError,
    OperatorInputError,
    UnauthorizedError,
)
from promptpotter.shared.identity import (
    ACCOUNT_TOKENS_CAP,
    DELEGABLE_CAPABILITIES,
    TERMINAL_IDENTITY_ID,
    AccessState,
    IdentityContext,
    acting_principal,
    capabilities_from_names,
    capability_names,
    default_identity,
    display_name,
    require_capability,
)
from promptpotter.shared.worded import Worded


def record_consent(
    account: Account, event: ConsentEvent, *, at: str, subject: str = "", device: Device | None = None
) -> None:
    account.users.record(
        ConsentLine(event=event, user_id=acting_principal(account.identity).id, subject=subject, device=device, at=at)
    )


class Arrival(NamedTuple):
    user: User
    # This call opened the account: the one moment there is somebody new to announce.
    opened: bool


SignInRefusal = Literal[
    "state_invalid_or_expired",
    "code_exchange_failed",
    "provider_returned_error",
    "callback_missing_params",
    "signin_unavailable",
    "accounts_full",
    "box_held",
]


class SignInRefusalInfo(NamedTuple):
    label: str
    tone: Tone


SIGN_IN_REFUSAL_INFO: Worded[SignInRefusal, SignInRefusalInfo] = Worded(
    {
        "state_invalid_or_expired": SignInRefusalInfo(
            "That sign-in took too long and expired. Try Continue with Google again.", "warn"
        ),
        "code_exchange_failed": SignInRefusalInfo("We couldn't verify your sign-in with Google. Try again.", "warn"),
        "provider_returned_error": SignInRefusalInfo(
            "Google sign-in was cancelled. Try again when you're ready.", "attention"
        ),
        "callback_missing_params": SignInRefusalInfo("That sign-in link was incomplete. Try again.", "warn"),
        "signin_unavailable": SignInRefusalInfo(
            "Sign-in is temporarily unavailable. Open a GitHub issue and we'll fix it.", "danger"
        ),
        "accounts_full": SignInRefusalInfo(
            "This server has reached its account limit, so it can't open a new account. "
            "If you already have one, sign in with it.",
            "warn",
        ),
        "box_held": SignInRefusalInfo(
            "Your account can't take over the campaigns of this server's terminal yet: a run holds one, or their "
            "folder can't move. Pause the run or let it end, then sign in. The operator's notice names what holds it.",
            "warn",
        ),
    }
)


class AccountCeilingError(ForbiddenError):
    """The box holds `Settings.MAX_ACCOUNTS` accounts, so no new one opens; an existing one is untouched."""

    code = "accounts_full"


def arriving(account: Account) -> Arrival:
    """The user on file, else the one the account opens with, refused at the box's ceiling. Writes nothing: who opens it
    (`open_account`) holds the accounts lock from here to there."""
    if (user := account.users.load()) is not None:
        return Arrival(user, opened=False)
    held = count_accounts(account.root.projects_root)
    if not account.identity.host and held >= settings.MAX_ACCOUNTS:
        raise AccountCeilingError(
            f"This box holds its ceiling of {settings.MAX_ACCOUNTS} accounts ({held} now), so it opens no new one.",
            details={"accounts": held, "ceiling": settings.MAX_ACCOUNTS},
        )
    return Arrival(_opening(account.identity), opened=True)


class AccountsOpen(StrictModel):
    open: int
    of: int


def accounts_open(signing: accounts.IdentityBundle | None) -> AccountsOpen | None:
    """What `arriving` leaves a stranger, counted off disk once a minute; ``None`` where no stranger may open one."""
    if auth_is_open() or signing is None or not signing.config.configured or settings.MAX_ACCOUNTS <= 0:
        return None
    root, now = signing.paths.projects_root, time.monotonic()

    def counted(last: tuple[float, int] | None) -> tuple[float, int]:
        return last if last and now - last[0] < 60 else (now, count_accounts(root))

    held = asked_at_once(("accounts", root), counted)[1]
    return AccountsOpen(open=max(0, settings.MAX_ACCOUNTS - held), of=settings.MAX_ACCOUNTS)


def open_account(account: Account, user: User, *, device: Device | None) -> None:
    record_consent(account, "account_created", at=user.created_at, device=device)
    account.users.save(user)


def _opening(identity: IdentityContext) -> User:
    return User(
        user_id=str(identity.user_id), tenant_id=str(identity.tenant_id), email=identity.email, created_at=utcnow_iso()
    )


def account_or_opening(account: Account) -> User:
    """The limits and preferences the caller's account holds, writing nothing: one not opened yet
    holds what it would open with (`arriving`)."""
    return account.users.load() or _opening(account.identity)


class ConnectedAccount(StrictModel):
    """One OIDC provider bound to the active session."""

    provider: str
    email: str | None


class MeResponse(StrictModel):
    """The caller's identity envelope, with the provider and consent state the account and consent gates read."""

    user_id: str
    tenant_id: str
    email: str | None
    name: str | None
    provider: str | None
    connected_accounts: list[ConnectedAccount]
    available_providers: list[str]
    capabilities: list[str]
    filable: list[CommandKind] = Field(description="The kinds this account may file (`command_kinds.py::filable`).")
    access_state: AccessState
    terms_version: str | None = Field(description="The terms to accept; null where nobody signs in, so none are asked.")
    terms_accepted_version: str | None
    deletable: bool = Field(description="Whether this account may delete itself: opened, never the host's.")
    release: ReleaseNotice | None = Field(
        description="Whether this install's release is still the one to run: the host's alone, who can upgrade it."
    )


def me(account: Account, user: User | None, *, configured: Iterable[str]) -> MeResponse:
    """``available_providers`` is the *configured* ones minus the connected one; *user* is
    ``None`` for an account not opened yet, which has accepted no terms. Consent is the acting
    principal's: a delegate accepts for itself, never by its delegator's acceptance."""
    identity = account.identity
    email, provider = identity.email, identity.provider
    return MeResponse(
        user_id=str(identity.user_id),
        tenant_id=str(identity.tenant_id),
        email=email,
        name=display_name(email),
        provider=provider,
        connected_accounts=[ConnectedAccount(provider=provider, email=email)] if provider else [],
        available_providers=sorted(set(configured) - {provider}),
        capabilities=sorted(identity.capabilities),
        filable=list(filable(identity)),
        access_state=identity.access_state,
        terms_version=None if identity.tenant_id == TERMINAL_IDENTITY_ID else TERMS_VERSION,
        terms_accepted_version=None if user is None else account.users.accepted_terms(acting_principal(identity).id),
        deletable=user is not None and not identity.host,
        release=held_release() if identity.host else None,
    )


class UserSettings(StrictModel):
    """The caller's per-user preferences."""

    demo_mode_enabled: bool


def user_settings(account: Account) -> UserSettings:
    return UserSettings(demo_mode_enabled=account_or_opening(account).demo_mode_enabled)


def set_user_settings(account: Account, settings_sent: UserSettings) -> UserSettings:
    account.users.update(lambda user: user.model_copy(update=settings_sent.model_dump()))
    return settings_sent


class TermsConsent(StrictModel):
    """The consent state after an accept, in the fields ``/me`` reports it."""

    terms_version: str
    terms_accepted_version: str | None


def require_live_terms(version: str) -> None:
    """A version other than the live ``TERMS_VERSION`` is refused, so the gate re-renders current text."""
    if version != TERMS_VERSION:
        raise ConflictError(
            "Terms version is out of date — reload to accept the current terms.",
            code="terms_version_stale",
            details={"expected": TERMS_VERSION, "received": version},
        )


def accept_terms(account: Account) -> TermsConsent:
    """The live ones. ``accepted_at`` is this server's clock, never the client's: its legal weight rests on that."""
    # The acceptance IS its consent line (`UserStore.accepted_terms`): no account rewrite loses it.
    record_consent(account, "terms_accepted", at=utcnow_iso(), subject=TERMS_VERSION)
    return TermsConsent(terms_version=TERMS_VERSION, terms_accepted_version=TERMS_VERSION)


def registered_or_default_identity(root: Root, explicit_tenant: str | None = None) -> IdentityContext:
    if explicit_tenant:
        return default_identity(tenant_id=explicit_tenant)
    uid = accounts.host_user_id(root.projects_root)
    return default_identity(tenant_id=uid) if uid else default_identity()


def require_host(account: Account, door: Door) -> None:
    """The host's administration of the box (decisions § 0004): never an inbound route, so the API
    door refuses it; every capability-holder reaches the kind, only the host's terminal or bot acts."""
    if door is Door.API or not account.identity.host:
        raise OperatorInputError(
            "Only whoever runs this box administers it, from its terminal or its bot.", code="administered_by_host"
        )


def blocked_emails(root: Root) -> list[str]:
    return grant_files.list_blocked(IdentityPaths(root.projects_root).blocklist)


def block_email(root: Root, email: str, *, actor: str) -> list[str]:
    paths = IdentityPaths(root.projects_root)
    return grant_files.block_email(paths.blocklist, email, actor=actor, audit_path=paths.blocklist_audit)


def unblock_email(root: Root, email: str, *, actor: str) -> list[str]:
    paths = IdentityPaths(root.projects_root)
    return grant_files.unblock_email(paths.blocklist, email, actor=actor, audit_path=paths.blocklist_audit)


def grants(root: Root) -> dict[str, PrincipalGrant]:
    return list_grants(IdentityPaths(root.projects_root).grants)


def revoke_grant(root: Root, sub_user_id: str, *, actor: str) -> bool:
    paths = IdentityPaths(root.projects_root)
    return revoke_principal(paths.grants, sub_principal_user_id=sub_user_id, actor=actor, audit_path=paths.grants_audit)


def grant(root: Root, sub_user_id: str, *, delegator: str, capabilities: frozenset[str], actor: str) -> None:
    paths = IdentityPaths(root.projects_root)
    grant_principal(
        paths.grants,
        sub_principal_user_id=sub_user_id,
        delegated_by_user_id=delegator,
        capabilities=capabilities,
        note=f"via {actor}",
        actor=actor,
        audit_path=paths.grants_audit,
    )


class TokenEntry(StrictModel):
    """One of the account's API tokens, as every read after its mint serves it: never its text."""

    id: str
    name: str
    scopes: list[str] = Field(description="The `grant-delegation` names of what it may command.")
    created_at: str
    revoked_at: str | None


class AccountTokens(StrictModel):
    tokens: list[TokenEntry] = Field(description="Oldest first, the revoked kept beside the live.")
    grantable: list[str] = Field(description="The scopes a token of this account may carry.")


class MintedToken(StrictModel):
    token: TokenEntry
    secret: str = Field(description="The bearer's text, served by this answer alone: copy it now.")


def _entry(token: tokens.ApiToken) -> TokenEntry:
    return TokenEntry(
        id=token.id,
        name=token.name,
        scopes=capability_names(token.scopes),
        created_at=token.created_at,
        revoked_at=token.revoked_at,
    )


def _tokens_file(account: Account) -> Path:
    return IdentityPaths(account.root.projects_root).tokens


def token_scopes(account: Account, scope_names: Iterable[str]) -> frozenset[str]:
    """What a token of the account is minted with: what it may delegate and holds, so a bearer never outranks it; the
    host mints none, as every request would refuse it (`accounts.py::account_identity`)."""
    if account.identity.host:
        raise UnauthorizedError(
            "The host acts through its own browser or terminal, never a bearer.",
            code="host_bearer_refused",
            next_acts=(NextAct(field="Cookie", value="the host's signed-in session"),),
        )
    try:
        scopes = capabilities_from_names(scope_names)
    except ValueError as exc:
        raise OperatorInputError(
            str(exc),
            code="token_scope_unknown",
            next_acts=(NextAct(field="scopes", value="names from the list it gave"),),
        ) from exc
    if unheld := scopes - account.identity.capabilities:
        raise OperatorInputError(
            f"Your account holds no {', '.join(capability_names(unheld))}, so no token of it may.",
            code="token_scope_unheld",
            next_acts=(NextAct(field="scopes", value="only what your account holds"),),
        )
    return scopes


def mint_token(account: Account, name: str, scopes: frozenset[str]) -> MintedToken:
    """Of *scopes* `token_scopes` let through, on an account that stands, so the bearer names one. It is
    filed under who acts, so a delegate's dies with its grant (`accounts.py::_token_account`)."""
    secret, token = tokens.mint_token(_tokens_file(account), user_id=_holder(account), name=name, scopes=scopes)
    return MintedToken(token=_entry(token), secret=secret)


def _holder(account: Account) -> str:
    """Whose tokens a caller mints, lists and revokes: its own, a delegate's never its delegator's."""
    return acting_principal(account.identity).id


def listed_tokens(account: Account) -> AccountTokens:
    """The token listing read's answer, asked of its own rung first: a delegate, a blocked account
    and a bearer hold no `account.tokens`, so each is refused as absent."""
    require_capability(account.identity, ACCOUNT_TOKENS_CAP, subject="api tokens")
    held = tokens.account_tokens(_tokens_file(account), _holder(account))
    return AccountTokens(
        tokens=[_entry(token) for token in held],
        # The host mints none (`token_scopes`), so it is offered no scope to mint with.
        grantable=[]
        if account.identity.host
        else capability_names(account.identity.capabilities & DELEGABLE_CAPABILITIES),
    )


def revoke_token(account: Account, token_id: str) -> None:
    if not tokens.revoke_token(_tokens_file(account), user_id=_holder(account), token_id=token_id):
        raise NotFoundError(
            f"No live token {token_id!r} on your account.",
            code="token_not_found",
            next_acts=(NextAct(field="token_id", value="the id of a live token of yours"),),
        )
