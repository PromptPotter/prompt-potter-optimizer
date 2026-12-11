"""The checks that ask the clone's leg store for legs: the offline run, the one builder
(`scripts/offline_run.py`: every optimizer's full entry, the controlled ones and the walk entry), the
served values, and `equals-main`, which reads a base revision's entries out of the same store. The
store builds a leg once, by the content it reaches; each other check reads what `offline-run` filed
before it, in process (`leg_store.py::where`), and `tests/journeys/` judges it (the `journeys` check)."""

import json
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from last_green import CONTROLLED_KIND, DERIVED, FULL, TRACE, WALK
from leg_store import WALK_ASKED, EntriesAsked, stands, where, workspace_of
from processes import LEG_STORE, REPO, Outcome, clone_cache, git, long_path, run

from gatehouse.kit import rewrote
from gatehouse.selection import Selection

LEGS = Path(long_path(clone_cache() / LEG_STORE))
# The entries `offline-run` builds, each kind its own directory, so a reader names the product it
# reads: the default entries, and the walk entry. The walk tier serves a copy of a walk entry's data
# root (`webapp/e2e/walk_world.py`): potter's straight run with an L4 campaign over inner runs nested
# in it, its straight run copied from potter's straight entry.
DEFAULT_ENTRIES = tuple(LEGS / kind for kind in (FULL, CONTROLLED_KIND))
WALK_WORLDS = LEGS / WALK


def _door(*flags: str, tree: Path = REPO) -> Outcome:
    return run([sys.executable, "scripts/offline_run.py", *flags], tree)


def stored(out: str) -> dict[str, Path]:
    """Each workspace's entry, off the `leg <workspace> <home>` lines `offline_run.py` prints."""
    return {
        name: Path(home)
        for name, _, home in (line[4:].partition(" ") for line in out.splitlines() if line.startswith("leg "))
    }


def walk_world_of() -> Path:
    """The walk world this tree's leg store holds, keyed as the tree reads when asked, never a
    build: `playwright` asks after `offline-run` built it, so an edit between them leaves it nothing
    to walk, as every check's key is its tree at its own start."""
    return workspace_of(WALK, where(WALK_ASKED)[WALK]) / "data"


def offline_run(sel: Selection) -> Outcome:
    """Every entry the gate's checks read, in one pool: the walk entry alone where they read only it
    (`Selection.products`), so an engine edit under `--changed` builds no default leg and writes no
    key. What that leaves unbuilt, the gate's end names (`leg_store.py::unvouched`)."""
    asked = entries_asked(sel)
    if stands(asked):
        return 0, "offline-run: every entry and key this tree asks stands in the store"
    return _door(*asked.flags())


def entries_asked(sel: Selection) -> EntriesAsked:
    """What `offline-run` asks the store for under *sel*: the walk alone where only its readers run."""
    walk_alone = sel.products is not None and {Path(p) for p in sel.products} == {WALK_WORLDS}
    return WALK_ASKED if walk_alone else EntriesAsked()


def served_values(_: Selection) -> Outcome:
    """The served values potter's straight run and its L4 campaign answer, red where they moved
    (`build_ts_types.py --served`): a served field or a prompt moved without regenerating them fails
    here, under `--changed` as in the full gate. The straight entry's root is read first, so each
    value a straight run serves is its; then the walk's, whose L4 campaign alone serves an inner
    run's outline. Both as `offline-run` filed them."""
    try:
        roots = [long_path(workspace_of(name, entry) / "data") for name, entry in where(WALK_ASKED).items()]
    except LookupError as unread:
        return 1, f"served-values: {unread}"
    served = [sys.executable, "-X", "utf8", "scripts/build_ts_types.py", "--served", *roots]
    rc, said = run(served, REPO)
    return (rc, said) if rc else rewrote(said)


def equals_main(sel: Selection) -> Outcome:
    """Every default entry this tree's store holds, against a base revision's (`sel.against`), a line
    per leg, which the gate prints green or red: red unless each leg's decisions and requests, and
    under `--derived` its derived files, read `UNMOVED`, and where an entry holds no trace to compare."""
    if sel.against is None:
        return 1, "equals-main reads a base revision: pass --against"
    try:
        legs = {name: workspace_of(name, entry) for name, entry in where(EntriesAsked()).items()}
    except LookupError as unread:
        return 1, f"equals-main: {unread}"
    if untraced := [name for name, at in legs.items() if not _traces(at)]:
        return 1, f"equals-main: {', '.join(untraced)}: the entry holds no trace, so nothing vouches for it"
    code, why, bases = base_entries(sel.against)
    if code:
        return code, why
    compared = moved_against(legs, bases)
    said = [
        f"{leg}: against {sel.against}: {_verdict(moved)}; derived {_verdict(files)}" for leg, moved, files in compared
    ]
    judged = [verdicts[: 1 + sel.derived] for _, *verdicts in compared]
    return int(any(moved != [] for verdicts in judged for moved in verdicts)), "\n".join(said)


