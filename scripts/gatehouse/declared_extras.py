"""The `extras` check: every extra a workflow or a script asks for is one `pyproject.toml` declares."""

import ast
import re
import tomllib

from processes import REPO, Outcome

from gatehouse.environment import PINNED_EXTRAS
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
    return (1, "\n".join(["not an extra in pyproject.toml:", *gone])) if gone else (0, "")
