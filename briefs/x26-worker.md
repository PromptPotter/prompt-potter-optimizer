# x26-worker: one worker entry; a detached run needs only its job id (backbone v2, wave 4)

**BASE:** `29905fe3a` = release/next with x25-boxlog and x25-limits landed. `common.md` binds you; where it differs, this
brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `docs/specs/backbone-v2.md` § How it lands, wave 4;
- `git show origin/brief/wave-5:briefs/RECON-backbone.md`: § 1, the wave 4 rows; § 3 "B2 WORKER"; § 5, symptoms 3
  and 4;
- the ledger row **"A launch kind's ack effect is spelled at every launch handler"**.

The box log has landed, but only a queued launch's line carries its command id. x25-boxlog cut the rest because
`admission.py::admit` and `commands/launching.py` were outside its Owns. Link 2 needs every launch line to carry its
command id, so do that first; `admission.py` is yours here.

**Owns:**
- `runner/entry.py`, `initialization/stages.py` and `jobs/launcher/held.py`;
- `queued_launch.py`, `jobs/spawning.py` and `commands/launching.py`;
- `command_events.py::QueuedLaunch` and `commands/dispatcher.py::Applier`;
- `application/jobs/launcher/admission.py`, for the command id on the launch line only;
- `bench/fork.py`, `domain/fork.py`, `opening.py::ForkCut` and `embedded_run.py`.

**Beside you:** x26-lease owns `opening.py::refuse_taken_cycle` and `slotless_opening`, and `holders.py`. `opening.py`
is the shared file, fenced at the def.

## Links

1. **The fact, red at base** (`tests/test_world_edges.py`): the worker module, started with only a job id, runs the
   admitted launch (today `JobSpec.model_validate_json` refuses it). A promoted queued launch enters by the same
   module.
2. **One worker entry.**
   - Every `JobSpec` field moves to its filed home: hop on the job; who asked and the run mode on the launch's
     command; the admitted budget and the share on the book; the standing axes and the round allowance on the
     cycle's `StandingBudgetRecord`; the roots are the install's.
   - Then `JobSpec`, `LaunchedAs`, `QueuedLaunch` and `HeldLaunch` go, as do the second `__main__` and the
     `run_watched` / `run_held` / `run_job` / `_run_opened` quartet. One run entry remains.
3. **Forks as two records.** The two-phase `ForkCut` and `launching.py::parse_cycle_start` fold onto the existing
   `CycleMintedRecord` / `CycleSupersededRecord`.
4. **The launch ack effect.** `Applier` defaults the effect for a launch kind, so
   `git grep -c "effect_fn=_launched_effect" -- promptpotter` is 0. Close the row.
5. **Cleanup faults** (symptom 4): an undeclared stop in `Opening.__exit__` and a kept fork stub in
   `ForkCut.withdraw` each land as a reported state, not an exception note, if links 2 and 3 left them standing.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- Five entry points (CLI, `/potter-run`, `embedded_run`, REST, webapp) launch through the one entry: name the test
  for each.
- `gate.py --changed` per link; the full gate once at the tip.
- **Wipe:** queued asks only, if their shape moves. Name it.

**Push:** `arc/x26-worker`. Your **report** (`out/x26-worker-report`, at most 250 words) covers:
- the links, as +/−;
- the fact;
- the five doors;
- the wipe;
- the gate's result;
- Rows to file;
- Symptoms.
