"""The MCP door serves a session to the caller that opened it alone, and admits the public origin's host alone
(`promptpotter/presentation/mcp/`)."""

import dataclasses
import json
from typing import Any, cast

import httpx
import pytest
from factories import workspace
from fastapi.testclient import TestClient
from starlette.types import Receive, Scope, Send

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
    # Signed in by cookie on equal grants, callers 1 and 2 are two delegates of one account differing only in who acts.
    delegates = [
        dataclasses.replace(
            _who("ada"),
            carried_by="cookie",
            capabilities=OWNER_COMMAND_CAPABILITIES,
            claims={"principal": principal, "delegated_by": "ada"},
        )
        for principal in ("bob", "cy")
    ]
    door, mounted = _door_on(monkeypatch, [*_tokens(1), *delegates])
    monkeypatch.setattr(settings_mod.settings, "ALLOWED_ORIGINS", "https://other.example")
    hello = {"Accept": "application/json, text/event-stream", "x-who": "0"}
    # Each row: its headers, the caller whose session it is sent on (None: no session), the status it answers.
    asked = {
        "a host that is only a CORS origin": ({"Host": "other.example"}, None, 421),
        "the public host": ({}, None, 200),
        "an Origin ALLOWED_ORIGINS names": ({"Origin": "https://other.example"}, None, 200),
        "an Origin nothing names": ({"Origin": "https://stranger.example"}, None, 403),
        "a delegate on the session another delegate of its account opened": ({"x-who": "2"}, 1, 404),
    }
    async with door.running(), _mcp_client(mounted) as http:
        for who, (headers, opened_by, status) in asked.items():
            session = {} if opened_by is None else await _mcp_opened(http, opened_by)
            answer = await http.post("/", json=_MCP_HELLO, headers={**hello, **session, **headers})
            assert answer.status_code == status, f"{who} answered {answer.status_code}"
