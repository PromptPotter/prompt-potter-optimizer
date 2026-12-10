# g4-critical-path: the cold gate's serial chain, and what the suite waits on

**BASE:** `d7601d217` (`arc/fx-night-b`'s green tip, on release/next `e97656ecf`: g3-schedule, t1-tiers-2,
t2-journeys and fx-night-a landed; fx-night-b lands as you work, unchanged).
`common.md` binds you; where it differs, this brief wins.
**SPEC:** a desk measurement on 12-10 (16 cores, ~6 GB free, every gate cache deleted before each run) of `main`
`2e20fbf5b` (before every gate and test chain) against release/next `e97656ecf`. **The cold full gate did not get
faster: 898 s → 882 s.** The suite alone got slower: `gate.py --only pytest` 343 s → 361 s, peak 417 → 440 MB.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** ship the root, never the patch. No new dependency, and the suite stays one process (no xdist).

## What the cold run showed (release/next)
- **The critical path is serial:** `offline-run` @6→417 s, then `journeys` @417→736 s, then `playwright`
  @736→882 s.
- `journeys` builds the `--controlled` entry (`graph.py`'s comment: "one it lacks … is built through the pool").
  Main built that entry in parallel, as `offline-run-controlled` (296 s). T2 moved ~300 s onto the chain.
- Playwright starts only when `journeys` ends, because `journeys` reserves `OFFLINE_RUN_CAP_MB` (2,282) while
  peaking at 650 MB. `served-values` reserves the same cap (204 MB peak); that is the filed G3 row.
- pytest runs 660 s beside the others, against 361 s alone. Alone it reads 0.52 cpu/wall, so half its wall is
  spent waiting, not computing.

## Links
1. **Every entry a leg reader judges is built by `offline-run`'s pool**, the controlled entry included, so
   `journeys` only judges. Give each of `journeys` and `served-values` a cap from its own measured peak, never
   `offline-run`'s. Prove it: one cold full gate on the desk shape (`gate.py`, empty `.gate_cache`). Report the
   critical path before and after, check by check (`@start`, wall).
2. **What the suite waits on.**
   - Run `pytest --durations=40` at BASE and at `2e20fbf5b`, and name the 40 slowest facts and fixtures, each with
     what it waits on (a child process, a world run, disk, a lock).
   - Name the cause of the 343 → 361 s and 417 → 440 MB rise (the tier filing's session-scoped worlds are the
     filed suspect: `tests/CLAUDE.md` § The world, and the § 14 memory row).
   - Cut the waiting at its root: a world run shared where several facts read it, a child process the fact does
     not need, a fixture scope that holds what it no longer needs. Never a fact deleted for time, and never a
     fact weakened.
3. **`offline_run.py` files its legs in the clone's `.gate_cache`, even with `PROMPTPOTTER_HOME` set**, so
   `--against <home>` reads "no base" for every leg once the store evicts them (fx-night-b's symptom). Root: a
   base home's legs are its own, or `--against` names a base the store keeps.

## Owns
`scripts/gatehouse/`, `scripts/offline_run.py`, `scripts/processes.py`, `tests/conftest.py`, `tests/edges/conftest.py`,
`tests/world.py` and the test files whose fixtures or facts link 2 reshapes, `tests/journeys/conftest.py`,
`docs/developer/offline-run.md`, `tests/CLAUDE.md` § The world and § Budget, and the § 14 rows these close or file.
Never touch `promptpotter/`.

## Proof
- `gate.py --changed` per link, and the full gate once at the tip.
- equals-main: every leg UNMOVED and digests equal (no production change).
- Report the cold full gate's wall and critical path at BASE and at the tip, on the same box, back to back,
  each cache-cold. Also report `gate.py --only pytest` and its peak at BASE and tip, and the 10 slowest facts
  before and after.

**Push:** `arc/g4-critical-path`. **Report** (`out/g4-critical-path-report`, ≤400 words): links as +/−; the
measurements; Rows closed; Rows to file; Symptoms.
