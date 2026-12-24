"""Login / callback / logout run before any session exists, so they are `auth_flow_router`'s, mounted public."""

import asyncio
import hmac
import ipaddress
import re
import secrets
from typing import Annotated, NamedTuple
from urllib.parse import quote, unquote

from fastapi import APIRouter, BackgroundTasks, Path, Query, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse

from promptpotter.application import account, browser_sign_in
from promptpotter.domain.visit_device import device_of
from promptpotter.infrastructure.identity.accounts import IdentityBundle
from promptpotter.infrastructure.identity.oidc import CodeExchangeError, IDTokenInvalidError
from promptpotter.presentation.api.deps import require_identity_bundle, served_root
from promptpotter.presentation.api.middleware.oidc import OWNER_DEVICE_COOKIE_NAME, SESSION_COOKIE_NAME

auth_flow_router = APIRouter(prefix="/auth", tags=["Auth"])

# The app's page at an address of its own, which rides the fragment alone: nothing else is gone back to,
# nor one whose quoted form would outgrow a cookie.
_IN_APP = re.compile(r"/(#[!-\[\]-~]{0,1000})?")
# `provider.state.nonce.back` of the sign-in this browser started; the callback honours no other.
OAUTH_FLOW_COOKIE_NAME = "promptpotter_oauth_flow"
_OAUTH_FLOW_TTL_S = 600
# The longest a browser keeps a cookie; each of the admin's sign-ins renews it.
_OWNER_DEVICE_TTL_S = 400 * 24 * 60 * 60


def _set_auth_cookie(response: Response, request: Request, *, key: str, value: str, max_age: int) -> None:
    response.set_cookie(
        key=key,
        value=value,
        max_age=max_age,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/",
    )


def _parent_domain(host: str) -> str | None:
    try:
        ipaddress.ip_address(host)
        return None
    except ValueError:
        labels = host.split(".")
        return ".".join(labels[1:]) if len(labels) > 2 else None


def _mark_owner_device(response: Response, request: Request) -> None:
    """On the parent domain (`app.example.com` → `example.com`), where the public site reads it.

    Script-readable, because the site's `?self=0` takes it off. A bare name or an address keeps it on this host.
    """
    response.set_cookie(
        key=OWNER_DEVICE_COOKIE_NAME,
        value="1",
        max_age=_OWNER_DEVICE_TTL_S,
        domain=_parent_domain(request.url.hostname or ""),
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/",
    )


class _Flow(NamedTuple):
    nonce: str
    back: str


def _in_app(back: str) -> str:
    """*back* where it is an address of this app's page, else its front page."""
    return back if _IN_APP.fullmatch(back) else "/"


def _flow_of(request: Request, provider: str, state: str) -> _Flow | None:
    """This browser's flow for `provider`, iff `state` is that flow's: no other browser's login lands here."""
    started = request.cookies.get(OAUTH_FLOW_COOKIE_NAME, "")
    flow_provider, _, rest = started.partition(".")
    flow_state, _, rest = rest.partition(".")
    nonce, _, back = rest.partition(".")
    if flow_provider != provider or not nonce:
        return None
    # The cookie is the browser's to write, so where it goes back to is read as strictly as it was sent.
    return _Flow(nonce, _in_app(unquote(back))) if hmac.compare_digest(flow_state.encode(), state.encode()) else None


def _redirect_with_error(code: account.SignInRefusal, back: str = "/") -> RedirectResponse:
    """Login and callback are browser-navigated: raising would dump raw JSON into the tab.

    A CODE and the address gone back to: the access log keeps this URL, so it never carries who tried.
    """
    response = RedirectResponse(url=f"/?auth_error={code}{back[1:]}", status_code=303)
    response.delete_cookie(OAUTH_FLOW_COOKIE_NAME, path="/")
    return response


@auth_flow_router.get("/login/{provider}")
async def login(
    request: Request,
    provider: Annotated[str, Path(pattern=r"^[a-z]+$", max_length=16)],
    back: Annotated[str, Query(description="The app's address to open once signed in; any other opens `/`.")] = "/",
) -> RedirectResponse:
    # The server's own name for the provider: no URL text travels on.
    offered = next((row for row in require_identity_bundle(request).clients.items() if row[0] == provider), None)
    if offered is None:
        return _redirect_with_error("signin_unavailable", _in_app(back))
    name, client = offered
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    response = RedirectResponse(url=client.authorize_url(state=state, nonce=nonce), status_code=307)
    started = f"{name}.{state}.{nonce}.{quote(_in_app(back), safe='')}"
    _set_auth_cookie(response, request, key=OAUTH_FLOW_COOKIE_NAME, value=started, max_age=_OAUTH_FLOW_TTL_S)
    return response


@auth_flow_router.get("/callback/{provider}")
async def callback(
    request: Request, background: BackgroundTasks, provider: Annotated[str, Path(pattern=r"^[a-z]+$", max_length=16)]
) -> RedirectResponse:
    bundle: IdentityBundle | None = getattr(request.app.state, "identity_bundle", None)
    client = bundle.clients.get(provider) if bundle is not None else None
    if bundle is None or client is None:
        return _redirect_with_error("signin_unavailable")

    state = request.query_params.get("state")
    if not state:
        return _redirect_with_error("callback_missing_params")
    # Only a flow this browser started is filed: a stranger's query writes nothing.
    flow = _flow_of(request, provider, state)
    if flow is None:
        return _redirect_with_error("state_invalid_or_expired")

    error = request.query_params.get("error")
    if error:
        return _redirect_with_error(
            await asyncio.to_thread(browser_sign_in.provider_refused, served_root(request), provider, error), flow.back
        )
    code = request.query_params.get("code")
    if not code:
        return _redirect_with_error("callback_missing_params", flow.back)

    try:
        identity = await client.exchange_code(code=code, nonce=flow.nonce)
    except (CodeExchangeError, IDTokenInvalidError) as exc:
        refused = await asyncio.to_thread(
            browser_sign_in.sign_in_refused, served_root(request), provider, str(exc), "code_exchange_failed"
        )
        return _redirect_with_error(refused, flow.back)

    device = device_of(request.headers.get("sec-ch-ua-mobile"), request.headers.get("user-agent"))
    # Off the loop: an arrival and the default's claim wait on the accounts lock.
    root = served_root(request)
    signed = await asyncio.to_thread(browser_sign_in.sign_in_oidc, bundle, identity, root, device=device)
    background.add_task(browser_sign_in.ring, signed, bundle, root)
    if isinstance(signed, browser_sign_in.SignInRefused):
        return _redirect_with_error(signed.refusal, flow.back)

    response = RedirectResponse(url=flow.back, status_code=303)
    _set_auth_cookie(response, request, key=SESSION_COOKIE_NAME, value=signed.session_id, max_age=60 * 60 * 24 * 7)
    response.delete_cookie(OAUTH_FLOW_COOKIE_NAME, path="/")
    if signed.host_admin:
        _mark_owner_device(response, request)
    return response


@auth_flow_router.post("/logout")
async def logout(request: Request) -> JSONResponse:
    bundle = require_identity_bundle(request)
    session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if session_id:
        bundle.session_store.delete(session_id)
    response = JSONResponse({"ok": True})
    response.delete_cookie(SESSION_COOKIE_NAME, path="/")
    return response