def _verdict(moved: list[str] | None) -> str:
    return "no base" if moved is None else "MOVED " + ", ".join(moved) if moved else "UNMOVED"


def base_entries(rev: str) -> tuple[int, str, dict[str, Path]]:
    """*rev*'s default entries out of the clone's leg store, each workspace's home: its own
    `offline_run.py` run in a scratch worktree of it, which finds them filed under its tree's keys or
    builds them, so a base is what the store holds for that tree, never a home a run left behind."""
    code, sha = git("rev-parse", "--verify", f"{rev}^{{commit}}")
    if code:
        return code, f"equals-main: {rev} names no commit:\n{sha}", {}
    with tempfile.TemporaryDirectory(prefix="pp-against-", ignore_cleanup_errors=True) as scratch:
        tree = Path(scratch) / "tree"
        code, said = git("worktree", "add", "--detach", str(tree), sha)
        if code:
            return code, said, {}
        try:
            # Its key files are its own tree's to rewrite, so only a leg that failed fails the base.
            _, out = _door(tree=tree)
        finally:
            git("worktree", "remove", "--force", str(tree))
    bases = stored(out)
    if not bases or "FAILED (exit" in out:
        return 1, f"equals-main: {rev}'s offline run filed no base:\n{out}", {}
    return 0, out, bases


def _traces(workspace: Path) -> list[Path]:
    """Every trace a workspace holds: its straight run's, and each leg's beside or nested in it."""
    return sorted(t for pattern in (TRACE, f"*/{TRACE}") for t in workspace.glob(pattern) if t.is_file())


def moved_against(
    workspaces: Mapping[str, Path], bases: Mapping[str, Path]
) -> list[tuple[str, list[str] | None, list[str] | None]]:
    """Per trace each entry's workspace holds (*workspaces*, by the entry's name), the fields of it
    that moved against the same leg of that entry's base home (*bases*), then the derived files that
    did, each side as its run filed them; `None` where no base holds it. The walk entry's are its
    owner's copied straight run and the L4 leg nested in it, which no other entry runs."""
    compared: list[tuple[str, list[str] | None, list[str] | None]] = []
    for name, workspace in workspaces.items():
        for trace in _traces(workspace):
            at = trace.parent.relative_to(workspace.parent).as_posix()
            leg = at if workspace.name == name else f"{name}/{at}"
            if name not in bases or not (then := bases[name] / at / TRACE).is_file():
                compared.append((leg, None, None))
                continue
            moved = trace_moved(*(json.loads(p.read_text(encoding="utf-8")) for p in (trace, then)))
            files = None
            if (filed := then.parent / DERIVED).is_file():
                files = derived_moved(
                    *(json.loads(p.read_text(encoding="utf-8")) for p in (trace.parent / DERIVED, filed))
                )
            compared.append((leg, moved, files))
    return compared


def trace_moved(now: dict[str, Any], then: dict[str, Any]) -> list[str]:
    """Where two of a leg's traces (`offline_run.py::BehaviourTrace`) differ: its world, its
    decisions two levels deep, and how many of its requests and its inner runs' requests."""

    def sent(name: str) -> list[str]:
        mine, theirs = now.get(name, {}), then.get(name, {})
        moved = [n for n in mine.keys() | theirs.keys() if mine.get(n) != theirs.get(n)]
        return [f"{name} ({len(moved)} of {len(mine)})"] if moved else []

    world = ["world"] * (now["world"] != then["world"])
    return [
        *world,
        *moved_paths(now["decisions"], then["decisions"], "decisions", 2),
        *sent("requests"),
        *sent("inner_requests"),
    ]


def moved_paths(now: Any, then: Any, path: str, depth: int) -> list[str]:
    """The paths, *depth* levels deep, where two traces' parts differ; a part one side lacks moved."""
    if now == then:
        return []
    if depth and isinstance(now, dict) and isinstance(then, dict):
        return [
            moved
            for key in sorted(now.keys() | then.keys())
            for moved in moved_paths(now.get(key), then.get(key), f"{path}.{key}", depth - 1)
        ]
    if depth and isinstance(now, list) and isinstance(then, list) and len(now) == len(then):
        return [
            moved
            for i, (a, b) in enumerate(zip(now, then, strict=True))
            for moved in moved_paths(a, b, f"{path}[{i}]", depth - 1)
        ]
    return [path]


def derived_moved(now: dict[str, dict[str, str]], then: dict[str, dict[str, str]]) -> list[str]:
    """The derived files whose digest moved, by name; a cycle one side lacks, by its label."""
    return sorted(
        {
            name if label in now and label in then else label
            for label in now.keys() | then.keys()
            for name in now.get(label, {}).keys() | then.get(label, {}).keys()
            if now.get(label, {}).get(name) != then.get(label, {}).get(name)
        }
    )
