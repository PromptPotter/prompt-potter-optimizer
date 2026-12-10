"""The `extras` check: what a workflow or a script asks of the declarations it restates. Every extra
a caller asks for is one `pyproject.toml` declares, and `ci.yml` restates the gate's
`kit.py::PLATFORM_JOBS` as its Windows matrix and the leg store's path as its cache."""

import ast
import re
import tomllib
from typing import Any

import yaml
from last_green import LEG_STORE
from processes import GATE_CACHE, REPO, Outcome

from gatehouse.environment import PINNED_EXTRAS
from gatehouse.kit import PLATFORM_JOBS
from gatehouse.selection import Selection

_EXTRA_ARG = re.compile(r"--extra[ =]([\w-]+)")
# The extras code asks for by name (`require_extra`): each must be one pyproject.toml declares.
_EXTRA_ENUM = REPO / "promptpotter" / "shared" / "extras.py"


def extras(_: Selection) -> Outcome:
    declared = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    known = set(declared["project"]["optional-dependencies"])
    callers = [*(REPO / ".github" / "workflows").glob("*.yml"), *(REPO / "deploy-linux").glob("*.sh")]
    asked = {(path.name, name) for path in callers for name in _EXTRA_ARG.findall(path.read_text(encoding="utf-8"))}
    asked |= {("environment.py::PINNED_EXTRAS", name) for name in PINNED_EXTRAS}
    asked |= {
        ("extras.py::Extra", member.value.value)
        for cls in ast.parse(_EXTRA_ENUM.read_text(encoding="utf-8")).body
        if isinstance(cls, ast.ClassDef) and cls.name == "Extra"
        for member in cls.body
        if isinstance(member, ast.Assign) and isinstance(member.value, ast.Constant)
    }
    gone = sorted(f"  {caller}: {name}" for caller, name in asked if name not in known)
    said = ["not an extra in pyproject.toml:", *gone] if gone else []
    said += ci_restated(yaml.safe_load((REPO / _CI).read_text(encoding="utf-8")))
    return (1, "\n".join(said)) if said else (0, "")


_CI = ".github/workflows/ci.yml"


def ci_restated(ci: dict[str, Any]) -> list[str]:
    """Where *ci* (`ci.yml`, parsed) differs from what it restates: its `windows` matrix from
    `PLATFORM_JOBS`, and each job's cache of the gate's clone cache from the leg store's path. The
    path is spelled, never asked of git: a check at 0 MB spawns no process."""
    store = f"{GATE_CACHE}/{LEG_STORE}"
    said = []
    if (matrix := ci["jobs"]["windows"]["strategy"]["matrix"]["job"]) != list(PLATFORM_JOBS):
        said.append(f"{_CI}: the windows matrix {matrix} is not kit.py::PLATFORM_JOBS {list(PLATFORM_JOBS)}")
    for name, job in ci["jobs"].items():
        cached = [step.get("with", {}).get("path", "") for step in job["steps"] if "/cache@" in step.get("uses", "")]
        for path in (p for p in cached if p.startswith(GATE_CACHE) and p != store):
            said.append(f"{_CI}: {name} caches {path}, not the leg store {store}")
        if not any(p == store for p in cached):
            said.append(f"{_CI}: {name} restores no leg store ({store})")
    return said
