"""What an account has on this box beside who it is (`account.py`): its opening's coupon, its trail, its keys, its
deletion, each of which asks the campaigns, the jobs or the charges."""

from collections.abc import Collection, Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path

from pydantic import Field, SecretStr

from promptpotter.application.account import Arrival, arriving, open_account, record_consent
from promptpotter.application.jobs.reaper import sweep_deleted
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import ACCOUNTS_LOCK, jobs_dir
from promptpotter.config.settings import LOCK_TIMEOUT
from promptpotter.domain.money_text import LifetimeSpend
from promptpotter.domain.records.workspace import AccountEvent, AccountEventRecord
from promptpotter.domain.spend import HOST, Budget, key_provider
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.identity import bulletin_board, tokens
from promptpotter.infrastructure.identity.grants import IdentityPaths, list_grants, revoke_principal
from promptpotter.infrastructure.identity.oidc import OIDCSessionStore
from promptpotter.infrastructure.identity.outbound import FiledNotice, filed_notices
from promptpotter.infrastructure.identity.user_store import (
    AccountDir,
    Torn,
    User,
    UserStore,
    read_accounts,
    remove_account,
)
from promptpotter.infrastructure.identity.visit_device import Device
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.registry import providers
from promptpotter.infrastructure.llm.wallet import key_ring, start_keys
from promptpotter.infrastructure.store.account_spend import key_bills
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
from promptpotter.infrastructure.store.root import Root, inner_trees, tenant_workspace
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.infrastructure.store.wallet_store import ChargeBook, SpentCouponStore
from promptpotter.shared.clock import epoch_seconds, utcnow_iso
from promptpotter.shared.errors import ConflictError, FileUnreadableError, NotFoundError, OperatorInputError, graceful
from promptpotter.shared.identity import HOST_ACCOUNT_ID, acting_principal, default_identity


@contextmanager
def _opening_held(projects_root: Path) -> Iterator[JobRegistry]:
    """What an account opens and goes under: the admission gate, so no paid call is admitted meanwhile, then the accounts
    lock, each given up on past `LOCK_TIMEOUT`."""
    registry = JobRegistry.attach(jobs_dir(projects_root))
    with registry.admission_gate(launching=True), held_lock(projects_root / ACCOUNTS_LOCK, wait_s=LOCK_TIMEOUT):
        yield registry


def arrive(stores: Stores, *, device: Device | None, signing_in: bool = False) -> Arrival:
    """The ONE place an account comes into being, whichever request reaches it first; its workspace too, but for a
    sign-in alone, so no act in flight re-makes an erased one."""
    if (user := stores.users.load()) is not None:
        return Arrival(user, opened=False)
    # Held from the count to the write, or two first sign-ins at the ceiling both read room for one.
    with _opening_held(stores.projects_root):
        arrival = arriving(stores)
        if arrival.opened:
            user = arrival.user
            # Read before a write, so a row no key opens leaves nothing half opened. No coupon binds the host.
            before = None if stores.identity.host else SpentCouponStore(stores.projects_root).of(user.user_id)
            if signing_in:
                make_workspace(stores.base_dir)
            # Before the user file: an opening cut short between them is done again, never one that forgot what was spent.
            if before is not None:
                stores.charges.begin(before, at=user.created_at)
            open_account(stores, user, device=device)
    return arrival


def account_of(stores: Stores) -> User:
    """The account an act charges or edits, opened first where none is."""
    return arrive(stores, device=None).user


def sign_in(stores: Stores, *, device: Device | None) -> Arrival:
    arrival, email = arrive(stores, device=device, signing_in=True), stores.identity.email
    # The terminal opened the host's with none.
    if stores.identity.host and arrival.user.email != email:
        stores.users.update(lambda user: user.model_copy(update={"email": email}))
    record_consent(stores, "signed_in", at=utcnow_iso(), subject=stores.identity.provider or "", device=device)
    return arrival


def _record(stores: Stores, event: AccountEvent, *, subject: str) -> None:
    CycleEventLog.open_workspace(stores.base_dir).append(
        AccountEventRecord(event=event, user_id=acting_principal(stores.identity).id, subject=subject)
    )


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


def set_coupon(projects_root: Path, user_id: str, face: Budget, *, afresh: bool) -> None:
    """The host-admin coupon (decisions.md § 0004): *face* per unit, drawing from the window the
    account's grant already draws from; *afresh* starts that window now. The bill stays whole:
    nothing it holds moves, and `/auth/coupon` serves what the coupon has left of the new face, which the account's
    book files (`ChargeBook.grant`)."""
    workspace = tenant_workspace(projects_root, user_id)
    if UserStore(workspace).load() is None:
        raise NotFoundError(f"No account {user_id!r} on this install.")
    ChargeBook(workspace).grant(face, afresh=afresh)


class AccountDeleted(StrictModel):
    user_id: str
    kept: str = Field(description="What is kept of it, or why nothing new is, as a person is told it.")


def _keep_spent(account_dir: Path, user_id: str) -> str:
    """What was kept and so what its sign-in's next account opens on, as `AccountDeleted.kept` says it: a fault stops no
    deletion, and the host's log alone names it."""
    kept, limit = "nothing new: this server could not make the fingerprint.", ""
    with graceful(f"what account {user_id} used of the free allowance is not kept"):
        money = ChargeBook(account_dir).money()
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
        if (user := UserStore(account_dir).load()) is None:
            raise NotFoundError(f"No account {user_id!r} on this install.")
        # As it is filed, never as it was typed: a file system may match an id in any case.
        user_id = user.user_id
        if user_id == HOST_ACCOUNT_ID:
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
        bulletin_board.drop_account(paths.bulletins, user_id)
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
    paid: LifetimeSpend | None = Field(
        description="What it paid since it was added; null: the box's, whose count is the allowance's."
    )
    last_sent_at: str | None = Field(description="Its latest send's end; null: none yet, or the box's.")
    refused: bool = Field(description="Its provider turned the latest send's key away.")


def account_keys(stores: Stores) -> list[AccountKey]:
    """Every key a campaign of the account may name, by provider."""
    held, start = stores.api_keys.load(), start_keys(stores)
    answered, rows = stores.charges.money().answered, []
    for key in key_ring(stores):
        own, (at, refused), provider = held.get(key), answered.get(key, (None, False)), key_provider(key)
        rows.append(
            AccountKey(
                key=key,
                provider=provider,
                last4=None if own is None else own.last4,
                added_at=None if own is None else own.added_at,
                default=key == start.get(provider),
                paid=None if own is None else LifetimeSpend.of(key_bills(stores.charges, key, since=own.added_at)),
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
