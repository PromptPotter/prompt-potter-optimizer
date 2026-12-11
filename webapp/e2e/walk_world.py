"""Stands the `walk` world up in a throwaway home: a copy of a run's workspace, its account agreed to the
live terms, as the owner of any campaign it holds has. The source is never served, so nothing the
walk server writes reaches it. Runs under ``PROMPTPOTTER_HOME=<home>``, which binds at import."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

from promptpotter.application.account import accept_terms, registered_or_default_identity
from promptpotter.application.maintenance.landing import complete_registries, entry_root
from promptpotter.config.settings import TERMS_VERSION
from promptpotter.domain.cycle_paths import PROJECTS_DIR
from promptpotter.infrastructure.store.io import rmtree_robust
from promptpotter.infrastructure.store.layout import inner_trees_dir
from promptpotter.infrastructure.store.stores import build_stores


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("[e2e] usage: PROMPTPOTTER_HOME=<home> walk_world.py <source workspace>", file=sys.stderr)
        return 2
    source = Path(argv[0]).resolve() / PROJECTS_DIR
    home = Path(os.environ["PROMPTPOTTER_HOME"]).resolve()
    # The guard is the PATH: this home is deleted whole.
    tmp = Path(tempfile.gettempdir()).resolve()
    if home == tmp or not home.is_relative_to(tmp):
        print(f"[e2e] REFUSING to replace {home} — the walk world must live under {tmp}.", file=sys.stderr)
        return 2
    if not source.is_dir():
        print(f"[e2e] no workspace at {source} — run `python scripts/gate.py --walk-world`", file=sys.stderr)
        return 2
    if home.exists():
        rmtree_robust(home)
    shutil.copytree(source, home / PROJECTS_DIR)
    # An L4 cell's inner run sits in the inner-tree registry beside the projects, never inside them.
    if (trees := inner_trees_dir(source)).is_dir():
        shutil.copytree(trees, inner_trees_dir(home / PROJECTS_DIR))
    # An entry: its registries complete before its first write (`io.py::complete_durable`).
    complete_registries()
    root = entry_root()
    accept_terms(build_stores(registered_or_default_identity(root), root=root), TERMS_VERSION)
    print(f"[e2e] walk world {home} from {source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
