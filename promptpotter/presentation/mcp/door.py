"""The API's MCP door: it names its server's maker, so the SDK's types load at the first host's call."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, cast

from starlette.types import Message, Receive, Scope, Send

from promptpotter.application.caller import Caller
from promptpotter.shared.identity import acting_principal
from promptpotter.shared.named_rows import imported

if TYPE_CHECKING:
    from collections.abc import Callable

    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager

_SESSION_ID = b"mcp-session-id"


@dataclass
class _Manager:
    """One authority's session manager, the task serving it, its requests in flight, and the door's
    own table of its sessions: each open one to the loop time it last answered."""

    manager: StreamableHTTPSessionManager
    serving: asyncio.Task[None]
    in_flight: int = 0
    sessions: dict[bytes, float] = field(default_factory=dict)

    def answered(self, scope: Scope, start: Message, now: float) -> None:
        """A session opens on the reply naming it; its DELETE, or a 404 (the SDK forgot it), ends it."""
        named = dict(scope["headers"]).get(_SESSION_ID) or dict(start["headers"]).get(_SESSION_ID)
        status = start["status"]
        if named and (status == 404 or (status < 400 and scope["method"] == "DELETE")):
            self.sessions.pop(named, None)
        elif named and status < 400:
            self.sessions[named] = now

    def ended(self, now: float) -> bool:
        """A session past the SDK's idle timeout ends here as it ends there, on the loop's clock."""
        idle = self.manager.session_idle_timeout or float("inf")
        self.sessions = {named: seen for named, seen in self.sessions.items() if now - seen < idle}
        return not self.in_flight and not self.sessions


class HttpDoor:
    """`server.py::host_server` over Streamable HTTP, its caller the one its mount's gate resolved
    (`deps.py::mounted_caller`) onto the request's state. One session manager per authority (its
    account, its token and the rungs they hold), so every session a manager holds runs as that one
    caller: a request on a session another opened finds no session there (404). A manager whose
    sessions all ended in the door's own table (`_Manager.sessions`) leaves at the door's next
    request. Its managers run in the API's lifespan (`running`), never at import."""

    def __init__(self) -> None:
        self._managers: dict[tuple[object, ...], _Manager] = {}
        self._opening = asyncio.Lock()
        self._serving: set[asyncio.Task[None]] | None = None

    @asynccontextmanager
    async def running(self) -> AsyncIterator[None]:
        serving: set[asyncio.Task[None]] = set()
        self._serving = serving
        try:
            yield
        finally:
            self._serving = None
            self._managers.clear()
            for task in serving:
                task.cancel()
            await asyncio.gather(*serving, return_exceptions=True)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        opened = await self._manager(scope["state"]["caller"])
        # A request cut before it answered moves no session.
        start: Message = {"status": 500, "headers": []}

        async def watched(message: Message) -> None:
            if message["type"] == "http.response.start":
                start.update(message)
            await send(message)

        try:
            await opened.manager.handle_request(scope, receive, watched)
        finally:
            async with self._opening:
                opened.in_flight -= 1
                opened.answered(scope, start, now := asyncio.get_running_loop().time())
                for authority, held in list(self._managers.items()):
                    if held.ended(now):
                        del self._managers[authority]
                        held.serving.cancel()

    async def _manager(self, caller: Caller) -> _Manager:
        who = caller.stores.identity
        # Who acts, a delegate in its delegator's account included: its session files its acts.
        acting = acting_principal(who).id
        authority = (who.user_id, acting, who.token_id, who.carried_by, who.capabilities)
        async with self._opening:
            if (opened := self._managers.get(authority)) is None:
                assert self._serving is not None, "the door runs in the API's lifespan"
                made = await asyncio.to_thread(imported, __package__, "server:session_manager")
                manager = cast("Callable[[Caller], StreamableHTTPSessionManager]", made)(caller)
                started = asyncio.Event()
                serving = asyncio.create_task(_served(manager, started))
                self._serving.add(serving)
                serving.add_done_callback(self._serving.discard)
                await started.wait()
                if serving.done():
                    serving.result()
                opened = self._managers[authority] = _Manager(manager, serving)
            opened.in_flight += 1
        return opened


async def _served(manager: StreamableHTTPSessionManager, started: asyncio.Event) -> None:
    """Until the door stops; *started* is set once it serves, or once it could not."""
    try:
        async with manager.run():
            started.set()
            await asyncio.Event().wait()
    finally:
        started.set()
