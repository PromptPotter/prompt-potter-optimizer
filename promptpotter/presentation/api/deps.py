from __future__ import annotations

import inspect
import re
from typing import Annotated, Any, get_origin

from fastapi import Depends, Header, Query, Request, UploadFile
from pydantic import Field, create_model
from pydantic.fields import FieldInfo

from promptpotter.application.account import registered_or_default_identity
from promptpotter.application.caller import Caller
from promptpotter.application.commands.dispatcher import MAX_IDEMPOTENCY_KEY_CHARS
from promptpotter.application.jobs.quota import refuse_request_rate
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.read_params import ReadParams
from promptpotter.config.settings import settings
from promptpotter.domain.command_kinds import NextAct, ReadKind
from promptpotter.domain.strict_model import UPLOAD_READ_BYTES, RequestBody
from promptpotter.infrastructure.identity.accounts import IdentityBundle
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.presentation.api.middleware.oidc import Resolved
from promptpotter.shared.errors import (
    PayloadInvalidError,
    PotterError,
    ServiceUnavailableError,
    UnauthorizedError,
)
from promptpotter.shared.identity import IdentityContext


def auth_is_open() -> bool:
    """Only ever said: a box with no sign-in provider configured answers 401, never opens."""
    return settings.PROMPTPOTTER_AUTH == "off"


def served_root(request: Request) -> Root:
    """The home the server landed at its start (`main.py::lifespan`); refused until it has."""
    root: Root | None = getattr(request.app.state, "root", None)
    if root is None:
        raise ServiceUnavailableError("data root not landed", code="data_root_unlanded")
    return root


def resolve_identity(request: Request) -> IdentityContext:
    """The one caller door (`OIDCMiddleware` resolved its carrier): a refusal or a bearer answers
    first, auth off or not, so the host's exemption never rides a bearer; then auth off is the host."""
    resolved: Resolved = getattr(request.state, "identity_ctx", None)
    if isinstance(resolved, PotterError):
        raise resolved
    if resolved is not None and resolved.carried_by == "bearer":
        return resolved
    if auth_is_open():
        return registered_or_default_identity(served_root(request))
    if resolved is None:
        raise UnauthorizedError(
            "sign-in required",
            code="sign_in_required",
            next_acts=(
                NextAct(field="Cookie", value="a browser signs in at /auth/login/{provider}"),
                NextAct(field="Authorization", value="a program sends Bearer and a live token"),
            ),
        )
    return resolved


IdentityDep = Annotated[IdentityContext, Depends(resolve_identity)]


def build_stores_from_identity(request: Request, identity: IdentityDep) -> Stores:
    """An inner sandbox is reached by DESCENT (``?descend=``), never by a store at another root."""
    return build_stores(identity, root=served_root(request))


StoresDep = Annotated[Stores, Depends(build_stores_from_identity)]


def get_job_registry(request: Request) -> JobRegistry:
    registry: JobRegistry | None = getattr(request.app.state, "job_registry", None)
    if registry is None:
        raise ServiceUnavailableError("job registry not initialised")
    return registry


JobRegistryDep = Annotated[JobRegistry, Depends(get_job_registry)]


def require_identity_bundle(request: Request) -> IdentityBundle:
    """The install's sign-in configuration, set at startup; refused until it is."""
    bundle: IdentityBundle | None = getattr(request.app.state, "identity_bundle", None)
    if bundle is None:
        raise ServiceUnavailableError(
            "identity backend not initialised", code="identity_not_initialised"
        )
    return bundle


def _drawn(request: Request, identity: IdentityDep) -> None:
    """The request drawn on its principal's rate, read or write as the kind its route is named by
    (every session route is named by one), before anything is built for it."""
    route = request.scope.get("route")
    refuse_request_rate(identity, read=getattr(route, "name", "") in ReadKind)


def _caller(request: Request, stores: Stores, jobs: JobRegistry) -> Caller:
    """It reads only: an account opens at sign-in or at its first act (`account_of`), never at a
    read."""
    carrier = getattr(request.state, "carrier", None) if stores.identity.carried_by else None
    return Caller(stores, jobs, require_identity_bundle(request), carrier)


def open_caller(
    request: Request,
    _rate: Annotated[None, Depends(_drawn)],
    stores: StoresDep,
    jobs: JobRegistryDep,
) -> Caller:
    """A session mount's gate: the request drawn on its rate first (`_drawn`, solved before the
    stores), then its caller on the request's one `StoresDep`."""
    return _caller(request, stores, jobs)


def mounted_caller(request: Request) -> Caller:
    """An ASGI mount's gate, applied before its app runs: the caller a session mount's would be,
    drawn on no rate, since what the app serves draws its own (`HostSession.answer`)."""
    stores = build_stores_from_identity(request, resolve_identity(request))
    return _caller(request, stores, get_job_registry(request))


CallerDep = Annotated[Caller, Depends(open_caller)]


def read_input(model: type[ReadParams]) -> Any:
    """A read route's one input: its row's `ReadParams` model, each field a path parameter where
    the model's `route` names it, else a query one on a GET (a list repeats) and a field of one
    `RequestBody` named for the model on a POST. Each keeps its field's own constraints and
    description, so a value the model refuses is refused before the route runs."""
    in_path = set(re.findall(r"\{(\w+)", model.route))
    params: list[inspect.Parameter] = []
    carried: dict[str, Any] = {}
    for name, field in model.model_fields.items():
        if model.method == "POST" and (field.alias or name) not in in_path:
            carried[name] = (field.annotation, field)
            continue
        spec: FieldInfo = (
            Query(description=field.description)
            if get_origin(field.annotation) is list
            # FastAPI makes a plain field a path parameter where the route's path names it.
            else Field(description=field.description)
        )
        spec.metadata = list(field.metadata)
        params.append(
            inspect.Parameter(
                field.alias or name,
                inspect.Parameter.KEYWORD_ONLY,
                annotation=Annotated[field.annotation, spec],
                default=inspect.Parameter.empty
                if field.is_required()
                else field.get_default(call_default_factory=True),
            )
        )
    body: type[RequestBody] | None = None
    if carried:
        body = create_model(
            f"{model.__name__.removesuffix('Params')}Body", __base__=RequestBody, **carried
        )
        params.append(inspect.Parameter("body", inspect.Parameter.KEYWORD_ONLY, annotation=body))

    def build(**sent: Any) -> ReadParams:
        if body is not None:
            posted = sent.pop("body")
            sent |= {name: getattr(posted, name) for name in carried}
        return PayloadInvalidError.validating(model, sent)

    signature = inspect.Signature(params, return_annotation=model)
    build.__signature__ = signature  # type: ignore[attr-defined]
    return Depends(build)


async def bounded_read(upload: UploadFile) -> bytes:
    return await upload.read(UPLOAD_READ_BYTES)


def sent_idempotency_key(
    key: Annotated[str, Header(alias="Idempotency-Key", max_length=MAX_IDEMPOTENCY_KEY_CHARS)] = "",
) -> str:
    """Read off the header alone: `CommandCall` refuses a command that names no key."""
    return key


IdempotencyKeyDep = Annotated[str, Depends(sent_idempotency_key)]
