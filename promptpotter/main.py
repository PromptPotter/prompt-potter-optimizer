import asyncio
import contextlib
import inspect
import logging
import math
import uuid
from collections.abc import AsyncIterator, Callable, Iterator, Mapping
from contextlib import asynccontextmanager
from typing import NamedTuple

from fastapi import APIRouter, Depends, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from scalar_fastapi import get_scalar_api_reference
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.middleware.gzip import GZipMiddleware
from starlette.routing import Mount
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from promptpotter.application import health, notices, webapp_bundle
from promptpotter.application.account import record_refusal
from promptpotter.application.commands.dispatcher import command_answer
from promptpotter.application.datasets.startability import offer_faults
from promptpotter.application.jobs.reaper import deaths_swept
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.maintenance.landing import entry_root, land_at_entry
from promptpotter.application.maintenance.periodic import periodic_sweep
from promptpotter.config.logging import setup_logging, silence_proactor_disconnect_noise
from promptpotter.config.paths import webapp_static_root
from promptpotter.config.settings import APP_VERSION, auth_is_open, non_utf8_encoding, settings
from promptpotter.domain.command_kinds import CommandKind, ReadKind
from promptpotter.domain.command_payloads import CommandAcceptedBody
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.workspace import HealthState
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Said
from promptpotter.domain.strict_model import MAX_UPLOAD_BYTES, RequestBody, StrictModel
from promptpotter.infrastructure.identity.accounts import IdentityBundle, build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.producer_lock import this_producer
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.presentation.api.deps import asks_read, mounted_caller, open_caller, resolve_identity, served_root
from promptpotter.presentation.api.middleware.headers import ResponseHeadersMiddleware
from promptpotter.presentation.api.middleware.oidc import install_oidc_middleware
from promptpotter.presentation.api.middleware.visits import OutsideVisitsMiddleware
from promptpotter.presentation.api.routers.auth import auth_flow_router
from promptpotter.presentation.api.routers.commands import commands_router, refused_payload
from promptpotter.presentation.api.routers.reads import READ_ROUTES, reads_router
from promptpotter.presentation.mcp.server import HttpDoor
from promptpotter.presentation.terminal.server_banner import render_server_banner
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import (
    PotterError,
    RateLimitedError,
    RetiredCode,
    ServedCode,
    TooLargeError,
    graceful,
    served_row,
)

setup_logging()
logger = logging.getLogger(__name__)


def _open_server(version: str) -> tuple[Root, IdentityBundle, JobRegistry]:
    """The server's sync preamble, run off the loop once: every step here may wait on a lock."""
    root = entry_root()
    land_at_entry(root, every_treatment=True)
    bundle = build_identity_bundle(IdentityPaths(root.projects_root))
    # Before any user can find out: what needs its fix (`health.needs_fix`) is told now, not at its first use.
    checked = notices.check_and_tell(root)
    print(
        render_server_banner(
            brand_name=settings.BRAND_SERVICE_NAME,
            version=version,
            data_root=root.home,
            auth_open=auth_is_open(),
            providers=bundle.config.configured,
            needs_fix=[health.row(c) for c in checked if health.needs_fix(c)],
            non_utf8=non_utf8_encoding(),
            offer=settings.dataset_offer,
            offer_faults=offer_faults(root),
        ),
        flush=True,
    )

    # The registry ends cycles whose JOB is proven dead; the sweep clears dead cycles it never saw.
    registry = JobRegistry.attach(root.jobs_dir)
    # Held for the server's life, so a reset elsewhere reads it live with no job in flight.
    this_producer(registry.jobs_dir)
    return root, bundle, registry


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    silence_proactor_disconnect_noise()
    root, bundle, registry = await asyncio.to_thread(_open_server, app.version)
    app.state.root = root
    app.state.identity_bundle = bundle
    app.state.job_registry = registry
    sweep_task = asyncio.create_task(periodic_sweep(root))
    async with MCP_DOOR.running(), deaths_swept(root):
        yield
    sweep_task.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await sweep_task
    await asyncio.to_thread(notices.tell_shutdown, root, registry)
    logger.info("Shutting down %s", settings.BRAND_SERVICE_NAME)


