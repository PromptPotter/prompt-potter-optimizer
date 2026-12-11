# start-in-the-run: a run declares its own stop from its START on, so no interrupt past START is unsaid

**BASE:** `32ca67513` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** `common.md` says any data may be
wiped. It may NOT (operator, 12-04): a reshape ships ONE step in `application/maintenance/steps.py::STEPS`, a pure
translator; a file it cannot translate refuses the landing, named; never a wipe. `gate.py --against` takes a revision.
**Keys: NONE is expected to move.** Landing `302cc7149db54116` moves only under verdict B below (a new box-line
arm). **Potter `e843554d9d68b483` UNMOVED, with every leg's requests and decisions,** under either verdict: a paid
re-seat runs at it, and a moved potter key is a bug, never a regeneration. Also UNMOVED: capo `b28bfb4ad5688889`,
capo-pobb `e1cd3ed1d93ef0a7`, gepa `4dd4920690d2fdbd`, levi `39d9729c161ad457`, estimator `3f9308d1ccaa0e83`,
`WORLD` `5`. No file under `optimizers/` is yours; **every leg runs through `entry.py::run_job`**, so the proof
that its trace is equal is the chain's main risk, not a formality.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `code-debt-cleanup.md:482–484` (**An interrupt after START and before the cycle is entered is reported
  nowhere**, filed by opening-exit): "the box lines cannot tell 'entered' from 'started', so `JobRegistry.release`
  stamps nothing there. Root: the cycle's entry is a line."
- The rule it names: `registry.py::_end` (:317–331) answers `None if job.started_at is not None and
  launch_interrupted(ended) else job.hop` (:331): past START an interrupt is "the runner's to declare"
  (`release`'s docstring :307–311), and `Opening.__exit__` (`opening.py:49–70`) stamps only a cycle it is handed.

## Where the plan is wrong
- **The row's root does not close its re-test.** The run's own stop region is `entry.py::run_optimization`'s
  inner `try` (:302–306: `open_launch` under `except (*RUN_STOPS, KeyboardInterrupt, asyncio.CancelledError)` →
  `close_cycle`). `run_job` (:334–351) files START at :349 (`_start` → `Opening.start`, `opening.py:83–88`),
  enters the cycle at :350 (`enter_cycle`, `open_cycle.py:108–139`) and reaches that `try` only at :351. A box
  line filed at entry tells release "entered", and an interrupt between that line and the `try` is unsaid
  exactly as today: the hole moves one statement, it does not close.
- **The cycle's entry already IS a line:** `enter_cycle` appends `RunPhaseRecord(state=Running())`
  (`open_cycle.py:128`) to the cycle's own ledger. A box line beside it is the same fact filed twice.
- **So the root is the region, not a line:** the runner can declare its own stop only where it holds an
  `EnteredCycle`; START should be taken where it does, inside the region whose `except` declares.
- **The naive swap opens a new hole. Do not ship it unproven.** Entering first and STARTing second leaves a
  cycle that reads `Running` if START itself raises a non-interrupt (`Opening.start`'s "job … is gone before its
  START", :87): `_end` reads `started_at is None and not launch_interrupted` (:324) as a refusal and answers no
  cycle to stamp, and `run_optimization`'s `except` does not catch a `RuntimeError`. Today that raise falls
  before entry and leaves the cycle as it stood.
- **A thread outlives its cancel.** START and entry both run under `asyncio.to_thread` (:349–350): a
  `CancelledError` surfaces at the `await` while the thread goes on to file its line or append `Running`. The
  table below must say what each window reads when the thread finishes after the release.

## Links
**Doors:** `run_job` is the one run of a held job (callers: `presentation/cli/commands/launch.py:143`,
`embedded_run.py:125, :147`, `worker.py:41`, `inner/spawn.py:275`); the other START is a scoring pass's
(`admission.py:451`, `opening.start()` with no cycle run: read it, it holds no `enter_cycle`). All five entry
points reach both through `application/`: parity is by construction if no caller's signature moves. No route,
served shape or generated file moves under verdict A.

### 0. The table, as edge facts (one commit: facts only, each asserting what BASE reads)
Rows: the window a raise falls in, by statement of `run_job`/`run_optimization`: landed, before `_start`; inside
`_start` before the line; START filed, before `enter_cycle`; inside `enter_cycle` before :128; `Running`
appended, before the `try` at :302; inside the `try`. Columns: an interrupt (`launch_interrupted`,
`registry.py:75`), a `RUN_STOPS` raise (`run_stop.py:41`), any other raise. Each cell: the job's END line (its
`refusal`), what the cycle's `run_state` reads, whether `EnteredCycle.release` ran. Mark every cell that reads
neither a refusal nor a stop, and every cell that leaves a cycle `Running` under an ended job. opening-exit
wrote this table's coarser form (`opening-exit.md:60–72`): reuse its facts (`tests/edges/test_cycle_holds.py`,
`test_admission_races.py`, `test_host_tasks.py`), add only the cells it did not split.

