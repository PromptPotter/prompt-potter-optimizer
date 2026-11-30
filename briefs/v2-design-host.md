# Design: HOST, the box (tree `adfdae41d`, read-only, 2026-11-30)

**The one root.** A launch's standing is one mutable JSON file per job, rewritten in place by `JobRegistry._stamp`, with five side files and four OS locks that each restate part of it. It is a fold with no log. The end state gives the box ONE log; a job, the queue, a refusal, a landing's closure and a cycle's holder are folds of it, and the kernel lock a process holds is the only liveness proof. "Host" here is the box; `application/host_surface.py` (585) is the MCP door of decisions § 0012 and is Control's (fork 5).

## 1. Today (`git grep -cE` over `promptpotter/`, hits / files)

Lines: install 2,676 exact (`maintenance/` 1,815 + `data_root.py` 861); notices 438 exact (`notices` 104, `bulletins` 72, `identity/bulletin_board` 75, `power_notice` 51, `power` 27, `outbound` 109); jobs 2,928 by my list against the critique's 2,910 `[U]` (`jobs/` 3,315 less `holds` 981, `quota` 342, `install_spend` 92; plus `producer_lock` 159, `holders` 137, `run_state` 165, `heartbeat` 98, `health` 403, `queued_launch` 66).

| Fact | Held in | Written by | Read by |
|---|---|---|---|
| a launch's standing | `domain/job.py:120 Job` (13 fields, `state` a property over 5 stamps), `jobs/<id>.json` | `registry.py:496 _persist` (4 calls), through `:231 move` (`LaunchMove\.` 6 / 4: `registry`, `holds.py:388` ADMIT, `opening.py:182` LAND, `entry.py:452` START) and `:285 adopt` | `JobRegistry.attach(` 19 / 15; `in_flight(` 15 / 6 |
| the live set | `jobs/live.json` (`LIVE_JOBS_INDEX` 6 / 3) | `registry.py:436 _index`, inside `_persist` | `registry.py:423 _live` |
| a queued ask | `jobs/queued/<id>.json`, `command_events.py:118 QueuedLaunch(LaunchedAs)` | `registry.py:180 file_ask` (1 caller) | `:208 _claim_head`, `holders.py:88` |
| how a launch ended unsaid | `jobs/refused/<id>.json` (`Refusal`) | `registry.py:324` in `_end` | `refused_path(\|\.refusal(` 10 / 8 |
| an ended job | `jobs/ended/<id>.json` (Fate.RUN) | `_persist`, `:464 reap_orphans` | `:336 launched_by` |
| a periodic step's faults | `jobs/unswept/<step>.json` | `registry.py:394 record_pass` (`reaper.py:85`) | `:383 unswept` (`machine_status`) |
| admission is closed for a landing | `jobs/<LANDING_FILE>` (5 / 3) | `interlock.py:37 close_for` | `:32 landing` |
| the root's landed schema | `jobs/.landed-schema`, `landing.py:542 LandedStamp` | `landing.py:620` | `:634 last_landing`, `:665 _landed` |
| the admission transaction | `interlock.py:22 AdmissionGate`, an OS lock over the jobs dir | `admission_gate(` 24 / 9 | the same sites |
| a process is alive | `jobs/producers/<pid-hex>.lock` (kernel lock), `producer_lock.py:104 this_producer` (6 / 4) | minted on first ask; `Job.producer_id` stamped at create, CLAIM and adopt | `holders.py:71 producer_alive` (3 / 2), `docker_host.py:164`, `reset.py:109` |
| a process started containers | `jobs/producers/<token>.machine` | `docker_host.py:220 claim_machine` (1 caller, `wiring.py:222`) | `:38 machine_producer` (4 / 2), `:160 _dead_producers` |
| a cycle is held | `cycles/<c>/` producer lock and pass lock, beside the ledger's `Hold` claim (`CYCLE_HOLDS`) | two takers: `run_phase_control.py:196 ProducerHold` (2 constructors) and `campaign_store.py:218 declare_ended` | `cycle_held(\|pass_held(` 9 / 5; `holders.py:129 holder_of` (5 / 4); `run_state.py:132` |
| what a spawned process needs | `held.py:28 JobSpec(LaunchedAs)`: 5 paths, an identity, hop, mode, budget, on stdin | `held.py:60 spawn_job`; a second carrier `QueuedLaunch` for `registry.py:192 promote` | two `__main__`s doing adopt, `tell_spawner`, run: `runner/entry.py:460`, `queued_launch.py:59` |
| which files exist, and each one's fate | `data_root.py:669 KINDS` (27 Host rows of `INSTALL_KINDS`; `_SURVIVOR` 24 hits) | one table; imports 20 modules' shapes | `landing.py`, `reset.py`, `scripts/build_specs.py` |
| which home | `store/root.py:11 Root`, `Root.from_env` | `landing.py:670 entry_root` (`land_at_entry(` 6 / 6) | every door |
| bulletins | `identity/bulletin_board.py`, one JSON rewritten whole by 3 defs (`post`, `withdraw`, `dismiss`) | `commands/bulletin_acts.py` (3 handlers) | `application/bulletins.py:33` |
| health | `HealthRecord` appended to the box's workspace ledger (`health.py:345`); fold `_LastProbes` | 1 writer | `health.py:286 standing` (already the spine) |
| operator notices | `outbound.py:65 notify_operator`, an appended file (`notify_operator(` 11 / 5) | 1 writer | `:86 filed_notices` (already a log) |