class ErrorEnvelope(Refusal):
    """What every refusal and failure answers, whatever raised it: a refusal's `Refusal`, named by its log line."""

    # The union, so the contract and the browser's types enumerate it; a filed row's is a string.
    code: ServedCode | RetiredCode = Field(description="The code a client branches on: the refusal's kind.")
    error_id: str = Field(description="Names the server log line that holds this failure.")


app = FastAPI(
    title=settings.BRAND_SERVICE_NAME,
    description="API-first prompt optimization service",
    version=APP_VERSION,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=lifespan,
    responses={"default": {"model": ErrorEnvelope}},
)

# The contract the repo already publishes as `openapi.generated.json`, served beside its reader.
_contract = APIRouter(include_in_schema=False)
_OPENAPI_PATH = "/openapi.json"


@_contract.get(_OPENAPI_PATH)
async def openapi_document() -> JSONResponse:
    return JSONResponse(app.openapi())


@_contract.get("/docs")
async def scalar_docs() -> Response:
    doc: Response = get_scalar_api_reference(openapi_url=_OPENAPI_PATH, title=app.title)
    return doc


def _bank_refusal(request: Request, subject: str, status: int) -> None:
    """An attempt by a signed-in person lands on their trail: a write, or what broke outside a read. A read files
    nothing, however it ends: its line would move the account's feed, whose frame has the page ask it again."""
    if asks_read(request) or (request.method in ("GET", "HEAD", "OPTIONS") and status < 500):
        return
    try:
        identity = resolve_identity(request)
    except PotterError:
        # Who called was itself refused: a bearer, or an identity file that does not load.
        return
    # The person's response outranks the record of it; the log line still names the refusal.
    with graceful("could not bank the refusal on the account's trail"):
        record_refusal(build_stores(identity, root=served_root(request)), subject=subject)


# The ONE flat envelope; no route raises HTTPException, so routing alone does.
def _error_response(
    request: Request,
    refused: Refusal,
    *,
    headers: Mapping[str, str] | None = None,
    exc_info: bool = False,
    banked: bool = True,
) -> JSONResponse:
    error_id = uuid.uuid4().hex[:12]
    details = refused.details
    code, status = served_row(refused.code)
    reason = f"/{details['reason']}" if "reason" in details else ""
    # A refusal is the server doing its job, as loud as the access line it repeats; a 5xx is a failure.
    logger.log(
        logging.ERROR if status >= 500 else logging.INFO,
        "api error [%s] %s %s -> %d %s%s",
        error_id,
        request.method,
        request.url.path,
        status,
        code,
        reason,
        exc_info=exc_info,
    )
    facts = "".join(
        f" {key}={value}" for key, value in details.items() if key != "reason" and isinstance(value, (str, int))
    )
    if banked:
        _bank_refusal(
            request,
            f"{request.method} {request.url.path} -> {status} {code}{reason} [{error_id}]{facts}: {refused.message}",
            status,
        )
    body = ErrorEnvelope(**dict(refused), error_id=error_id)
    return JSONResponse(status_code=status, content=body.model_dump(mode="json"), headers=headers)


@app.exception_handler(PotterError)
async def potter_error_handler(request: Request, exc: PotterError) -> JSONResponse:
    return _error_response(
        request,
        Refusal.of(exc),
        headers=({"Retry-After": str(math.ceil(exc.retry_after_s))} if isinstance(exc, RateLimitedError) else None),
        banked=not isinstance(exc, RateLimitedError),
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    # A command's route refuses with its own model (`commands.py::_CommandRoute`); any other is here.
    return await potter_error_handler(request, refused_payload(exc))


_API = "/api/v1"
_COMMANDS = f"{_API}{commands_router.prefix}/"


@app.exception_handler(HTTPException)
async def routing_error_handler(request: Request, exc: HTTPException) -> JSONResponse:
    if isinstance(cause := exc.__cause__, PotterError):
        # FastAPI wraps what its body parse raised (`BodyBoundMiddleware`'s refusal) as a 400.
        return await potter_error_handler(request, cause)
    asked = request.url.path.removeprefix(_COMMANDS)
    if request.url.path.startswith(_COMMANDS) and asked not in CommandKind:
        unknown = f"No command kind {asked!r}; the kinds are {', '.join(CommandKind)}."
        return _error_response(request, Refusal(code="command_kind_unknown", message=unknown, details={}))
    code, _status = served_row(exc.status_code)
    return _error_response(request, Refusal(code=code, message=exc.detail, details={}), headers=exc.headers)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, _exc: Exception) -> JSONResponse:
    # `exc_info` logs the traceback beside the `error_id`, the only way back to it.
    return _error_response(
        request, Refusal(code="internal_error", message="Internal server error", details={}), exc_info=True
    )


