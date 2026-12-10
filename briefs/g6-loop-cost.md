# g6-loop-cost: what an edit costs the gate, and the cold path's waits

**BASE:** `5cecb61d3` (release/next, regrouped; G4, G5 and fx-night-c+d landed). `common.md` binds you; where it
differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** ship the root, never the patch. No new dependency. A narrowed verdict never replaces the landing gate:
`gate.py` (full) stays whole.

**SPEC:** three independent critiques of the gate on 12-10 (the desk's verdict logs, CI run 48335340223, and their
own probes). Each finding below was read at `4d5880dcb`; quote the lines again at BASE before you cut.

## Links
1. **An engine edit under `--changed` builds every optimizer's legs.** `served-values` is an edit check whose
   reads name the leg store directory (`graph.py:346-353`, `:72`), so `_with_builders` (`graph.py:606-615`) pulls
   in `offline-run`: five optimizers plus the controlled entry, 71 legs. `docs/developer/offline-run.md:20` says
   pre-commit and `--changed` leave it out, so the code is the stale side. `served_values` reads only potter's `.`
   and `l4` roots (`offline_legs.py:69-70`) but asks for potter's whole full entry (`:66`). Root: it asks for the
   entry it reads, and the builder edge is keyed by that entry, not by the store directory. **Prove:** `graph.query`
   on a `promptpotter/` path no longer selects `offline-run`, and the served values equal the full entry's.
2. **Every gate start and both commit hooks pay 8–13 s to import the check graph.**
   - `kit._module_files` (`kit.py:40-50`) makes 145,545 `is_file` probes, one batch per import statement of 165
     test files. `_suite()` alone takes 8.9–9.2 s.
   - `gate.py:28` imports the graph before `--commit-msg` returns (`:92`).
   - A warm no-op gate went 1.9 s (main) → 19.3 s. ~11.6 s pass before the timer, inferred to be
     `walk_world_of()` spawning `offline_run.py --where` (`gate.py:136`). The store-kept checks rerun because they
     keep no green (`graph.py:143`).
   - Root: list `scripts/` and `tests/` once and resolve from that set; import the graph only after the hook doors;
     key store entries without starting the engine.
   - **Prove:** the warm no-op gate's wall, and the hook's wall on a one-line edit, at BASE and at the tip.
3. **A test-only edit reruns the whole suite.** `pytest` has no `narrow` (`graph.py:302-309`). Root: when only
   `tests/` files moved, `--changed` runs those files (plus the files whose conftest or helpers moved). Any
   production move keeps the whole suite.
4. **The cold path's waits** (the critical path is three chains; schedule fixes are capped near 90 s on the desk):
   - **Lock before built:** `build()` takes every entry's lock before asking `built()`
     (`offline_run.py:2723-2727`), so `served-values` waits 55 s at 0.21 cpu/wall beside `walk-world` on potter's
     straight entry. A built entry is read under a shared lock.
   - **The regenerator edge:** `served-values` writes a webapp file, so eslint, tsc, vitest, vite-build, ruff,
     doc-claims and surface-ledger all wait for it. A rewrite is already red (`kit.py:77-85`), and a moved key drops
     the green (`graph.py:524`). Order only the readers that need the regenerated file.
   - **eslint reserves 2,135 MB against a 261 MB peak.** Its cap gets the platform line G5 gave playwright.
   - **The duplicate L4:** the walk entry reruns potter's L4 (38.4 s), which the full entry's `l4` leg also runs
     with the same flag (`offline_run.py:2464`, `:2835`). One leg, read by both.
   - **The ready sort** (`graph.py:588`) ignores the downstream path. Order by remaining path wall.
   - **The leg pool queues its longest legs last** (`offline_run.py:2785`, `:2824`); the last ~130 s use at most 3 of
     8 workers. Submit longest first, by each leg's last measured wall.
5. **Seven engine probes each start an interpreter and import the engine:** `help-imports`, `handler-tables`,
   `refusal-words`, `specs`, `schema-builds`, `ts-types`, `optimizer-schemas`, 53 s on the desk. Root: one process
   answers all seven, each still its own verdict.
6. **A doc edit triggers mypy and deptry** (default reads, `graph.py:56, 204-205`). Scope them to what they read:
   `.py` files and `pyproject.toml`.
7. **CI's wall is the Windows job** (495–596 s; Linux ~200–240 s): `offline-run` and pytest run back to back on 4
   cores.
   - Split the platform-bound checks over two Windows jobs (pytest | legs + journeys + optimizer-plugin).
   - Restore the content-keyed leg store with `actions/cache` on PR runs only; main pushes stay cold.

## Owns
- `scripts/gate.py`, `scripts/gatehouse/`, `scripts/offline_run.py`, `scripts/processes.py`.
- `.github/workflows/`, `.githooks/`, `docs/developer/` gate and offline-run pages, `tests/CLAUDE.md` § Budget.
- § 14 rows.
- Never `promptpotter/` (a store chain may follow) and never `tests/` facts.

## Proof
- `gate.py --changed` per link, and the full gate at the tip.
- equals-main: every leg UNMOVED and digests equal (no production change).
- Report, at BASE and at the tip on your box, back to back:
  - the cold full gate's wall and critical path;
  - the warm no-op gate;
  - `--changed` after a one-line edit to (a) a doc, (b) a `tests/edges` file, (c) a `promptpotter/application`
    module, each with the checks it selected.

**Push:** `arc/g6-loop-cost`. **Report** (`out/g6-loop-cost-report`, ≤450 words): links as +/−; the
measurements; Rows closed; Rows to file; Symptoms.