Money sits inside it: `holds.py:388` appends the job's ADMIT, `holds.py:477 reap_dead_runs` drives `reap_orphans`,
and `opening.py:76` closes the money hold in the job's exit. 48 files import `application.jobs` (98 imports).

## 2. The end state

**The box log**: `jobs/box.jsonl`, SURVIVOR, one `Log[R]` (Control's K2 appender). Accounts' identity log
(`projects/identity.jsonl`) stays its own subject. Events, `domain/records/box.py`:

| Event | Replaces |
|---|---|
| `WorkerOpened(worker, pid, code)` | the token mint; `Job.producer_id` and `Job.code_revision` |
| `LaunchAsked(job, user, principal, workspace, holder, command_id, door, slot \| queued)` | `JobRegistry.create`, `request_slot`, `file_ask`, the queued file |
| `SlotGranted(job)` | `LaunchMove.CLAIM` |
| `LaunchTaken(job, worker)` | `adopt`, the stdout `adopted` handshake |
| `LaunchLanded(job, hop, scoring_pass)` | `LaunchMove.LAND`; the cycle and pass locks (link H6) |
| `LaunchStarted(job)` / `LaunchEnded(job, refusal \| None)` | START and END; the refused file; the ended file |
| `MachineClaimed(worker)` | the `.machine` file |
| `AdmissionClosed(target)` / `StepPassed(step, faults)` | the landing file; the unswept files |
| `BulletinPosted` / `BulletinWithdrawn` (dismissal is the account log's `BulletinDismissed`) | `bulletin_board.py` |

**Fold** (`domain/job.py::BoxState`, pure, snapshotted by `LedgerIndex`): `jobs`, `workers`, `closed_for`, `steps`, `bulletins`. `LAUNCH_MOVES` stays, as the fold's transition table. **Liveness is an input, never a clock:** `BoxState.view(live: frozenset[worker]) -> BoxView`. The port `infrastructure/box.py::live_workers` probes the kernel locks (`workers/<id>.lock`), so a death is read at once by every reader, as today; the sweep appends `LaunchEnded(died)` afterwards, which frees nothing a read had not already derived.

**Commands** (existing `CommandKind` rows): launch asks a slot, withdraw a queued launch, close for landing, post or withdraw a bulletin. Each is `decide(BoxView, payload) -> events`, appended under the log's one lock, which IS the admission gate: a count and its write are one append. **Views**: `machine-status`, the queue, a cycle's holder (`BoxView.holder_of(hop)`), `launched_on(day, user)`, a draft's start stage.

**Workers.** One function `application/worker.py::work(job_id)` at every door. It reads `BoxView.jobs[job_id]`: not landed, it acts the job's command (`LaunchAsked.command_id`), as `queued_launch.py` does today; landed, it runs the cycle. A server launch runs it in a new process (`python -m promptpotter.application.worker <job_id>`, the id the only argument); the CLI's inline run, `embedded_run` and an inner seat call it in the asking process, which is then the worker. A job no worker took is pending, never dead: whatever frees a slot, and the sweep, start a worker for it.

**One owner per fact**: a launch's standing, the queue, slots and capacity, who holds a cycle, which process is alive:
`BoxState`. Which file exists and its fate: `data_root.KINDS`, kept central (the recipe "one row" already holds).
Which home and the environment: `entry_root() -> Install` (`Root` plus the frozen settings), read once.

**Imports, as ladder ranks**: `domain` (events, fold) < `infrastructure/box.py` (the log's door, the lease port, the
spawn port) < `data_root.py` < A2 `jobs/` (the decide handlers, `capacity.py`, `machine_status.py`) < A8
(`worker.py`, `maintenance/`, the sweep). Host imports no Money, no Runs and no store of an account.

## 3. Boundaries (what crosses, as data)

| With | Crosses | Type |
|---|---|---|
| Money | Host tells which jobs live; a hold's id is its job's id. Money's fold reads a hold whose job is not live as released (the expired lease), so no reaper call and no `Release` owed by Host. Host never learns "admitted": `admitted_at` and `LaunchMove.ADMIT` go to Money as `Held(job_id)`. The daily launch COUNT is Host's fold; the limit, the rate buckets (`quota.py`) and `install_spend.py` are Money's | `BoxView.live_jobs: frozenset[str]`, `LaunchEnded`; in: nothing |
| Accounts | Host opens the home; a job names its account, never five paths; `BulletinDismissed` rides the account log, so deleting an account drops it with no Host code | `Install`, `Account` (their A2) |
| Runs | the launch handler's order: `LaunchAsked` (box), then `Held` (account), then the mint and `LaunchLanded`, then the worker's `LaunchStarted`. A crash after any step leaves a job whose worker is dead: ended by the fold, its hold released by Money's read. The run's stop stays the cycle ledger's | `job_id`, `CycleHop`, `BoxView.holder_of` |
| Records | Host owns the table, each piece its row's shape; `archive_maintenance.py` (576) is Records', only filed under `maintenance/` | `data_root.Kind` |
| Control | handlers are rows; `landing.py::complete_registries` (imports the whole stack) is Control's, called by the landing | `CommandKind`, `ReadKind`, `REFUSALS` rows |
| Pipelines | a container carries the worker id as its label; machine slot locks (`backend.py:127`) stay a connector port | `worker: str` |

## 4. The deletions (estimates `[U]`: about +320 / −930 package lines, net about −610)

`registry.py::{_persist,_index,_indexed,_stamp,adopt,file_ask,record_pass,unswept,refusal,_claim_head}` (510 to about 260) · `holders.py::{job_path,queued_path,refused_path,ended_path,read_job,producer_alive,hold_released}` (137 to about 40) · `interlock.py` (59, whole) · `queued_launch.py` (66, whole) · `runner/entry.py::run_job` and its `__main__` (35) · `held.py::{JobSpec,launched_as,stores_of,_adoption}` (63) · `spawning.py::{adopted,tell_spawner}` (19) · `domain/job.py::{LaunchedAs,JOB_ADAPTER,LIVE_JOB_IDS,UNSWEPT_FAULTS,Job.admitted}` (35) · `command_events.py::QueuedLaunch` (10) · `producer_lock.py::{hold_cycle,release_cycle,cycle_held,hold_pass,release_pass,pass_held}` and the claim half of `retire_producer` (64) · `docker_host.py::{_claim_path,machine_producer}` (20) · `migrations/{job_endings,job_hops,job_workspaces}.py` (74) · `identity/bulletin_board.py` (75) · 9 `INSTALL_KINDS` rows to 2 (30) · `holds.py::reap_dead_runs` (Money's file).

## 5. Data

- **Survivors, migrated by one one-shot under the landing** (`migrations/jobs_to_box_log.py`): each `jobs/*.json`
  and `jobs/queued/*.json` becomes its events in `box.jsonl`, in stamp order; `bulletins.json` becomes
  `BulletinPosted` rows, its dismissals `BulletinDismissed` on each account's log. A landing already waits out a
  live job on other code (`close_for_landing`), so no job is mid-run at the rewrite.
- **Wiped (run data)**: `jobs/ended/`, `jobs/refused/`, `jobs/unswept/`, `jobs/live.json` (derived).
- **Retired machine files** (`data_root.RETIRED_KINDS` rows): `producers/*.lock`, `*.machine`, the landing file,
  each cycle's producer and pass lock.
- **Unaffected**: every cycle ledger, the archive, the account logs, the caches, `.env`, `.landed-schema` (it is
  read before any log is proven, so it stays a file).

## 6. The falsifier

- **`tests/test_security.py`**: `test_a_launch_holds_its_cycle_from_the_moment_it_is_accepted_and_a_full_box_queues_it`, `test_a_step_queued_behind_a_running_cycle_runs_in_its_own_process_once_the_slot_frees`, `test_a_reaped_queued_launchs_retry_replays_it_and_its_task_reads_the_jobs_own_ending`, `test_the_reaper_takes_a_producer_only_once_it_no_longer_holds_its_cycle`, `test_one_sweep_reclaims_a_dead_producers_containers_and_then_its_lock`, `test_a_landing_closes_admission_once_no_live_job_runs_other_code_to_all_but_its_target`, `test_a_reset_asks_again_at_its_act_and_never_refills_the_daily_launch_quota`, `test_no_launched_jobs_spec_holds_the_credential_its_caller_came_by`, `test_a_survivors_write_reaches_the_disk_before_it_returns`, the three `test_a_job_v0_8_21_*` (re-pointed at the new migration), `test_only_the_host_posts_a_bulletin_and_a_dismissal_is_its_accounts_alone`.
- **`tests/test_spend.py`**: `test_a_job_retargeted_mid_stamp_is_never_overwritten_by_the_runs_stale_copy`, `test_a_busy_admission_gate_refuses_a_launch_and_never_a_running_jobs_stamp`, `test_a_killed_hold_stays_out_of_a_bursts_spend_while_its_job_holds_and_is_unreported_after`, `test_arms_asked_in_one_tick_are_admitted_whatever_order_their_ids_draw`.
- **Offline run**: every leg `UNMOVED` and `derived UNMOVED` (`gate.py --against base --derived`). The legs that walk this piece: `interrupted/`, `interrupted-twice/` (exit 130, slot released, lease dropped), `resumed/`, `gated/`, `l4/` (slotless inner jobs), `controlled/` (arms admitted in one act), and `proven_homes` (the landing plans what every leg wrote). Digests equal: `estimator` and every `treatment:<optimizer>`; `behaviour_keys.json` unchanged, since no link touches a prompt or a decision.

## 7. The links (each one commit, gate-green, every leg UNMOVED)

| # | Link | Defs that go | Files owned | Done when `git grep -cE … -- promptpotter` is 0 | Diff. | Easier after |
|---|---|---|---|---|---|---|
| H1 | the box log; `Job` is its fold | `_persist`, `_index`, `_indexed`, `read_job`, `job_path`, `ended_path`, the three job migrations | `domain/records/box.py`, `domain/job.py`, `infrastructure/box.py`, `registry.py`, `holders.py`, `data_root.py`, `migrate.py`, `reset.py`, `landing.py` | `JOB_ADAPTER\|LIVE_JOBS_INDEX\|ENDED_JOBS_DIR` | 4 | Control K2 (one appender type) |
| H2 | side files are events | `file_ask`, `queued_path`, `refused_path`, `record_pass`, `unswept`, `AdmissionGate.close_for`, `interlock.py` | `registry.py`, `holders.py`, `interlock.py`, `reaper.py`, `run_state.py`, `config/paths.py` | `REFUSED_JOBS_DIR\|QUEUED_JOBS_DIR\|UNSWEPT_DIR\|LANDING_FILE\|AdmissionGate` | 2 | H1 |
| H3 | the lease is the worker | `producer_id`, `adopt`'s stamp, `_claim_path`, `machine_producer`, `producer_alive` | `producer_lock.py`, `docker_host.py`, `holders.py`, `domain/job.py`, `main.py`, `wiring.py` | `producer_id\|_claim_path\|\.machine\b` | 3 | H1 |
| H4 | one worker entry, no carrier | `JobSpec`, `LaunchedAs`, `launched_as`, `stores_of`, `QueuedLaunch`, `adopted`, `tell_spawner`, `_adoption`, `run_job`, `queued_launch.py` | `application/worker.py`, `held.py`, `spawning.py`, `runner/entry.py`, `command_events.py`, `registry.py::promote` | `JobSpec\|LaunchedAs\|QueuedLaunch\|tell_spawner` | 4 | Accounts A2 (a job carries `Account`); Money's "`HeldBudget` is a fold of the book" `[U]`; Control's "a launch is one command and one event" |
| H5 | admission's money half leaves | `LaunchMove.ADMIT`, `admitted_at`, `Job.admitted`, `reap_dead_runs`, the `release_run` in `Opening.__exit__` | `domain/job.py`, `opening.py`, `reaper.py`; shared with Money: `holds.py`, `quota.py` | `admitted_at\|LaunchMove\.ADMIT\|reap_dead_runs` | 4 | Money's "held is a fold; a dead job's hold reads released" `[U]` |
| H6 | a cycle's hold is a lease in the fold | the six cycle and pass lock defs, `CycleLayout.producer_lock`, `CycleHolder.declared`'s jobless branch, the lock take in `declare_ended` | `producer_lock.py`, `run_phase_control.py`, `campaign_store.py`, `run_state.py`, `layout.py`, `holders.py` | `hold_cycle\|hold_pass\|cycle_held\|pass_held` | 5 | H3, H4; Runs' "a crash and a resume are the same" |
| H7 | bulletins are events | `bulletin_board.py`, `BulletinBoard`, `IdentityPaths.bulletins` | `domain/bulletin.py`, `application/bulletins.py`, `bulletin_acts.py`, a migration | `BulletinBoard\|bulletin_board` | 2 | H1; Accounts A6 (the account log) |
| H8 | `Install`: the environment is read once; `complete_registries` leaves the landing | `Root.from_env` callers outside `entry_root`; `landing.py::complete_registries` | `store/root.py`, `landing.py`, `application/registries.py`, `health.py`, `docker_host.py` | `os\.environ\|os\.getenv` in `application/ infrastructure/` (4 today); `def complete_registries` in `maintenance/` | 3 | Accounts A5 |

Probes each link moves in `application/CLAUDE.md` § Run admission: `_persist\(` == 4 (H1), the `utcnow_iso` == 3
stamp probe (H1, H5), and its text on the job file, the queue and the spawn (H2, H4).

## 8. Forks for the operator

1. **What proves a lease dead: the kernel lock, or a timed lease on the log.** SPINE says "a lease that expired";
   the code says death has no clock (`reaper.py:25`, `docker_host.py:163`) and readers see it before any sweep.
   **Recommend the kernel lock**: one per worker, an input to a pure fold; no heartbeat write, no clock.
2. **One box log, or a log per job.** One log makes the slot count and its write a single append, and needs a
   compaction (the sweep drops jobs ended over 7 days, today's `_ENDED_KEPT`; a reset keeps today's launches).
   **Recommend one log.** `[U]`: append cost with fsync at about six events per launch.
3. **H6, the cycle and pass locks.** It is the riskiest link, and `run_state.py::read_run_state` ranks on both
   locks. `[U]`: whether `tests/world.py` or `scripts/offline_run.py` holds a cycle with no job. **Recommend last**,
   after H3 and H4 prove the lease; the backbone is right without it, two lock files heavier.
4. **Health on the box log.** It appends to a workspace ledger of the box today (run data, `[U]` its path), so the
   box has two logs. **Recommend** `HealthRecord` rides `box.jsonl`; a reset then keeps probe history, harmlessly.
5. **Two meanings of "host"**: § 0012's (whoever the user talks to) and the box. **Recommend** the piece keeps
   "Host", its code says "box" (`box.jsonl`, `BoxState`), and `host_surface.py` stays Control's.
6. **Does the API still admit money before it answers?** One worker entry allows either. **Recommend yes**: the
   handler decides slot and hold in the asking process, so a refusal is the request's answer; a queued launch alone
   decides in its worker, as today.
