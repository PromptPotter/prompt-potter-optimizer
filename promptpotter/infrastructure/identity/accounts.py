import logging
from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import NamedTuple

from promptpotter.config.paths import ACCOUNTS_LOCK
from promptpotter.config.settings import LOCK_TIMEOUT, auth_is_open, settings
from promptpotter.domain.command_kinds import Door, NextAct
from promptpotter.infrastructure.identity import bulletin_board
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    PrincipalGrant,
    check_blocklist,
    read_grant,
    resolve_effective_capabilities,
)
from promptpotter.infrastructure.identity.oidc import (
    GitHubProviderClient,
    GoogleProviderClient,
    JWKSCache,
    OIDCSessionStore,
    ProviderConfigBundle,
    SessionData,
    SignInClient,
    load_provider_config,
)
from promptpotter.infrastructure.identity.tokens import TOKEN_CHARS, TOKEN_PREFIX, ApiToken, account_tokens, token_of
from promptpotter.infrastructure.store.io import held_lock, move_tree
from promptpotter.infrastructure.store.layout import tenant_workspace
from promptpotter.infrastructure.store.user_store import USER_FILE, User, UserStore, read_accounts
from promptpotter.shared.errors import UnauthorizedError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.identity import (
    OWNER_COMMAND_CAPABILITIES,
    TERMINAL_IDENTITY_ID,
    AccessState,
    Asker,
    Carrier,
    IdentityContext,
    TenantId,
    UserId,
    default_identity,
    safe_name,
)


def derive_user_id(issuer: str, subject: str) -> UserId:
    return UserId(safe_name(stable_hash([issuer, subject])))


logger = logging.getLogger(__name__)


def claim_default(*, projects_root: Path, user_id: str, email: str | None) -> str | None:
    """The host's account takes the terminal's: ONE act under the accounts lock, so no sign-in
    opens either directory meanwhile; its caller holds the admission gate over the terminal's
    cycles (`application/browser_sign_in.py::claim_box`). ``None`` once claimed; else why it refused, the
    terminal's tree left in place so the host's next sign-in asks again."""
    with held_lock(projects_root / ACCOUNTS_LOCK, wait_s=LOCK_TIMEOUT):
        user_dir = projects_root / user_id
        default_dir = projects_root / TERMINAL_IDENTITY_ID
        if not default_dir.is_dir():
            return None
        if user_dir.exists():
            return f"both {default_dir} and {user_dir} exist: merge or remove one, then sign in"
        # The terminal's record becomes the signer's before the rename, which commits the claim: a
        # crash between the two leaves the terminal's tree for the next sign-in to claim again.
        users = UserStore(default_dir)
        if users.load() is not None:
            users.update(
                lambda held: held.model_copy(update={"user_id": user_id, "tenant_id": user_id, "email": email})
            )
        bulletin_board.rekey(IdentityPaths(projects_root).bulletins, old_id=TERMINAL_IDENTITY_ID, new_id=user_id)
        try:
            move_tree(default_dir, user_dir)
        except PermissionError as refused:
            return f"{default_dir} did not move ({refused.strerror}): close what holds it, then sign in"
        logger.info("Claimed default tenant: %s → %s", default_dir, user_dir)
    return None


def is_declared_host(email: str | None) -> bool:
    """The account signed in with `HOST_ADMIN_EMAIL`, a VERIFIED email (every provider passes only one), so whoever
    holds that inbox. Unset means nobody is: signing up is the grant, so "first one in wins" is unsafe."""
    declared = settings.HOST_ADMIN_EMAIL.strip().lower()
    return bool(declared) and (email or "").strip().lower() == declared


def is_host_account(user_id: str, email: str | None) -> bool:
    """The terminal's own account, or the one `HOST_ADMIN_EMAIL` names: a live identity's `host`
    stamp (`account_identity`) and an account's on a directory walk alike."""
    return user_id == TERMINAL_IDENTITY_ID or is_declared_host(email)


def host_user_id(projects_root: Path) -> str | None:
    """The declared host's account once its sign-in opened one; ``None`` before."""
    return next(
        (
            account.user.user_id
            for account in read_accounts(projects_root)
            if isinstance(account.user, User)
            and account.user.user_id != TERMINAL_IDENTITY_ID
            and is_host_account(account.user.user_id, account.user.email)
        ),
        None,
    )


