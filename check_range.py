"""Checks a range of the clean series' commits, each as it will stand, and lays them again with what the code's own scripts write.

    python check_range.py <first> <last> <out-branch>        in a clone with .venv and webapp/node_modules, on a clean tree

*first* and *last* are places in the series, from 1. The series is origin/regroup/2026-12-25-check6 over 60157bdea. A commit is
laid on the one before; its generated files are written anew here (in the series they are stale before the last code commit: no fault).
From commit OWN on the page's served values are what the commit's own offline run answers, about a minute where anything it reads
moved; before it, the copy next to it in the series that fits the page's types.
At the range's last commit, and at each one that brings an offline leg, the legs run and the journeys judge them.
Writes faults.json and prints one line a commit; a commit with a fault is laid all the same, so the next one is checked too."""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

# From OWN on the served values are a commit's own; LAST is the last code commit, the pages after it write nothing.
BRANCH, BASE, OWN, LAST = "regroup/2026-12-25-check6", "60157bdea", 21, 49
SERIES = f"origin/{BRANCH}"
REPO = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())
PY = str(REPO / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python"))
SERVED, CEILINGS = "webapp/lib/served-values.generated.ts", "scripts/complexity_ledger.py"
MADE = re.compile(
    r"^docs/specs/(openapi|events-asyncapi|data-root)\.generated\.json$|^webapp/lib/api/types\.generated\.ts$"
    r"|^webapp/lib/served-values\.generated\.ts$|landing_key\.json$|served_contract\.py$|resolved_schemas\.json$"
)
HOME = REPO.parent / "check-home"


def g(*a, ok=True):
    r = subprocess.run(["git", *a], cwd=REPO, capture_output=True, stdin=subprocess.DEVNULL)
    if ok and r.returncode:
        raise SystemExit(f"git {' '.join(a)}: {r.stderr.decode()}")
    return r.stdout.decode("utf8", "replace")


def run(*a, timeout=2400):
    """One command in the commit's own tree, against a data folder of its own that starts empty."""
    shutil.rmtree(HOME, ignore_errors=True)
    HOME.mkdir()
    env = {**os.environ, "PYTHONPATH": str(REPO), "PYTHONUTF8": "1", "PROMPTPOTTER_HOME": str(HOME), "RELEASE_CHECK": "false"}
    env |= {"PROMPTPOTTER_ENV_FILE": str(HOME / ".env"), "BOX_KEY_FILE": str(HOME / "box.key")}
    r = subprocess.run(a, cwd=REPO, env=env, capture_output=True, stdin=subprocess.DEVNULL, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).decode("utf8", "replace")


def type_errors():
    r = subprocess.run(
        ["node", "node_modules/typescript/bin/tsc", "--noEmit", "-p", "tsconfig.json"],
        cwd=REPO / "webapp",
        capture_output=True,
        stdin=subprocess.DEVNULL,
    )
    return [l for l in r.stdout.decode("utf8", "replace").splitlines() if re.match(r"\S+\(\d+,\d+\): error", l)]


def without(lines, n):
    depth, end = 0, n - 1
    while True:
        depth += sum(lines[end].count(c) for c in "[{") - sum(lines[end].count(c) for c in "]}")
        if depth <= 0:
            break
        end += 1
    return lines[: n - 1] + lines[end + 1 :]


def page_types(versions):
    """The page's type errors, none where one of *versions* of the served values fits once what the types no longer name is cut."""
    file, said = REPO / SERVED, []
    for v in dict.fromkeys(versions):
        lines = v.split("\n")
        while True:
            file.write_bytes("\n".join(lines).encode())
            errors = type_errors()
            if other := [e for e in errors if not e.startswith("lib/served-values.generated.ts")]:
                return other
            extra = [int(e.split("(")[1].split(",")[0]) for e in errors if "may only specify known properties" in e]
            if len(extra) < len(errors) or not errors:
                break
            for n in sorted(set(extra), reverse=True):
                lines = without(lines, n)
        if not errors:
            return []
        said = said or errors
    return said


def served_values(last):
    """The page's served values off the commit's own offline run: what the gate said where they come to no rest, else nothing."""
    for _ in range(1 if last else 2):  # a rewrite reads red once; the second pass reads what the first one wrote
        ask = [PY, "scripts/gate.py", "--only", "served-values"]  # as at a landing: the clone's own settings, its leg store kept
        r = subprocess.run(ask, cwd=REPO, capture_output=True, stdin=subprocess.DEVNULL, timeout=2400)
        if not r.returncode:
            return ""
    return (r.stdout + r.stderr).decode("utf8", "replace")


def legs(sha):
    return set(re.findall(r"\bLeg\(\s*([^,()]+),\s*([^,()]+),", g("show", f"{sha}:scripts/offline_run.py")))


def offline(last):
    """The commit's offline legs and the journeys that judge them: what the gate said where they stay red, else nothing.
    Before the last code commit the legs write `behaviour_keys.json` and `estimator_corpus.json` anew and read red once:
    no fault, so a second pass reads what the first one wrote, and neither file is laid."""
    for _ in range(1 if last else 2):
        ask = [PY, "scripts/gate.py", "--only", "offline-run", "--only", "journeys"]
        r = subprocess.run(ask, cwd=REPO, capture_output=True, stdin=subprocess.DEVNULL, timeout=3600)
        if not r.returncode:
            break
    g("read-tree", "--reset", "-u", "HEAD")
    return "" if not r.returncode else (r.stdout + r.stderr).decode("utf8", "replace")


def check(n, sha, series, parent, first_here, last_here):
    t0, bad, last = time.time(), {}, n >= LAST
    g("read-tree", "--reset", "-u", sha)
    if not last:  # the generated files start as the commit before has them
        for p in g("ls-tree", "-r", "--name-only", "HEAD").split("\n"):
            if MADE.search(p) and p != SERVED:
                g("checkout", "HEAD", "--", p)
    g("add", "-A")
    start = g("write-tree").strip()
    for a in (["check", "-q", "--fix", "--select", "F401,I001"], ["format", "-q"]):
        code, said = run(PY, "-m", "ruff", *a, "promptpotter", "scripts", "tests")
        if code:
            bad["ruff"] = said
    if moved := g("diff", "--name-only").split():
        bad["ruff moved"] = " ".join(moved)
    code, said = run(PY, "-c", "import promptpotter.main")
    if code:
        bad["import"] = said
    for script in ("build_ts_types", "build_optimizer_schemas"):
        code, said = run(PY, f"scripts/{script}.py")
        if code:
            bad[script] = said
    code, said = run(PY, "scripts/build_specs.py")
    if code:
        bad["build_specs"] = said
    if n >= OWN:
        if not last:
            g("checkout", "HEAD", "--", SERVED)
        if first_here or g("diff", "--name-only", "HEAD", "--", "promptpotter", "scripts", "webapp/lib/api"):
            if said := served_values(last):
                bad["served values"] = said
        errors = type_errors()
    else:
        near = [series[i] for i in sorted(range(len(series)), key=lambda i: abs(i - n + 1))]
        first = [sha, "HEAD"] if g("diff", "--name-only", f"{sha}~1", sha, "--", SERVED) else ["HEAD", sha]
        errors = page_types([g("show", f"{c}:{SERVED}") for c in [*first, *near[:12]]])
    if errors:
        bad["page types"] = "\n".join(errors)
    code, said = run(PY, CEILINGS, "--check" if last else "--rebaseline")
    if code:
        bad["complexity_ledger"] = said
    g("add", "-A")
    tree = g("write-tree").strip()
    if last and tree != start:
        bad["the last commit's generated files"] = g("diff", "--stat", start, tree)
    code, said = run(PY, "-m", "mypy", "--platform", "win32")
    if code:
        bad["mypy"] = said
    code, said = run(PY, "scripts/gate.py", "--staged")
    if code:
        bad["hook"] = "\n".join(l for l in said.splitlines() if "  ok  " not in l)
    msg = REPO.parent / "check-message"
    msg.write_bytes(g("log", "-1", "--format=%B", sha).encode())
    code, said = run(PY, "scripts/gate.py", "--commit-msg", str(msg))
    if code:
        bad["subject"] = said
    new = g("commit-tree", tree, "-p", parent, "-F", str(msg)).strip()
    g("update-ref", "HEAD", new)
    if last_here or legs(sha) - legs(f"{sha}~1"):
        if said := offline(last):
            bad["offline legs"] = said
    print(f"{n} {sha[:9]} -> {new[:9]} {'ok' if not bad else 'FAULT ' + ', '.join(bad)} [{time.time() - t0:.0f} s]", flush=True)
    for k, v in bad.items():
        print("\n".join(f"    {k}: {l}" for l in v.strip().splitlines()[:40]), flush=True)
    return new, bad


def main():
    first, last, branch = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    g("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/{SERIES}")
    series = g("rev-list", "--reverse", f"{BASE}..{SERIES}").split()
    parent, found = g("rev-parse", (series[first - 2] if first > 1 else BASE) + "^{commit}").strip(), {}
    g("checkout", "-q", "-B", branch, parent)
    for n in range(first, last + 1):
        parent, bad = check(n, series[n - 1], series, parent, n == first, n == last)
        if bad:
            found[f"{n} {series[n - 1][:9]}"] = bad
        (REPO.parent / "faults.json").write_text(json.dumps(found, indent=1))
    print("commits with a fault:", list(found) or "none", "| branch", branch, parent)


if __name__ == "__main__":
    main()
