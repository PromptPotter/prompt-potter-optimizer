"""The built-in optimizers' loader: each package's `members.MEMBERS`, registered from above into
`optimizer_contract.py::NODE_MEMBERS` where every registry completes."""

from __future__ import annotations

import importlib
import pkgutil
import sys
from collections.abc import Iterator
from pathlib import Path

from promptpotter.application.optimizer_contract import NodeMember

BUILTIN_PACKAGES = frozenset(pkg.name for pkg in pkgutil.iter_modules(__path__) if pkg.ispkg)


def builtin_members() -> Iterator[tuple[str, object]]:
    for package in sorted(BUILTIN_PACKAGES):
        module = importlib.import_module(f"{__name__}.{package}.members")
        for obj in module.MEMBERS:
            yield module.__name__, obj


def member_files(member: NodeMember) -> list[Path]:
    """The code declaring *member*: a built-in's package, a toolkit kind's own module, or the top
    package of a plugin's."""
    module = type(member).__module__
    package = module.removeprefix(f"{__name__}.").split(".")[0]
    if package not in BUILTIN_PACKAGES and module.startswith(f"{__name__}."):
        return [Path(str(sys.modules[module].__file__))]
    top = f"{__name__}.{package}" if package in BUILTIN_PACKAGES else module.split(".")[0]
    return sorted(Path(str(sys.modules[top].__file__)).parent.rglob("*.py"))
