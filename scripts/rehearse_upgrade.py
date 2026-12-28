"""A real folder of the last release, taken to this tree's code: `python scripts/rehearse_upgrade.py <work dir>`.

The release fills one data root with what a host's folder holds (`rehearsal/fill.py`), in its own tree, environment and
offline world; its own `deploy-wait` answers what `deploy-linux/update.sh` asks before the switch; this tree lands a
copy; and each account is asked the same questions of both (`rehearsal/asked.py`). It prints what differs, account by
account, then what each can still do (`rehearsal/acted.py`), and exits 1 where the landing refuses, past which it goes on
over a book edited by hand. A folder already filled under the work dir is landed again as it is."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
REHEARSAL = Path(__file__).resolve().parent / "rehearsal"
RELEASE = "v0.9.3"


def ran(tree: Path, home: Path, line: Sequence[object], *, log: Path, stdin: str | None = None) -> int:
    """*line* under *tree*'s own interpreter and imports over the data root *home*; this tree lends `rehearsal/` alone."""
    paths = (tree, tree / "scripts", REHEARSAL.parent)
    box = {"PROMPTPOTTER_HOME": str(home), "HOST_ADMIN_EMAIL": "host@example.com"}
    env = os.environ | box | {"PYTHONPATH": os.pathsep.join(map(str, paths))}
    with log.open("w", encoding="utf-8") as out:
        python = [str(tree / ".venv" / "bin" / "python"), "-X", "utf8"]
        done = subprocess.run(
            [*python, *map(str, line)], cwd=tree, env=env, stdout=out, stderr=subprocess.STDOUT, input=stdin, text=True
        )
    print(f"{log.stem}: exit {done.returncode}, {log}", flush=True)
    return done.returncode


def filled(work: Path) -> tuple[Path, Path]:
    """The release's tree, with its locked environment, and the folder it filled."""
    tree, home = work / "release", work / "filled"
    if not tree.is_dir():
        subprocess.run(["git", "worktree", "add", "--detach", tree, RELEASE], cwd=REPO, check=True)
        subprocess.run(["uv", "sync", "--locked", "--all-extras", "--quiet"], cwd=tree, check=True)
    if not home.is_dir():
        half = work / "filling"
        shutil.rmtree(half, ignore_errors=True)
        fill = REHEARSAL / "fill.py"
        for name, asked in (("fill-l4", [work / "scratch"]), ("fill", [])):
            if ran(tree, half, [fill, *asked], log=work / f"{name}.log"):
                raise SystemExit(f"{RELEASE} did not fill its folder: {work / name}.log")
        half.with_suffix(".kept.json").rename(home.with_suffix(".kept.json"))
        half.rename(home)
    return tree, home


def copied(home: Path, to: Path) -> Path:
    shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(home, to, symlinks=True)
    shutil.copy(home.with_suffix(".kept.json"), to.with_suffix(".kept.json"))
    return to


def answers(tree: Path, home: Path, work: Path, name: str) -> dict[str, Any]:
    """Asked of a copy: a sign-in writes."""
    to = work / f"{name}.json"
    if ran(tree, copied(home, work / f"{name}-copy"), [REHEARSAL / "asked.py", to], log=work / f"{name}.log"):
        raise SystemExit(f"the accounts were not read: {work / name}.log")
    answered: dict[str, Any] = json.loads(to.read_text(encoding="utf-8"))
    return answered


def hand_edited(home: Path) -> int:
    """The one edit the changelog of a release that drops a word of the book names: each hold on it goes, with the line
    that releases it, every other line byte for byte. How many went."""
    gone = 0
    for book in home.glob("projects/*/money_book.jsonl"):
        lines = book.read_bytes().splitlines(keepends=True)
        read = [json.loads(line) for line in lines]
        held = {one["hold_id"] for one in read if one.get("on") == "campaign_name"}
        kept = [line for line, one in zip(lines, read, strict=True) if one.get("hold_id") not in held]
        book.write_bytes(b"".join(kept))
        gone += len(lines) - len(kept)
    return gone


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("work", type=Path, help="a directory for the release's tree, its folder and every copy")
    work: Path = parser.parse_args().work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    tree, home = filled(work)
    old = answers(tree, home, work, "old-answers")

    landed = copied(home, work / "landed")
    key = (REPO / "promptpotter" / "infrastructure" / "landing_key.json").read_text(encoding="utf-8")
    ran(tree, landed, ["-m", "promptpotter", "deploy-wait"], log=work / "deploy-wait.log", stdin=key)
    land = ["-m", "promptpotter", "land-data"]
    if refused := ran(REPO, landed, [*land, "--dry-run"], log=work / "dry-run.log"):
        said = (work / "dry-run.log").read_text(encoding="utf-8").splitlines()
        print("REFUSED", *(line for line in said if line.startswith(("unloadable", "refused", "unknown"))), sep="\n  ")
        print(f"what lies past it: {hand_edited(landed)} line(s) of the books taken out by hand, on the copy")
    if ran(REPO, landed, land, log=work / "land.log"):
        print((work / "land.log").read_text(encoding="utf-8")[-2000:])
        return 1
    new = answers(REPO, landed, work, "new-answers")
    for who, was in old.items():
        for asked, before in was.items():
            after = new[who].get(asked)
            print(f"{'same ' if after == before else 'MOVED'} {who}: {asked}: {json.dumps(before)}")
            if after != before:
                print(f"      now {json.dumps(after)}")
    ran(REPO, copied(landed, work / "acted-copy"), [REHEARSAL / "acted.py"], log=work / "acted.log")
    said = (work / "acted.log").read_text(encoding="utf-8").splitlines()
    print(*(line for line in said if line.startswith(("ok ", "REFUSED ", *old))), sep="\n")
    return int(bool(refused))


if __name__ == "__main__":
    sys.exit(main())
