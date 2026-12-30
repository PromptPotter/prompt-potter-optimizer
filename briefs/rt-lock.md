# rt-lock: the two libraries with an open advisory go to their mended versions

Base: `origin/release/next` = `b24df335fe`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`. Work on `arc/rt-lock`. One small commit.

1. `uv.lock`: `pyarrow` from 24.0.0 to at least 26.0.1 (GHSA-9v8h-qqgm-4m35), the newest that `datasets` and `pandas` as locked accept, with `uv lock --upgrade-package pyarrow` alone: no other package moves unless pyarrow asks for it, and then say which and why. Should the resolver be free to fall back, add the floor where the lock already holds such floors (`[tool.uv] constraint-dependencies`), with its reason in one line.
2. `webapp/package-lock.json`: `minimatch` 11.0.10 to at least 11.0.25 (GHSA-p9q2-3w37-w9wr), a development dependency, with npm 12.0.2 on Linux, that package alone. The other `minimatch` in the lock (3.x) is not in the advisory's range: leave it.
3. Prove it: in the locked environment, read one shipped dataset that comes through `infrastructure/dataset_hub.py::from_hub` where the network allows, else a small parquet file written and read back through `datasets`; `python scripts/gate.py` whole; `python scripts/gate.py --release` and quote what it still names.

No line in `CHANGELOG.md`. The hash landing key and the generated files follow their own tools.
**Report** (at most 15 lines): versions before and after, everything else that moved in either lock, the results of 3, anything `--release` still names.
