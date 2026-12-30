"""Whether the page a checkout serves was built from that checkout's `webapp/`: the health check's
`webapp:bundle` probe, and what `/health` says to a page the checkout moved past."""

import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Iterable
from functools import partial
from pathlib import Path

from promptpotter.config.paths import source_checkout_root, webapp_static_root
from promptpotter.domain.records.workspace import ProbeReading
from promptpotter.domain.said import Said

# What `npm run build` stamps beside the bundle (`webapp/vite.config.ts::BUILD_SOURCE`).
BUILD_SOURCE = "build-source.json"
WEBAPP_BUNDLE = "webapp:bundle"
REBUILD = "run `npm run build` in webapp/, then reload the page"


type _Stats = dict[Path, tuple[int, int, int]]


def _stats(paths: Iterable[Path]) -> _Stats:
    return {path: (st.st_mtime_ns, st.st_size, st.st_ino) for path, st in ((p, p.stat()) for p in paths)}


# Each checkout's answer beside the stat of every file and directory it read, taken before git hashed
# them (a file added or removed moves its directory): while none moves it stands, and no git runs.
_kept: dict[Path, tuple[_Stats, ProbeReading]] = {}


def webapp_bundle() -> ProbeReading | None:
    """A checkout serves `webapp/out/` as last built, however old: a bundle built from other
    `webapp/` bytes than the checkout's is broken, refusing nothing. None where nothing is built."""
    checkout, served = source_checkout_root(), webapp_static_root()
    if checkout is None or not served.is_dir():
        return None
    try:
        if (kept := _kept.get(checkout)) is not None and _stats(kept[0]) == kept[0]:
            return kept[1]
    except OSError:
        _kept.pop(checkout, None)  # a path it read is gone: the answer moved
    # The worktree's bytes as `webapp/vite.config.ts::webappTree` stamps them, in an index of its own copied from the
    # checkout's, so only a file whose stat moved is hashed (every path git reads is statted, an empty directory and
    # the ignore files included); its objects land in a scratch store over the checkout's, which the box holds read-only.
    with tempfile.TemporaryDirectory() as scratch:
        index = Path(scratch) / "index"
        git = partial(subprocess.run, cwd=checkout, capture_output=True, text=True, timeout=10)
        at = ["git", "rev-parse", "--path-format=absolute", "--git-path", "index", "--git-path"]
        try:
            held, store = map(Path, git([*at, "objects"], check=True).stdout.splitlines())
            exclude = store.with_name("info") / "exclude"  # beside `objects/`, in the common dir
            ignored = git(["git", "ls-files", "-zoi", "--directory", "--exclude-standard", "--", "webapp"], check=True)
            pruned = {checkout / name.rstrip("/") for name in ignored.stdout.split("\0") if name}
            read = [held, served, served / BUILD_SOURCE, checkout, checkout / ".gitattributes", exclude.parent, exclude]
            for top, subs, names in os.walk(checkout / "webapp"):
                subs[:] = [sub for sub in subs if Path(top, sub) not in pruned]
                read += [Path(top), *(Path(top, name) for name in names)]
            stats = _stats(p for p in (*read, checkout / ".gitignore") if p.exists())
            shutil.copyfile(held, index)
            own = {"GIT_INDEX_FILE": str(index), "GIT_OBJECT_DIRECTORY": scratch}
            git = partial(git, env={**os.environ, **own, "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(store)})
            git(["git", "add", "-A", "--", "webapp"], check=True)
            # What a bundle never reads, from the one file `webapp/vite.config.ts::webappTree` reads too.
            excluded = json.loads((checkout / "webapp" / "build-excludes.json").read_text(encoding="utf-8"))["exclude"]
            drop = [
                "git",
                "rm",
                "-r",
                "-q",
                "-f",
                "--cached",
                "--ignore-unmatch",
                "--",
                *(f":(glob){g}" for g in excluded),
            ]
            git(drop, check=True, cwd=checkout / "webapp")
            tree = git(["git", "write-tree", "--prefix=webapp/"], check=True).stdout.strip()
        except (OSError, ValueError, subprocess.SubprocessError) as exc:  # a failed git says why on its stderr
            return ProbeReading("unverified", f"no webapp/ tree to compare: {getattr(exc, 'stderr', None) or exc}")
    built = _stamp("webapp_tree")
    stamp = "carries no build stamp" if built is None else "was built from another webapp/ than this checkout's"
    same = ProbeReading("held", "built from this checkout's webapp/")
    reading = same if built == tree else ProbeReading("broken", f"the page {stamp}")
    _kept[checkout] = (stats, reading)
    return reading


def _stamp(of: str) -> object:
    try:
        built = json.loads((webapp_static_root() / BUILD_SOURCE).read_text(encoding="utf-8")).get(of)
    except OSError, ValueError, AttributeError:
        built = None
    return built


def stale_page(contract: str) -> Said | None:
    """The page's own build, said where the checkout moved past it, in `webapp/` or in the API it was built
    against (*contract* is the one served now): `/health` serves it."""
    bundle = webapp_bundle()
    if bundle is None or (bundle.state != "broken" and _stamp("served_contract") == contract):
        return None
    said = bundle.said if bundle.state == "broken" else "the page was built against another API than this checkout's"
    return Said(key=WEBAPP_BUNDLE, tone="warn", label="This page is out of date", sub=f"{said}: {REBUILD}.")