@dataclass
class IdentityBundle:
    paths: IdentityPaths
    config: ProviderConfigBundle
    session_store: OIDCSessionStore
    jwks_cache: JWKSCache
    # One row per CONFIGURED provider, keyed by its `SUPPORTED_PROVIDERS` name.
    clients: Mapping[str, SignInClient]


def build_identity_bundle(paths: IdentityPaths) -> IdentityBundle:
    config = load_provider_config(paths.provider_config)
    jwks_cache = JWKSCache()
    clients: dict[str, SignInClient] = {}
    if config.google is not None:
        clients["google"] = GoogleProviderClient(config.google, jwks_cache)
    if config.github is not None:
        clients["github"] = GitHubProviderClient(config.github)
    return IdentityBundle(
        paths=paths,
        config=config,
        session_store=OIDCSessionStore(paths.sessions_dir),
        jwks_cache=jwks_cache,
        clients=clients,
    )


def resolve_access_state(email: str | None, paths: IdentityPaths) -> AccessState:
    return "blocked" if check_blocklist(paths.blocklist, email) else "active"


def _session_capabilities(access_state: AccessState) -> frozenset[str]:
    if access_state == "blocked":
        return frozenset()
    return OWNER_COMMAND_CAPABILITIES


def _delegated_identity(presented: IdentityContext, grant: PrincipalGrant, paths: IdentityPaths) -> IdentityContext:
    delegator = None if grant.is_denied else _user(paths, grant.delegated_by)
    if delegator is None:
        # A sub-principal's entitlement IS its grant, never the blocklist: revoked reads blocked,
        # and so does a grant onto no standing account, whose first act would open it.
        return replace(presented, access_state="blocked", capabilities=frozenset())
    # A delegate stands on its delegator's access: blocking the delegator blocks it (bl4.B7).
    access_state = resolve_access_state(delegator.email, paths)
    return replace(
        presented,
        user_id=UserId(grant.delegated_by),
        tenant_id=TenantId(grant.delegated_by),
        access_state=access_state,
        claims={**presented.claims, "principal": presented.user_id, "delegated_by": grant.delegated_by},
        capabilities=resolve_effective_capabilities(grant, _session_capabilities(access_state)),
    )


def account_identity(presented: IdentityContext, paths: IdentityPaths) -> IdentityContext:
    """THE builder of who an account is, every door's: *presented* names the account as its door
    read it, and its grant, its delegated path, its access state and its host are read here."""
    grant = read_grant(paths.grants, presented.user_id)
    if grant is not None:
        # A delegate is never the host, whoever delegated it.
        return _delegated_identity(presented, grant, paths)
    access_state = resolve_access_state(presented.email, paths)
    return replace(
        presented,
        access_state=access_state,
        capabilities=_session_capabilities(access_state),
        host=is_host_account(presented.user_id, presented.email),
    )


def _user(paths: IdentityPaths, user_id: str) -> User | None:
    return UserStore(tenant_workspace(paths.projects_root, user_id)).load()


def identity_of_session(data: SessionData, bundle: IdentityBundle) -> IdentityContext:
    return account_identity(
        IdentityContext(
            user_id=UserId(data.user_id),
            tenant_id=TenantId(data.tenant_id),
            email=data.email,
            provider=data.provider,
            claims={"subject": data.subject},
        ),
        bundle.paths,
    )


_LIVE_TOKEN = NextAct(
    field="Authorization", value="Bearer and a live token of your account, minted in its API keys tab"
)


def _token_identity(carrier: Carrier, bundle: IdentityBundle) -> IdentityContext:
    if not carrier.key.startswith(TOKEN_PREFIX) or len(carrier.key) != TOKEN_CHARS:
        raise UnauthorizedError(
            "That bearer is no PromptPotter token.", code="token_malformed", next_acts=(_LIVE_TOKEN,)
        )
    return _token_account(token_of(bundle.paths.tokens, carrier.key), bundle.paths)


def _named(paths: IdentityPaths, principal: str) -> IdentityContext | None:
    """*principal* as its door names it: by its own id, even a delegate's, whose sign-in opened no
    row of its own (it arrives in its delegator's), with the email its row holds where it has one;
    ``None`` where it is neither an account here nor granted into one."""
    row = _user(paths, principal)
    if row is None and read_grant(paths.grants, principal) is None:
        return None
    return IdentityContext(
        user_id=UserId(principal),
        tenant_id=TenantId(principal if row is None else row.tenant_id),
        email=None if row is None else row.email,
    )


