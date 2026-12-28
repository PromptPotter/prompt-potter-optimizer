"""The MCP door serves a session to the caller that opened it alone, and admits the public origin's host alone
(`promptpotter/presentation/mcp/`)."""

import dataclasses
import json
from typing import Any, cast

import httpx
import pytest
from fastapi.testclient import TestClient

from edges.security_world import _minted, _SignUp, _TokenBox, _who
from promptpotter.application.host_surface import HOST_TOOLS
from promptpotter.config import settings as settings_mod
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.infrastructure.identity.tokens import mint_token
from promptpotter.main import MCP_DOOR, app
from promptpotter.presentation.api.middleware.oidc import SESSION_COOKIE_NAME
from promptpotter.shared.identity import CAMPAIGN_STEP_CAP, IdentityContext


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
