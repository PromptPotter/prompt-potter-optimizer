# carriers-go: a held launch is a job id; its grant, mode and clock are its job's lines; one run entry

**BASE:** `529c5856a` (origin/release/next). Every file:line and count was read there; recount at BASE. `common.md`
binds you; where it differs, this brief wins. **It differs on data:** a reshape ships one step
(`application/maintenance/steps.py::STEPS`), never a wipe (operator, 12-04). This chain ships none.
**Keys:** NO behaviour key moves. `offline_run.py::unrun` (:2130) keys `optimizers/<package>/**`, the toolkit files
they import and `variation/`; none imports `stages`, `jobs/launcher`, `worker` or `run_held` (measured: 0 lines).
`RebaseRequest` keeps its name and keywords (potter reads it at `escalation.py`, `members.py`; `entry.py:189` is not
yours). At BASE: potter `31851c5d539fdc6d`, capo `d867633c066c3a33`, capo-pobb `67560c03becb8fac`, gepa
`641bf5a3db13e478`, levi `384153aa1f7aba2d`, estimator `9938073f025fe11e`. **Landing key `b8dc6f35352bd8bf` stays,
settled by reading:** `scripts/build_specs.py::derived_landing_key` (:85) hashes each `data_root.py::KINDS` row's
patterns, fate and SHAPE. Link 2 moves the VALUE a run files in `LaunchClockRecord.started_at`
(`records/lineage.py:140`, a `RECORDS` kind under `file_kinds.py::LEDGER`); its shape stays, so no step. A link that
needs a new box line or a field on one (`BOX_LINE`, the `box log` row, `data_root.py:189`, a SURVIVOR) moves the
key: it stops and is named. **Link 3's second pipeline read is keyed nowhere, read not run:** a fingerprint folds a
leg's decisions, its trace's requests (the router's `requests/` files) and `unrun` (`offline_run.py:2091`);
`offline_world.py::FakeBackend` counts cell sends alone (:826), never `/pipeline` (:816); `digests` (:2046) hashes
treatments. Derived files drop `started_at`, `wall_clock`, `worked_s` (`_UNSHARED_KEYS`, :1882). A key that moves
all the same is a failed proof: stop, never regenerate.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `backbone-v2.md:81` (wave 4) and `roadmap.md:84–85`: "what does a detached run need?" is a job id. Today that
  holds only in `worker.py::work`. Every other door is handed a `HeldLaunch` (request, opening, hop, closing stack,
  session-or-`None`) and spells hold-then-run itself, at eight sites.
- `launch-lines` (landed) took the run state off the session; the carriers are the bag left beside the job's lines.
- A detached mint and an inline mint open their run two ways (`worker.py::_handed` from disk; `stages.py::hold`
  from the mint's own session): parity is one opener.

## Where the plan is wrong
- **The count holds, the file list does not.** 109 lines in 15 package files, 38 in 13 test files (`tests/world.py`
  and TWELVE `tests/edges` files, not nine), 2 in `scripts/offline_run.py`: 149 in 29. Field reaches sit in files that
  never spell a name (`tests/edges/identity_world.py:59–69`, `test_host_tasks.py:415`,
  `cli/commands/launch.py:303–307, 395–397`).
- **"The four go" was judged by name. Sorted by what each holds:**
  - `HeldLaunch`: `request` is read for `.mode` alone (`entry.py:337`), which the job's command holds
    (`worker.py:85–86`); `opening` is a job id; `hop` is the job's; `closing` and `session` are process objects, and
    `session is None` marks a second concept (to be detached). **It goes** (links 2, 3).
  - `Opening` is no launch carrier: it is every job's exit, a scoring pass's and a paid call's too
    (`admission.py:354, 407`; seven test files build it). Its `held` is `Job.granted`, filed on the ADMIT/LAND line
    (`worker.py:78` already reads it there); its `ask` is read only as "admitted, not landed" (`admission.py:284`),
    which is the job's `hop`. Those go (link 1). `_stamps`, `_running`, `_handed` are the exit's own process state:
    **the class stays**, holding no fact a line holds.
  - `LaunchRequest` and `Launched.admitted` hold process objects with no filed home between a launch's ack and its
    mint: an arm's planned sessions (`plans`, `closing`), a check-in's claim and its one backend read. They go only
    when the mint runs in the job's own process, which moves where a mint's refusal is served: § Next pass 1.
- **"The launch's clock is its job's START line" needs no step and no new line** (Keys). It is a named value move.
- **The plan's probe "`is LaunchAnswer` in `presentation/` and `host_surface.py` reads 0" (2 at BASE) is not this
  chain's:** those two are the carry past a Start's ack, which stands on `Launched.admitted`.
- **Five hold-then-run sites are eight:** add `tests/edges/test_fork.py:326–330`, `embedded_run.py:142–149`
  (`run_here`) and `inner/spawn.py:237–259`; the plan's line numbers drifted (`offline_run.py:1376–1379`,
  `world.py:414–417`, `embedded_run.py:120–122`, `launch.py:138–143`).

## Links (one commit each)
**Doors:** CLI and `/potter-run` through `cli/commands/launch.py::_watch`; REST and the webapp through
`worker.py::work`; the embedded door through `embedded_run.py::run_campaign` and `run_head_to_head`; an L4 seat
through `inner/spawn.py::_run_inner_campaign`. No route, served shape or generated file moves (`LaunchAnswer` and
`LaunchedJob` stay): regenerate types and specs and expect no diff.

### 1. `Opening` is the exit alone: a job's grant and its awaited LAND are its lines [no key]
- **Wrong:** `Opening.held` copies `Job.granted`; `Opening.ask` keeps a whole `LaunchAsk` to answer one bool
  (`admission.py:276, 284, 294`); `Opening.job` is the snapshot its ask returned, stale after every move.
- **The decision:** `held` and `ask` go. A grant is read off the job as the registry holds it now
  (`JobRegistry.get`), under the gate its caller already holds; `land_admitted` refuses a job that is not admitted
  or already names a hop. `worker.py:78`'s `held=job.granted` goes with the field.
- **First, prove the sort for `fork`:** a superseding fork left untaken is derivable (`opening.py::untaken_fork`
  off the job's hop). An OFFSHOOT is not: `_left_behind` (:220) answers `None` for it, yet `stand`
  (`stages.py:216`) sets `fork` for every `ForkAsk` and the exit withdraws it. If no line says "minted here, not
  yet taken" for an offshoot, `fork` stays a field: say so, never add a line.
- **The trap:** `admit_job` and `land_admitted` run under `admission_gate`; a registry read that re-takes the gate
  from inside it must not deadlock (check `JobRegistry.get`).
- **Holders:** `opening.py:37–43, 91–95`; `admission.py:255–294, 447`; `stages.py:216, 395, 428`;
  `commands/launching.py:316–323`; `worker.py:78`; `mint.py:448–454, 484–486`; `tests/edges/conftest.py:174`,
  `test_ceiling_admission.py:142, 178`, the nine `Opening(` sites in seven test files.
- **Probe:** `git grep -cE "opening\.(fork|held|ask)\b|Opening\([^)]*held=" -- 'promptpotter/*.py' 'tests/*.py'`
  7 in 4 files → 0 (→ 2, `launching.py:316` and `stages.py:216`, if `fork` stays);
  `git grep -cE "^    (fork|held|ask): " -- promptpotter/application/jobs/launcher/opening.py` 4 → 0 (or 1).

### 2. A run's mode and its clock are its job's [no key; named value move]
- **Wrong:** `run_held` reads the run's mode off the request that admitted it (`entry.py:337`) while the worker
  re-derives it from the job's command (`worker.py:85–86`). A launch has two start instants: its job's START line
  (`entry.py:333`, `records/box.py:157`) and `launch_scope`'s clock (:151), taken after `enter_cycle`.
- **The decision:** one def answers a job's `RunMode` from its command's filed payload (`RunMode()` where it acts
  for none: an L4 seat), in `application/`, read by the run entry. The entry takes the instant where it moves
  START: `LaunchClock.started_at` IS the job's `started_at`, its monotonic read beside it, handed to
  `launch_scope`. `HeldLaunch.request` goes.
- **The named move:** a run's `LaunchClockRecord.started_at`, `CycleFinal.wall_clock` and `worked_s` now span
  `enter_cycle`. Old records stay as measured. One decision reads it: the book's wall-clock axis opens at the
  clock's monotonic (`open_cycle.py:81`), so a `wall_clock_s` cap now spans `enter_cycle` and cuts that much
  sooner. `run_standing.py::Climb` (:207) prices `worked_s` as display strings. `--against` names any decision.
- **Where the mode def sits:** `runner/` already imports `domain.command_payloads` (`round.py:40`); if reading the
  command's filing from `runner/` would raise a `ladder_edges` or `piece_edges` row (`--edges`), the opener
  resolves the mode and hands it. Never raise a row.
- **Holders:** `entry.py:33, 88, 146–156, 294–315` (`run_optimization` enters `launch_scope`: it takes the
  clock), `318–337`; `worker.py:85–86`; `tests/edges/factories.py:359–376` and `test_open_cycle.py:172` (each
  enters with no START: it takes a clock as `commands/measuring.py:100` does, which stays).
- **Probe:** `git grep -c "request\.mode" -- 'promptpotter/*.py'` 1 → 0; an edge fact, red at BASE: a run's
  `LaunchClockRecord.started_at` equals its `Job.started_at`, on a minted run and a resumed one.

### 3. One opener of a job's cycle, one run entry by job id; `HeldLaunch` goes [no key; named request move]
- **Wrong:** the eight sites above. `hold(here=…)` (`stages.py:384`) is a flag keeping two concepts apart: open
  here, or answer a `HeldLaunch` with no session. `work` releases its job in its `except` (:46) and its
  `Opening`'s exit releases it again.
- **The decision:** a launch command's dispatch admits, stands and mints, closes what its mint opened, and
  answers its jobs (`LaunchedJob`). Whoever runs a job opens its cycle from disk through ONE opener (today's
  `worker.py::_handed` plus `LaunchRequest.open`'s `CampaignCycle` arm, `stages.py:261–268`) and runs it through
  one entry in `work`'s shape: `run_job(job_id, session, readout_sink=…)`, the exit from its first line.
  `run_job` collides with nothing (0); `run_held` stays the run state's and code's name alone
  (`phases.py:415`, `errors.py:129`), closing `code-debt-cleanup.md:217–219`. A job's own process (`work`), a
  terminal, a host and the offline world call the same two defs; a detach is `spawn_job(job_id, hop)`.
  `HeldLaunch`, `Launched.held`, `hold`'s `here`, `LaunchRequest.held`/`handed`/`run_here` and `run_each` go.
  The opener takes a host's `program`: `wiring.py::bind_cycle_session` (:189) passes none today.
- **The seat:** `_open_seat` (`spawn.py:208–238`) is rewritten once. Its session's layers are its spawn
  context's, never its job's, so it opens its own and hands session and job id to `run_job`; its admission stays
  before its mint. Call `_laid_seat`, never edit it (window-c's).
- **The named move:** an inline mint (CLI `new`, an embedded mint, a hosted head-to-head arm, every offline leg)
  reads its backend's pipeline and bank a second time at its run, as a detached mint's worker does today.
- **First, prove the premise (stop if red):** at BASE, one potter mint run inline and one through the worker
  (`tests/edges/test_job_worker.py`, `conftest.py:239` `ran_elsewhere`) file equal decisions and LLM requests;
  a campaign a host minted from `rows` (`mint.py:687–688`) resumes on that bank (`world.campaign` then
  `world.resume`). Report the backend reads and the seconds one `world.campaign` gains.
- **The trap:** `run_held`'s three-state stamp (`owns(None)` :332, START, `running_on` :336): a raise inside
  `enter_cycle` stamps no cycle, an interrupt past the boundary declares no second stop. Keep each state; write
  the fact first. Between a dispatch's answer and `run_job` the job has no exit in scope: an inline door enters
  `run_job` in the same expression.
- **Holders:** `stages.py:1–2, 254–350, 384–409`; `entry.py:318–337`; `worker.py:33–88`; `held.py:15–33`;
  `commands/launching.py:190–214, 303–325, 369`; `embedded_run.py:11, 119–122, 142–149`;
  `cli/commands/launch.py:126–143, 303–307, 395–397`; `spawn.py:12, 208–238, 252–259`;
  `scripts/offline_run.py:111, 1371–1379`; `tests/world.py:36, 411–417`; `tests/edges/factories.py:341–376`,
  `identity_world.py:59–69`, `test_fork.py:18, 313–330`, `conftest.py:44, 239–245`, `test_host_tasks.py:201, 260,
  291, 415`, `test_job_worker.py:49`; docstrings `bench/fork.py:190`, `registry.py:308`, `money_admit.py:553`.
- **Probe:** `git grep -cE "\bHeldLaunch\b" -- 'promptpotter/*.py' 'tests/*.py' 'scripts/*.py'` 27 in 7 → 0;
  `git grep -cE "\brun_held\b"` on the same paths 17 in 9 → 2;
  `git grep -cE "here=|\.held\(\)|\.handed\(\)|run_here|run_each"` on the same paths 20 in 11 → 0. Report
  `\b(LaunchRequest|HeldLaunch|Launched|Opening)\b` before (149 in 29) and after: it does not reach 0 (see
  above), and a rename to move it is refused.

## Owns
The defs and holders above. **Shared files** (seven chains start beside you; edit only your defs):
- `inner/spawn.py`: yours :12, `_open_seat`, `_run_inner_campaign` :252–259; `window-c` has :18 and :169–188
  (`_laid_seat`, `arm_layer`).
- `runner/entry.py`: yours :33, `run_held`, and `launch_scope`, `run_optimization`'s signature and `close_cycle`
  :88 for the clock alone; `window-c` has `_cut_rebase_fork` (:201).
- `scripts/offline_run.py`: yours :111 and :1371–1379; `rewrite-kind` has :118, :2049–2074, :2295, :2736;
  `window-c` :314–316, :943.
- `tests/edges/test_fork.py`: yours :18, :313–330; `window-c` adds a cut-at-round-0 fact. `tests/edges/conftest.py`:
  yours :44, :174, :239–245.
- Generated files: expect no diff; a diff is a served shape moved, which stops the link.
**Never touch:** `application/optimizers/**`, `variation/`, `config_map.py`, `optimizer_contract.py`,
`optimizer_manifest.py`, `pipeline_responses.py` (`knobs-model`, `rewrite-kind`); `inner/tasks.py`,
`run_standing.py`, `mask/`, `domain/round.py`, `origin_panel.py`, `campaign_config.py` (`window-c`);
`maintenance/steps.py`, `landing_key.json`; `scripts/build_ts_types.py`, `webapp/lib/api/commands.ts`
(`browser-door`); `ruler_store.py`, `tenant_dataset_store.py`, `user_store.py`, `read_model.py`, `io.py`
(`logs-on-log`); the store delegators, `campaign_store.py`, `hierarchy_listing.py` (`store-callers`: read
`holder`, `hold_group`, `campaign_cycle` as they stand; a need to edit stops the link);
`scripts/gatehouse/engine_probes.py`, `graph.py`, `python_tools.py` (`gate-probes`); `RunSpec`, `CampaignConfig`;
`domain/records/box.py`'s lines; `RebaseRequest`.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges` and `piece_edges` by pair, none raised (the
  opener sits at or below A6, `run_job` in `runner/`; `worker.py` and the doors import down).
- **At the tip:** the full gate, then `gate.py --against 529c5856a`: every key, fingerprint, the estimator, `WORLD`
  and each leg's decisions and LLM requests UNMOVED; link 3's extra backend read per inline mint named by leg.
- **No step:** `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE home names nothing.
- **The seats:** each L4 pin seat's `source_pin.instrument` equal at BASE and the tip. Surface ledger: no row raised.
- **Docs, same commit:** `application/CLAUDE.md:60–63` (the door's answer, what an entry hands, the one run
  entry); `code-debt-cleanup.md:217–219` (closed), `:281` (re-point `stages.py::HeldLaunch`), `:551` (kept);
  `docs/operations/access-model.md:37` (`stages.py::admit_and_hold`, if it moves); `stages.py`'s docstring. The roadmap is the orchestrator's: report what `:84–85` should say. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `bind_cycle_session` passes no `program` (`wiring.py:189–191`), so a host's RESUMED run opens a workload without
  the program its mint ran on (`embedded_run.py:119`). PLAUSIBLE: write the fact before link 3 fixes it.
- "Does this raise end an admitted run" is decided twice: `JobRegistry._end` off `started_at` (`registry.py:321–328`)
  and `Opening.__exit__` off `_running` (`opening.py:61–66`).
- The carry past a launch's ack is spelled at four doors (`routers/commands.py:123`, `host_surface.py:448–450`,
  `cli/commands/launch.py:120`, `worker.py:70`).
- `Launched.exits` has one reader (`cli/commands/launch.py:307`); a job's end is already a box line.
- Nine test sites build an `Opening` by hand to reach `admit_job`, beside the door (`request_jobs(asks=…)`).
- `stages.py` is named for stages its classes no longer are; `spawn.py:232`'s comment cites the slotless door.

## Next pass (by def)
1. **The request goes: every mint runs in its job's process** [operator's decision; no key]: `act_claimed`
   (`dispatcher.py:386`) for every launch, not a queued one alone, so `LaunchRequest.plans`/`closing`/`openings`,
   `Launched` and `launching.py::launched` go and `is LaunchAnswer` reads 0 outside the dispatcher. It moves a
   REST mint's refusal from its response to its job's ended line.
2. **`Opening`'s stamp rule on the lines** [landing key if a line is added]: one "ended an admitted run" rule,
   `_running` read off START; then the exit is a release by job id.
3. **Box-line kinds and their one step; bulletins; the landing-proof rows; the fork-ask rows; the node document;
   the stop owns its cut** (`launch-lines` § Next pass 2–7, unchanged).

**Push:** `arc/carriers-go`. **Report** (`out/carriers-go-report`, ≤400 words): links +added/−deleted; probes
before → after; link 1's `fork` sort; link 3's premise and its measured reads and seconds; link 2's value move;
every key and digest unmoved (or named); the landing key; gate and `--against`; the seat print; Rows; Symptoms.
