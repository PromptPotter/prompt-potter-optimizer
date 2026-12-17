"""The MCP door serves a session to the bearer that opened it alone, and leaves once it ends
(`promptpotter/presentation/mcp/`)."""

import asyncio
import dataclasses
import json
from typing import Any, cast

import httpx
import pytest
from factories import workspace
from fastapi.testclient import TestClient
from pydantic import ValidationError
from starlette.types import Receive, Scope, Send

from edges.factories import on_jumping_clock
from edges.security_world import _minted, _SignUp, _TokenBox, _who
from promptpotter.application.caller import Caller
from promptpotter.application.host_surface import HOST_TOOLS
from promptpotter.config import settings as settings_mod
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.infrastructure.identity.tokens import mint_token
from promptpotter.main import MCP_DOOR, app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.shared.identity import CAMPAIGN_STEP_CAP, OWNER_COMMAND_CAPABILITIES, IdentityContext


def _mcp_said(answer: httpx.Response) -> dict[str, Any]:
    """The one JSON-RPC message an MCP POST answered, framed as an SSE event or as JSON."""
    if not answer.headers.get("content-type", "").startswith("text/event-stream"):
        return cast(dict[str, Any], answer.json())
    (data,) = [line[5:] for line in answer.text.splitlines() if line.startswith("data:")]
    return cast(dict[str, Any], json.loads(data))


_MCP_HELLO = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "test-host", "version": "0"},
    },
}


# One door's journey: the session a bearer opens answers it, and no other caller.
async def test_the_mcp_door_over_http_serves_a_session_to_the_bearer_that_opened_it_alone(
    sign_up: _SignUp, token_box: _TokenBox, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings_mod.settings, "PUBLIC_ORIGIN", "http://testserver")
    mine = _minted(token_box.browser, "step")["secret"]
    _, theirs_session = await sign_up.sign_in("ada")
    _, host_session = await sign_up.sign_in("root")
    assert theirs_session is not None and host_session is not None
    theirs_browser = TestClient(app, cookies={SESSION_COOKIE_NAME: theirs_session})
    theirs = _minted(theirs_browser, "step")["secret"]
    host_me = TestClient(app, cookies={SESSION_COOKIE_NAME: host_session}).get("/api/v1/auth/me")
    host_token, _ = mint_token(
        token_box.paths.tokens,
        user_id=cast(dict[str, str], host_me.json())["user_id"],
        name="ci",
        scopes=frozenset({CAMPAIGN_STEP_CAP}),
    )
    accept = {"Accept": "application/json, text/event-stream"}
    hello = _MCP_HELLO
    listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}

    def bearer(secret: str) -> dict[str, str]:
        return {**accept, "Authorization": f"Bearer {secret}"}

    asgi = httpx.ASGITransport(app=app)
    async with MCP_DOOR.running(), httpx.AsyncClient(transport=asgi, base_url="http://testserver") as http:
        unsigned = await http.post("/mcp/", json=hello, headers=accept)
        assert unsigned.status_code == 401, "an MCP session opened on no carrier"
        hosted = await http.post("/mcp/", json=hello, headers=bearer(host_token))
        assert (hosted.status_code, hosted.json()["code"]) == (401, "host_bearer_refused"), (
            "the host's bearer opened an MCP session"
        )
        opened = await http.post("/mcp/", json=hello, headers=bearer(mine))
        assert opened.status_code == 200, opened.text
        session = {"mcp-session-id": opened.headers["mcp-session-id"]}
        initialized = {"jsonrpc": "2.0", "method": "notifications/initialized"}
        await http.post("/mcp/", json=initialized, headers={**bearer(mine), **session})
        listed = await http.post("/mcp/", json=listing, headers={**bearer(mine), **session})
        tools = {tool["name"] for tool in _mcp_said(listed)["result"]["tools"]}
        # A `step`-scoped bearer is listed every read and only the commands its scope files.
        scoped = {
            name
            for name, tool in HOST_TOOLS.items()
            if tool.read_only or (isinstance(tool.kind, CommandKind) and tool.kind.capability == CAMPAIGN_STEP_CAP)
        }
        assert tools == scoped, "the HTTP door listed a tool its bearer's scope refuses"
        for who, headers in (("another account's bearer", bearer(theirs)), ("no carrier", accept)):
            refused = await http.post("/mcp/", json=listing, headers={**headers, **session})
            assert refused.status_code in (401, 404), f"{who} was served a session it never opened"


def _tokens(count: int) -> list[IdentityContext]:
    return [dataclasses.replace(_who("ada"), token_id=f"tok-{i}") for i in range(count)]


def _door_on(monkeypatch: pytest.MonkeyPatch, identities: list[IdentityContext]) -> Any:
    """An `HttpDoor` and the app mounting it, its caller the `x-who`'th of *identities*."""
    from promptpotter.presentation.mcp.server import HttpDoor

    monkeypatch.setattr(settings_mod.settings, "PUBLIC_ORIGIN", "http://testserver")
    door = HttpDoor()
    callers = [Caller(workspace(identity)) for identity in identities]

    async def mounted(scope: Scope, receive: Receive, send: Send) -> None:
        scope["state"] = {"caller": callers[int(dict(scope["headers"])[b"x-who"])]}
        await door(scope, receive, send)

    return door, mounted


