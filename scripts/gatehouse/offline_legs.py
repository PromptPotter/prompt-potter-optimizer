"""The checks that ask the clone's leg store for legs: the offline run, the one builder
(`scripts/offline_run.py`: every optimizer's full entry, the controlled ones and the nested entry), the
served values, and `equals-main`, which reads a base revision's entries out of the same store. The
store builds a leg once, by the content it reaches; each other check reads what `offline-run` filed
before it, in process (`leg_store.py::where`), and `tests/journeys/` judges it (the `journeys` check)."""

import gzip
import json
import os
import sys
import tempfile
from collections import Counter
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

from last_green import CONTROLLED_KIND, DERIVED, DERIVED_VALUES, FULL, NESTED, TRACE, LastGreen
from leg_store import NESTED_ASKED, EntriesAsked, stands, unvouched, where, workspace_of
from processes import LEG_STORE, REPO, Outcome, clone_cache, git, long_path, run

from gatehouse.kit import rewrote
from gatehouse.selection import Selection

LEGS = Path(long_path(clone_cache() / LEG_STORE))
# The entries `offline-run` builds, each kind its own directory, so a reader names the product it
# reads: the default entries, and the nested entry: potter's straight run with an L4 campaign over inner
# runs nested in it, its straight run copied from potter's straight entry.
DEFAULT_ENTRIES = tuple(LEGS / kind for kind in (FULL, CONTROLLED_KIND))
NESTED_ENTRIES = LEGS / NESTED
# A leg's run's data root (`offline_run.py::data_root`): its outputs and the legs nested in it sit beside it.
_DATA = "data"
# A leg only one side holds, printed and never red: a landing's brief names the legs it adds and removes.
_NEW, _GONE = "new leg", "gone"
# A leg neither side's verdict covers: its directory on the side named, and no trace or no filed values.
_NO_BASE, _NO_TRACE = "no base", "no trace"


def _door(*flags: str, tree: Path = REPO) -> Outcome:
    return run([sys.executable, "scripts/offline_run.py", *flags], tree)


def stored(out: str) -> dict[str, Path]:
    """Each workspace's entry, off the `leg <workspace> <home>` lines `offline_run.py` prints."""
    return {
        name: Path(home)
        for name, _, home in (line[4:].partition(" ") for line in out.splitlines() if line.startswith("leg "))
    }


def offline_run(sel: Selection) -> Outcome:
    """Every entry it owns, in one pool: the nested entry alone where it was pulled in for readers of
    only that (`Selection.products`), so an engine edit under `--changed` builds no default leg and
    writes no key. What that leaves, its own line names (`left_unbuilt`). Under `--against` it builds
    the base's entries too, after this tree's, so `equals-main` only reads them."""
    asked = entries_asked(sel)
    built = (
        (0, "offline-run: every entry and key this tree asks stands in the store")
        if stands(asked)
        else _door(*asked.flags())
    )
    if sel.against is None or built[0]:
        return built
    code, said, _ = base_entries(sel.against)
    return code, f"{built[1]}\n{said}"


def entries_asked(sel: Selection) -> EntriesAsked:
    """What `offline-run` asks the store for under *sel*: the nested entry alone where only its readers run, and
    the Windows legs alone in CI's job of them."""
    nested_alone = sel.products is not None and {Path(p) for p in sel.products} == {NESTED_ENTRIES}
    return NESTED_ASKED if nested_alone else EntriesAsked(windows=sel.windows)


def left_unbuilt() -> list[str]:
    """What of the default run the store lacks for this tree once `offline-run` ran, by name."""
    left = None if (tree := LastGreen.of_tree()) is None else unvouched(tree)
    return ["every entry (no reach fact)"] if left is None else left


def served_values(_: Selection) -> Outcome:
    """The served values potter's straight run and its L4 campaign answer, red where they moved
    (`build_ts_types.py --served`): a served field or a prompt moved without regenerating them fails
    here, under `--changed` as in the full gate. The straight entry's root is read first, so each
    value a straight run serves is its; then the nested entry's, whose L4 campaign alone serves an inner
    run's outline. Both as `offline-run` filed them."""
    try:
        roots = [long_path(workspace_of(name, entry) / _DATA) for name, entry in where(NESTED_ASKED).items()]
    except LookupError as unread:
        return 1, f"served-values: {unread}"
    served = [sys.executable, "-X", "utf8", "scripts/build_ts_types.py", "--served", *roots]
    rc, said = run(served, REPO)
    return (rc, said) if rc else rewrote(said)


def equals_main(sel: Selection) -> Outcome:
    """Every default entry this tree's store holds, against a base revision's (`sel.against`), a line
    per leg, which the gate prints green or red: red unless each leg's decisions and requests and its
    derived files read `UNMOVED`, and where an entry holds no trace to compare; a leg only one side
    holds prints `new leg` or `gone` and is never red (`moved_against`)."""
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
        line
        for leg, moved, files, told in compared
        for line in (f"{leg}: against {sel.against}: {_verdicts(moved, files)}", *told)
    ]
    red = any(_red(verdict) for _, *verdicts, _ in compared for verdict in verdicts if verdict is not None)
    return int(red), "\n".join(said)