_health = APIRouter(tags=["Health"])


class HealthResponse(StrictModel):
    status: HealthState = Field(description="The box's verdict over every probe as last checked; the word alone")
    timestamp: str
    version: str = Field(description="`APP_VERSION` — the browser's one source of it")
    webapp: Said | None = Field(
        default=None, description="The page's own build, said where the checkout's moved past it."
    )


@_health.get("/health")
async def health_check(request: Request) -> HealthResponse:
    stands = await asyncio.to_thread(health.verdict, request.app.state.root)
    page = await asyncio.to_thread(webapp_bundle.stale_page)
    return HealthResponse(status=stands.state, timestamp=utcnow_iso(), version=APP_VERSION, webapp=page)


class RouterMount(NamedTuple):
    """An `APIRouter`, or an ASGI app mounted whole at its prefix."""

    router: APIRouter | ASGIApp
    prefix: str
    # Applied at the mount, so no route under it can forget it; `None` is public by declaration.
    # An ASGI app's is `mounted_caller`, run before the app, its caller on the request's state.
    gate: Callable[..., object] | None

    @property
    def routes(self) -> list[APIRoute]:
        if not isinstance(self.router, APIRouter):
            return []
        return [route for route in self.router.routes if isinstance(route, APIRoute)]


class _Gated:
    """An ASGI mount behind its gate: refused before its app runs, as a router's route is."""

    def __init__(self, app: ASGIApp, gate: Callable[[Request], object]) -> None:
        self.app, self.gate = app, gate

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        caller = await asyncio.to_thread(self.gate, Request(scope))
        scope.setdefault("state", {})["caller"] = caller
        await self.app(scope, receive, send)


# The MCP door, `host_server` over Streamable HTTP; its sessions run in `lifespan`.
MCP_DOOR = HttpDoor()
WEBAPP_DIR = webapp_static_root()

API_ROUTERS: tuple[RouterMount, ...] = (
    RouterMount(_contract, "", None),
    RouterMount(_health, _API, None),
    RouterMount(reads_router, _API, open_caller),
    RouterMount(commands_router, _API, open_caller),
    RouterMount(auth_flow_router, _API, None),
    RouterMount(MCP_DOOR, "/mcp", mounted_caller),
    # A catch-all, so it MUST stay the last row: Starlette resolves in order.
    *((RouterMount(StaticFiles(directory=WEBAPP_DIR, html=True), "", None),) if WEBAPP_DIR.exists() else ()),
)
_ROUTES = [route for mount in API_ROUTERS for route in mount.routes]


def _off_catalogue(route: APIRoute) -> str | None:
    """A session route out of the catalogue: named by no kind (its rate draw would read it as a
    write, `deps.py::_drawn`), a read's route other than the one its row's loop made, or a
    command route answering other than the kind applies."""
    where = f"{sorted(route.methods or ())} {route.path}"
    if route.name in ReadKind:
        made = route is READ_ROUTES[ReadKind(route.name)]
        return None if made else f"{where} serves read {route.name!r} beside its row's route"
    kind = next((kind for kind in CommandKind if kind == route.name), None)
    if kind is None:
        return f"{where} is named {route.name!r}, no kind"
    applied = command_answer(kind)
    # A task kind applying no model answers its launch, whose handle its route projects.
    if applied is None and kind.answering == "task":
        return None
    # Set by FastAPI on every route, though its stubs do not declare it.
    served = vars(route)["response_model"]
    if served != (applied or CommandAcceptedBody):
        return f"{where} serves {served!r}; {kind} applies {applied!r}"
    return None


# Refused at import, over the copies the mounts carry: a session route is named by its row, and an
# ASGI app, which no kind names, is gated as one whole.
if _faults := [
    *(
        fault
        for mount in API_ROUTERS
        if mount.gate is open_caller
        for route in mount.routes
        if (fault := _off_catalogue(route)) is not None
    ),
    # A router's gate is a dependency, an app's the one gate taking its request alone.
    *(
        f"{mount.prefix or '/'} is gated by {mount.gate!r}"
        for mount in API_ROUTERS
        if mount.gate is not None and isinstance(mount.router, APIRouter) is (mount.gate is mounted_caller)
    ),
]:
    raise RuntimeError("the surface is out of the catalogue:\n  " + "\n  ".join(_faults))
