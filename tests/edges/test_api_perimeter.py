"""A stranger reaches only the routes mounted public, a body past the largest is refused before any
gate spools it, and the data root reaches no other user (`promptpotter/main.py`)."""

import asyncio
import json
import os
import re
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.types import Message

from promptpotter.application.maintenance.landing import land_at_entry
from promptpotter.config import settings as settings_mod
from promptpotter.infrastructure.store.private_root import DataRootExposedError, hold_private
from promptpotter.main import API_ROUTERS, MAX_REQUEST_BYTES, app

pytestmark = pytest.mark.usefixtures("served_home")


def test_a_stranger_reaches_only_the_routes_mounted_public_by_method(monkeypatch: pytest.MonkeyPatch) -> None:
    # A gated method beside a public one on one path is still gated; a route added under a gated
    # router inherits its gate.
    monkeypatch.setattr(settings_mod.settings, "PROMPTPOTTER_AUTH", "on")
    public = {
        (method.lower(), f"{mount.prefix}{route.path}")
        for mount in API_ROUTERS
        if mount.gate is None
        for route in mount.routes
        for method in route.methods or ()
    }
    anonymous = TestClient(app)
    assert anonymous.get("/api/v1/health").status_code == 200, "the health probe asked for a session"
    # The route table, never `app.openapi()`: that builds every schema just to list the paths. Each
    # included router lists its routes at their served paths, a route out of the schema too.
    served = [
        (method, route.path)
        for included in app.routes
        if hasattr(included, "effective_route_contexts")
        for route in included.effective_route_contexts()
        for method in sorted(route.methods or ())
    ]
    assert len(served) >= len(public), "guard: the route table listed fewer routes than are public"
    for method, path in served:
        if (method.lower(), path) in public:
            continue
        answer = anonymous.request(method, re.sub(r"\{[^}]+\}", "x", path))
        assert answer.status_code == 401, f"{method} {path} answered a stranger"


def test_a_body_past_the_largest_any_route_takes_is_refused_before_any_gate_spools_it() -> None:
    # By its declared length, and by its bytes where it declares none.
    for declared in (True, False):
        status, error, read = asyncio.run(_oversized_upload(declared))
        assert (status, error) == (413, "too_large"), "an oversized body reached a route's parse"
        assert read == (0 if declared else MAX_REQUEST_BYTES // _CHUNK + 1), (
            "an oversized body was read past the first chunk that overran the bound"
        )


def test_the_data_root_reaches_no_other_user_whoever_launches_under_whatever_umask(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The entry's landing makes a fresh root 0700 and tightens a wider one; one this process cannot
    # tighten is refused by name.
    if sys.platform != "win32":
        opened = tmp_path / "opened-root"
        opened.mkdir(mode=0o755)
        opened.chmod(0o755)
        roots = (tmp_path / "fresh-root" / "home", opened)
        # In this process, under a umask of 0o022 put back after: no child re-imports the landing.
        umask = os.umask(0o022)
        try:
            for root in roots:
                monkeypatch.setenv("PROMPTPOTTER_HOME", str(root))
                land_at_entry(every_treatment=False)
        finally:
            os.umask(umask)
        for root in roots:
            assert root.stat().st_mode & 0o777 == 0o700, f"{root.name} reached other users"
        narrowed = tmp_path / "narrowed-root"
        narrowed.mkdir(mode=0o500)
        hold_private(narrowed)
        assert narrowed.stat().st_mode & 0o777 == 0o500, "a root its owner narrowed was widened"
        narrowed.chmod(0o700)
        opened.chmod(0o755)

        def not_owner(*_: object, **__: object) -> None:
            raise PermissionError

        with monkeypatch.context() as denied, pytest.raises(DataRootExposedError) as refused:
            denied.setattr(os, "chmod", not_owner)
            hold_private(opened)
        assert refused.value.details == {"path": str(opened)}


_CHUNK = 1024 * 1024


async def _oversized_upload(declared: bool) -> tuple[int, str, int]:
    """An upload past `MAX_REQUEST_BYTES` through the app's raw ASGI door: a file part whose bytes
    are one shared buffer sent over and over, so nothing body-sized is ever held."""
    chunk = b"x" * _CHUNK
    head = b'--b\r\nContent-Disposition: form-data; name="file"; filename="f"\r\n\r\n'
    read = 0

    async def receive() -> Message:
        nonlocal read
        read += 1
        return {"type": "http.request", "body": head if read == 1 else chunk, "more_body": True}

    sent: list[Message] = []

    async def send(message: Message) -> None:
        sent.append(message)

    headers = [(b"content-type", b"multipart/form-data; boundary=b")]
    if declared:
        headers.append((b"content-length", str(MAX_REQUEST_BYTES + 1).encode()))
    path = "/api/v1/commands/ingest-upload"
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "root_path": "",
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": ("testserver", 80),
    }
    await app(scope, receive, send)
    start, body = sent[0], b"".join(m.get("body", b"") for m in sent[1:])
    return start["status"], json.loads(body)["code"], read
