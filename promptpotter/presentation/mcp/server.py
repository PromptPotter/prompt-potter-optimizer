"""The host registry served over MCP: list and call it and get its prompts, over
stdio to a local host and over Streamable HTTP (`door.py::HttpDoor`) on the API.

Every answer is `application/host_surface.py`'s `HostSession`; this module only words it in MCP's
types. A task kind's call answers the Tasks extension's handle: claimed (`resultType: "task"`) where
the request itself declares the extension on a 2026-era wire, and as the call's structured content
everywhere else, since a client MUST reject a claimed result its request did not declare and a
handshake-era wire carries none. `tasks/get`, `tasks/result` and `tasks/cancel` serve both. A
task held at its arms gate asks for its input as one form elicitation per hold: on a 2026-era wire
as `tasks/get`'s input requests, answered by `tasks/update`; on a handshake-era one sent on
`tasks/result`'s stream, tied to the task, where the client declares elicitation. A client declaring
the UI extension is offered the run's page, once it is built: one resource and two tools
(`host_surface.py::PAGE_TOOLS`), absent for every other. A refusal is its `domain/refusal.py::Refusal` on every answer: a call's error result, every other
request's JSON-RPC error data.
"""

import argparse
import inspect
import json
from functools import partial
from typing import Any, cast

from promptpotter.shared.extras import Extra, require_extra

try:
    import mcp.types as types
    from mcp.server.context import ServerRequestContext
    from mcp.server.lowlevel import Server
    from mcp.server.stdio import stdio_server
    from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
    from mcp.server.transport_security import TransportSecuritySettings
    from mcp.shared.exceptions import MCPError
    from mcp.shared.message import ServerMessageMetadata
except ModuleNotFoundError:
    require_extra(Extra.MCP)
    raise

from promptpotter.application import host_surface
from promptpotter.application.caller import Caller
from promptpotter.application.cycle_reads import versions_said
from promptpotter.application.host_surface import HostAnswer, HostHold, HostSession, HostTask, ShownRun
from promptpotter.application.jobs.reaper import deaths_swept
from promptpotter.application.read_params import ReadEnvelope
from promptpotter.application.read_workers import off_loop
from promptpotter.config.settings import settings
from promptpotter.domain.command_events import CLIENT_CHARS
from promptpotter.domain.refusal import FAILURE_KINDS, Refusal
from promptpotter.shared.command_result import CommandResult
from promptpotter.shared.errors import NotFoundError, OperatorInputError, PotterError

TASKS_EXTENSION = "io.modelcontextprotocol/tasks"
_ACCEPTS_TASKS = types.ClientCapabilities(extensions={TASKS_EXTENSION: {}})
UI_EXTENSION = "io.modelcontextprotocol/ui"
_DRAWS = types.ClientCapabilities(extensions={UI_EXTENSION: {}})
_PAGE_MIME = "text/html;profile=mcp-app"
_PAGE_META = {"ui": {"availableDisplayModes": ["inline", "fullscreen"]}}
# `show-run` carries the page; `read` is the page's own, hidden from the model.
_PAGE_TOOL_META: dict[str, dict[str, Any]] = {
    "show-run": {"ui": {"resourceUri": host_surface.HOST_PAGE}},
    "read": {"ui": {"visibility": ["app"]}},
}
_ELICITS = types.ClientCapabilities(elicitation=types.ElicitationCapability())
# The Tasks spec's tie of a message to the task it serves.
_RELATED_TASK = "io.modelcontextprotocol/related-task"

type Ctx = ServerRequestContext[Any, Any]


def _modern(ctx: Ctx) -> bool:
    return ctx.protocol_version in types.version.MODERN_PROTOCOL_VERSIONS


def _claims_task(ctx: Ctx) -> bool:
    """Per request: a 2026-era envelope declares its own capabilities, so a client advertising the
    extension at discovery may still send a call that accepts no task."""
    return _modern(ctx) and ctx.session.check_client_capability(_ACCEPTS_TASKS)


