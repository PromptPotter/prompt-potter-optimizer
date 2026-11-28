"""Every `ReadKind` row, mounted at the route its params declare: named by its kind, described by
its params' docstring, its input its params (`deps.py::read_input`) and its answer their `answer`.

How HTTP frames the answer is the row's too (`read_params.py::ReadParams`): a stamp answering 304
before the work, an ETag of the body after it, a file or a stream in place of JSON. Every other row
answers its model.
"""

from __future__ import annotations

import hashlib
import inspect
from collections.abc import AsyncIterator, Callable
from pathlib import PurePosixPath
from typing import Annotated, Any, cast

from fastapi import APIRouter, Request, Response
from fastapi.routing import APIRoute
from pydantic import BaseModel
from sse_starlette import EventSourceResponse

from promptpotter.application.caller import Caller
from promptpotter.application.cycle_reads import (
    FEED_SUBJECT_HEADER,
    FEED_VERSIONS_HEADER,
    SERVING_PROCESS,
    feed_versions_said,
    stamped_frames,
)
from promptpotter.application.read_params import PARAMS_FOR_READ, ReadParams, Validated
from promptpotter.application.read_workers import off_loop
from promptpotter.application.views.render.export import ExportFiles
from promptpotter.domain.command_kinds import ReadKind
from promptpotter.domain.strict_model import StrictModel
from promptpotter.presentation.api.deps import CallerDep, read_input
from promptpotter.presentation.api.served_contract import SERVED_CONTRACT
from promptpotter.shared.named_rows import returned

reads_router = APIRouter(tags=["Reads"])


def _weak(digest: str) -> str:
    return f'W/"{digest[:32]}"'


def client_has_etag(if_none_match: str | None, etag: str) -> bool:
    """Tolerates a proxy having stripped ``W/``: weak comparison ignores it."""
    if not if_none_match:
        return False
    wanted = etag.removeprefix("W/")
    for candidate in if_none_match.split(","):
        tag = candidate.strip()
        if tag == "*" or tag.removeprefix("W/") == wanted:
            return True
    return False


def _model_json(model: BaseModel, *, headers: dict[str, str] | None = None) -> Response:
    """Serialized ONCE: returned as a model, FastAPI dumps, validates and encodes it again."""
    return Response(
        content=model.model_dump_json(by_alias=True),
        media_type="application/json",
        headers=headers,
    )


def _conditional(request: Request, validated: Validated) -> Response:
    """A 304 before the row's build runs."""
    etag = _weak(
        hashlib.sha256(
            "\x1f".join(map(repr, (SERVING_PROCESS, *validated.version))).encode()
        ).hexdigest()
    )
    if client_has_etag(request.headers.get("if-none-match"), etag):
        return Response(status_code=304, headers={"ETag": etag})
    return _model_json(validated.build(), headers={"ETag": etag})


def _hashed(request: Request, answer: BaseModel) -> Response:
    """Decided after the work, for a read no input stamp covers."""
    response = _model_json(answer)
    etag = _weak(hashlib.sha256(response.body).hexdigest())
    if client_has_etag(request.headers.get("if-none-match"), etag):
        return Response(status_code=304, headers={"ETag": etag})
    response.headers["ETag"] = etag
    return response


_EXPORT_MEDIA = {".txt": "text/plain", ".json": "application/json", ".zip": "application/zip"}


def _file(files: ExportFiles) -> Response:
    name = files.download_name
    single = files.single
    return Response(
        content=files.zipped() if single is None else single.encode(),
        media_type=_EXPORT_MEDIA[PurePosixPath(name).suffix],
        headers={"Content-Disposition": f'attachment; filename="{name}"'},
    )


def _framed(request: Request, caller: Caller, read: ReadParams) -> Response:
    """The row's own HTTP framing, run on the reads' workers as `answered` runs a sync answer."""
    if read.frame is not None:
        # LF is the contract (the default is CRLF); X-Accel-Buffering is the header sse-starlette omits.
        frames = stamped_frames(
            cast(AsyncIterator[StrictModel], read.answer(caller)), SERVED_CONTRACT
        )
        return EventSourceResponse(frames, sep="\n", headers={"X-Accel-Buffering": "no"})
    if read.validates():
        return _conditional(request, read.validated(caller))
    answer = read.answer(caller)
    if read.framing == "file":
        return _file(cast(ExportFiles, answer))
    return _hashed(request, cast(BaseModel, answer))


def _framed_route(params: type[ReadParams]) -> dict[str, Any] | None:
    """What the mount documents of a framed row in place of its answer model: a stream's one
    frame, a file's media; ``None`` for a row answering its model."""
    if params.frame is not None:
        return {"response_class": EventSourceResponse, "response_model": params.frame}
    if params.framing == "file":
        return {
            "response_class": Response,
            "response_model": None,
            "responses": {200: {"content": {media: {} for media in _EXPORT_MEDIA.values()}}},
        }
    if params.framing == "hashed" or params.validates():
        return {}
    return None


def _endpoint(params: type[ReadParams], framed: bool) -> Callable[..., Any]:
    async def answer(
        request: Request, response: Response, caller: Caller, read: ReadParams
    ) -> object:
        # Taken before the body, so the body stands on at least these.
        named = request.headers.get(FEED_SUBJECT_HEADER)
        stood = (
            None
            if named is None
            else await off_loop(feed_versions_said, caller.stores, caller.jobs, named)
        )
        if framed:
            answered: object = await off_loop(_framed, request, caller, read)
        else:
            answered = await read.answered(caller)
        if stood is not None:
            framed_response = answered if isinstance(answered, Response) else response
            framed_response.headers[FEED_VERSIONS_HEADER] = stood
        return answered

    keyword = inspect.Parameter.KEYWORD_ONLY
    answer.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        [
            inspect.Parameter("request", keyword, annotation=Request),
            inspect.Parameter("response", keyword, annotation=Response),
            inspect.Parameter("caller", keyword, annotation=CallerDep),
            inspect.Parameter("read", keyword, annotation=Annotated[params, read_input(params)]),
        ]
    )
    return answer


def mount_read(router: APIRouter, params: type[ReadParams]) -> APIRoute:
    """*params*' row as its one route, named by its kind and described by its docstring."""
    framed = _framed_route(params)
    router.add_api_route(
        params.route,
        _endpoint(params, framed is not None),
        methods=[params.method],
        name=params.read,
        description=inspect.cleandoc(params.__doc__ or ""),
        **{"response_model": returned(params.answer), **(framed or {})},
    )
    return cast(APIRoute, router.routes[-1])


# Each row's one route, as the loop below made it: the surface refuses any other route a read
# names (`main.py::_off_catalogue`).
READ_ROUTES: dict[ReadKind, APIRoute] = {
    # In row order, which is route precedence: `/hierarchy/{address:path}/@` before its subtree.
    read: mount_read(reads_router, PARAMS_FOR_READ[read])
    for read in ReadKind
}
