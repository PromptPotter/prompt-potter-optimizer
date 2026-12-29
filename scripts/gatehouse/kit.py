"""What more than one check calls: a tool's argv, the tree walk, a regenerator's verdict, a probe."""

import shutil
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from processes import REPO, Outcome, run

from gatehouse.selection import Selection

WEBAPP = REPO / "webapp"
# The plug point's one out-of-package optimizer.
EXAMPLE_PLUGIN_DIR = "examples/optimizer-plugin"
# Where the hand-written code stands (`complexity_ledger.py`).
COUNTED_ROOTS = (
    *("promptpotter", "scripts", "tests", EXAMPLE_PLUGIN_DIR),
    *(f"webapp/{root}" for root in ("app", "components", "lib")),
)
COUNTED_SUFFIXES = (".py", ".ts", ".tsx", ".css")


def own_files(
    root: str, suffixes: tuple[str, ...], config: tuple[str, ...]
) -> Callable[[Sequence[str]], tuple[str, ...] | None]:
    """A per-file linter's narrowing: the changed files it lints that stand on disk, relative to
    *root*, where it runs; only its config or its own code moving is the whole tree."""

    def narrow(changed: Sequence[str]) -> tuple[str, ...] | None:
        if any(path in config for path in changed):
            return None
        mine = (p for p in changed if p.startswith(root) and p.endswith(suffixes))
        return tuple(p[len(root) :] for p in mine if (REPO / p).is_file())

    return narrow


def py(*args: str) -> list[str]:
    return [sys.executable, "-m", *args]


def node(exe: str, *args: str) -> list[str]:
    # Windows ships npm/npx as .cmd shims, which subprocess will not find bare.
    return [shutil.which(exe) or exe, *args]


def rewrote(out: str) -> Outcome:
    # Every regenerator writes through `processes.py::replace_changed` and names each output on a
    # line, `wrote` where it moved and `unchanged` where it did not: a run naming none is unjudged.
    lines = out.splitlines()
    if not any(line.startswith(("wrote ", "unchanged ")) for line in lines):
        return 1, "named no output on a `wrote|unchanged` line, so nothing judged what it wrote."
    stale = [line[len("wrote ") :] for line in lines if line.startswith("wrote ")]
    return (1, f"{', '.join(stale)} stale — regenerated in {REPO}; re-run to confirm.") if stale else (0, "")


def sources(root: Path, *patterns: str) -> list[Path]:
    return sorted(p for pattern in patterns for p in root.rglob(pattern))


def tree_files() -> dict[str, str]:
    """This tree's files the size check counts, each one's text by its name from the repo."""
    paths = (p for root in COUNTED_ROOTS for p in sources(REPO / root, *(f"*{s}" for s in COUNTED_SUFFIXES)))
    return {p.relative_to(REPO).as_posix(): p.read_text(encoding="utf-8") for p in paths}


def probe(source: str, judge: Callable[[str], Outcome]) -> Callable[[Selection], Outcome]:
    argv = [source] if source.endswith(".py") else ["-c", source]

    def check(_: Selection) -> Outcome:
        rc, out = run([sys.executable, "-X", "utf8", *argv], REPO)
        return (rc, out) if rc else judge(out)

    return check
