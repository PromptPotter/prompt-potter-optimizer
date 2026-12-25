"""Joins the checked ranges to one series: each commit as the series has it, with the generated files its check wrote.

    python weave.py <out-branch> <laid-branch>...        in any clone; plumbing alone, no checkout, nothing of the code runs

A laid branch is what `check_range.py` leaves: a later one wins where two hold a commit. A commit is found by its subject. It is taken
only where the laid tree differs from the series' in what scripts write and in Markdown; else its number is printed and nothing is laid.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

from check_range import BASE, CEILINGS, LAST, MADE, SERIES

# A laid branch stands on the series' own commits, whose generated files nobody wrote.
STALE = ("--not", "--remotes=origin/regroup/*")


def g(*a, data=b"", env=None):
    r = subprocess.run(["git", *a], capture_output=True, input=data, env={**os.environ, **(env or {})})
    if r.returncode:
        raise SystemExit(f"git {' '.join(a)}: {r.stderr.decode()}")
    return r.stdout.decode("utf8", "replace")


def files(commit):
    rows = (l.split("\t") for l in g("ls-tree", "-r", "-z", commit).split("\0") if l)
    return {path: (at.split()[0], at.split()[2]) for at, path in rows}


def written(path):
    return bool(MADE.search(path)) or path == CEILINGS


def main():
    out, laid = sys.argv[1], sys.argv[2:]
    series = g("rev-list", "--reverse", f"{BASE}..{SERIES}").split()
    held = {}
    for branch in laid:
        for row in g("log", "--format=%H %s", f"{BASE}..origin/{branch}", *STALE).splitlines():
            sha, subject = row.split(" ", 1)
            held[subject] = sha
    index = {"GIT_INDEX_FILE": str(Path(g("rev-parse", "--absolute-git-dir").strip()) / "weave.index")}
    parent, owed = g("rev-parse", f"{BASE}^{{commit}}").strip(), []
    for n, sha in enumerate(series, 1):
        mine, subject = files(sha), g("log", "-1", "--format=%s", sha).strip()
        if n < LAST:  # from there on the series' own files are the checkpoint's
            theirs = files(held[subject]) if subject in held else {}
            other = sorted(p for p in {*mine, *theirs} if mine.get(p) != theirs.get(p) and not written(p))
            if code := [p for p in other if not p.endswith(".md")]:
                owed.append(n)
                print(f"{n} {subject[:60]}: " + ("not checked" if not theirs else f"{len(code)} files moved since, {code[0]}"))
                continue
            mine = {p: v for p, v in mine.items() if not written(p)} | {p: v for p, v in theirs.items() if written(p)}
        rows = "".join(f"{mode} {blob}\t{path}\0" for path, (mode, blob) in sorted(mine.items()))
        g("read-tree", "--empty", env=index)
        g("update-index", "-z", "--index-info", data=rows.encode("utf8"), env=index)
        tree = g("write-tree", env=index).strip()
        message = g("log", "-1", "--format=%B", sha).rstrip("\n") + "\n"
        parent = g("commit-tree", tree, "-p", parent, "-F", "-", data=message.encode("utf8")).strip()
    if owed:
        raise SystemExit(f"nothing laid: {len(owed)} commits need a check, {owed}")
    assert g("rev-parse", f"{parent}^{{tree}}") == g("rev-parse", f"{SERIES}^{{tree}}"), "the last tree moved"
    g("update-ref", f"refs/heads/{out}", parent)
    print(out, parent, f"{len(series)} commits")


if __name__ == "__main__":
    main()
