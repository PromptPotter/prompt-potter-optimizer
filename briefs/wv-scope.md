# wv-scope: RunScope holds only what no session holds (cloud · Opus)

**Binding.** `briefs/wv-shared.md` binds you (BASE `3c3fde9bb`).

**Root.** `infrastructure/run_scope.py` types six handles that import it back, the largest share of the
`type_cycles` count (18).

**Kill list:** every field of `RunScope` that a `Session` or `Launch` already holds, and each import cycle through
`run_scope.py`. Its worth is `type_cycles` 18 → about 12, not lines.

**Closes:** **`run_scope.py` types six handles that import it back**.

**Owns:** `infrastructure/run_scope.py` and the import lines of its readers. Name every reader file you touch;
other wave chains own their bodies.

**Done when** `python scripts/complexity_ledger.py --edges` lists no cycle through `run_scope.py`, `type_cycles` is
measured, every leg unmoved, full gate green.