def _verdicts(moved: list[str] | str | None, files: list[str] | str) -> str:
    """A leg's line: one verdict where one side lacks it, its derived one alone where it files no trace."""
    if isinstance(moved, str):
        return moved
    return f"derived {_verdict(files)}" if moved is None else f"{_verdict(moved)}; derived {_verdict(files)}"


def _verdict(moved: list[str] | str) -> str:
    return moved if isinstance(moved, str) else "MOVED " + ", ".join(moved) if moved else "UNMOVED"


def _red(verdict: list[str] | str) -> bool:
    return verdict not in (_NEW, _GONE) if isinstance(verdict, str) else bool(verdict)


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


def _traces(home: Path, filed: str = TRACE) -> list[Path]:
    """Every *filed* file *home* holds, at any depth: its straight run's, and each leg's beside or nested in
    it, never one inside a run's data root."""
    return sorted(t for t in home.rglob(filed) if t.is_file() and _DATA not in t.relative_to(home).parts)


def _legs(name: str, workspace: Path) -> dict[str, Path]:
    """Each leg whose trace or derived values an entry's *workspace* holds, by its name (its path off the
    entry's home, under the entry's *name* where its workspace is named otherwise: the nested entry's, its
    owner's), its path."""
    found = {p.parent for filed in (TRACE, DERIVED) for p in _traces(workspace, filed)}
    ats = (at.relative_to(workspace.parent).as_posix() for at in sorted(found))
    return {(at if workspace.name == name else f"{name}/{at}"): Path(at) for at in ats}


def moved_against(
    workspaces: Mapping[str, Path], bases: Mapping[str, Path]
) -> list[tuple[str, list[str] | str | None, list[str] | str, list[str]]]:
    """Per leg either side holds, each entry by its name (*workspaces* this tree's, *bases* the base's
    homes), the fields of its trace that moved (`None` where neither side's leg files a trace), then the
    derived files that did, each side as its run filed them, and the lines naming each moved file's first
    moved entry (`moved_entries`). A leg one side lacks reads as one verdict: `new leg` where the base's
    entry lacks its directory or is missing whole, `gone` where this tree's does; `no base` where the
    base's entry holds its directory and no trace or derived files, `no trace` where this tree's does;
    `derived no base` where the base filed no derived files, `derived no trace` where this tree did not.
    The nested entry's are its owner's copied straight run and the L4 leg nested in it, which no other
    entry runs."""
    compared: list[tuple[str, list[str] | str | None, list[str] | str, list[str]]] = []
    for name in sorted(workspaces.keys() | bases.keys()):
        # This tree's workspace names the base's; an entry only the base holds lays its out under its name.
        named = workspaces[name].name if name in workspaces else name
        homes = (workspaces[name].parent if name in workspaces else None, bases.get(name))
        mine, theirs = (_legs(name, home / named) if home else {} for home in homes)
        for leg in sorted(mine.keys() | theirs.keys()):
            if leg not in mine or leg not in theirs:
                other = homes[1] if leg in mine else homes[0]
                held = other is not None and (other / (mine.get(leg) or theirs[leg])).is_dir()
                verdict = (_NO_BASE if held else _NEW) if leg in mine else (_NO_TRACE if held else _GONE)
                compared.append((leg, verdict, verdict, []))
                continue
            ours, base = (home / at[leg] for home, at in zip(homes, (mine, theirs), strict=True) if home)
            moved: list[str] | str | None = None
            told: list[str] = []
            if (ours / TRACE).is_file() or (base / TRACE).is_file():
                if not (base / TRACE).is_file() or not (ours / TRACE).is_file():
                    verdict = _NO_BASE if (ours / TRACE).is_file() else _NO_TRACE
                    compared.append((leg, verdict, verdict, []))
                    continue
                now, was = (json.loads((p / TRACE).read_text(encoding="utf-8")) for p in (ours, base))
                moved = trace_moved(now, was)
                told = requests_moved(now, was, ours, base)
            files: list[str] | str = _NO_BASE if not (base / DERIVED).is_file() else _NO_TRACE
            if (base / DERIVED).is_file() and (ours / DERIVED).is_file():
                now, was = (json.loads((p / DERIVED).read_text(encoding="utf-8")) for p in (ours, base))
                if files := derived_moved(now, was):
                    told += moved_entries(now, was, ours, base)
            compared.append((leg, moved, files, told))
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


