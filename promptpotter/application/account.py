"""An account's life, written and read back.

Each fact is stamped ONCE and written to the account's consent trail before ``user.json``, so no account exists without
its record; a write that fails between the two repeats the record on the retry, which reads as the same fact twice and
never as one missing. A terms acceptance is its consent line alone (`user_store.py::UserStore.accepted_terms`).
"""

from collections.abc import Collection, Iterable, Iterator, Mapping
from contextlib import contextmanager, nullcontext
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import Field, SecretStr

from promptpotter.application.jobs.reaper import sweep_deleted
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.release_notice import ReleaseNotice, held_release
from promptpotter.config.paths import ACCOUNTS_LOCK, jobs_dir
from promptpotter.config.settings import LOCK_TIMEOUT, TERMS_VERSION, settings
from promptpotter.domain.command_kinds import CommandKind, Door, NextAct, filable
from promptpotter.domain.money_text import LifetimeSpend
from promptpotter.domain.records.workspace import AccountEvent, AccountEventRecord
from promptpotter.domain.said import Tone
from promptpotter.domain.spend import HOST, NO_BILLS, Budget, key_provider
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.visit_device import Device
from promptpotter.infrastructure.identity import accounts, bulletin_board, tokens
from promptpotter.infrastructure.identity import grants as grant_files
from promptpotter.infrastructure.identity.grants import (
    IdentityPaths,
    PrincipalGrant,
    grant_principal,
    list_grants,
    revoke_principal,
)
from promptpotter.infrastructure.identity.oidc import OIDCSessionStore
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.registry import providers
from promptpotter.infrastructure.llm.wallet import key_ring, start_keys
from promptpotter.infrastructure.outbound import FiledNotice, filed_notices
from promptpotter.infrastructure.store.account_spend import account_bill
from promptpotter.infrastructure.store.account_trail import (
    TrailLine,
    command_line,
    command_what,
    cycle_stops,
    ledger_lines,
    stop_line,
)
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.io import held_lock, make_workspace
from promptpotter.infrastructure.store.layout import inner_trees, tenant_workspace
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.infrastructure.store.user_store import (
    AccountDir,
    ConsentEvent,
    ConsentLine,
    Torn,
    User,
    UserStore,
    count_accounts,
    read_accounts,
    remove_account,
)
from promptpotter.infrastructure.store.wallet_store import ChargeBook, CouponGrant, SpentCouponStore
from promptpotter.shared.clock import epoch_seconds, utcnow_iso
from promptpotter.shared.errors import (
    ConflictError,
    FileUnreadableError,
    ForbiddenError,
    NotFoundError,
    OperatorInputError,
    UnauthorizedError,
    graceful,
)
from promptpotter.shared.identity import (
    ACCOUNT_TOKENS_CAP,
    DELEGABLE_CAPABILITIES,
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


def _consent(stores: Stores, event: ConsentEvent, *, at: str, subject: str = "", device: Device | None = None) -> None:
    stores.users.record(
        ConsentLine(event=event, user_id=acting_principal(stores.identity).id, subject=subject, device=device, at=at)
    )


def _record(stores: Stores, event: AccountEvent, *, subject: str) -> None:
    CycleEventLog.open_workspace(stores.base_dir).append(
        AccountEventRecord(event=event, user_id=acting_principal(stores.identity).id, subject=subject)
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


@contextmanager
def _opening_held(projects_root: Path) -> Iterator[JobRegistry]:
    """What an account opens and goes under: the admission gate, so no paid call is admitted meanwhile, then the accounts
    lock, each given up on past `LOCK_TIMEOUT`."""
    registry = JobRegistry.attach(jobs_dir(projects_root))
    with registry.admission_gate(launching=True), held_lock(projects_root / ACCOUNTS_LOCK, wait_s=LOCK_TIMEOUT):
        yield registry


def arrive(stores: Stores, *, device: Device | None, signing_in: bool = False, claiming: bool = False) -> Arrival:
    """The ONE place an account comes into being, whichever request reaches it first; its workspace too, but for a
    sign-in alone, so no act in flight re-makes an erased one. *claiming*: `browser_sign_in.py::claim_box` holds the lock."""
    existing = stores.users.load()
    if existing is not None:
        return Arrival(existing, opened=False)
    # Held from the count to the write, or two first sign-ins at the ceiling both read room for one.
    with nullcontext() if claiming else _opening_held(stores.projects_root):
        # A concurrent first request of this same person may have opened it while this one waited.
        existing = stores.users.load()
        if existing is not None:
            return Arrival(existing, opened=False)
        held = count_accounts(stores.projects_root)
        if not stores.identity.host and held >= settings.MAX_ACCOUNTS:
            raise AccountCeilingError(
                f"This box holds its ceiling of {settings.MAX_ACCOUNTS} accounts ({held} now), so it opens no new one.",
                details={"accounts": held, "ceiling": settings.MAX_ACCOUNTS},
            )
        user = _opening(stores.identity)
        # Read before a write, so a row no key opens leaves nothing half opened. No coupon binds the host.
        before = None if stores.identity.host else SpentCouponStore(stores.projects_root).of(user.user_id)
        if signing_in:
            make_workspace(stores.base_dir)
        _consent(stores, "account_created", at=user.created_at, device=device)
        if before is not None:
            stores.charges.begin(before, at=user.created_at)
        stores.users.save(user)
    return Arrival(user, opened=True)


def _opening(identity: IdentityContext) -> User:
    return User(
        user_id=str(identity.user_id), tenant_id=str(identity.tenant_id), email=identity.email, created_at=utcnow_iso()
    )


def account_of(stores: Stores) -> User:
    """The account an act charges or edits, opened first where none is."""
    return arrive(stores, device=None).user


def account_or_opening(stores: Stores) -> User:
    """The limits and preferences the caller's account holds, writing nothing: one not opened yet
    holds what `arrive` would open it with."""
    return stores.users.load() or _opening(stores.identity)


def sign_in(stores: Stores, *, device: Device | None, claiming: bool = False) -> Arrival:
    arrival = arrive(stores, device=device, signing_in=True, claiming=claiming)
    _consent(stores, "signed_in", at=utcnow_iso(), subject=stores.identity.provider or "", device=device)
    return arrival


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
    terms_version: str
    terms_accepted_version: str | None
    deletable: bool = Field(description="Whether this account may delete itself: opened, never the host's.")
    release: ReleaseNotice | None = Field(
        description="Whether this install's release is still the one to run: the host's alone, who can upgrade it."
    )


def me(stores: Stores, user: User | None, *, configured: Iterable[str]) -> MeResponse:
    """``available_providers`` is the *configured* ones minus the connected one; *user* is
    ``None`` for an account not opened yet, which has accepted no terms. Consent is the acting
    principal's: a delegate accepts for itself, never by its delegator's acceptance."""
    identity = stores.identity
    accepted = None if user is None else stores.users.accepted_terms(acting_principal(identity).id)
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
        terms_version=TERMS_VERSION,
        terms_accepted_version=accepted,
        deletable=user is not None and not identity.host,
        release=held_release() if identity.host else None,
    )


class UserSettings(StrictModel):
    """The caller's per-user preferences."""

    demo_mode_enabled: bool


def user_settings(stores: Stores) -> UserSettings:
    return UserSettings(demo_mode_enabled=account_or_opening(stores).demo_mode_enabled)


def set_user_settings(stores: Stores, settings_sent: UserSettings) -> UserSettings:
    account_of(stores)
    stores.users.update(lambda user: user.model_copy(update=settings_sent.model_dump()))
    return settings_sent


class TermsConsent(StrictModel):
    """The consent state after an accept, in the fields ``/me`` reports it."""

    terms_version: str
    terms_accepted_version: str | None


def accept_terms(stores: Stores, version: str) -> TermsConsent:
    """``accepted_at`` is this server's clock, never the client's: its legal weight rests on that.
    A version other than the live ``TERMS_VERSION`` is refused, so the gate re-renders current text."""
    if version != TERMS_VERSION:
        raise ConflictError(
            "Terms version is out of date — reload to accept the current terms.",
            code="terms_version_stale",
            details={"expected": TERMS_VERSION, "received": version},
        )
    account_of(stores)
    # The acceptance IS its consent line (`UserStore.accepted_terms`): no account rewrite loses it.
    _consent(stores, "terms_accepted", at=utcnow_iso(), subject=version)
    return TermsConsent(terms_version=TERMS_VERSION, terms_accepted_version=version)


def record_refusal(stores: Stores, *, subject: str) -> None:
    """A person's attempt the server turned down: without it, a failed first try leaves no trace."""
    _record(stores, "request_refused", subject=subject)


def record_upload(stores: Stores, *, filename: str, kept: Path) -> None:
    """Names the kept bytes beside the refusal that may follow, so the trail leads to the file."""
    _record(stores, "uploaded", subject=f"{filename} -> uploads/{kept.name}")


class TrailEntry(StrictModel):
    """One `account_trail.py::TrailLine`, a blank where it has nothing to say."""

    at: str
    what: str
    subject: str
    campaign: str = Field(description="The campaign it acted on.")
    dataset: str = Field(description="That campaign's dataset, while it still exists.")
    by: str = Field(description="Who acted, where it is somebody else.")
    device: str


class AccountTrail(StrictModel):
    """What an account did, oldest first."""

    accounts: list[str] = Field(description="Whose it is: empty where no readable account carries the email asked for.")
    lines: list[TrailEntry]
    unreadable: list[str] = Field(
        description="Workspaces that could not be read, so what they hold is missing from `lines`."
    )


def _trail(
    own: Collection[str], lines: Iterable[TrailLine], datasets: Mapping[str, str], unreadable: list[str]
) -> AccountTrail:
    return AccountTrail(
        accounts=sorted(own),
        lines=[
            TrailEntry(
                at=line.at,
                what=line.what,
                subject=line.subject,
                campaign=line.campaign_id,
                dataset=datasets.get(line.campaign_id, ""),
                by="" if line.actor in own else line.actor,
                device=line.device or "",
            )
            # A stamp that will not parse sorts first rather than costing the read.
            for line in sorted(lines, key=lambda line: epoch_seconds(line.at) or 0.0)
        ],
        unreadable=unreadable,
    )


OPERATOR_NOTIFIED = "operator_notified"


def _notice_lines(notices: Iterable[FiledNotice], about: Collection[str]) -> list[TrailLine]:
    """Each notice about one of *about*, read as its outcome and then its first line."""
    return [
        TrailLine(n.at, OPERATOR_NOTIFIED, f"{n.outcome}: {n.text.partition(chr(10))[0]}", "", "")
        for n in notices
        if n.about in about
    ]


def _workspace_lines(stores: Stores) -> Iterator[TrailLine]:
    """Unordered: the account's consent trail and command log, the workspace's own ledgers, then the
    cycles of every inner tree it owns."""
    campaigns = stores.campaigns
    yield from (
        TrailLine(line.at, line.event, line.subject, line.user_id, "", line.device)
        for line in UserStore(campaigns.workspace).consent_trail()
    )
    book = stores.commands.book()
    for spelled, command in book.lines():
        end = book.end(command.command_id)
        what = command_what(command.kind, book.status(command.command_id), end is not None and end.refusal is not None)
        yield command_line(spelled, command.timestamp, what, command.issued_by.id)
    yield from ledger_lines(campaigns.workspace)
    for campaign_id in campaigns.list_campaign_ids():
        for hop in campaigns.campaign_cycle_hops(campaign_id):
            yield from (stop_line((), stop) for stop in cycle_stops(hop, campaigns.ledger(hop)))
    for _, owner in inner_trees(campaigns.workspace.parent):
        if owner is not None:
            inner_store = campaigns.in_inner_tree(owner)
            for hop in inner_store.cycle_hops():
                stops = cycle_stops(hop, inner_store.ledger(hop))
                yield from (stop_line(inner_store.inside, stop) for stop in stops)


def tenant_trail(stores: Stores) -> AccountTrail:
    """The caller's own trail, a delegate's in its delegator's workspace the lines it acted; the operator's notices,
    about it or about no account, are the host's alone to read."""
    own = {acting_principal(stores.identity).id}
    lines = [line for line in _workspace_lines(stores) if stores.identity.user_id in own or line.actor in own]
    if stores.identity.host:
        lines += _notice_lines(filed_notices(stores.root), {*own, ""})
    return _trail(own, lines, _datasets(stores.campaigns, lines), [])


def _scanned(
    root: Root, accounts: Iterable[AccountDir], unreadable: list[str]
) -> Iterator[tuple[AccountDir, list[TrailLine]]]:
    """A ledger or file that will not read costs its own workspace and no other (opened as the
    operator reads it, no `user.json` asked): it is named, then skipped."""
    for account in accounts:
        try:
            found = list(_workspace_lines(build_stores(default_identity(tenant_id=account.workspace.name), root=root)))
        except OSError, FileUnreadableError:
            if (who := _who(account)) not in unreadable:
                unreadable.append(who)
            continue
        yield account, found


def _who(account: AccountDir) -> str:
    """The email, else the id: an account no provider vouched an address for still acted."""
    return account.workspace.name if isinstance(account.user, Torn) else (account.user.email or account.user.user_id)


def trail_by_email(root: Root, email: str) -> AccountTrail:
    """The operator-admin read (decisions.md § 0004) of what one PERSON did, across every workspace on the box.

    Everything in a workspace they own, whoever did it, and their own lines in anyone else's: a
    delegate acts in its delegator's workspace. Several ids where one address signed in through more
    than one provider, since the id is per issuer.
    """
    wanted = email.strip().lower()
    accounts = read_accounts(root.projects_root)
    own = frozenset(
        account.user.user_id
        for account in accounts
        if not isinstance(account.user, Torn) and (account.user.email or "").strip().lower() == wanted
    )
    unreadable = [account.workspace.name for account in accounts if isinstance(account.user, Torn)]
    lines: list[TrailLine] = []
    datasets: dict[str, str] = {}
    for account, found in _scanned(root, accounts if own else (), unreadable):
        if not isinstance(account.user, Torn) and account.user.user_id in own:
            theirs = found
        else:
            theirs = [
                line._replace(subject=f"{account.workspace.name}:{line.subject}") for line in found if line.actor in own
            ]
        lines += theirs
        datasets |= _datasets(_campaigns_of(root, account), theirs)
    lines += _notice_lines(filed_notices(root), own)
    return _trail(own, lines, datasets, unreadable)


def _dataset_of(store: CampaignStore, campaign_id: str) -> str | None:
    """A manifest that will not read names no dataset; its lines still list."""
    try:
        campaign = store.load_campaign(campaign_id)
    except FileUnreadableError:
        return None
    return None if campaign is None else campaign.dataset_name


def _campaigns_of(root: Root, account: AccountDir) -> CampaignStore:
    return build_stores(default_identity(tenant_id=account.workspace.name), root=root).campaigns


def _datasets(store: CampaignStore, lines: Iterable[TrailLine]) -> dict[str, str]:
    """Campaign id -> the dataset it optimizes, for each campaign a line names that still exists."""
    return {
        campaign_id: dataset
        for campaign_id in {line.campaign_id for line in lines if line.campaign_id}
        if (dataset := _dataset_of(store, campaign_id)) is not None
    }


def trails_since(root: Root, since: float) -> tuple[list[tuple[str, AccountTrail]], list[str]]:
    """The operator-admin read (decisions.md § 0004) of what EVERY account did from ``since`` (epoch) on.

    One trail per workspace that has a line, whoever acted in it, by `_who`, then the workspaces that could not be read.
    """
    accounts = read_accounts(root.projects_root)
    unreadable = [account.workspace.name for account in accounts if isinstance(account.user, Torn)]
    trails: list[tuple[str, AccountTrail]] = []
    notices = filed_notices(root)
    for account, found in _scanned(root, accounts, unreadable):
        if isinstance(account.user, Torn):
            continue
        found += _notice_lines(notices, {account.user.user_id})
        recent = [line for line in found if (epoch_seconds(line.at) or 0.0) >= since]
        if recent:
            datasets = _datasets(_campaigns_of(root, account), recent)
            trails.append((_who(account), _trail({account.user.user_id}, recent, datasets, [])))
    return trails, unreadable


def registered_or_default_identity(root: Root, explicit_tenant: str | None = None) -> IdentityContext:
    if explicit_tenant:
        return default_identity(tenant_id=explicit_tenant)
    uid = accounts.host_user_id(root.projects_root)
    return default_identity(tenant_id=uid) if uid else default_identity()


def require_host(stores: Stores, door: Door) -> None:
    """The host's administration of the box (decisions § 0004): never an inbound route, so the API
    door refuses it; every capability-holder reaches the kind, only the host's terminal or bot acts."""
    if door is Door.API or not stores.identity.host:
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


def set_coupon(projects_root: Path, user_id: str, face: Budget, *, afresh: bool) -> CouponGrant:
    """The host-admin coupon (decisions.md § 0004): *face* per unit, drawing from the window the
    account's grant already draws from; *afresh* starts that window now. The bill stays whole:
    nothing it holds moves, and `/auth/coupon` serves what the coupon has left of the new face, which the account's
    book files (`ChargeBook.grant`)."""
    workspace = tenant_workspace(projects_root, user_id)
    if UserStore(workspace).load() is None:
        raise NotFoundError(f"No account {user_id!r} on this install.")
    return ChargeBook(workspace).grant(face, afresh=afresh)


class AccountDeleted(StrictModel):
    user_id: str
    kept: str = Field(description="What is kept of it, or why nothing new is, as a person is told it.")


def _keep_spent(account_dir: Path, user_id: str) -> str:
    """What was kept and so what its sign-in's next account opens on, as `AccountDeleted.kept` says it: a fault stops no
    deletion, and the host's log alone names it."""
    kept, limit = "nothing new: this server could not make the fingerprint.", ""
    with graceful(f"what account {user_id} used of the free allowance is not kept"):
        money = ChargeBook(account_dir).folded
        if money.granted is not None:
            limit = " The limit the host set goes with it: a new account has this server's standard allowance."
        SpentCouponStore(account_dir.parent).keep(user_id, money.coupon_spent)
        kept = (
            "nothing, as nothing counts against its free allowance."
            if not money.coupon_spent
            else "a scrambled fingerprint of this account and how much of the free allowance it used, so a new account "
            "goes on from there."
        )
    return kept + limit


def delete_account(root: Root, user_id: str, *, actor: str) -> AccountDeleted:
    """The host-admin deleter (decisions.md § 0004), the one writer that removes an account: every
    survivor row it owns goes, its door first (its tokens, the grants it stands on either side of,
    its sign-ins), then its bulletin dismissals, then its parts of the inner trees and its own tree (its user, consent
    trail, held keys, charges book, coupon and own datasets with their uploads, and its run data), each in one rename,
    so one cut short leaves an account the next try deletes, or none; its sign-ins' streams end before them, since
    Windows moves no directory one listens below. Held under the gate and the lock an opening takes (`_opening_held`),
    so no sign-in reopens it and no launch admits meanwhile, and its files go after (`reaper.py::sweep_deleted`); refused
    for the host's and while it runs anything."""
    account_dir, paths = tenant_workspace(root.projects_root, user_id), IdentityPaths(root.projects_root)
    with _opening_held(root.projects_root) as registry:
        user = UserStore(account_dir).load()
        if user is None:
            raise NotFoundError(f"No account {user_id!r} on this install.")
        # As it is filed, never as it was typed: a file system may match an id in any case.
        user_id = user.user_id
        if accounts.is_host_account(user_id, user.email):
            raise ConflictError("The host's account is never deleted.", code="host_undeletable")
        if live := registry.list_in_flight(user_id=user_id):
            raise ConflictError(
                f"{user_id!r} runs {len(live)} job(s): stop them, then delete it.",
                code="account_running",
                details={"jobs": [job.job_id for job in live]},
            )
        kept = _keep_spent(account_dir, user_id)
        tokens.drop_account(paths.tokens, user_id)
        for sub, held in list_grants(paths.grants).items():
            if user_id in (sub, held.delegated_by):
                revoke_principal(paths.grants, sub_principal_user_id=sub, actor=actor, audit_path=paths.grants_audit)
        OIDCSessionStore(paths.sessions_dir).end_account(user_id)
        bulletin_board.rekey(paths.bulletins, old_id=user_id, new_id=None)
        remove_account(account_dir)
    sweep_deleted(root)
    return AccountDeleted(user_id=user_id, kept=kept)


class AccountKey(StrictModel):
    """One key a call may be paid on (`CampaignConfig.keys`): the account's own, or the box's."""

    key: str = Field(description="`provider` or `provider/name`; the box's is `provider/host`.")
    provider: str
    last4: str | None = Field(description="Its last four characters, all that is ever served back; null: the box's.")
    added_at: str | None
    default: bool = Field(description="A new campaign starts on it.")
    paid: LifetimeSpend | None = Field(description="What it paid; null: the box's, whose count is the allowance's.")
    last_sent_at: str | None = Field(description="Its latest send's end; null: none yet, or the box's.")
    refused: bool = Field(description="Its provider turned the latest send's key away.")


def account_keys(stores: Stores) -> list[AccountKey]:
    """Every key a campaign of the account may name, by provider."""
    held, start, paid = stores.api_keys.load(), start_keys(stores), account_bill(stores.charges)
    answered, rows = stores.charges.money().answered, []
    for key in key_ring(stores):
        own, (at, refused), provider = held.get(key), answered.get(key, (None, False)), key_provider(key)
        rows.append(
            AccountKey(
                key=key,
                provider=provider,
                last4=None if own is None else own.last4,
                added_at=None if own is None else own.added_at,
                default=key == start.get(provider, f"{provider}/{HOST}"),
                paid=None if own is None else LifetimeSpend.of(paid.get(key, NO_BILLS)),
                last_sent_at=at,
                # A key replaced since is not the one refused.
                refused=refused and own is not None and at is not None and at > own.added_at,
            )
        )
    return rows


def set_account_key(stores: Stores, key: str, secret: SecretStr | None, *, default: bool) -> AccountKey:
    """Stored as given: the provider is the one that says whether it is good, at the first send."""
    provider = key_provider(key)
    if secret is not None:
        if provider not in providers() or key == f"{provider}/{HOST}":
            said = f"No key of yours is {key!r}: name one of {', '.join(sorted(providers()))}, or `provider/name`."
            raise OperatorInputError(said, code="unknown_provider")
        if secret.get_secret_value().split() != [secret.get_secret_value()]:
            raise OperatorInputError(f"A {provider} key is one unbroken string.", code="api_key_malformed")
        stores.api_keys.put(key, secret)
    if key not in key_ring(stores):
        raise NotFoundError(f"Your account holds no key {key}.", code="api_key_not_held")
    if default:
        account_of(stores)
        stores.users.update(lambda user: user.model_copy(update={"keys": {**user.keys, provider: key}}))
    return next(row for row in account_keys(stores) if row.key == key)


class RemovedKey(StrictModel):
    """What a removal answers, its retry too: the id it emptied, whose key is gone for good."""

    key: str


def remove_account_key(stores: Stores, key: str) -> RemovedKey:
    if not stores.api_keys.remove(key):
        raise NotFoundError(f"Your account holds no key {key}.", code="api_key_not_held")
    return RemovedKey(key=key)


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


def _tokens_file(stores: Stores) -> Path:
    return IdentityPaths(stores.projects_root).tokens


def mint_token(stores: Stores, name: str, scope_names: Iterable[str]) -> MintedToken:
    """Its scopes are what the account may delegate and holds, so a bearer never outranks it; the
    host mints none, as every request would refuse it (`accounts.py::account_identity`). It is
    filed under who acts, so a delegate's dies with its grant (`accounts.py::_token_account`)."""
    if stores.identity.host:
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
    if unheld := scopes - stores.identity.capabilities:
        raise OperatorInputError(
            f"Your account holds no {', '.join(capability_names(unheld))}, so no token of it may.",
            code="token_scope_unheld",
            next_acts=(NextAct(field="scopes", value="only what your account holds"),),
        )
    # Its first act opens the account, so the bearer names one.
    account_of(stores)
    secret, token = tokens.mint_token(_tokens_file(stores), user_id=_holder(stores), name=name, scopes=scopes)
    return MintedToken(token=_entry(token), secret=secret)


def _holder(stores: Stores) -> str:
    """Whose tokens a caller mints, lists and revokes: its own, a delegate's never its delegator's."""
    return acting_principal(stores.identity).id


def listed_tokens(stores: Stores) -> AccountTokens:
    """The token listing read's answer, asked of its own rung first: a delegate, a blocked account
    and a bearer hold no `account.tokens`, so each is refused as absent."""
    require_capability(stores.identity, ACCOUNT_TOKENS_CAP, subject="api tokens")
    held = tokens.account_tokens(_tokens_file(stores), _holder(stores))
    return AccountTokens(
        tokens=[_entry(token) for token in held],
        # The host mints none (`mint_token`), so it is offered no scope to mint with.
        grantable=[]
        if stores.identity.host
        else capability_names(stores.identity.capabilities & DELEGABLE_CAPABILITIES),
    )


def revoke_token(stores: Stores, token_id: str) -> None:
    if not tokens.revoke_token(_tokens_file(stores), user_id=_holder(stores), token_id=token_id):
        raise NotFoundError(
            f"No live token {token_id!r} on your account.",
            code="token_not_found",
            next_acts=(NextAct(field="token_id", value="the id of a live token of yours"),),
        )
