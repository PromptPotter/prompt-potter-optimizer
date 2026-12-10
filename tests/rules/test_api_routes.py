"""A hand-written route serving a read is refused, and another origin is offered only what is served
(`promptpotter/main.py`)."""

from typing import Any, cast

import pytest
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from promptpotter.domain.command_kinds import ReadKind
from promptpotter.main import _off_catalogue, app
from promptpotter.presentation.api.routers.reads import reads_router


def test_a_hand_written_route_serving_a_read_beside_or_on_its_mount_is_refused() -> None:
    # It would serve the read past its row's params, answer models and framing.
    async def forwarded() -> None: ...

    beside = APIRoute("/hierarchy", forwarded, name=ReadKind.HIERARCHY.value)
    assert _off_catalogue(beside), "a hand-written route serving a read beside its mount passed"
    with pytest.MonkeyPatch.context() as patched:
        patched.setattr(reads_router, "routes", [*reads_router.routes, beside])
        assert _off_catalogue(beside), "a second route serving a read on its mount was admitted"


def test_a_cross_origin_caller_is_offered_only_the_methods_served_and_headers_sent() -> None:
    # Another origin is offered nothing.
    site = "https://site.example"
    served: dict[str, Any] = next(
        {**m.kwargs, "allow_origins": [site]} for m in app.user_middleware if m.cls is cast(Any, CORSMiddleware)
    )
    crossing = TestClient(CORSMiddleware(app, **served))

    def preflight(origin: str, method: str, headers: str = "content-type") -> Any:
        return crossing.options(
            "/api/v1/health",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": method,
                "Access-Control-Request-Headers": headers,
            },
        )

    assert preflight(site, "POST", "content-type, idempotency-key").status_code == 200
    for method, headers, why in (
        ("TRACE", "content-type", "a method no route serves"),
        ("POST", "x-forged", "a header no client sends"),
    ):
        assert preflight(site, method, headers).status_code == 400, f"{why} was offered"
    assert "access-control-allow-origin" not in preflight("https://evil.example", "GET").headers
