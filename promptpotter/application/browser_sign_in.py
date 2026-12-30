"""The browser sign-in: above admission, since the host's first one claims the terminal's tree
under the gate every destroyer holds (`jobs/launcher/opening.py::destroying`)."""

from collections.abc import Iterator
from contextlib import ExitStack, contextmanager, nullcontext
from typing import NamedTuple

from promptpotter.application import health
from promptpotter.application.account import AccountCeilingError, Arrival, SignInRefusal
from promptpotter.application.account_holdings import record_refusal, sign_in
from promptpotter.application.jobs.launcher.opening import destroying
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import ACCOUNTS_LOCK
from promptpotter.config.settings import LOCK_TIMEOUT, settings
from promptpotter.domain.visit_device import Device
from promptpotter.infrastructure.identity import accounts
from promptpotter.infrastructure.identity.accounts import (
    IdentityBundle,
    derive_user_id,
    identity_of_session,
    resolve_access_state,
)
from promptpotter.infrastructure.identity.oidc import ProviderIdentity
from promptpotter.infrastructure.identity.outbound import forward_new_account_to_crm, notify_operator
from promptpotter.infrastructure.identity.user_store import count_accounts
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.errors import CycleBusyError, fault_said
from promptpotter.shared.identity import TERMINAL_IDENTITY_ID, IdentityContext, default_identity, display_name


@contextmanager
def claim_box(root: Root, *, user_id: str, email: str | None) -> Iterator[str | None]:
    """`accounts.py::claim_default` under `destroying` of each of the terminal's campaigns, so no
    run or pass takes a cycle of the tree it moves: ``None`` once claimed, else why it refused. The
    accounts lock stays held inside, where the host's record is written, so no entry reads a box without a host."""
    terminal = build_stores(default_identity(tenant_id=TERMINAL_IDENTITY_ID), root=root)
    refused = None
    with ExitStack() as held:
        try:
            for campaign_id in terminal.campaigns.list_campaign_ids():
                held.enter_context(destroying(terminal, JobRegistry.attach(terminal.jobs_dir), campaign_id))
        except CycleBusyError:
            refused = f"a run holds a cycle under {terminal.base_dir}: pause it or let it end, then sign in"
        held.enter_context(held_lock(root.projects_root / ACCOUNTS_LOCK, wait_s=LOCK_TIMEOUT))
        yield refused or accounts.claim_default(projects_root=root.projects_root, user_id=user_id, email=email)


def sign_in_refused(root: Root, provider: str, why: str, refusal: SignInRefusal) -> SignInRefusal:
    """A sign-in the provider or its exchange turned down, filed once on the box's trail (nobody
    signed in yet, so it is the box's own to keep), and answered by the provider's health standing:
    no retry of the person's mends a provider the health check found refusing this server."""
    record_refusal(health.box_stores(root), subject=f"sign-in through {provider}: {why}")
    last = health.standing(root).get(health.signin_probe(provider))
    return "signin_unavailable" if last is not None and last.state == "broken" else refusal


# RFC 6749 § 4.1.2.1's closed set: a refusal is filed in these words, never the query's text.
_PROVIDER_ERRORS = frozenset(
    {
        "invalid_request",
        "unauthorized_client",
        "access_denied",
        "unsupported_response_type",
        "invalid_scope",
        "server_error",
        "temporarily_unavailable",
    }
)


def provider_refused(root: Root, provider: str, error: str) -> SignInRefusal:
    """The provider's `?error=` on a flow that checked out, in the RFC's words or one fixed word."""
    word = error if error in _PROVIDER_ERRORS else "unrecognized_error"
    return sign_in_refused(root, provider, f"the provider returned {word}", "provider_returned_error")


class SignedIn(NamedTuple):
    session_id: str
    identity: IdentityContext
    # Its `opened` is the one moment there is somebody new to announce (`ring`).
    arrival: Arrival
    device: Device | None
    # The declared host admin: its browser is marked the owner's.
    host_admin: bool
    # What the operator is rung with: a claim the host's sign-in did not take.
    rings: tuple[str, ...]


