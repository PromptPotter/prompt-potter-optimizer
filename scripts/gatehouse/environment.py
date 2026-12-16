"""The pinned venv every verdict is taken in: synced, its surplus refused, the gate re-exec'd into it."""

import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
from importlib import metadata
from pathlib import Path
from urllib.request import url2pathname

from last_green import digest
from processes import REPO, clone_root

# The clone's one venv: a worktree or an index's checkout reads it in place, so it builds none.
_PINNED = clone_root() / ".venv"
_REEXEC = "PROMPTPOTTER_GATE_REEXEC"


# The one list of the env every verdict is taken in; CI's and a release's gate build it too.
# `api`, `mcp`: mypy resolves fastapi and the MCP SDK. `harbor`, `dspy`, `mcp`: a test skipped
# for a missing extra never ran. `benchmarks`: the hub datasets the box offers start here too.
PINNED_EXTRAS = ("dev", "api", "harbor", "dspy", "excel", "mcp", "benchmarks")
_LOCK_STAMP = _PINNED / "gate-lock.sha256"


def _install_digest(uv: str, extras: list[str]) -> str:
    """The resolved pinned set, never the lock's bytes: a lock edit outside the pinned extras, or
    the project's own version (a release bumps it and installs nothing else), moves nothing."""
    export = subprocess.run(
        [uv, "export", "--frozen", "--quiet", "--no-header", "--no-annotate", *extras],
        cwd=REPO,
        capture_output=True,
        encoding="utf-8",
    )
    if export.returncode:
        raise SystemExit(f"gate: `uv export --frozen` failed:\n{export.stderr}")
    return digest(export.stdout.encode()).hex()


def _editable_target() -> Path | None:
    # The tree `_PINNED`'s editable `promptpotter` imports from, read off its install record.
    sites = (*_PINNED.glob("Lib/site-packages"), *_PINNED.glob("lib/python*/site-packages"))
    dist = next(iter(metadata.distributions(name="promptpotter", path=[str(p) for p in sites])), None)
    record = dist.read_text("direct_url.json") if dist else None
    if not record:
        return None
    # Not `Path.from_uri` (3.13+): this runs before the re-exec, on whatever `python3` the hook names.
    return Path(url2pathname(urllib.parse.urlparse(json.loads(record)["url"]).path)).resolve()


def _surplus(uv: str, owner: Path, extras: list[str]) -> list[str]:
    """What the venv holds that an exact sync to the pinned extras would uninstall."""
    dry = subprocess.run(
        [uv, "sync", "--frozen", "--dry-run", *extras],
        cwd=owner,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    if dry.returncode:
        raise SystemExit(f"gate: `uv sync --dry-run` failed:\n{dry.stdout}{dry.stderr}")
    said = (dry.stdout + dry.stderr).splitlines()

    def named(sign: str) -> set[str]:
        return {re.split(r"[=@ ]", ln[3:], maxsplit=1)[0] for ln in said if ln.startswith(sign)}

    # An editable install is reinstalled on every sync: out and in again is no surplus.
    return sorted(named(" - ") - named(" + "))


def reexec_pinned() -> None:
    # From another interpreter, `mypy` resolves different stubs than `uv.lock` pins.
    if os.environ.get(_REEXEC):
        return
    # A sync from another tree would re-point the owner's editable install.
    owner = _PINNED.resolve().parent
    extras = [arg for extra in PINNED_EXTRAS for arg in ("--extra", extra)]
    exact = f"uv sync --frozen {' '.join(extras)}"
    uv = shutil.which("uv")
    if not uv:
        raise SystemExit(f"gate: `uv` is not on PATH, so the locked env is unreachable.\nRun: {exact}")
    locked = _install_digest(uv, extras)
    bindir = _PINNED / ("Scripts" if sys.platform == "win32" else "bin")
    python = bindir / ("python.exe" if sys.platform == "win32" else "python")
    stamped = _LOCK_STAMP.exists() and _LOCK_STAMP.read_text() == locked
    target = _editable_target()
    fresh = python.exists() and stamped and target == owner
    if not fresh:
        if owner != REPO:
            remedy = (
                f"Run the gate in {owner}: it syncs the clone's venv."
                if stamped
                else f"Run `git -C {owner} switch --detach <sha>`, then the gate in {owner}: only "
                f"that tree syncs the venv, and the switch moves the shared main tree."
            )
            raise SystemExit(
                f"gate: {_PINNED} is {owner}'s venv, and the gate never syncs a venv this tree "
                f"does not own (pins {'match' if stamped else 'differ'}, editable on {target}).\n"
                f"{remedy}"
            )
        if subprocess.run([uv, "sync", "--frozen", "--inexact", *extras], cwd=REPO).returncode:
            raise SystemExit("gate: `uv sync` could not build the locked env.")
        _LOCK_STAMP.write_text(locked)
    # `--inexact` keeps what an exact sync would uninstall, so a surplus is refused, never dropped.
    if surplus := _surplus(uv, owner, extras):
        raise SystemExit(
            f"gate: {_PINNED} holds {', '.join(surplus)} beyond the pinned extras, and an optional "
            f"import loads what the gate would measure. Run in {owner}: {exact}"
        )
    if fresh and Path(sys.prefix) == _PINNED and target == REPO:
        return
    proc = subprocess.run(
        [str(python), str(REPO / "scripts" / "gate.py"), *sys.argv[1:]],
        cwd=REPO,
        env={
            **os.environ,
            _REEXEC: "1",
            "VIRTUAL_ENV": str(_PINNED),
            # A borrowed venv's editable install names its owner; the checks read this tree.
            "PYTHONPATH": os.pathsep.join(filter(None, (str(REPO), os.environ.get("PYTHONPATH")))),
            "PATH": f"{bindir}{os.pathsep}{os.environ.get('PATH', '')}",
        },
    )
    raise SystemExit(proc.returncode)
