# r04-launch-is-its-jobs-lines: a launch's handler asks and answers; its job acts, in its own process

**BASE:** `8b05fe366` (= `origin/release/next`). Every file:line and count below was read there with
`git grep … 8b05fe366`; recount at BASE. `common.md` binds you; where it differs, this brief wins. **It differs
three ways:** (1) data: a reshape ships ONE step in `application/maintenance/steps.py::STEPS`, a pure translator
from the shapes the key it leaves wrote; a file it cannot translate refuses the landing, named; NEVER a wipe;
(2) "rows to file" and "three cuts stop the chain" do not apply inside this root: a holder of the root outside
Owns is added to Owns and named in the report; (3) no "Next pass": a link too big is split into more links here.
**Keys at BASE:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`, landing
`9ab505120376e654`.
**ROOT (R04, `ledger-roots.md` § 2):** a launch is its job's lines. A launch command's handler refuses what it
can refuse with nothing open, asks its jobs (`admission.py::request_jobs`) and answers them. Everything past the
ask (the money admission, a fork's stand, the mint, the cycle's open, START, the run) is the job's act, run by
ONE def from the job id, in whichever process runs the job. Nothing is carried between the two: no
`LaunchRequest`, no `Launched`, no `Inline`, no `MintAsk`, no `ForkAsk`. **The operator decided GO, 2026-12-11.**
**ROWS IT CLOSES (13 titles; text and Re-test: `git show 8b05fe366:docs/specs/code-debt-cleanup.md`):**
- R04's eight: **A held job has no exit between its dispatch's answer and `job_cycle`** · **`Launched.exits` has
  one reader** · **The carry past a launch's ack is spelled at four doors** · **`stages.py` is named for stages its
  classes no longer are** · **`enter_cycle` closes its dead bench outside the `try` that lets its projections go**
  · **A cancel at a fork's move is unsaid** · **The job's exit decides the stamp a second time** · **A head-to-head's
  end lines name no arm key** (§ 12).
- R14's two in `opening.py` (ledger-roots § 4 routes them here): **A withdrawn launch drops its stub delete's
  refusal** · **A failed claim stamp is swallowed into a note**.
- R03's three in files this chain opens: **An admission gate is per registry instance, its OS lock per open file**
  (§ 06) with its § 02 twin **A registry's admission gate is its instance's, not its jobs dir's** (one fact, two
  rows: both go) · **A faulted job is never filed ended** · **A steered fork is refused while its paused sibling's
  hold stands** (§ 14).
- Also dissolved: **Two test sites hand-build an `Opening`** (§ 06, R29's: link 4 deletes the reason they exist).
**WHAT STAYS OPEN OF THIS ROOT:** nothing. Left to their own roots, with the reason:
- R03 **A doorbell rings only the tmp namespace it shares**: `store/io.py::ring` is not opened here, and its
  re-test needs two systemd units with `PrivateTmp` (the box).
- R03 **A resumed run's cycle is emptied under it**: an unreproduced sighting from 11-29. Run its re-test once in
  the census (the leg 20× beside a CPU load). Green: report it as closed by wave 6's claim (the fact named in
  `backbone-v2.md`'s wave table) and delete the row. Red: it is link 2's, `opening.py::destroying` is owned.
- R02, none taken. Only **An L4 fork's inner tree is its process's** touches `inner/`, and its defs
  (`session.py::retarget_inner_spawn`, `spawn.py::_ran_where`, `connector.py::CellHop`) are not the one this chain
  rewrites (`_open_seat`); it needs an L4-outer-fork world case no leg holds. The other five sit in `store/io.py`,
  `storage_report.py`, `money_fold.py`, `views/` and the paused `arc/v2-own-address` files.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `backbone-v2.md` § The spine: "an object that carries in-flight state from function to function is a missing
  event plus a fold"; wave 4: "what does a detached run need? a job id". Today that holds for a QUEUED launch
  alone (`worker.py::_asked` → `dispatcher.py::act_claimed`). Every other launch rides `LaunchRequest` (ten fields
  and properties of process objects) from its handler through `Launched.admitted` to a second call
  (`launching.py::launched`) that four doors each spell.
- carriers-go (`8614abcca`) landed the carriers "until the operator decides" and filed four rows on what it left;
  start-in-the-run (`751c519a8`) filed three more on the entry. Transition code, and the rows it spawned.
- The queued path is already the end state. This chain makes it the only path and deletes the other.

## Where the plan is wrong
- **The probe is 64 lines in 8 package files, but the root is wider.** `git grep -cwE "LaunchRequest|Launched"`
  over `promptpotter tests scripts` is 85 in 17. The carriers' satellites are `MintAsk|ForkAsk|Inline` (62 in
  16; 40 in 8 in the package), `job_cycle` (23 in 10), `dispatch_launch` (9 in 4), `act_claimed` (2 in 2),
  `Applier.rides` (`git grep -cw rides` in `dispatcher.py` 4, its two setters `launching.py:377, 396`),
  `held.py::spawn_job`. All go or fold; a probe at 0 with `Inline` standing is not done.
- **"It moves a REST mint's refusal" understates the served move.** For a launch that takes its slot at once,
  everything `launching.py::_hand_over` awaits today is answered on the response: an unreachable backend
  (`refuse_unreachable`), the money refusal (`admit_job`), a fork's cut, a mint's plan refusals, a drifted
  resume, and the minted cycle's hop. After, each is the job's: its END line's refusal (`JobEnded.refusal`,
  served by `command_reading.py::_on_cycle`) or its LAND line's hop. A queued launch already reads this way, and
  the webapp already has the reader (`webapp/lib/hooks/useQueuedStart.ts`). § Refusals sorts every one.
- **A head-to-head cannot plan in its jobs alone.** Its admission is all-or-none and needs every arm's budget and
  sends (`stages.py::admit` :375–384), which need its plans (`LaunchRequest.planned`). So its handler still plans,
  as a READ: it prices, refuses, asks and closes what it opened. Each arm's job plans its own arm again.
- **A check-in's claim is already a line.** `CampaignLaunch.draft_id` is on the asked line and
  `JobRegistry.draft_starts` reads it; `act_claimed` (:398–401) already re-claims the draft in the job's process.
  The `DraftClaim` object riding `Launched.admitted` is the copy.
- **`stages.py` is deleted, not renamed.** Nothing its row wants named is left in it.

## The field map (every carried field, and where it lives after)
- `LaunchRequest.budget`, `step_rounds`, `MintAsk.layers` / `task_text` / `arms`, `ForkAsk.payload`: the command's
  filed payload (`stores.commands.book().filing(job.command.command_id)`, as `entry.py::job_run_mode` reads it).
- `LaunchRequest.command`: `Job.command` (there since `_commands_ride_the_ask`).
- `LaunchRequest.cycle` as a `CampaignCycle`: `Job.hop`. `ForkAsk.parent`: the payload's address. `ForkAsk.start`:
  resolved in the act (`launching.py::fork_start`; r05 then makes it the payload's own field).
- `MintAsk.claim`, `label`: `CampaignLaunch.draft_id`, `dataset_name`. `MintAsk.checkin` (the Start's one backend
  read): read again in the act. `MintAsk.campaign_id`, `LaunchRequest.spawner`, `plans` for an L4 seat: arguments
  of the seat's in-process run (it acts for no command).
- A head-to-head's arm seat: NEW, `CampaignLaunch.arm` (link 1). `LaunchRequest.dataset`, `plans`, `closing`,
  `openings`: locals of the act (and of the head-to-head handler's planning read).
- `Inline.no_wait`, and the "host" slot `Inline.hosted` implies: the call's own (`dispatcher.py::CommandCall`),
  read where the job is asked. `Hosted.program`, `rows`: arguments of the in-process run. `Inline.claimed`: gone.
- `Launched.launches`: `LaunchAnswer.launches`, built by the handler from the jobs it asked. `Launched.inline`:
  the door knows what it dispatched. `Launched.exits`: each job's END line. `Launched.admitted`: gone.

## Refusals (which door serves each after)
- **On the response, as today** (nothing is open or held when they raise): the rung, the address, the door, an
  inner cycle, `_press_admitted`, payload validation, `RunState.start_refusal`, `rewind_enters`, a fork's typed
  start (`fork_start`), `offered_dataset`, a mint's laid config (`LaunchRequest.declares`, :359),
  `assert_origin_ready` on the Start's backend read, a head-to-head's every plan refusal and its all-or-none
  money, and everything `request_jobs` asks (quotas, `refuse_campaign`, `refuse_taken_cycle`, `machine_busy` for
  `--no-wait` and for arms, a landing).
- **On the job's END line** (`JobEnded.refusal`), for every lone launch, as a queued one's today:
  `refuse_unreachable`, the money admission (`admit_job`), a fork's cut and its child's open, a mint's plan and
  framing refusals, `ConfigDriftError` and every other raise of the cycle's open.
- **How each door reads a moved one:** a door that runs the job here (the terminal, `/potter-run` through it, the
  embedded run, the offline world, an L4 seat) gets the raise itself, from the one run def:
  `cli/commands/launch.py::cmd_resume`'s `except ConfigDriftError` (:397) and `_checkin`'s `OriginIncompleteError`
  (:237) keep working, prove each. REST, the webapp and a host's task read the command (`read_command`): the
  webapp through `useQueuedStart` for EVERY launch (rename it for what it now holds; `useIngestFlow.ts:494` reads
  `launches[0]` off the response and must read the same hook), a host task as it does now.
- **Report as cells:** kind × refusal × door, before and after, for start-run, fork-cycle, mint-campaign,
  start-checkin and head-to-head. A refusal that reaches no surface after is a failed link.

## Links (one commit each, in this order; the last leaves the probe at 0)
**Doors:** CLI and `/potter-run` (`cli/commands/launch.py`), REST and the webapp (`routers/commands.py::
_Dispatching`), the embedded run (`embedded_run.py`), a host's tools (`host_surface.py::_open`), an L4 seat
(`inner/spawn.py::_open_seat`), the worker (`worker.py::work`), the offline world (`scripts/offline_run.py:1376–
1387`, `tests/world.py:411–422`). Parity is the proof: after link 4 all of them call the same two defs.

### 1. A job's lines hold what its act and its end need [LANDING KEY, one step]
- **Wrong:** an arm's job does not say which arm it is (`job.py::CampaignLaunch` :36–47), so no process but the
  one holding the plans could mint it, and `views/render/answers.py::command` names arms by campaign. A failed
  stop stamp and a kept stub are said in an exception note (`opening.py:61–66, 213–217`), which no file holds. A
  job a box line cannot be read for is never ended (`registry.py::reap_orphans` :440 skips it, `get` :354 raises).
  `interlock.py::AdmissionGate` nests per `JobRegistry` instance and `attach` (:86) makes one per call.
- **The decision:**
  - `CampaignLaunch.arm: ArmKey | None`, set per job where arms are asked together; `LaunchedJob` and
    `Job.what` carry it; the head-to-head's end text names each arm key. `request_jobs` takes one `holder` for
    N jobs today (`admission.py:166–175`): a seat per job changes that signature. `LaunchedJob` is also filed in
    a command's ack effect (`LaunchedEffect`, the command log): `arm` defaults there too, so old acks read.
  - A job's END line says what its exit could not do: the stamp it failed to declare, the fork or stub its
    withdrawal kept. One optional field on `JobEnded` (`records/box.py` :87), filed by `JobRegistry.release` from
    what `Opening.__exit__` hands it, served where the refusal is. `withdraw_fork` and the stub delete return
    their answer as a value; the two `add_note` sites go.
  - The sweep ends a faulted job whose producer is gone. First, prove which faults an END line can follow: one
    whose ASKED line reads folds an END (`box.py::told_line` :135); one whose ASKED line is the fault holds no
    job to end, and already holds no slot (`Box.held_faults`). Say what `machine-status` reads for each after.
  - One gate per jobs dir per process: the re-entry count lives where the lock file is named, not on the
    instance. Fact: two `attach`es on one dir, nested in one thread, return.
- **The step:** `Step("9ab505120376e654", <regenerated>, "r04: a job names its arm seat and what its exit could
  not do; no file's shape")`. Both fields default to null, so every old box line validates: an empty step, as
  `d4c452904aee18dc` was. Prove it (walk twice; `land-data --dry-run` on a copied BASE home names nothing).
  If a later link adds a line or a field, it edits THIS step's `enters`: one step per landing.
- **Holders:** `domain/job.py:36–47, 163–176`; `domain/records/box.py:87–93, 243–248`;
  `domain/command_effects.py::LaunchedJob`; `jobs/registry.py:86–95, 307–342, 435–452`; `jobs/interlock.py`;
  `jobs/launcher/opening.py:49–68, 210–217`; `stages.py:375–384`; `views/render/answers.py::command`;
  `machine_status.py`; the regenerated `openapi.generated.json`, `types.generated.ts`, `landing_key.json`.
- **Probe:** `git grep -c "add_note" -- promptpotter/application/jobs/launcher/opening.py` 2 → 0; the three row
  re-tests (a refused stub delete under a withdrawal is on the END line; a failed stamp is; two nested
  `attach`es return); `head-to-head`'s end text names each arm key.

### 2. Before START a job's ending is its END line's alone; the entry's every write is declared [no key]
- **Wrong:** `JobRegistry._end` (:319–333) answers the job's hop for an interrupt before START, and
  `Opening.__exit__` then drops it where `stop != self.fork` (:58): two deciders. `enter_cycle` calls
  `close_dead_bench` after its `except BaseException` (`open_cycle.py:138`), so a raise there leaves the index
  pinned with RUNNING appended. `onto_fork` awaits `asyncio.to_thread(_rebased, …)` bare (:162), so a cancel
  surfaces while the thread supersedes the parent.
- **The decision:** `release` answers a cycle only for a job past its START whose raise is no interrupt. Before
  START the cycle keeps the stop it had (what `stages.py::job_cycle`'s docstring already promises), and an
  untaken fork is withdrawn by the scope that cut it, never by a field the exit reads: at this link that scope
  is `launching.py::_held_fork` from its hold to its take (`LaunchRequest.stand` guards its own two lines);
  link 3 folds both into the fork's act. `Opening.fork`, `take_fork` and the `stop != self.fork` guard go.
  `close_dead_bench` moves inside the `try`. `_rebased` runs under `completing`, its cancel raised where the
  region declares it.
- **No ending unsaid:** today an interrupt before START files no refusal (`_end` :324–328) and stamps the
  cycle; with the stamp gone it would read "completed: returned" (`command_reading.py::_on_cycle` :67–90).
  So an interrupt before START is filed on the END line as what it is, a launch stopped before it started,
  and `_on_cycle` reads it `cancelled`, as a queued launch withdrawn reads today (that branch keys on
  `QUEUED`: it keys on "never STARTed, stopped on request" after). Link 3 widens this window to the whole
  mint, so write its fact here: Ctrl+C during a mint's plan reads cancelled at every door, never failed, never
  returned.
- **First, prove (write each as a fact before the edit):** what a fresh mint interrupted between its LAND and its
  START reads as with no stop stamped (if `derive_run_state` reads it as anything but startable, the mint's act
  declares its stop in its own scope, as the fork's withdraws); the same for a resume interrupted during its
  open; that an offshoot's withdrawal (today `opening.py:67–68` for every `ForkAsk`) still deletes its stub.
- **The paused sibling (R03 § 14):** `cold/launch.spec.ts:34` saw a fork refused `campaign_ceiling_held` while
  the line's paused cycle still held its share. A run's stop is declared before its exit closes its hold
  (one-start made the exit the one closer, after `drain_cycle`). Fact first, as an edge: a fork asked between
  its sibling's declared stop and that sibling's END is admitted. The fix is in the order of the stop and the
  close, or in what `admission.py::campaign_share` reads of a job whose run declared its stop: decide by the
  fact, name the readers of the moved instant.
- **Holders:** `jobs/registry.py:307–333`; `jobs/launcher/opening.py:36–37, 49–68, 97–102`;
  `initialization/open_cycle.py:108–139, 150–175`; `runner/entry.py:312–349`; `commands/launching.py:314–331`;
  `stages.py:211–219`; `jobs/launcher/admission.py:258–295, 460–472`;
  `tests/edges/test_open_cycle.py::test_how_a_raise_in_each_window_of_a_held_jobs_run_reads`.
- **Probe:** `git grep -c "stop != self.fork" -- promptpotter` 1 → 0; `git grep -cE "opening\.fork|take_fork" --
  promptpotter tests` 5 in 3 → 0; the `entered` rows of the window fact read let-go `True`; a cancel during `_rebased`
  reads as a pause on the fork; `gate.py --web` green three runs running.

### 3. Every launch kind's job acts in its own process [named served move; requests named below]
- **Wrong:** five handlers build a `LaunchRequest` and either hand it on (`_hand_over`, `launching.py:200–219`)
  or answer it unfinished (`.answer`, :394), and `act_claimed` re-runs the whole handler on `Inline.claimed` to
  reach its second half: one function, two meanings, told apart by a flag on the dispatcher.
- **The decision:** each launch kind is two named defs in `commands/launching.py`. Its HANDLER refuses (§
  Refusals), asks its jobs with their command (`request_jobs(command=…)`), and answers `LaunchAnswer`
  (`Applier[LaunchAnswer]`; `dispatcher.py::command_answer`'s `Launched` arm :279 and `CommandOutcome.launch`
  :187–191 go). Its ACT takes the job and the filed payload and does the rest in today's order: start-run
  admits, opens, runs; fork-cycle admits and stands under one gate (`admit_and_hold`), opens its child, files
  `ArmAct.FORK`, leaves its parent, takes the fork, runs; mint-campaign and start-checkin plan, admit, mint
  (the Start adopting its draft under the claim it takes here), open, run; a head-to-head arm plans its own
  seat (`CampaignLaunch.arm`) on the group its handler declared, mints, opens, runs. The depth press
  (`SetSampleLookaheadPayload`) is filed by the act once the cycle is held, before START.
- **ONE run def:** `runner/entry.py::run_job(job_id, …)` is the exit from its first line, reads the job and its
  command's filing, runs the kind's act and the run. `stages.py::job_cycle` folds into it (its body is the
  start-run act's open). `worker.py::work` calls it for every job; `_asked`'s `if job.admitted` branch,
  `act_claimed` and `Inline.claimed` go.
- **ONE start of a job's process:** `spawning.start` + `on_adoption`, called by `JobRegistry.promote` for the
  queue's head and by a detaching door for a job that took its slot at its ask. `jobs/launcher/held.py` goes.
  The job's words before its LAND are its refusal's last words (`registry.py::_last_words`); from its LAND the
  worker points its own log at the cycle's `job_log` (`layout.py:198`), so that file keeps its kind and no step
  drops it.
- **A head-to-head's handler:** plans every arm on one opened source, refuses, declares or checks the group
  under `hold_group`, asks N jobs with their money (`request_jobs(asks=…, count=N)`, each holder naming its
  arm), closes the source, answers. First, prove: what `mint.py::_mint_all` does for the group today
  (`declare_group`, `_numbered`, `_refuse_off_record`) holds when each arm mints alone, in any order, in N
  processes; an arm whose mint refuses ends refused on its END line and its siblings run on (today a raise at a
  later arm leaves the earlier ones owned: the same reading, now said per arm).
- **Named moves:** (a) every moved refusal and hop in § Refusals; (b) a mint, a check-in and each arm read
  their backend's pipeline a second time (the plan at the handler where it reads one, the plan at the act), as
  a queued launch does today; `offline_world.py::FakeBackend` counts cell sends alone, so no digest reads it:
  name it by leg all the same; (c) a launch's quota token is debited at its ask, as now.
- **The traps:** the admission's order (`admit_job` before any mint; a fork's stand under the gate a sibling
  reads); a Start's draft untouched until its job holds a slot; `admitted_off_loop`'s cancel rule now guards the
  ask alone (`Asked.withdraw`); a job whose command's filing is gone refuses (`entry.py:299`); an asker's
  account that lost its rung since the ack refuses in the act (`_require_rung`, as `act_claimed` does).
- **Holders:** `commands/launching.py:25–33, 144–162, 172–241, 270–413`; `commands/dispatcher.py:12, 112–132,
  173–191, 269–283, 317–322, 386–404, 468`; `initialization/stages.py` whole; `initialization/mint.py:448–574,
  623–705`; `worker.py:25–66`; `jobs/launcher/held.py`; `jobs/registry.py:200–236`;
  `presentation/api/routers/commands.py:13, 119–127`; `host_surface.py:441–455`;
  `cli/commands/launch.py:290–320` (the arms' wait reads each job's END line off the box log, woken by its write,
  never `exits`); `webapp/lib/hooks/useQueuedStart.ts`, `useIngestFlow.ts:494`; `webapp/e2e/cold/launch.spec.ts`;
  `tests/edges/test_command_log.py:369–371`, `test_host_surface.py:211–275`, `test_host_tasks.py:259, 290`,
  `test_job_worker.py:49`, `test_draft_campaign.py:149–167`, `conftest.py:239–245`.
- **Probe:** `git grep -cw act_claimed -- promptpotter tests` 2 → 0; `git grep -cw dispatch_launch --
  promptpotter tests` 9 in 4 → 0; `git grep -c "is LaunchAnswer" -- promptpotter` 5 in 3 → the dispatcher's own;
  `git grep -cE "\.exits\b" -- promptpotter tests scripts` 1 → 0; `git ls-files
  promptpotter/application/jobs/launcher/held.py` → empty; a REST mint, a fork and a Start each answer their
  job before any backend is read (a fact per kind).

### 4. The doors that run a job here call the same def; the carriers and `stages.py` go [no key]
- **Wrong:** the terminal (`launch.py:126–143`), the embedded run (`embedded_run.py:121–125, 145–158`), the
  offline world (`offline_run.py:1384–1387`, `tests/world.py:419–422`), `tests/edges/factories.py:341–376` and
  the L4 seat (`spawn.py:243–259`) each spell dispatch → `(launch,) = launched.inline` → `job_cycle` → `run_job`.
- **The decision:** a door that runs its job here dispatches and calls `run_job(job_id, …)` in the same
  expression, handing what only its process holds as arguments: a host's `program` and `rows`, a terminal's
  `readout_sink`, a seat's plan and spawner. Whether a full machine queues or refuses (`--no-wait`) and which
  slot the job asks ("host" for an embedded run) are the CALL's, read at `request_jobs`. A queued job answered
  to a terminal says its place, as now. An L4 seat asks its job at the one door and runs it through the one
  def; `stages.py::admit` and `hold` fold into the handlers and acts that call them. `LaunchRequest`,
  `Launched`, `Inline`, `MintAsk`, `ForkAsk`, `mint.py::Hosted`, `launching.py::launched`, `_admitted`,
  `_hand_over`, `relaunched`'s `Launched` and `Applier.rides` (no rider is left: prove, then delete the field
  and its three readers) go, and `initialization/stages.py` with them. `fork_preview` (:144–162) prices its
  steer through the fork act's own ask, never a request it builds to throw away.
- **The two hand-built `Opening`s** (`tests/edges/conftest.py::shared_ceiling`, `test_admission_races.py::
  _admit`) reach `admit_job` beside the door because the door could not admit a lone job apart from its run.
  After link 3 a job is asked and admitted in two acts by construction: both sites use them.
- **Holders:** every file of the probe; `embedded_run.py:12, 121–125, 142–158`; `cli/commands/launch.py:26, 75,
  116–160, 210–241, 281–287, 384–399`; `inner/spawn.py:19, 215–259`; `bench/fork.py:176` and
  `domain/money_admit.py:553` (docstrings); `scripts/offline_run.py:112, 1376–1387`; `tests/world.py:37,
  411–422`; `tests/edges/factories.py:32, 341–376`, `test_ceiling_admission.py:35, 120`, `test_fork.py:17,
  313–330`, `test_supersede.py:20`, `test_mint.py`, `identity_world.py:59–72`; the 23 files that cite
  `stages.py` or import it (2 in `application/CLAUDE.md` :61, :63; `docs/operations/access-model.md`; 4 lines of
  the ledger); `.claude/skills/potter-run/SKILL.md` where it words a queued launch.
- **Probe (the root's):** `git grep -cwE "LaunchRequest|Launched" -- promptpotter` 64 in 8 → 0, and over
  `promptpotter tests scripts` 85 in 17 → 0; `git grep -cwE "MintAsk|ForkAsk|Inline" -- promptpotter tests
  scripts` 62 in 16 → 0; `git grep -cw job_cycle -- promptpotter tests scripts` 23 in 10 → 0;
  `git grep -cw rides -- promptpotter/application/commands/dispatcher.py` 4 → 0; `git ls-files
  promptpotter/application/initialization/stages.py` → empty; `git grep -cE "stages\.py|initialization\.stages"`
  over the tree → 0. A rename to move any of them is refused.
- **Re-tests this chain writes for the four rows that had none:** a kill between a launch's ack and its run
  leaves a job ASKED, no hold on the book and no cycle minted (the held-job row); `\.exits\b` 0; `dispatch_launch`
  0 and `is LaunchAnswer` in the dispatcher alone (the four doors); `stages.py` gone.

## Owns
Every def and holder above. **Whole files:** `initialization/stages.py`, `jobs/launcher/held.py` (deleted),
`commands/launching.py`, `worker.py`, `jobs/launcher/opening.py`, `jobs/interlock.py`, `jobs/registry.py`.
**Shared files** (edit only your defs; no chain runs beside you in lane A):
- `runner/entry.py`: `job_run_mode`, `_start`, `run_job` (:292–349). `close_cycle`, `_run_line`,
  `_cut_rebase_fork` stand.
- `commands/dispatcher.py`: the `Launched` readers, `Applier.rides`, `CommandOutcome.launch`, `command_answer`,
  `act_claimed`, the `inline` argument. `Applier` itself and `_inner_refusal` are R01's: leave their shape.
- `initialization/mint.py`: `mint`, `_mint_all`, `_record_held`, `Hosted`, `open_source`'s `hosted`. The plan
  defs (`resolve_cycle_plan`, `arm_plans`, `resolve_resume`) are called, not edited.
- `initialization/open_cycle.py`: `enter_cycle`, `_rebased`, `onto_fork`.
- `jobs/launcher/admission.py`: `request_jobs`, `admit_job`, `land_admitted`, `Asked`, `campaign_share`.
- `inner/spawn.py`: `_open_seat` and its import line. `_laid_seat`, `_ran_where`, `panel_rows` stand.
- `bench/fork.py`: the docstring at :176 alone. `cut_operator_fork`, `operator_start` and
  `launching.py::fork_start`'s BODY are r05's: call them, move them if a file goes, change nothing inside.
- `domain/job.py`, `domain/records/box.py`: the two fields. `steps.py::STEPS`, `landing_key.json`, the generated
  specs and types: yours for this landing; r05 chains its step onto your key.
- `docs/specs/code-debt-cleanup.md`: the rows named above, deleted per link.
**Never touch:** `application/optimizers/**`, the toolkit, `variation/` (no behaviour key moves);
`command_payloads.py::ForkStart`, `ForkCyclePayload`, `records/lineage.py`, `cycle_index.py`,
`cycle_state.py`, `campaign_config.py` (r05); `command_kinds.py`, `phases.py`, the handlers' refusal words
(R01); `stores.py` (R06); `store/io.py`, `storage_report.py`, `money_fold.py`; `hierarchy_subtree.py`,
`hierarchy_listing.py`, `compare/*`, `webapp/lib/state/*` (the paused `arc/v2-own-address`);
`scripts/complexity_ledger.py` BASELINE; `docs/specs/roadmap.md`.

## Proof
- **Per link:** its probes, its facts red before and green after, `gate.py --changed`; `ladder_edges`,
  `piece_edges` and the surface ledger, no row raised (the run def sits in `runner/`, the acts in `commands/`;
  if `runner/` importing an act would raise an edge, the act is handed to `run_job` by its caller, the worker
  and each door, through one table in `commands/`: never raise a row). This chain is expected net negative in
  `promptpotter/`; report +added/−deleted per link.
- **At the tip:** the full gate, then `gate.py --against 8b05fe366`: potter, capo, capo-pobb, gepa, levi, the
  estimator and `WORLD` UNMOVED; every leg's decisions and LLM requests UNMOVED; the second pipeline read named
  by leg. A leg's box lines move (a mint's LAND now follows its process's adoption): name any digest that reads
  them.
- **The landing key:** `9ab505120376e654` → the regenerated one, ONE step, empty. The step walked twice on a
  copied BASE home is byte-equal to once; `land-data --dry-run` on an old-shape home (an offline leg's at BASE,
  and one holding a queued ask, an ended head-to-head and a refused fork) names nothing to translate and reads
  whole. The lander runs it on the desk's real home.
- **Parity, as facts:** one launch of each kind through each door (terminal, REST, host tool, embedded, seat)
  files the same job lines in the same order, less the adoption; `/potter-run` rides the terminal's.
- **Generated, same link:** `python scripts/build_specs.py` and `build_ts_types.py` after links 1 and 3;
  `LaunchAnswer` and `LaunchedJob` are the only served shapes that may move (`arm`, and what the END line says).
- **Docs, same commit:** `application/CLAUDE.md:61–63`; `docs/operations/access-model.md` where it cites
  `stages.py::admit_and_hold`; `backbone-v2.md`'s wave-4 row if its demonstration's words change;
  `.claude/skills/potter-run/SKILL.md`; the ledger rows. Report what `roadmap.md` should say. No paid run.

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `registry.py::_end` decides "refused" off three unrelated facts in one expression (:324–328): link 2 leaves
  it two; say what the third is.
- `JobRegistry.promote`'s child log is a `TemporaryFile` closed at adoption (:206–221): a promoted job's later
  words go nowhere. Link 3's log decision closes it.
- `worker.py::work` swallows every `Exception` into `StopOutcome.FAILED` (:44–46): prove each is filed first.
- `launching.py::launch_cancels` words three refusals as `task_uncancellable` (:257–264) off job fields: R01's.
- `CommandDispatcher._on_cycle` rebuilds a dispatcher to descend (:468): with `inline` gone, say what is left.
- `embedded_run.py::run_head_to_head` pushes an `Opening` per arm by hand (:152–158): link 4's.

**Push:** `arc/r04-launch-is-its-jobs-lines`; `wip/r04-launch-is-its-jobs-lines` after every commit.
**Report** (`out/r04-launch-is-its-jobs-lines-report`, ≤400 words): per link the commit and +added/−deleted;
every probe before → after; the refusal cells; the second-read legs; the landing key old → new and the step's
dry-run lines; every behaviour key unmoved; gate and `--against`; the resumed-run re-test's 20 runs. Appendices:
Rows closed (titles), Symptoms (fixed or rooted), holders added to Owns.