for _mount in API_ROUTERS:
    if isinstance(_mount.router, APIRouter):
        app.include_router(
            _mount.router, prefix=_mount.prefix, dependencies=[] if _mount.gate is None else [Depends(_mount.gate)]
        )
    else:
        gated = _mount.router if _mount.gate is None else _Gated(_mount.router, _mount.gate)
        app.router.routes.append(Mount(_mount.prefix, app=gated))


def _request_bodies() -> Iterator[type[BaseModel]]:
    for route in _ROUTES:
        # FastAPI sets `dependant` on the instance outside `APIRoute`'s declared attributes.
        for param in vars(route)["dependant"].body_params:
            body = param.field_info.annotation
            if isinstance(body, type) and issubclass(body, BaseModel):
                yield body


def _open_request_objects() -> set[str]:
    opened: set[str] = set()
    for body in _request_bodies():
        schema = body.model_json_schema()
        opened |= {
            node["title"]
            for node in (schema, *schema.get("$defs", {}).values())
            if "properties" in node and node.get("additionalProperties") is not False
        }
    # Open by design: a call's other keys are its backend's.
    return opened - {NodeCall.__name__}


# A request object refuses an unknown key (`StrictModel`), or a misspelled knob runs as its default.
assert not (_open := _open_request_objects()), f"request bodies keep unknown keys: {sorted(_open)}"
_deferred = sorted({body.__name__ for body in _request_bodies() if not issubclass(body, RequestBody)})
assert not _deferred, f"request bodies that are no `RequestBody`: {_deferred}"

# The largest body any route accepts: an upload at its cap, beside the one form part bounded by the
# `max_part_size` a route's form parse runs with (FastAPI calls `Request.form()` bare).
MAX_REQUEST_BYTES = MAX_UPLOAD_BYTES + inspect.signature(Request.form).parameters["max_part_size"].default


class BodyBoundMiddleware:
    """Pure ASGI, so a stream passes through untouched: a body past `MAX_REQUEST_BYTES` is refused
    by its declared length before a byte is read, and by the bytes counted as they arrive, before
    any parse spools it — ahead of every gate a route's dependencies hold. A counted overrun raises
    into the read that met it, and the app's own handler answers and banks that one refusal."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        declared = Headers(scope=scope).get("content-length", "")
        if declared.isdigit() and int(declared) > MAX_REQUEST_BYTES:
            await _too_large(scope)(scope, receive, send)
            return
        counted = 0

        async def bounded() -> Message:
            nonlocal counted
            message = await receive()
            counted += len(message.get("body", b""))
            if counted > MAX_REQUEST_BYTES:
                raise TooLargeError(_TOO_LARGE)
            return message

        await self.app(scope, bounded, send)


_TOO_LARGE = f"A request body holds at most {MAX_REQUEST_BYTES} bytes."


def _too_large(scope: Scope) -> JSONResponse:
    return _error_response(Request(scope), Refusal(code="too_large", message=_TOO_LARGE, details={}))


# Innermost of the stack, so the refusal carries every header the outer seams add.
app.add_middleware(BodyBoundMiddleware)

# Credentialed, so never `*`: the methods the routes serve, and the headers a client sends beyond the CORS-safelisted
# ones (the command key, and the validators a conditional read revalidates with).
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    # Starlette types `methods` optional; an `APIRoute` always sets it.
    allow_methods=sorted({method for route in _ROUTES for method in route.methods or ()}),
    allow_headers=["Idempotency-Key", "If-None-Match"],
)

# Tokens never appear past this boundary (decisions.md § 0002): downstream code sees only IdentityContext.
install_oidc_middleware(app)
# Outside the OIDC seam, so it reads the session that seam resolved.
app.add_middleware(OutsideVisitsMiddleware)


# Inside the header seam; GZip passes ``text/event-stream`` through, so SSE is never buffered.
app.add_middleware(GZipMiddleware, minimum_size=1024, compresslevel=5)
app.add_middleware(ResponseHeadersMiddleware)
