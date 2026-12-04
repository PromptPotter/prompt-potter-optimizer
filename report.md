# x26-worker — one worker entry

Base `29905fe3a` (origin/main dated Thu Dec 3 16:18 2026). Tip `4ace4210b` on `arc/x26-worker`. promptpotter net, base→tip: +275/−353.

**Links**
- 1+2 `4ace4210b` +261/−339. The fact ships in the same commit as the worker it proves.
  - `worker.py::work(job_id)` is the only entry for a job's process.
  - Gone: `JobSpec`, `LaunchedAs`, `QueuedLaunch`, the second `__main__`, `run_watched`, `run_job` and `_run_opened`; `run_held` is the one run entry.
  - Re-test counts (lines/files): JobSpec 9/3→0, LaunchedAs 9/3→0, QueuedLaunch 15/5→0, run_watched/run_job/_run_opened→0.
  - **`HeldLaunch` stays** (25/6). It is now the value `run_held` takes, not a second carrier.
- 3: **cut, not built.** `ForkCut` is also held by `bench/resume.py` and `initialization/open_cycle.py`, neither in Owns. ForkCut is 23/7 and parse_cycle_start 6/3, both unchanged.
- 4 `8cba0ad16` +15/−15: `effect_fn=_launched_effect` count 5→0. Ledger row closed.
- 5: no change. A failed stop-stamp still files the job's refusal on its ended line, which the cycle reads as `refused_with`. A kept stub is listed by `deletable_stubs`. Both states are already reported; only the detail rides as an exception note.

**The fact**: `tests/test_world_edges.py::test_a_job_id_alone_runs_its_launch_held_past_admission_or_promoted_off_the_queue`. It covers three cases: held, promoted off the queue, and a campaign archived past the handoff, which ends refused and released.

**Five doors**:
- CLI and `/potter-run`: `cli/commands/launch.py` → `run_held`, exercised by the offline-run legs.
- embedded_run: every `world.campaign` fact.
- REST: the fact above (the dispatcher door) and `test_security.py::test_a_sweep_whose_promotion_fails_claims_no_launch`.
- webapp: the gate's `playwright` and `walk-world` checks.

**Wipe**: `jobs/box.jsonl`. The line shapes moved: `JobAsked.command`, `JobQueued` keeps only its job id, and `JobAdmitted`/`JobLanded` gain `.granted`. `landing_key.json` was regenerated.

**Gate**: `--changed` green on each link, and the full gate green at the tip (31/31).
**Equals-main**: 59/59 legs UNMOVED (decisions and requests); all digests are identical to the base.

**Decided in-run**: the admitted budget is filed on the job's ADMIT/LAND line (`Job.granted`), not on the book. The book holds only the reserve and the claim's share.

## Rows closed
- **The command id rides only a queued launch's box line**
- **A launch kind's ack effect is spelled at every launch handler**

## Rows to file
- **A fork is a two-phase `ForkCut` beside its records.** `opening.py::ForkCut` and `launching.py::parse_cycle_start` fold onto `CycleMintedRecord`/`CycleSupersededRecord`. This needs `bench/resume.py::resume_with_divergence_check` and `open_cycle.py::onto_fork`, which hold the cut (x26-worker link 3, cut).

## Symptoms
- `opening.py:72`: a failed stop-declare is only an exception note. The suspected root is that the stamp is written outside the release's own write.
- `opening.py:248`: a failed stub withdrawal is only an exception note. The stub stays listed by `deletable_stubs`.