### 1. The verdict, then the build [A: no key · B: landing key, one step]
Write the verdict in the report before the build, with the table's marked cells counted BASE → target 0.
- **A (expected): the region opens at START.** One `try` holds START, the launch scope and the run; its
  `except` and `finally` are the ones `run_optimization` has (:304–306, :313–315). The cycle is entered before
  that region opens, and a raise between entry and the region is declared by the exit off the job's lines
  (`started_at is None`), which `_end` already answers with the cycle for an interrupt (:331) and must answer
  for the non-interrupt cell named above without filing a refusal the cycle then contradicts. `_end`'s rule
  stays ONE expression over the job's lines; if it needs the cycle's ledger to decide, that is verdict B's
  evidence, so stop and write B.
- **B (only if A's table keeps an unsaid cell): `entered` is a box line.** One `JobEntered` arm between
  `JobStarted` and `JobEnded` (`records/box.py:81–93`), its `LAUNCH_MOVES` row (`domain/job.py:87–91`), filed by
  `enter_cycle`'s caller under the gate. **The step translates nothing, refuses nothing and guesses nothing:**
  an old log's started job has no `entered` line, so its entry reads UNKNOWN, never "not entered" and never
  "entered" (a started job with no END can stand on an old log: row § 06 "A faulted job is never filed ended";
  and `box-lines` turns the landing's blanket live-job refusal, `landing.py:750–752`, into a read of reach). The
  release rule for such a job is today's. A fact holds that. Composes after `box-lines`' translator in the merge.
- **Either way the row's re-test is a fact:** an interrupt after START and before the run's region reads as a
  pause on the cycle, from the CLI's `run_job` and from an inner seat's (`inner/spawn.py:275`).
- **Holders:** `runner/entry.py:292–351` (`run_optimization`, `_start`, `run_job`); `registry.py:306–331`
  (`release`, `_end`); `opening.py:49–70, :83–88`; `open_cycle.py:108–139` (read; edit only if entry and START
  share a gate); the five `run_job` callers (no edit expected); under B also `records/box.py`, `domain/job.py`,
  `holders.py:27–41`, `steps.py::STEPS`, `landing_key.json`, `data-root.generated.json`.
- **Probe:** the table's unsaid cells, counted at BASE (link 0) → 0; `git grep -c "asyncio.to_thread" --
  promptpotter/application/runner/entry.py` 4 → no higher; the row's re-test.

## Owns
`runner/entry.py::{run_optimization, _start, run_job}`; `registry.py::{release, _end}`;
`opening.py::Opening.{__exit__, start}`. **Shared files** (edit only your defs):
- `application/jobs/registry.py`: `request_slot` and `create` are `box-lines`' (their `workspace` parameter).
- `domain/records/box.py`, `infrastructure/holders.py`, `infrastructure/data_root.py`: `box-lines`'; yours only
  under B, and then one arm and its `told_line` / `moved` clause, by def.
- `runner/entry.py`: `_cut_rebase_fork`, `_run_line`, `open_line`, `close_cycle`'s body: read, no edit.
- `steps.py::STEPS`, `landing_key.json`, generated files, `scripts/complexity_ledger.py`: every chain's; under B
  append your own step and regenerate for your own proof; the merge chain (`key-window-3`) re-does them once.
**Never touch:** every file under `application/optimizers/**`; `bench/fork.py`, `initialization/mint.py`,
`jobs/launcher/admission.py`, `jobs/launcher/held.py`, `stages.py` (the `LaunchRequest`/`Launched` decision is
the operator's); `maintenance/reset.py`, `maintenance/landing.py`, `outbound.py` (`box-lines`);
`scripts/build_specs.py`, `optimizer_contract.py` (`landing-key-members`); `store/io.py`, `store/read_model.py`
(`checkpoint-frames-bounded`, in flight); any `pytestmark` line or `conftest.py` fixture
(`tests-ask-what-they-read`); every `webapp/` file.

## Proof
- **Per link:** its probe and `gate.py --changed`; the surface ledger, none raised without its reason.
- **At the tip:** the full gate, then `gate.py --against 32ca67513`: **every leg's requests and decisions
  UNMOVED; potter and all five other values and `WORLD` UNMOVED.** Print them. A moved decision here means the
  order of START and entry reached a leg's trace: find which record, do not regenerate.
- **Under B:** the step's fact; `land-data --dry-run` on a copied BASE home walks one step, refuses nothing.
- **Docs, same commit:** `code-debt-cleanup.md:482–484` closed (or cut to its open half, said);
  `application/CLAUDE.md`'s jobs lines and `release`'s docstring where the rule is restated. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- A START or an entry whose `await` was cancelled still files from its thread, after the job's END.
- `enter_cycle` voids the inbox and saves the active pointer (`open_cycle.py:132–134`) before any START.
- `_start` reads the run's mode before START "first" (:328–331): a mode read that raises is a pre-START refusal.
- `Opening.__exit__` turns a failed stop stamp into a note (:66; row § 06 "A failed claim stamp is swallowed").
- `release` answers a cycle and `Opening.__exit__` decides again with `stop != self.fork` (:58).

## Next pass (by def)
1. **A scoring pass's START** (`admission.py:451`) has no run region at all: what an interrupt past it reads.
2. **The stamp fault on the END line** (row § 06): a `JobEnded` field, with the next box-line key move.

**Push:** `arc/start-in-the-run`. **Report** (`out/start-in-the-run-report`, ≤400 words): the verdict (A or B)
and the cell that decided it, first; the table's unsaid cells BASE → tip; links +added/−deleted; under B the
step and the landing key old → new; all six behaviour values and `WORLD`, unmoved; gate and `--against`; Rows;
Symptoms.
