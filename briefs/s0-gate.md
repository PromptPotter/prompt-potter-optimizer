# s0-gate: the gate's caches and homes are its worktree's, and what it counts reads names and load the way the code does

**BASE:** `2e20fbf5b` = release/next = main. `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief and the ledger rows it names by title (`docs/specs/code-debt-cleanup.md`); delete each row you
close. Run data may be wiped, never migrated (operator, 2026-12-09).

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

The gate is the one judge every chain lands on, and four of its answers depend on something other than the change:
which worktree ran beside it, which desk load ran beside it, whether a field is read by a roster or by its own model,
and whether `--changed` remembered a generated file. Each answer below becomes a function of the tree alone.

## Links, in this order (one commit each)

### 1. A heavy check's cache and homes are its worktree's
Row: "Every worktree's heavy checks write one cache and one e2e home". `scripts/processes.py::clone_cache` is the
clone's one `.gate_cache`; `webapp/e2e/world.ts`'s `COLD_HOME` is one `%TEMP%\promptpotter-e2e`; the gate hands each
run its own walk home (`PP_E2E_WALK_HOME`) but not its cold home (`PP_E2E_COLD_HOME` exists as an override). Key the
cache and every home a heavy check writes by the worktree it runs in, so the heavy lock guards memory only, never
correctness. Then `PROMPTPOTTER_HEAVY_LOCK_HELD` (`processes.py::_HELD`) has no reason to exist: delete it and every
reader, doc and skill line naming it. A fact keyed by blob stays as it is (`complexity_ledger.py::_Facts`).
Probe: `git grep -c PROMPTPOTTER_HEAVY_LOCK_HELD` over the repo = 0; the row's re-test (two worktrees'
`gate.py --only offline-run,playwright` at once, both green) if the box you run on can hold it, else one worktree's
`--only offline-run` beside the main tree's, both green.

### 2. The surface ledger reads a field the way the code does
Rows: "The surface ledger reads a field only by name" and "`p_served` counts a read only at a path roster". In
`scripts/complexity_ledger.py`, a model a terminal view walks whole (`model_fields`) marks its fields read
(`_unread_fields`), and a read is any site outside the declaring module (`_read_names`). Probe: `p_unread_fields`
falls to 0 with `views/render/evidence.py` unchanged; `p_served` falls by at least one with
`domain/verification.py::ReadPair.beside` unmoved. Lower both `BASELINE` rows to the new counts.

### 3. `--changed` regenerates what a change makes stale
Row: "`gate.py --changed` never regenerates the served values". The changed-set map omits the served-values build,
so a prompt move is green per link and red only in the full gate. Probe: the row's re-test.

### 4. No decision or bound reads the desk's load
Rows: "Two unhealed legs move under load" and "A wall-clock bound fails under desk load". Hunt the first: the row
suspects `infrastructure/store/read_model.py::shielded` catching `store/io.py::write_lock`'s `TimeoutError` (an
`OSError`) as `derived_file_stale` under lock contention; a lock timeout is not a stale file. Re-bound the second by
what was read, not seconds. Probe: `offline_run.py --against` BASE's home beside a busy pytest reads every leg
UNMOVED; the security fact green under `-n 16` beside a running offline-run. If the first does not reproduce on your
box, state what you ran and leave its row with that line added.

## Owns
`scripts/processes.py`, `scripts/gate.py` (never `_PIECES` or `_LADDER`), `scripts/complexity_ledger.py`,
`scripts/offline_world.py`, `webapp/e2e/` config and `world.ts`, `infrastructure/store/read_model.py` (`shielded`),
`infrastructure/store/io.py` (`write_lock` only), `tests/test_security.py` (the one fact),
`docs/developer/` gate and offline-run pages, `.claude/` lines naming the deleted variable, the rows above.
Never touch `application/inner/`, `application/optimizers/`, `research/datasets/`, `maintenance/steps.py`,
`assets/behaviour_keys.json`: an L4 seat's instrument must not move (seat C0s are being run on this pin).

## Proof
- Each link's probe. `gate.py --changed` per link; the full gate once at the tip.
- `offline_run.py --against` BASE's home: every leg UNMOVED (no decision changes in this chain).
- Print each L4 pin seat's `source_pin.instrument` at the tip, as `y1-rows` did; it must equal BASE's
  (`4e2f1338`, `b4b90f06`, `e8f1a160`, `a8b76b25`, `991b6190`).

**Push:** `arc/s0-gate`. **Report** (`out/s0-gate-report`, at most 300 words): links as +/−; each probe before and
after; the seat instrument print; gate; Rows closed; Rows to file; Symptoms.
