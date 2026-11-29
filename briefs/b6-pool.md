# b6-pool: the offline run imports once (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `935d07f6f`. b5-node, b5-refusal2 and b6-gate run beside you; b6-gate owns
`scripts/gate.py`.

**Why.** `scripts/offline_run.py`'s `run_child` (inside `main`) starts a fresh interpreter per leg, about 60 per run.
Each pays the full import: 1.9 s quiet, up to 15 s on a loaded desk. The offline run is the gate's longest check.

**The home already re-points in one process.**
- `config/paths.py::user_data_root` reads `PROMPTPOTTER_HOME` on every call, and `_long_root` is an `lru_cache`
  keyed by that value.
- `tests/world.py` re-points the home per world with `setenv` (lines 139 and 426).
- So a worker that runs legs one after another can re-point per leg with the same mechanism. Add no new one.
- Other process state may leak between legs: `send_pacing` (`tests/world.py` clears it), settings, and module
  caches. Find each by the falsifier below, and reset it the way `tests/world.py` does.
- If a leg needs a package change to stop leaking, stop and report the def and the line.

**One link, one commit.**
- `run_child` feeds a pool of long-lived workers. Its size is `scripts/processes.py::RamBudget.offline_run_children`.
- Each worker imports once and takes legs from a queue.
- `run_terminal`'s legs keep a process of their own: a real CLI under Ctrl+C is their fact.

**The falsifier.**
- Build a home at BASE with the old code.
- Run the new code with `PROMPTPOTTER_HOME=<new home> scripts/offline_run.py --against <old home>`. Every leg,
  derived files included, must be UNMOVED.
- Then `--digests` alone, as a separate call: all six equal.
- Report the wall clock and the process count, before and after, on the same machine.

**Old code reaches 0 by def:** the per-leg interpreter spawn for every leg but `run_terminal`'s.

**Data.** None. Every leg and the six digests are unmoved.

**Owns:**
- `scripts/offline_run.py::{run_child,child_env,run_child_leg}` and `main`'s spawn block;
- `scripts/processes.py::RamBudget`;
- `docs/developer/offline-run.md`'s process lines.

**Not yours:** the leg bodies and what they assert; `scripts/gate.py`; `promptpotter/`.

**Done when:**
- The process count is at most the pool size plus `run_terminal`'s legs.
- Every leg is UNMOVED and the digests are equal.
- The full gate is green.
