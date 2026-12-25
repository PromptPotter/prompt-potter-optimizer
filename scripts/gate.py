import sys
import tomllib
from pathlib import Path


def _refuse_below_floor() -> None:
    """Below `requires-python`, one line naming the floor and the command that builds the locked env,
    before an import that needs the floor's runtime (3.14's lazy annotations, in `processes.py`)."""
    pyproject = (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    floor = tomllib.loads(pyproject)["project"]["requires-python"].removeprefix(">=")
    if sys.version_info < tuple(int(part) for part in floor.split(".")):
        raise SystemExit(
            f"gate: Python {floor} is the floor, and {sys.executable} is {sys.version.split()[0]}; "
            "run: uv run --frozen --inexact python scripts/gate.py"
        )


_refuse_below_floor()

import argparse
import dataclasses
import os
import tempfile
import time

from gate_upkeep import Walls, prune_caches, queue_behind_siblings
from gatehouse.doors import prove_index, prove_subject, prove_tips, tree_is_index
from gatehouse.environment import reexec_pinned
from gatehouse.kit import PLATFORM_JOBS
from gatehouse.selection import Selection
from last_green import OFFLINE_RUN, WALLS, LastGreen
from leg_store import unvouched
from metering import free_mb, on_battery
from processes import LEG_STORE, branch_base, clone_cache, end_children_with_this_process, git


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run every check CI runs.")
    parser.add_argument("--py", action="store_true", help="only the Python half")
    parser.add_argument("--web", action="store_true", help="only the webapp half")
    parser.add_argument(
        "--release",
        action="store_true",
        help="the pre-release advisory checks (network-bound; never in the default run)",
    )
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--staged", action="store_true", help="the pre-commit fast set, scoped to staged files")
    scope.add_argument(
        "--push",
        action="store_true",
        help="the pre-push hook: CI's word on the tip pushed to main, which runs nothing here",
    )
    scope.add_argument(
        "--changed",
        action="store_true",
        help="while iterating: the checks that read a file the tree changed since the line it left (the "
        "nearest origin/land/*, origin/release/* or origin/main, named on stdout; HEAD where a line holds it), "
        "and inside ruff, eslint and vitest only what owns one",
    )
    scope.add_argument(
        "--platform-bound",
        metavar="JOB",
        help="the checks whose verdict is the platform's, of one of CI's `windows` jobs (`kit.py::PLATFORM_JOBS`)",
    )
    parser.add_argument(
        "--only",
        metavar="NAME",
        action="append",
        default=[],
        help="checks by name, the flag repeated or the names comma-separated",
    )
    parser.add_argument(
        "--against",
        metavar="REV",
        help="adds a landing's parity (`equals-main`) to the checks asked: the offline run's traces against this "
        "revision's, out of the leg store, which builds them where it lacks them (alone: `--only equals-main`)",
    )
    parser.add_argument("--commit-msg", metavar="FILE", help="the commit-msg hook: a subject opening on ASCII")
    return parser


def selected(staged: bool, changed: bool) -> Selection:
    """The paths that moved: the tree's under `--changed`, the index's under `--staged`; none is all."""
    if changed:
        # The tree, its commits past the lines included, against where HEAD left them.
        _, untracked = git("ls-files", "-o", "--exclude-standard")
        ref, base = branch_base()
        moved = [path for row in _name_status(base) for path in row[1:]]
        fresh = [*filter(None, untracked.split("\n"))]
        note = "" if ref == "HEAD" else f"gate --changed: reading the tree against merge-base {base[:9]} with {ref}"
        return Selection((*moved, *fresh), note=note)
    if not staged:
        return Selection()
    return Selection(tuple(path for row in _name_status("--cached") for path in row[1:]))


def _name_status(against: str) -> list[list[str]]:
    """``[status, path]``, or ``[status, old, new]`` for a rename: both sides moved."""
    _, out = git("diff", against, "--name-status", "--diff-filter=ACMRD")
    return [line.split("\t") for line in out.splitlines() if line]


def main() -> int:
    # Tools print ✖ and →, which raise on a cp1252 console while REPORTING the failure.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    end_children_with_this_process()
    parser = _parser()
    args = parser.parse_args()
    if args.commit_msg:
        return prove_subject(Path(args.commit_msg))
    if args.push:
        return prove_tips(sys.stdin.read())
    # Past the hook doors: building the check graph reads every check's code, which no hook pays.
    from gatehouse.graph import (
        CORES,
        NAMED,
        asked_checks,
        asked_kinds,
        file_walls,
        owed_readings,
        query,
        schedule,
        with_builders,
    )

    asked = asked_checks(args)
    if unknown := sorted(asked - NAMED.keys()):
        parser.error(f"no such check: {', '.join(unknown)} (have: {', '.join(NAMED)})")
    if args.against is None and any(NAMED[name].kind == "parity" for name in asked):
        parser.error("equals-main reads the revision `--against` names")
    if args.platform_bound and (asked or asked_kinds(args) != {"py", "web"}):
        parser.error("--platform-bound names its own checks: no --only, --py, --web or --release")
    if args.platform_bound and args.platform_bound not in PLATFORM_JOBS:
        parser.error(f"--platform-bound names one of CI's windows jobs: {', '.join(PLATFORM_JOBS)}")

    sel = selected(args.staged, args.changed)
    queried = query(args, sel)
    checks = queried if args.staged else with_builders(queried)
    # Over the very checks the run executes, builders included: `--web` runs offline-run, an engine run.
    if any(c.pinned for c in checks):
        reexec_pinned()
    if sel.note:
        print(sel.note)
    if sel.changed is not None and not checks:
        label = "staged" if args.staged else f"{'+'.join(sorted(asked_kinds(args)))}/changed"
        print(
            f"gate[{label}]: "
            + (f"no check reads what changed ({len(sel.changed)} paths)" if sel.changed else "nothing changed")
        )
        return 1
    if args.staged and checks and not tree_is_index():
        return prove_index()
    kinds = "+".join(sorted(asked_kinds(args)))
    label = (
        "staged"
        if args.staged
        else f"platform-bound/{args.platform_bound}"
        if args.platform_bound
        else kinds + ("/changed" * args.changed)
    )
    # A CI runner has no sibling to queue behind, so it takes the lock like a desk does.
    unqueued = all(c.tier == "commit" for c in checks)
    if not unqueued:
        queue_behind_siblings(f"gate[{label}]")
        prune_caches()
    free_at_start = free_mb()
    unplugged = on_battery()

    # `--staged` checks less than any key names, so it neither reads nor records a green, and CI
    # keeps none.
    store = None if args.staged else LastGreen.open()
    sel = dataclasses.replace(sel, unqueued=unqueued, against=args.against)
    started = time.monotonic()
    # CI's configuration, never the desk's: no `.env` and no workspace, or a verdict reads either.
    with tempfile.TemporaryDirectory(prefix="pp-gate-", ignore_cleanup_errors=True) as home:
        os.environ["PROMPTPOTTER_HOME"] = home
        os.environ["PROMPTPOTTER_ENV_FILE"] = str(Path(home) / ".env")
        # Off the data root, as the box's credential is (`identity/sealing.py::key_path`).
        os.environ["BOX_KEY_FILE"] = f"{home}.box.key"
        os.environ["RELEASE_CHECK"] = "false"
        walls = Walls.read(clone_cache() / LEG_STORE / WALLS)
        results, hosts = schedule(checks, queried, sel, store, walls)
    Path(f"{home}.box.key").unlink(missing_ok=True)
    total = time.monotonic() - started
    if sel.changed is None:  # under `--changed` or `--staged` a narrowed wall measures no whole check
        file_walls(results, walls)
    if store is not None:
        store.record({r.check.name: None if r.rc else r.key for r in results if not r.kept})
    failed = [r for r in results if r.rc]
    kept = sum(r.kept for r in results)
    unchanged = f", {kept} unchanged since green" if kept else ""

    # A parity's verdict is its lines, one per leg compared: said green as red, so a leg it did not
    # compare is missed on the page and never silently.
    for r in results:
        if r.rc or (r.check.kind == "parity" and r.out):
            print(f"\n--- {r.check.name} ---\n{r.out}")
    for owed in owed_readings([*((r.check, r.peak_mb) for r in results), *hosts]):
        print(f"cap reading owed: {owed}")
    # Said by every gate that keeps a green, one that ran no `offline-run` too: each default entry or
    # key an edit moved is named here, never built to be found out.
    if store is not None and (unbuilt := unvouched(store)) != []:
        named = "reach unknown for this tree" if unbuilt is None else f"moved and unbuilt: {', '.join(unbuilt)}"
        print(f"leg store: {named}: unvouched until `python scripts/gate.py --only {OFFLINE_RUN}`")
    busy = sum(r.secs for r in results)
    # A wall read off the mains is the battery's, at its start or its end: said, or it reads as the tree's.
    powered = ", on battery" * bool(unplugged or on_battery())
    timed = f"{total:.1f}s ({busy:.1f}s of checks, at {free_at_start} MB free on {CORES} cores{powered})"
    if failed:
        print(
            "\nChange the failing fact where it is DECIDED, not where it shows. Green on rerun, or"
            "\nred only on this machine, is a defect in the gate or the desk, never a pass."
        )
        print(f"\ngate[{label}]: {len(results)} checks, {len(failed)} failed{unchanged}, {timed}")
        return 1
    part = sum(bool(r.left) for r in results)
    in_part = f", {part} in part" if part else ""
    print(f"gate[{label}]: {len(results) - part} checks green{in_part} in {timed}{unchanged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
