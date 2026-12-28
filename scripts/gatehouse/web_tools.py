"""The webapp tools' checks: eslint, tsc, vitest, vite's build."""

import contextlib
import os
import shutil
from collections.abc import Sequence
from pathlib import Path

from processes import REPO, Outcome, run

from gatehouse.import_closure import code
from gatehouse.kit import WEBAPP, node, own_files
from gatehouse.selection import Selection

# This module and what it imports: what each check here runs.
CODE = code("scripts/gatehouse/web_tools.py")
_ESLINT_CONFIG = tuple(
    f"webapp/{name}" for name in ("eslint.config.mjs", "package.json", "package-lock.json", "tsconfig.json")
)
# What each file's lint reads beside the file: moved, the whole tree is linted again.
LINTED_FILES = own_files("webapp/", (".ts", ".tsx", ".js", ".jsx", ".mjs"), (*_ESLINT_CONFIG, *CODE))
# Anything else under `webapp/` is in no module graph, so it narrows nothing.
_WEB_MODULES = ("webapp/app/", "webapp/components/", "webapp/lib/")


def _npm(script: str, *args: str) -> Outcome:
    # Without its `pre` script: `ts-types` wrote the served types once for every check here.
    return run(node("npm", "run", "--ignore-scripts", script, "--", *args), WEBAPP)


def tsc(_sel: Selection) -> Outcome:
    # `vite build` strips types and checks none, so this is the one type check.
    return _npm("typecheck")


def vite_build(_sel: Selection) -> Outcome:
    return _npm("build")


def eslint(sel: Selection) -> Outcome:
    if sel.narrowed == ():
        return 0, ""
    # Bare `eslint`, unnarrowed, means the whole tree.
    own: tuple[str, ...] = ()
    if sel.unqueued:
        # Beside a sibling, it lints on a copy of the tree's cache: eslint rewrites it every run.
        copy = Path(os.environ["PROMPTPOTTER_HOME"]) / ".eslintcache"
        with contextlib.suppress(FileNotFoundError):
            shutil.copyfile(WEBAPP / ".eslintcache", copy)
        own = (f"--cache-location={copy}",)
    return _npm("lint", *own, *(sel.narrowed or ()))


def web_modules(changed: Sequence[str]) -> tuple[str, ...] | None:
    if not all(path.startswith(_WEB_MODULES) and path.endswith((".ts", ".tsx")) for path in changed):
        return None
    # None of its own, where the served types alone moved, is every module.
    return tuple(path[len("webapp/") :] for path in changed if (REPO / path).is_file()) or None


def vitest(sel: Selection) -> Outcome:
    if sel.narrowed:
        related = ("vitest", "related", "--run", "--passWithNoTests", *sel.narrowed)
        return run(node("npx", *related), WEBAPP)
    # Not `npm test`, which queues on the lock this gate already holds.
    return run(node("npx", "vitest", "run"), WEBAPP)