def _task(task: HostTask) -> types.Task:
    return types.Task(
        task_id=task.task_id,
        status=task.status,
        status_message=task.status_message,
        created_at=task.created_at,
        last_updated_at=task.last_updated_at,
        ttl=None,
    )


def _task_json(task: HostTask) -> dict[str, Any]:
    return _task(task).model_dump(mode="json", by_alias=True, exclude_none=True)


def _text(value: object) -> list[types.ContentBlock]:
    return [types.TextContent(text=json.dumps(value, ensure_ascii=False))]


# Any other kind is the caller's mistake; a throttle's code is of JSON-RPC's implementation-defined server range.
_RPC_CODES = {"throttled": -32029, "transient": types.INTERNAL_ERROR}


def _refused(exc: PotterError) -> MCPError:
    refused, code = Refusal.of(exc), _RPC_CODES.get(FAILURE_KINDS[exc.code], types.INVALID_PARAMS)
    return MCPError(code=code, message=refused.message, data=refused.model_dump(mode="json"))


async def _rpc_answer[A](session: HostSession, request: host_surface.HostRequest[A]) -> A:
    """Every request but a call answers a refusal as its JSON-RPC error."""
    try:
        return await session.answer(request)
    except PotterError as exc:
        raise _refused(exc) from exc


def _elicitation(held: HostHold) -> types.ElicitRequest:
    """The hold's one form elicitation, tied to its task."""
    asking = types.ElicitRequestFormParams(
        message=held.message,
        requested_schema=held.requested_schema(),
        meta=cast(types.RequestParamsMeta, {_RELATED_TASK: {"taskId": held.task_id}}),
    )
    return types.ElicitRequest(params=asking)


def _client(ctx: Ctx) -> str | None:
    """What the host calls itself, on one printable line, where it says."""
    if (params := ctx.session.client_params) is None:
        return None
    named = params.client_info.title or params.client_info.name
    return "".join(c for c in named if c.isprintable())[:CLIENT_CHARS].strip() or None


def _accepted(ctx: Ctx, held: HostHold, reply: object) -> host_surface.AnswerHold | None:
    """A decline, a cancel or no reply answers nothing, and the task stays held."""
    if not isinstance(reply, types.ElicitResult) or reply.action != "accept" or not reply.content:
        return None
    return host_surface.AnswerHold(held, reply.content, _client(ctx))


async def _asked(ctx: Ctx, held: HostHold) -> host_surface.AnswerHold | None:
    """A handshake-era wire's ask, on the `tasks/result` request's own stream."""
    reply = await ctx.session.send_request(
        _elicitation(held), types.ElicitResult, metadata=ServerMessageMetadata(related_request_id=ctx.request_id)
    )
    return _accepted(ctx, held, reply)


def _task_read(ctx: Ctx, task: HostTask) -> Any:
    """`tasks/get`'s answer; on a 2026-era wire a held task's carries its holds' input requests."""
    if not (_modern(ctx) and task.holds):
        return types.GetTaskResult(**_task(task).model_dump())
    asking = {
        held.key: _elicitation(held).model_dump(mode="json", by_alias=True, exclude_none=True) for held in task.holds
    }
    return {**_task(task).model_dump(mode="json", by_alias=True), "inputRequests": asking}


class UpdateTaskParams(types.RequestParams):
    """The tasks extension's `tasks/update`: a client's answers to a task's input requests, keyed
    as `tasks/get` asked them."""

    task_id: str
    input_responses: types.InputResponses


async def _update(session: HostSession, ctx: Ctx, params: UpdateTaskParams) -> types.EmptyResult:
    for held in (await _rpc_answer(session, host_surface.TaskStatusOf(params.task_id))).holds:
        if answer := _accepted(ctx, held, params.input_responses.get(held.key)):
            await _rpc_answer(session, answer)
    return types.EmptyResult()


