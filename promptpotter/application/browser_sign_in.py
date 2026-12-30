"""The browser sign-in."""

from typing import NamedTuple

from promptpotter.application import health
from promptpotter.application.account import AccountCeilingError, Arrival, SignInRefusal
from promptpotter.application.account_holdings import record_refusal, sign_in
from promptpotter.infrastructure.identity.accounts import (
    IdentityBundle,
    account_id,
    identity_of_session,
    is_declared_host,
)
from promptpotter.infrastructure.identity.oidc import ProviderIdentity
from promptpotter.infrastructure.identity.outbound import forward_new_account_to_crm, notify_operator
from promptpotter.infrastructure.identity.user_store import count_accounts
from promptpotter.infrastructure.identity.visit_device import Device
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.errors import fault_said
from promptpotter.shared.identity import IdentityContext, display_name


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


class SignInRefused(NamedTuple):
    refusal: SignInRefusal
    # What the operator is rung with.
    why: str


def sign_in_oidc(
    bundle: IdentityBundle, verified: ProviderIdentity, root: Root, *, device: Device | None
) -> SignedIn | SignInRefused:
    """THE browser sign-in: the account ceiling and the opening are decided here, and a session stands only for an
    account that does. A blocked one still gets a session, whose capabilities the session seam empties per request."""
    user_id = str(account_id(verified.issuer, verified.subject, verified.email))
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
        # Resolved as every later request resolves it, so a delegate's sign-in lands where its commands do.
        identity = identity_of_session(session, bundle)
        arrival = sign_in(build_stores(identity, root=root), device=device)
        return SignedIn(session_id, identity, arrival, device, is_declared_host(verified.email))
    except AccountCeilingError as full:
        why = f"Sign-up refused for {verified.email or 'no email'}: {full.message}"
        refusal = "accounts_full"
    except Exception as fault:  # noqa: BLE001 -- any fault refuses: no sign-in goes unrecorded
        # Refused rather than let through unrecorded: the trail's promise is that no sign-in is missing.
        why = f"A {verified.provider} sign-in could not be recorded: {fault_said(fault)[0]}"
        refusal = "signin_unavailable"
    bundle.session_store.delete(session_id)
    return SignInRefused(refusal, why)


def ring(signed: SignedIn | SignInRefused, bundle: IdentityBundle, root: Root) -> None:
    """After the response, never on it: the operator is rung with a refused sign-in, or an opened account's arrival."""
    if isinstance(signed, SignInRefused):
        notify_operator(signed.why, ring=True, root=root)
        return
    if not signed.arrival.opened:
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
