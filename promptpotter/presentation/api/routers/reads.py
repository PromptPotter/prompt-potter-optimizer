"""Every `ReadKind` row, mounted at the route its params declare: named by its kind, described by
its params' docstring, its input its params (`deps.py::read_input`) and its answer their `answer`.

How HTTP frames the answer is the row's too (`read_params.py::ReadParams`): its envelope (`ReadParams.enveloped`),
whose validator is the `ETag` and whose "unchanged" a 304, or a file or a stream in place of JSON.
"""

import inspect
from collections.abc import AsyncIterator, Callable
from pathlib import PurePosixPath
from typing import Annotated, Any, cast

from fastapi import APIRouter, Request, Response
from fastapi.routing import APIRoute
from sse_starlette import EventSourceResponse

from promptpotter.application.caller import Caller
from promptpotter.application.cycle_reads import (
    FEED_SUBJECT_HEADER,
    FEED_VERSIONS_HEADER,
    feed_versions_said,
    stamped_frames,
)
from promptpotter.application.read_params import PARAMS_FOR_READ, ReadParams
from promptpotter.application.read_workers import off_loop
from promptpotter.application.views.render.export import ExportFiles
from promptpotter.domain.command_kinds import ReadKind
from promptpotter.domain.strict_model import StrictModel
from promptpotter.presentation.api.deps import CallerDep, read_input
from promptpotter.presentation.api.served_contract import SERVED_CONTRACT
from promptpotter.shared.named_rows import returned

reads_router = APIRouter(tags=["Reads"])


_EXPORT_MEDIA = {".txt": "text/plain", ".json": "application/json", ".zip": "application/zip"}


def _file(files: ExportFiles) -> Response:
    name = files.download_name
    single = files.single
    return Response(
        content=files.zipped() if single is None else single.encode(),
        media_type=_EXPORT_MEDIA[PurePosixPath(name).suffix],
        headers={"Content-Disposition": f'attachment; filename="{name}"'},
    )


async def _framed(request: Request, caller: Caller, read: ReadParams) -> Response:
    """The row's own HTTP framing: a stream, a file, or its envelope, the validator as `ETag`, the one
    held as `If-None-Match` and "unchanged" as 304."""
    if read.frame is not None:
        # LF is the contract (the default is CRLF); X-Accel-Buffering is the header sse-starlette omits.
        frames = stamped_frames(cast(AsyncIterator[StrictModel], await read.answered(caller)), SERVED_CONTRACT)
        return EventSourceResponse(frames, sep="\n", headers={"X-Accel-Buffering": "no"})
    if read.framing == "file":
        return await off_loop(_file, cast(ExportFiles, await read.answered(caller)))
    answered = await read.enveloped(caller, request.headers.get("if-none-match"))
    tagged = {"ETag": answered.validator}
    if answered.body is None:
        return Response(status_code=304, headers=tagged)
    return Response(content=answered.body, media_type="application/json", headers=tagged)


def _framed_route(params: type[ReadParams]) -> dict[str, Any]:
    """What the mount documents of a row: its answer model, a stream's one frame, or a file's media."""
    if params.frame is not None:
        return {"response_class": EventSourceResponse, "response_model": params.frame}
    if params.framing == "file":
        return {
            "response_class": Response,
            "response_model": None,
            "responses": {200: {"content": {media: {} for media in _EXPORT_MEDIA.values()}}},
        }
    return {"response_model": returned(params.answer)}


def _endpoint(params: type[ReadParams]) -> Callable[..., Any]:
    async def answer(request: Request, caller: Caller, read: ReadParams) -> Response:
        # Taken before the body, so the body stands on at least these.
        named = request.headers.get(FEED_SUBJECT_HEADER)
        stood = None if named is None else await off_loop(feed_versions_said, caller.stores, caller.jobs, named)
        answered = await _framed(request, caller, read)
        if stood is not None:
            answered.headers[FEED_VERSIONS_HEADER] = stood
        return answered

    keyword = inspect.Parameter.KEYWORD_ONLY
    answer.__signature__ = inspect.Signature(  # type: ignore[attr-defined]
        [
            inspect.Parameter("request", keyword, annotation=Request),
            inspect.Parameter("caller", keyword, annotation=CallerDep),
            inspect.Parameter("read", keyword, annotation=Annotated[params, read_input(params)]),
        ]
    )
    return answer


def mount_read(router: APIRouter, params: type[ReadParams]) -> APIRoute:
    """*params*' row as its one route, named by its kind and described by its docstring."""
    router.add_api_route(
        params.route,
        _endpoint(params),
        methods=[params.method],
        name=params.read,
        description=inspect.cleandoc(params.__doc__ or ""),
        **_framed_route(params),
    )
    return cast(APIRoute, router.routes[-1])


# Each row's one route, as the loop below made it: the surface refuses any other route a read
# names (`main.py::_off_catalogue`).
READ_ROUTES: dict[ReadKind, APIRoute] = {
    # In row order, which is route precedence: `/hierarchy/{address:path}/@` before its subtree.
    read: mount_read(reads_router, PARAMS_FOR_READ[read])
    for read in ReadKind
}