def _answered(name: str, answer: HostAnswer) -> types.CallToolResult:
    structured = host_surface.host_tool(name).structured(answer.value)
    return types.CallToolResult(content=_text(answer.value), structured_content=structured)


def _page_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name=name,
            description=inspect.cleandoc(asked.__doc__ or ""),
            input_schema=asked.model_json_schema(),
            annotations=types.ToolAnnotations(read_only_hint=True),
            meta=_PAGE_TOOL_META[name],
        )
        for name, asked in host_surface.PAGE_TOOLS.items()
    ]


async def _page_answer(session: HostSession, name: str, arguments: dict[str, Any]) -> types.CallToolResult:
    """Sent once, as text: a read's body is spliced in as the bytes its route serves."""
    answer: ShownRun | ReadEnvelope = await session.answer(
        OperatorInputError.validating(host_surface.PAGE_TOOLS[name], arguments)
    )
    if isinstance(answer, ReadEnvelope):
        body = "null" if answer.body is None else answer.body.decode()
        said = f'{{"body":{body},"validator":{json.dumps(answer.validator)},"stood":{versions_said(answer.stood)}}}'
    else:
        said = answer.model_dump_json()
    return types.CallToolResult(content=[types.TextContent(text=said)])


def host_server(session: HostSession) -> Server[Any]:
    """One server per `HostSession`: every request it answers runs as that session's one identity."""
    page = host_surface.host_page()

    def draws(ctx: Ctx) -> bool:
        return page is not None and ctx.session.check_client_capability(_DRAWS)

    async def list_tools(ctx: Ctx, _params: types.PaginatedRequestParams | None) -> types.ListToolsResult:
        return types.ListToolsResult(
            tools=[
                types.Tool(
                    name=tool.name,
                    description=tool.description,
                    input_schema=tool.input_schema(),
                    output_schema=None if tool.as_task else tool.output_schema(),
                    # Optional: a call accepting no task gets the handle as its answer.
                    execution=types.ToolExecution(task_support="optional") if tool.as_task else None,
                    # A command may touch the world past this box (a provider's key): the default.
                    annotations=types.ToolAnnotations(read_only_hint=tool.read_only, destructive_hint=tool.destructive),
                )
                for tool in await session.answer(host_surface.ListTools())
            ]
            + (_page_tools() if draws(ctx) else [])
        )

    async def call_tool(ctx: Ctx, params: types.CallToolRequestParams) -> Any:
        try:
            if params.name in host_surface.PAGE_TOOLS and draws(ctx):
                return await _page_answer(session, params.name, params.arguments or {})
            answer = await session.answer(host_surface.CallTool(params.name, params.arguments or {}, _client(ctx)))
        except PotterError as exc:
            # The tool's answer, so the model reading it can correct its call.
            return types.CallToolResult(content=_text(Refusal.of(exc).model_dump(mode="json")), is_error=True)
        if answer.task is None:
            return _answered(params.name, answer)
        task = _task_json(answer.task)
        if _claims_task(ctx):
            return {"resultType": "task", "task": task}
        return types.CallToolResult(content=_text({"task": task}), structured_content={"task": task})

    async def get_task(ctx: Ctx, params: types.GetTaskRequestParams) -> Any:
        return _task_read(ctx, await _rpc_answer(session, host_surface.TaskStatusOf(params.task_id)))

    async def task_result(ctx: Ctx, params: types.GetTaskPayloadRequestParams) -> types.CallToolResult:
        # A client declaring no elicitation is never asked, nor a 2026-era wire, whose input
        # requests ride `tasks/get`: its result waits past every hold.
        asks = not _modern(ctx) and ctx.session.check_client_capability(_ELICITS)
        asked: set[str] = set()
        while isinstance(
            outcome := await _rpc_answer(session, host_surface.TaskResultOf(params.task_id, frozenset(asked))), HostHold
        ):
            asked.add(outcome.key)
            if asks and (answer := await _asked(ctx, outcome)) is not None:
                await _rpc_answer(session, answer)
        return _answered(*outcome)

    async def cancel_task(_ctx: Ctx, params: types.CancelTaskRequestParams) -> types.CancelTaskResult:
        task = await _rpc_answer(session, host_surface.CancelTask(params.task_id))
        return types.CancelTaskResult(**_task(task).model_dump())

    async def list_prompts(_ctx: Ctx, _params: types.PaginatedRequestParams | None) -> types.ListPromptsResult:
        return types.ListPromptsResult(
            prompts=[
                types.Prompt(
                    name=p.name,
                    description=p.description,
                    arguments=[types.PromptArgument(name=a, required=True) for a in p.arguments],
                )
                for p in host_surface.HOST_PROMPTS.values()
            ]
        )

    async def get_prompt(_ctx: Ctx, params: types.GetPromptRequestParams) -> types.GetPromptResult:
        text = await _rpc_answer(session, host_surface.RenderPrompt(params.name, params.arguments or {}))
        return types.GetPromptResult(
            description=host_surface.HOST_PROMPTS[params.name].description,
            messages=[types.PromptMessage(role="user", content=types.TextContent(text=text))],
        )

    async def list_resources(ctx: Ctx, _params: types.PaginatedRequestParams | None) -> types.ListResourcesResult:
        run = types.Resource(uri=host_surface.HOST_PAGE, name="run", mime_type=_PAGE_MIME, meta=_PAGE_META)
        return types.ListResourcesResult(resources=[run] if draws(ctx) else [])

    async def read_resource(ctx: Ctx, params: types.ReadResourceRequestParams) -> types.ReadResourceResult:
        if page is None or not draws(ctx) or str(params.uri) != host_surface.HOST_PAGE:
            raise _refused(NotFoundError(f"no resource {str(params.uri)!r}"))
        drawn = types.TextResourceContents(
            uri=host_surface.HOST_PAGE,
            mime_type=_PAGE_MIME,
            meta=_PAGE_META,
            text=await off_loop(page.read_text, "utf-8"),
        )
        return types.ReadResourceResult(contents=[drawn])

    # Served only where there is a page: the SDK advertises `resources` by the handler alone.
    server: Server[Any] = Server(
        "promptpotter",
        on_list_tools=list_tools,
        on_call_tool=call_tool,
        on_list_prompts=list_prompts,
        on_get_prompt=get_prompt,
        on_list_resources=None if page is None else list_resources,
        on_read_resource=None if page is None else read_resource,
    )
    if page is not None:
        server.extensions[UI_EXTENSION] = {}
    server.add_request_handler("tasks/get", types.GetTaskRequestParams, get_task)
    server.add_request_handler("tasks/result", types.GetTaskPayloadRequestParams, task_result)
    server.add_request_handler("tasks/cancel", types.CancelTaskRequestParams, cancel_task)
    server.add_request_handler("tasks/update", UpdateTaskParams, partial(_update, session))
    server.extensions[TASKS_EXTENSION] = {}
    return server


def session_manager(caller: Caller) -> StreamableHTTPSessionManager:
    """The HTTP door's, admitting the host of the install's `PUBLIC_ORIGIN` alone (unset, none: each request 421)."""
    host = settings.public_host
    guard = TransportSecuritySettings(allowed_hosts=[host] if host else [], allowed_origins=settings.cors_origins)
    return StreamableHTTPSessionManager(host_server(HostSession(caller)), security_settings=guard)


async def cmd_mcp(args: argparse.Namespace) -> CommandResult:
    """The `mcp` verb, until its host closes stdin; stdout is the wire, so nothing else may print to it. As the
    principal every other verb acts as: a host is one more door of the terminal's."""
    server = host_server(HostSession(Caller.holding(args.stores)))
    async with stdio_server() as (read, write), deaths_swept(args.stores.root):
        await server.run(read, write, server.create_initialization_options())
    return CommandResult(human="")
