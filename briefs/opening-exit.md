# opening-exit: "does this raise end an admitted run" is the registry's one rule, on the job's lines; the exit is a release by job id

**BASE:** `8a8925e17` (release/next `4b0b7c78a` plus the window-c / knobs-model-4 landing; base on it once it is
`origin/release/next`). Every file:line and count was read there; recount at BASE. `common.md` binds you; where it
differs, this brief wins. **It differs on data:** a reshape ships ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator from the shapes the key it leaves wrote; a file it
cannot translate refuses the landing, named; NEVER a wipe (operator, 12-04). This chain ships none.
`gate.py --against` takes a revision.
**Keys:** NO behaviour key moves: no file under `optimizers/**`, the toolkit or `variation/` is yours
(`offline_run.py::unrun` :2135). At BASE: potter `8a4054bdd07e414c`, capo `a8a298a7d73a54ab`, capo-pobb
`c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`.
**Landing key `973c27ee2973b68d` stays:** every fact the rule reads is a box line that exists (LAND's `hop`,
START's `at`, a CLAIM's or an adoption's `producer_id`, QUEUED). A link that needs a new box line or a field on
one (`domain/records/box.py`, a SURVIVOR) moves the key: it stops and is named. **Named value move (link 1):**
which stop a cycle files for a raise in three windows; no leg is expected to raise there, and `--against` names
any decision that moves. A key that moves all the same is a failed proof: stop, never regenerate.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- carriers-go left `Opening` "the exit alone", holding three process facts and a snapshot. Its rows
  (`code-debt-cleanup.md:546–551`, `:558–560`) name the root: the exit holds a job id; the rule reads the lines.
- `backbone-v2.md:81`: what a detached run needs is a job id. The exit is the last holder of more.
- Root CLAUDE.md § Working: a state the system can enter but not report is the costliest bug here. The rule
  decided twice leaves such states between its two halves (link 1's table).

## Where the plan is wrong
- **"Read it off START" is one window short.** START is filed at `entry.py:335`, BEFORE `enter_cycle` (:356;
  carriers-go's clock move, which stays); `_running` is set after it (:358). In between, a raise that is no
  interrupt ends the job with no refusal (`registry.py:323`: it started) and stamps no cycle (`Opening.of` leaves
  `_stamps` unset): said nowhere. PLAUSIBLE, read not run.
- **The comment that keeps that window unstamped is stale** (`entry.py:347–348`, "whose own producer may still
  be running it"): `enter_cycle` says the job's claim holds the cycle (`open_cycle.py:114`). Prove which side.
- **`_stamps` is `Job.hop` at every `owns` site but two:** `mint.py:454` (before the cycle's ledger exists and
  before its LAND, :484–486) and `run_job` (none, on purpose). And after an in-run fork it is the wrong cycle:
  `running_on` is called once (:358) while `cut_run_fork` lands the job on the fork (`bench/fork.py:220`), so a
  late raise stamps the parent the cut already ended. PLAUSIBLE.
- **Neither row names `_handed`**, the third process fact (`opening.py:40, 58, 123–125`) and a second mechanism
  beside `pop_all` (the module's own docstring, :1–2).
- **`Opening.job`'s snapshot is load-bearing at the queue:** "queued, as its ask answered" decides whether this
  process holds the run (`stages.py:279, 288, 396–401`, `launching.py:184`, `admission.py:181–186`). A fresh read
  there races `JobRegistry.promote` (:199). The as-asked `Job` is the ask's ANSWER (`Asked.jobs`, :146).
- **"An id alone" keeps its registry:** the admission gate re-enters per registry INSTANCE (row :527–531);
  `land_admitted` runs under `opening.job_registry.admission_gate()` (`mint.py:485`, `stages.py:328`) and moves
  the job on the same instance. The exit holds `stores`, that registry, a job id, and `fork`.
- **"Nine test sites reach `admit_job`":** nine in seven files holds; four reach `admit_job` alone
  (`conftest.py:174`, `test_account_spend.py:529`, `test_admission_races.py:73`, `test_ceiling_admission.py:418`),
  five drive the exit (`test_admission_holds.py:639`, `test_admission_races.py:333, 365`,
  `test_cycle_holds.py:219`, `test_host_tasks.py:201`). The door serves the four.
- **Not yours (the operator's pending call):** `LaunchRequest`, `Launched`, the mint in the job's process, and
  the row "A held job has no exit between its dispatch's answer and `job_cycle`" (:552–555).

## Links (one commit each)
**Doors:** every job is asked at `admission.py::request_jobs` and run at `entry.py::run_job`, from all five entry
points, a scoring pass, a paid call and an L4 seat alike; the rule lands below them once. No route, served shape
or generated file moves: regenerate types and specs and expect no diff.

### 1. One rule, in the registry, on the job's lines [no key; named value move]
- **Wrong:** `JobRegistry._end` (`registry.py:316–328`) decides "refused" off `started_at` and answers a bool;
  `Opening.__exit__` (`opening.py:63–68`) decides again off `_stamps` and `_running`.
- **First, write the table as edge facts (stop where a cell cannot be told from the lines):** rows are the
  window a raise falls in (asked; admitted, no hop; landed, no START; started, not entered; running; moved onto
  a fork); columns an interrupt (`launch_interrupted`), a `CampaignRefusedError`, any other raise; each cell
  what the job's END line and the cycle's `run_state` read at BASE, per door that reaches it (`request_jobs`'
  own stack, `admit_and_hold`, `mint.py::_minted`, `held.py::spawn_job`, `launching.py::_held_fork`,
  `stages.py::job_cycle`, `run_job`, `embedded_run.py:157`, `paid_pass`, `paid_call`). Mark each cell that reads
  neither a refusal nor a stop.
- **The decision:** `JobRegistry.release(job_id, ended)` answers the cycle whose stop the raise declares
  (`Job.hop`) or none, one rule over LAND, START, QUEUED and the raise; the exit declares on what it is handed.
  `_stamps`, `_running`, `owns` and `running_on` go. Expected to move, each a named move with its fact: (a)
  started, not entered, a raise: nothing → the cycle's stop; (b) `run_job`'s landed, not started interrupt
  (:349–355): nothing → the pause every other door's exit files there; (c) a raise after an in-run fork: the
  parent → the fork. A fourth moved cell stops the link.
- **The traps:** a torn mint (`mint.py:454`, a raise before LAND) reads no hop off the lines: its cell must read
  as today to the sweep and `destroying`. A withdrawn fork is never stamped first (`cleanup_stub_fork_if_empty`
  keeps a stamped child; row :502–506's second half, closed here). A stamp fault still rides the raise as a note
  (:70–76): row :522–526 wants it on the END line, which is a box field: not here.
- **Holders:** `registry.py:306–328`; `opening.py:26–40, 57–78, 107–121`; `entry.py:345–359`;
  `admission.py:285`; `mint.py:454`; `held.py:20`; `embedded_run.py:157`; `tests/edges/test_host_tasks.py:202`,
  `test_admission_races.py:326–365`, `test_admission_holds.py:639`, `test_cycle_holds.py:219`.
- **Probe:** `git grep -cE "_running|_stamps" -- promptpotter/application/jobs/launcher/opening.py` 8 → 0 (the
  row's re-test); `git grep -cE "\.(owns|running_on)\(" -- 'promptpotter/*.py' 'tests/*.py'` 7 in 7 → 0; the
  table's unreported cells, counted at BASE → 0.

### 2. The exit is a release by job id [no key]
- **Wrong:** `Opening.job` (`opening.py:35`) is the `Job` as admitted, `current` (:93–98) its fresh read beside
  it, `granted` (:100–105) a third; `_handed` remembers what the box log says (another producer adopted the job,
  `registry.py:284–292`; or it waits queued for its own process).
- **The decision:** the exit holds the id; every state read is `JobRegistry.get`'s under the gate its caller
  holds; `current` goes, `job` with it. "As asked" is read off the ask's answer where a decision needs it (the
  queue sites above). The rule of link 1 releases nothing for a job this producer does not hold
  (`Job.producer_id` against `registry.py::_producer`), so `hand_off` goes.
- **First, prove per `hand_off` site** (`stages.py:401`, `held.py:35`, `conftest.py:245`) that its fact is on a
  line when its exit could run. Where one is not, `_handed` stays for it, said: never add a line.
- **The trap:** `launched` (`stages.py:293–299`) exits every arm when a later arm's spawn fails; the adopted
  ones must stay their own process's.
- **Holders:** `opening.py:26–52, 93–125`; `admission.py:141–147, 181–186, 263, 282, 294–295, 352–355,
  444–445`; `stages.py:269, 279–280, 288, 300, 342, 359, 385, 396–401`; `launching.py:184, 320–323`;
  `entry.py:332–336`; `held.py:20–35`; `tests/edges/conftest.py:239–245`, `identity_world.py:71`, the nine sites.
- **Probe:** `git grep -cE "opening\.job\b|\.current\b|self\.job\b" -- promptpotter/application/jobs
  promptpotter/application/initialization promptpotter/application/commands promptpotter/application/runner`
  16 in 5 → 0; `git grep -cE "_handed|hand_off\(" -- 'promptpotter/*.py' 'tests/*.py'` 11 in 8 → 0 (or the
  kept site, named).

### 3. A test asks at the door [no key]
- **Wrong:** four facts build a job and an `Opening` by hand to reach `admit_job`, beside the door.
- **The decision:** those four ask `request_jobs(asks=…)`; the five that drive the exit open it by id, as
  `Opening.of` does. A fact that needs a state the door cannot produce says so and stays, named.
- **Probe:** `git grep -cE "\bOpening\(" -- 'tests/*.py'` 9 in 7 → 0; `git grep -cE "admit_job\(" --
  'tests/*.py'` 5 in 4 → 1 or fewer, each named.

## Owns
The defs and holders above. **Shared files** (edit only your defs):
- `runner/entry.py`: yours `_start` and `run_job` (:332–359). `fork-ask` has `_cut_rebase_fork` (:191–216).
- `bench/fork.py`: read `cut_run_fork`'s job, claim and `land_job` lines (:194–223) as they stand; `fork-ask`
  edits its signature. A need to edit there stops the link.
- `initialization/mint.py`: yours :454 and :484–486 in `_minted`. `inner/spawn.py`: `_open_seat` (:245–257)
  pushes the exit and reads `opening.job_id`; expect no edit. `replayed-cell` has `_cell_transcript`.
- `initialization/stages.py`: yours the `.job` reads in `launches`, `withdraw`, `launched`, `hold`, `job_cycle`,
  `admit`. `LaunchRequest`'s fields, `Launched`, `ForkAsk`, `stand` and `minted` stand.
**Never touch:** `domain/fork.py`, `domain/records/lineage.py`, `escalation.py`, `bench/resume.py` (`fork-ask`);
`maintenance/steps.py`, `landing_key.json`, `domain/records/box.py`'s lines, `domain/job.py::Job`'s fields;
`application/optimizers/**`, `optimizer_manifest.py`, `race.py`, the knob models, `domain/pipeline_schema.py`,
`potter/dispatch/bundle.py`, `l4/cells.py`, `archive_queries.py` (`kind-row`, `accept-knobs`, `node-document`,
`replayed-cell`); `worker.py`, `dispatcher.py::act_claimed`, `Opening.fork` and `take_fork`,
`withdraw_fork`'s body.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges` and `piece_edges` by pair, none raised (the
  rule sits in `jobs/registry.py`, which `opening.py` already imports); the surface ledger, no row raised.
- **At the tip:** the full gate, then `gate.py --against 8a8925e17`: every key, fingerprint, the estimator,
  `WORLD` and each leg's decisions and LLM requests UNMOVED; a moved stop named by leg and by table cell.
- **No step:** `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE home names nothing.
- **Docs, same commit:** `opening.py`'s docstrings; `application/CLAUDE.md:60–61` where it words the exit;
  `code-debt-cleanup.md:546–551` and `:558–560` (closed), `:502–506` (cut to its open half). No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `Opening.granted` raises on a job read before its admission (:103–105): a read standing in for a state check.
- `release_run` (:128–132) closes a hold beside `JobRegistry.release`: two writes for one ending.
- `conftest.py:244–245` releases a job, then hands it off: the second is already a no-op.
- `_pass_started` (`admission.py:435–446`) and `entry.py::_start` each file START: two sites for one move.
- `withdraw` drops a refused stub delete (row :518–521); `machine-status` names a faulted job (row :540–542).

## Next pass (by def)
1. **The request goes: every mint runs in its job's process** [operator's decision; no key]: carriers-go § Next
   pass 1, unchanged; it closes the row at :552–555 and `Launched.exits` (:556–557).
2. **A stamp's fault rides the END line** [landing key: a box field, one step]: row :522–526.
3. **`Opening.fork` on a line** [landing key]: only if an offshoot's "minted, not taken" is ever filed.

**Push:** `arc/opening-exit`. **Report** (`out/opening-exit-report`, ≤400 words): links +added/−deleted; probes
before → after; link 1's table (cells at BASE, cells moved, each with its fact) and which side of the stale
comment held; link 2's `hand_off` sort; every key and digest unmoved (or named); the landing key; gate and
`--against`; Rows; Symptoms.
