"""A stranger reaches only the routes mounted public, a served page runs no injected script or style,
and the data root reaches no other user (`promptpotter/main.py`, `presentation/api/middleware/headers.py`)."""

import os
import re
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from promptpotter.application.maintenance.landing import entry_root, land_at_entry
from promptpotter.config import settings as settings_mod
from promptpotter.infrastructure.identity.private_root import DataRootExposedError, hold_private
from promptpotter.main import API_ROUTERS, app


@pytest.mark.usefixtures("served_home")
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
                land_at_entry(entry_root(), every_treatment=False)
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
