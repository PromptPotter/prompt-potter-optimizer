"""The size check: hand-written lines, functions, types and wrong-way imports, against the tree the work started from.

    python scripts/complexity_ledger.py                # the counts; the gate's `surface-ledger`, red where one rose
    python scripts/complexity_ledger.py --edges        # each wrong-way import, under its knot or its pieces' pair

That tree is the merge base with `origin/main`. A count rises by what the commits since state, added up, each a line of
a commit's body: `Size: package_lines +240, because …`.
"""

import re
import subprocess
import sys
from collections import Counter
from collections.abc import Mapping

from gatehouse.kit import COUNTED_ROOTS, COUNTED_SUFFIXES, tree_files
from gatehouse.layering import ladder, ladder_knots, piece_pairs, pieces, walked
from processes import REPO, git

# Matched by line, a child program's in a quoted string among them.
_FUNCTION = re.compile(r"^\s*(?:async )?def \w", re.MULTILINE)
_TYPE = re.compile(r"^\s*(?:class \w+[(:\[]|type \w+(?:\[.*\])? = )", re.MULTILINE)
_STATED = re.compile(r"^Size: (\w+) \+(\d+), because \S", re.MULTILINE)


def _files_at(commit: str) -> dict[str, str]:
    """`tree_files` of *commit*, off git's objects: nothing is checked out."""
    _, listed = git("ls-tree", "-r", "--format=%(objectname) %(path)", commit, "--", *COUNTED_ROOTS)
    named = [line.split(" ", 1) for line in listed.splitlines() if line.endswith(COUNTED_SUFFIXES)]
    # Bytes, as each blob is as long as its head line says.
    asked = "".join(f"{blob}\n" for blob, _ in named).encode()
    out = subprocess.run(
        ["git", "cat-file", "--batch"], cwd=REPO, input=asked, stdout=subprocess.PIPE, check=True
    ).stdout
    files, at = {}, 0
    for _, path in named:
        head = out.index(b"\n", at)
        at = head + 1 + int(out[at:head].split()[-1])
        files[path] = out[head + 1 : at].decode("utf-8")
        at += 1
    return files


def _counts(files: Mapping[str, str]) -> dict[str, int]:
    counted: dict[str, int] = {}
    for name, root in (("package", "promptpotter/"), ("scripts", "scripts/"), ("tests", "tests/")):
        texts = [t for p, t in files.items() if p.startswith(root) and p.endswith(".py")]
        counted[f"{name}_lines"] = sum(len(text.splitlines()) for text in texts)
        counted[f"{name}_functions"] = sum(len(_FUNCTION.findall(text)) for text in texts)
        counted[f"{name}_types"] = sum(len(_TYPE.findall(text)) for text in texts)
    # The webapp's TypeScript and styles, vitest's files among them.
    browser = (t for p, t in files.items() if p.startswith("webapp/") and ".generated." not in p)
    counted["browser_lines"] = sum(len(text.splitlines()) for text in browser)
    # Imports against `gatehouse/layering.py`'s two orders, as this tree states them: `_LADDER` (a member's past its
    # fence too) and `_PIECES`.
    walk = walked(files)
    return counted | {"ladder_edges": len(ladder(walk)[2]), "piece_edges": len(pieces(walk)[1])}


def main(args: list[str]) -> int:
    files = tree_files()
    if "--edges" in args:
        walk = walked(files)
        for held, edges in (*ladder_knots(ladder(walk)[2]).items(), *piece_pairs(pieces(walk)[1]).items()):
            print(f"{held} ({len(edges)})", *(f"  {edge}" for edge in edges), sep="\n")
        return 0
    code, base = git("merge-base", "HEAD", "origin/main")
    if code:
        print(
            "This clone holds no merge base with origin/main, so nothing was compared: `git fetch --unshallow origin`."
        )
        return 1
    began, stated = _counts(_files_at(base)), Counter[str]()
    for row, by in _STATED.findall(git("log", "--format=%B", f"{base}..HEAD")[1]):
        stated[row] += int(by)
    owed = []
    for row, count in _counts(files).items():
        print(f"{row:<18}{count:>8} / {began[row]}{f' +{stated[row]}' if stated[row] else ''}")
        if (past := count - began[row] - stated[row]) > 0:
            owed.append(f"Size: {row} +{past}, because …")
    if owed:
        print(f"Risen since {base[:9]}. Subtract instead, or say why in a commit's body:", *owed, sep="\n")
    return bool(owed)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