def _token_account(token: ApiToken | None, paths: IdentityPaths) -> IdentityContext:
    """The account of the principal that minted it as a session of it reads, narrowed to the token's scopes: a
    delegate's dies with its grant. Never the host's, whose exemption from every bucket never rides a bearer."""
    named = None if token is None else _named(paths, token.user_id)
    if token is None or named is None:
        raise UnauthorizedError("That token names no account here.", code="token_unknown", next_acts=(_LIVE_TOKEN,))
    if token.revoked_at is not None:
        raise UnauthorizedError(
            f"That token was revoked at {token.revoked_at}.", code="token_revoked", next_acts=(_LIVE_TOKEN,)
        )
    account = account_identity(named, paths)
    if account.host:
        raise UnauthorizedError(
            "The host acts through its own browser or terminal, never a bearer.",
            code="host_bearer_refused",
            next_acts=(NextAct(field="Cookie", value="the host's signed-in session"),),
        )
    return replace(account, capabilities=account.capabilities & token.scopes, token_id=token.id)


class SignIn(NamedTuple):
    """What a caller's sign-in stands on: each file whose write may end it, and the instant it ends with no write."""

    files: tuple[Path, ...] = ()
    until: float | None = None


def _carried(carrier: Carrier, bundle: IdentityBundle) -> tuple[IdentityContext, SignIn] | None:
    """Who *carrier* names, and its own file; the files the account behind it is read from are `still_carried`'s."""
    if carrier.kind == "bearer":
        identity, stands = _token_identity(carrier, bundle), SignIn((bundle.paths.tokens,))
    else:
        path, data = bundle.session_store.path_of(carrier.key), bundle.session_store.read(carrier.key)
        if path is None or data is None:
            return None
        identity, stands = identity_of_session(data, bundle), SignIn((path,), data.expires_at)
    return replace(identity, carried_by=carrier.kind), stands


def identity_of_carrier(carrier: Carrier, bundle: IdentityBundle) -> IdentityContext | None:
    """THE caller door: a cookie's session or a bearer's token, as every request and every read of
    its streams resolves it; ``None`` for a session that is gone, a refusal for a bearer that is."""
    return None if (carried := _carried(carrier, bundle)) is None else carried[0]


def identity_of_asker(asker: Asker, door: Door, paths: IdentityPaths) -> IdentityContext:
    """THE door of an act kept past its request (a queued launch's, at its turn): its asker's account as it stands now,
    read as its *door* reads it now, so a right granted since applies and one cut since is gone, and a token revoked
    since refuses. With no carrier it is the box's own process (the terminal, a host's), acting as the tenant it names;
    through the API only while its auth is off, as `deps.py::resolve_identity` reads it, else refused."""
    if asker.carried_by is None:
        if door is Door.API and not auth_is_open():
            raise UnauthorizedError(
                "This launch was asked with no sign-in, which this server now requires.", code="sign_in_required"
            )
        return default_identity(asker.principal)
    if asker.token_id is not None:
        token = next((t for t in account_tokens(paths.tokens, asker.principal) if t.id == asker.token_id), None)
        return replace(_token_account(token, paths), carried_by=asker.carried_by)
    if (named := _named(paths, asker.principal)) is None:
        raise UnauthorizedError(f"The account {asker.principal!r} that asked is gone.", code="account_gone")
    return replace(account_identity(named, paths), carried_by=asker.carried_by)


def still_carried(opened: IdentityContext, carrier: Carrier, bundle: IdentityBundle) -> SignIn | None:
    """What *carrier* stands on while it still resolves to *opened*, its delegator's account included; ``None`` once a
    revoke, a logout, an expiry, a block or a narrowed grant ended what it opened."""
    try:
        carried = _carried(carrier, bundle)
    except UnauthorizedError:
        return None
    if carried is None or carried[0] != opened:
        return None
    paths, stands = bundle.paths, carried[1]
    accounts = dict.fromkeys((str(opened.claims.get("principal", opened.user_id)), opened.user_id))
    rows = (tenant_workspace(paths.projects_root, account) / USER_FILE for account in accounts)
    return stands._replace(files=(*stands.files, paths.grants, paths.blocklist, *rows))