class SignInRefused(NamedTuple):
    refusal: SignInRefusal
    # What the operator is rung with: a refused sign-up, a claim the host's sign-in did not take.
    rings: tuple[str, ...]


def sign_in_oidc(
    bundle: IdentityBundle, verified: ProviderIdentity, root: Root, *, device: Device | None
) -> SignedIn | SignInRefused:
    """THE browser sign-in: blocked, the box's claim, the account ceiling and the opening are
    decided here, and a session stands only for an account that does."""
    user_id = str(derive_user_id(verified.issuer, verified.subject))
    host_admin = accounts.is_declared_host(verified.email)
    rings = list[str]()
    # A blocked account still gets a session: the session seam empties its capabilities per request.
    blocked = resolve_access_state(verified.email, bundle.paths) == "blocked"
    # The terminal's tree is the box's own, so who takes it is declared, never inferred from arrival order.
    claiming = host_admin and not blocked
    if not claiming and not blocked and accounts.host_user_id(root.projects_root) is None:
        why = (
            "HOST_ADMIN_EMAIL's account has not signed in yet"
            if settings.HOST_ADMIN_EMAIL.strip()
            else "HOST_ADMIN_EMAIL is unset, so no browser identity is the host"
        )
        rings.append(
            f"Sign-in by {verified.email} did not claim this box: {why}. Terminal and browser "
            "resolve different tenants until it is claimed."
        )
    session_id, session = bundle.session_store.create(
        user_id=user_id,
        tenant_id=user_id,
        issuer=verified.issuer,
        subject=verified.subject,
        email=verified.email,
        provider=verified.provider,
    )
    refusal: SignInRefusal
    try:
        with claim_box(root, user_id=user_id, email=verified.email) if claiming else nullcontext() as refused:
            if refused is not None:
                rings.append(f"Your sign-in did not claim this box: {refused}")
            # The host's first: an account opened beside the terminal's tree would keep every later claim from it.
            if refused is None or accounts.host_user_id(root.projects_root) is not None:
                # Resolved as every later request resolves it, so a delegate's sign-in lands where its commands do.
                identity = identity_of_session(session, bundle)
                arrival = sign_in(build_stores(identity, root=root), device=device, claiming=claiming)
                return SignedIn(session_id, identity, arrival, device, host_admin, tuple(rings))
        refusal = "box_held"
    except AccountCeilingError as full:
        rings.append(f"Sign-up refused for {verified.email or 'no email'}: {full.message}")
        refusal = "accounts_full"
    except Exception as fault:  # noqa: BLE001 -- any fault refuses: no sign-in goes unrecorded
        # Refused rather than let through unrecorded: the trail's promise is that no sign-in is missing.
        rings.append(f"A {verified.provider} sign-in could not be recorded: {fault_said(fault)[0]}")
        refusal = "signin_unavailable"
    bundle.session_store.delete(session_id)
    return SignInRefused(refusal, tuple(rings))


def ring(signed: SignedIn | SignInRefused, bundle: IdentityBundle, root: Root) -> None:
    """After the response, never on it: the operator's rings, then an opened account's arrival."""
    for line in signed.rings:
        notify_operator(line, ring=True, root=root)
    if not isinstance(signed, SignedIn) or not signed.arrival.opened:
        return
    email, user_id = signed.arrival.user.email, signed.arrival.user.user_id
    # Read once the account is on disk, so the arriving account is inside the total.
    total = count_accounts(bundle.paths.projects_root)
    notify_operator(
        f"New PromptPotter account: {email or f'(no email) {user_id}'}\n"
        f"Accounts now: {total}\n"
        f"Access: {signed.identity.access_state}\n"
        f"Device: {signed.device or 'unknown'}" + (f"\nRevoke it with:  /block-email {email}" if email else ""),
        # A stranger's arrival is the one decision this channel offers: /block-email it now, or not.
        ring=True,
        root=root,
        about=user_id,
    )
    # Fires regardless of access: a blocked account is still a contact worth keeping.
    forward_new_account_to_crm(
        email=email, name=display_name(email), user_id=user_id, account_count=total, device=signed.device
    )
