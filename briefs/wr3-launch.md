# wr3-launch: a launch is three stages, request, admission and opening (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr3-shared.md`.

**Why.** wr2-launch made the gate one per ask and the holds one door. Six stage types still stand where a launch
has three stages. Read wr2-launch's report (`origin/out/wr2-launch-report:report.md`), § "Rows to file".

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `initialization/open_cycle.py::Admitted`, `::Launched`, `::HeldRun`;
- `initialization/group.py::AdmittedHeadToHead`, `::HeadToHeadLaunched`;
- `jobs/launcher/held.py::HeldLaunch`.
`JobSpec` (the wire form) and `domain/job.py::LaunchedAs` (the survivor queued-launch shape) stand. State it.

**The collapse.**
- **One admission type.** A head-to-head admits its arms as one admission of N, as a single run is one of 1.
- **One opened launch.** `HeldRun` merges into `HeldLaunch`. The type moves to `initialization/`, because `held.py`
  is A2 and cannot name `Session`. The session is optional until it opens, and every `.session`/`.cycle` read (≈15:
  `runner/entry.py`, `cli/commands/launch.py`, `inner/spawn.py`, `group.py`, factories, tests) reads it.
- **One answer.** `Launched` and `HeadToHeadLaunched` become one answer of N arms.
- **The re-test:** `git grep -cE "class (Admitted|Launched|HeldRun|HeldLaunch|AdmittedHeadToHead|HeadToHeadLaunched)\b"
  -- promptpotter` goes from 6 to 3.

**Also close the bug** **The close presumes a wired run** (§ 03). `entry.py::declare_run_stop` asserts
`run_limits`, so a Ctrl+C at `open_launch`'s first await (`refresh_rates`, before `declare_run_wiring`) raises
`AssertionError`. Fix the root: the wiring is declared before the first await, or the stop needs no limits. Its
re-test is a Ctrl+C at `refresh_rates`: the run exits 130, paused. Put that in the offline world if a door fits.

Close these rows: **A launch is six stage types where three stages fit** and **The close presumes a wired run**.

**Data.** `job` and `queued launch` are SURVIVOR rows: their bytes stay unmoved. If a survivor must move, stop and
report. No re-key. Decisions and requests are unmoved on every leg.

**Owns:**
- `initialization/{open_cycle,group,mint}.py`, `jobs/launcher/{held,admission,opening}.py`;
- `commands/launching.py`, `embedded_run.py`, `jobs/queued_launch.py`, `inner/spawn.py`;
- `cli/commands/launch.py`, `presentation/api/routers/` launch routes;
- `runner/entry.py`: wr3-shared's region;
- the launch factories in `tests/`.

**Done when:**
- every item is accounted for;
- the re-tests hold;
- every leg is unmoved;
- package lines are measured;
- the full gate is green.