def moved_entries(now: dict[str, dict[str, str]], then: dict[str, dict[str, str]], mine: Path, base: Path) -> list[str]:
    """Per derived file whose digest moved in a cycle both sides hold, read off each side's
    `DERIVED_VALUES` (*mine* this tree's leg, *base* the base's): a side whose values disagree with
    its digest, then how many entries only one side holds and the first of each (`entries`)."""
    # A check runs in the pinned venv; this module's own imports also run under the bare one.
    from promptpotter.shared.hashing import stable_hash

    sides = {"the base": (then, _values(base)), "this tree": (now, _values(mine))}
    told = [f"  ({side} kept no values)" for side, (_, values) in sides.items() if values is None]
    for label in sorted(now.keys() & then.keys()):
        for name in sorted(now[label].keys() & then[label].keys()):
            if now[label][name] == then[label][name]:
                continue
            told += [
                f"  {label} {name}: values disagree with the digest ({side})"
                for side, (digests, values) in sides.items()
                if values is not None and stable_hash(values.get(label, {}).get(name)) != digests[label][name]
            ]
            kept = [values for _, values in sides.values() if values is not None]
            if len(kept) < len(sides):
                continue
            theirs, ours = (entries(values.get(label, {}).get(name)) for values in kept)
            only_base, only_tip = Counter(theirs) - Counter(ours), Counter(ours) - Counter(theirs)
            if not only_base and not only_tip:
                told.append(f"  {label} {name}: the digests differ and no entry does: the rendering lost the move")
                continue
            words = " (an entry is a line's sorted words)" if name == "readout.log" else ""
            told += [
                f"  {label} {name}: {only_base.total()} entries only in the base, "
                f"{only_tip.total()} only in this tree{words}:",
                *(f"    {line}" for line in span(_first(theirs, only_base), _first(ours, only_tip))),
            ]
    return told


def entries(value: Any) -> list[str]:
    """A derived file's canonical value as entries: the readout's lines as they are (each its sorted
    words), anything else one `path: value` per leaf, dict keys sorted, an empty dict or list one entry."""
    if isinstance(value, list) and all(isinstance(line, str) for line in value):
        return value
    return list(_leaves(value, ""))


def _leaves(o: Any, path: str) -> Iterator[str]:
    if isinstance(o, dict) and o:
        for key in sorted(o):
            yield from _leaves(o[key], f"{path}.{key}" if path else key)
    elif isinstance(o, list) and o:
        for i, v in enumerate(o):
            yield from _leaves(v, f"{path}[{i}]")
    else:
        yield f"{path}: {json.dumps(o, ensure_ascii=False)}"


def _first(side: list[str], only: Counter[str]) -> str:
    """The first entry of *side* among *only*."""
    return next((entry for entry in side if only[entry]), "")


# The span printer's bounds: the characters kept of what both sides share around the differing middle,
# and the most it prints of each side's middle.
_CONTEXT, _SPAN = 40, 400
# The moved request files named under a moved trace; the rest are counted.
_NAMED = 3


def span(base: str, tip: str) -> list[str]:
    """Where *base* and *tip* differ, as two lines: the head and tail they share trimmed to `_CONTEXT`
    characters about the differing middle, which each side prints from its offset, cut at `_SPAN`."""
    head = len(os.path.commonprefix([base, tip]))
    tail = len(os.path.commonprefix([base[head:][::-1], tip[head:][::-1]]))
    at = max(head - _CONTEXT, 0)

    def middle(text: str) -> str:
        cut = text[at : len(text) - max(tail - _CONTEXT, 0)]
        return cut if len(cut) <= _SPAN else f"{cut[:_SPAN]}… ({len(cut) - _SPAN} more)"

    return [f"- @{at}: {middle(base)}", f"+ @{at}: {middle(tip)}"]


def requests_moved(now: dict[str, Any], then: dict[str, Any], mine: Path, base: Path) -> list[str]:
    """Per request list a leg's two traces moved, each moved file's differing span, read off both sides'
    `requests/` (*mine* this tree's leg, *base* the base's): the first `_NAMED` named, the rest counted."""
    told: list[str] = []
    for kind in ("requests", "inner_requests"):
        ours, theirs = now.get(kind, {}), then.get(kind, {})
        moved = sorted(n for n in ours.keys() | theirs.keys() if ours.get(n) != theirs.get(n))
        for name in moved[:_NAMED]:
            sides = [p / "requests" / name for p in (base, mine)]
            texts = [p.read_text(encoding="utf-8") if p.is_file() else "" for p in sides]
            told += [f"  {kind} {name}:", *(f"    {line}" for line in span(*texts))]
        if len(moved) > _NAMED:
            told.append(f"  {kind}: {len(moved) - _NAMED} more moved")
    return told


def _values(leg: Path) -> dict[str, dict[str, Any]] | None:
    """The derived values a leg filed beside its trace, or `None` where its run kept none."""
    if not (filed := leg / DERIVED_VALUES).is_file():
        return None
    values: dict[str, dict[str, Any]] = json.loads(gzip.decompress(filed.read_bytes()))
    return values
