"""`smoke_wheel.py <wheel>` installs the wheel (`[api]`: the smoke mounts the app, and an extra is
what a consumer asks for) into a venv of its own, then reruns itself there, CWD and
`PROMPTPOTTER_HOME` outside any checkout, so `source_checkout_root()` answers no and no assertion
is vacuous. No test framework."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import venv
from pathlib import Path


def _elsewhere(wheel: Path) -> int:
    with tempfile.TemporaryDirectory(prefix="pp-smoke-") as scratch:
        root = Path(scratch)
        venv.create(root / "venv", with_pip=True)
        bindir = root / "venv" / ("Scripts" if sys.platform == "win32" else "bin")
        python = bindir / ("python.exe" if sys.platform == "win32" else "python")
        install = [str(python), "-m", "pip", "install", "--quiet", f"{wheel.resolve()}[api]"]
        if rc := subprocess.run(install).returncode:
            return rc
        elsewhere = root / "elsewhere"
        elsewhere.mkdir()
        env = {**os.environ, "PROMPTPOTTER_HOME": str(root / "home")}
        cli = [str(bindir / "promptpotter"), "--help"]
        if rc := subprocess.run(cli, cwd=elsewhere, env=env, stdout=subprocess.DEVNULL).returncode:
            return rc
        return subprocess.run([str(python), __file__], cwd=elsewhere, env=env).returncode


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def _get(url: str) -> tuple[int, bytes, str]:
    """An ``HTTPError`` is an ANSWER here: urllib raises on the 404 and the 500 this asks about."""
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            return resp.status, resp.read(), resp.headers.get("content-type", "")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), exc.headers.get("content-type", "")


def main() -> int:
    home = os.environ.get("PROMPTPOTTER_HOME")
    assert home, "set PROMPTPOTTER_HOME to a scratch dir before running this"
    home_path = Path(home).expanduser().resolve()

    from promptpotter.config import paths
    from promptpotter.config.settings import ENV_FILE
    from promptpotter.infrastructure.store.root import Root

    root = Root.from_env()
    assert paths.source_checkout_root() is None, (
        f"running from a checkout at {paths.source_checkout_root()} — "
        "install the wheel into a clean venv and run from outside the repo"
    )

    # `pyproject.toml::package-data` decides this, and a typo there drops a whole tree silently.
    bench = paths.install_datasets_root()
    assert bench.is_dir(), f"benchmark definitions absent from the wheel: {bench}"
    assert (bench / "justlogic" / "d234" / "dataset.yaml").is_file(), (
        f"{bench} exists but carries no dataset definitions"
    )
    # The wheel ships only what a user may start: L4's panel is a checkout's research tier.
    assert not (bench / "promptpotter-self").exists(), f"{bench} ships the research tier"
    assert paths.PACKAGE_ROOT in bench.parents or bench.is_relative_to(paths.PACKAGE_ROOT), (
        f"benchmarks resolved outside the installed package: {bench}"
    )

    manifest_path = paths.optimizers_root() / "potter" / "pipeline.yaml"
    assert manifest_path.is_file(), f"optimizer manifest absent from the wheel: {manifest_path}"
    checkin_path = paths.checkin_assets_root() / "pipeline.yaml"
    assert checkin_path.is_file(), "check-in manifest absent from the wheel"
    assert root.projects_root.is_relative_to(home_path), (
        f"Root.projects_root = {root.projects_root}, expected under {home_path}"
    )
    assert ENV_FILE.is_relative_to(home_path), f"ENV_FILE = {ENV_FILE}, expected under {home_path}"

    from promptpotter.infrastructure.llm.pricing import cache_path

    assert cache_path().is_relative_to(home_path), (
        f"rates cache = {cache_path()}, expected under {home_path}"
    )

    from promptpotter.application.maintenance.landing import complete_registries
    from promptpotter.application.optimizer_manifest import (
        bench_choice,
        checkin_manifest,
        select_optimizer,
    )

    complete_registries()
    from promptpotter.application.maintenance.landing_key import landing_key

    assert landing_key(), "the wheel ships no landing key"  # absent, it raises
    potter = select_optimizer(bench_choice("potter"), root)
    assert potter.llm_nodes, "the potter manifest declares no llm node"
    assert potter.resolved_schemas, "the potter schema registry is empty"
    assert checkin_manifest(root).schema.get_node("checkin"), "the check-in manifest has no checkin"

    from promptpotter.infrastructure.store.stores import build_stores
    from promptpotter.shared.identity import default_identity

    store = build_stores(default_identity(), root=root)
    assert store.base_dir.is_relative_to(home_path), f"store rooted at {store.base_dir}"
    assert store.install_datasets_root == bench
    assert store.research_datasets_root is None, (
        f"an install resolves a research tier at {store.research_datasets_root}"
    )
    from promptpotter.infrastructure.store.dataset_access import resolve_dataset
    from promptpotter.shared.errors import DatasetAccessError

    try:
        resolve_dataset(store, "promptpotter-self/run")
    except DatasetAccessError as refused:
        assert "no research tier" in str(refused), f"the L4 panel refused unexplained: {refused}"
    else:
        raise AssertionError("an install resolved the L4 panel")

    from promptpotter.main import app

    # `openapi()`, not `app.routes`: FastAPI versions disagree on whether an included router flattens.
    served = app.openapi().get("paths") or {}
    assert "/api/v1/hierarchy" in served, f"API did not mount its routes: {sorted(served)[:8]}"

    # `main.py` mounts behind a bare `.exists()`: a wheel serving a naked API reads as `--no-webapp`.
    if os.environ.get("PROMPTPOTTER_SMOKE_EXPECT_WEBAPP") == "1":
        from promptpotter.main import WEBAPP_DIR

        assert WEBAPP_DIR.is_relative_to(paths.PACKAGE_ROOT), (
            f"dashboard resolved outside the installed package: {WEBAPP_DIR}"
        )
        assert (WEBAPP_DIR / "index.html").is_file(), (
            f"no index.html under {WEBAPP_DIR} — the API mounts, the dashboard 404s"
        )
        from fastapi.staticfiles import StaticFiles
        from starlette.routing import Mount

        # The mount itself, never a name: `main.py`'s mounts carry none.
        assert any(
            isinstance(r, Mount) and r.path == "" and isinstance(r.app, StaticFiles)
            for r in app.routes
        ), "index.html is present but nothing mounted it at /"

    # The uvicorn a deploy runs, never an in-process ASGI client: the lifespan runs too.
    port = _free_port()
    base = f"http://127.0.0.1:{port}"
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "promptpotter.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
            "--log-level",
            "warning",
        ],
        # A local harness: a closed box answers this read 401 by design.
        env={**os.environ, "PROMPTPOTTER_AUTH": "off"},
    )
    try:
        # Poll the exit code beside the socket: a crash during startup is a process that is gone.
        status, body = 0, b""
        deadline = time.monotonic() + 90.0
        while time.monotonic() < deadline:
            assert server.poll() is None, f"server exited during startup, rc={server.returncode}"
            try:
                status, body, _ = _get(f"{base}/api/v1/health")
                break
            except OSError:
                time.sleep(0.25)
        else:
            raise AssertionError(f"nothing answered at {base}/api/v1/health within 90s")
        assert status == 200, f"health answered {status}: {body[:300]!r}"
        assert json.loads(body).get("status") == "healthy", f"health body: {body[:300]!r}"

        status, body, _ = _get(f"{base}/api/v1/hierarchy")
        assert status == 200, f"GET /api/v1/hierarchy answered {status}: {body[:300]!r}"
        listing = json.loads(body)
        assert "entries" in listing, f"hierarchy listing off-contract: {body[:300]!r}"

        if os.environ.get("PROMPTPOTTER_SMOKE_EXPECT_WEBAPP") == "1":
            status, body, content_type = _get(f"{base}/")
            assert status == 200, f"dashboard root answered {status}: {body[:300]!r}"
            assert "text/html" in content_type, f"dashboard root served {content_type!r}"
            assert b"<html" in body.lower(), f"dashboard root body: {body[:300]!r}"
    finally:
        server.terminate()
        try:
            server.wait(timeout=20)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=10)

    print(f"wheel smoke OK — package {paths.PACKAGE_ROOT}, user data {home_path}")
    return 0


if __name__ == "__main__":
    sys.exit(_elsewhere(Path(sys.argv[1])) if sys.argv[1:] else main())