def _mcp_client(app: Any) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver")


async def _mcp_opened(http: httpx.AsyncClient, who: int) -> dict[str, str]:
    """The headers of a session token *who* opened."""
    headers = {"Accept": "application/json, text/event-stream", "x-who": str(who)}
    opened = await http.post("/", json=_MCP_HELLO, headers=headers)
    assert opened.status_code == 200, opened.text
    return {**headers, "mcp-session-id": opened.headers["mcp-session-id"]}


async def test_the_mcp_door_admits_the_public_origins_host_alone_and_the_origins_cors_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A door admitting a CORS origin's host, or any page's Origin, serves a rebinding page the account's session.
    door, mounted = _door_on(monkeypatch, _tokens(1))
    monkeypatch.setattr(settings_mod.settings, "ALLOWED_ORIGINS", "https://other.example")
    hello = {"Accept": "application/json, text/event-stream", "x-who": "0"}
    asked = {
        "a host that is only a CORS origin": ({"Host": "other.example"}, 421),
        "the public host": ({}, 200),
        "an Origin ALLOWED_ORIGINS names": ({"Origin": "https://other.example"}, 200),
        "an Origin nothing names": ({"Origin": "https://stranger.example"}, 403),
    }
    async with door.running(), _mcp_client(mounted) as http:
        for who, (headers, status) in asked.items():
            answer = await http.post("/", json=_MCP_HELLO, headers={**hello, **headers})
            assert answer.status_code == status, f"{who} answered {answer.status_code}"


def test_the_public_origin_is_one_exact_origin_and_a_loose_one_refuses_the_settings() -> None:
    # A loose value would admit a host nobody declared, or none at all.
    for loose in ("https://a.example,https://b.example", "https://a.example/mcp", "https://a.example https://b"):
        with pytest.raises(ValidationError) as refused:
            settings_mod.Settings(PUBLIC_ORIGIN=loose, _env_file=None)
        assert "PUBLIC_ORIGIN takes one" in str(refused.value), refused.value
    # A client sends `Host: host` at its scheme's own port: `host:443` admitted answers 421 to everyone.
    for scheme, port in (("https", 443), ("http", 80)):
        for field in ("PUBLIC_ORIGIN", "ALLOWED_ORIGINS"):
            with pytest.raises(ValidationError) as refused:
                settings_mod.Settings.model_validate({field: f"{scheme}://app.example:{port}"})
            assert "default port" in str(refused.value), (scheme, field)
    said = settings_mod.Settings(
        PUBLIC_ORIGIN="https://App.Example:8443", ALLOWED_ORIGINS="https://app.example:8443", _env_file=None
    )
    assert (said.public_host, said.cors_origins) == ("app.example:8443", ["https://app.example:8443"])


async def test_the_mcp_doors_managers_leave_once_their_sessions_end(monkeypatch: pytest.MonkeyPatch) -> None:
    door, mounted = _door_on(monkeypatch, _tokens(50))
    async with door.running(), _mcp_client(mounted) as http:
        for who in range(50):
            session = await _mcp_opened(http, who)
            assert (await http.delete("/", headers=session)).status_code == 200
        assert not door._managers, "the door kept a manager for each token whose session ended"


@on_jumping_clock
async def test_an_mcp_session_the_sdk_expired_idle_leaves_the_doors_table(monkeypatch: pytest.MonkeyPatch) -> None:
    door, mounted = _door_on(monkeypatch, _tokens(2))
    async with door.running(), _mcp_client(mounted) as http:
        idle = await _mcp_opened(http, 0)
        [held] = door._managers.values()
        assert held.manager.session_idle_timeout is not None
        await asyncio.sleep(held.manager.session_idle_timeout + 1)
        await http.delete("/", headers=await _mcp_opened(http, 1))
        assert not door._managers, "the door kept a manager whose one session expired idle"
        listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
        assert (await http.post("/", json=listing, headers=idle)).status_code == 404, (
            "the door dropped a session the SDK still serves"
        )


async def test_a_delegate_is_never_served_the_mcp_session_another_delegate_of_its_account_opened(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Signed in by cookie on equal grants, two delegates differ only in who acts.
    delegates = [
        dataclasses.replace(
            _who("ada"),
            carried_by="cookie",
            capabilities=OWNER_COMMAND_CAPABILITIES,
            claims={"principal": principal, "delegated_by": "ada"},
        )
        for principal in ("bob", "cy")
    ]
    door, mounted = _door_on(monkeypatch, delegates)
    async with door.running(), _mcp_client(mounted) as http:
        bobs = await _mcp_opened(http, 0)
        initialized = {"jsonrpc": "2.0", "method": "notifications/initialized"}
        await http.post("/", json=initialized, headers=bobs)
        listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
        borrowed = await http.post("/", json=listing, headers={**bobs, "x-who": "1"})
        assert borrowed.status_code == 404, (
            "a delegate was served another delegate's session, its acts filed as that delegate's"
        )
