# RECON: backbone v2, what remains (read-only, 2026-12-04, tip `93006d946`)

Read at `.claude/worktrees/wt-health`. Nothing was run: every verdict is from reading and `git grep` counts
(`hits/files` over `promptpotter/*.py`). Line estimates are guesses, marked [est]. [U] = not verified.

**The one finding:** the box log does not exist (`box_log|BoxLog|box\.jsonl` 0/0), and wave 3's demonstration, wave 4
and wave 6 all hang on it. Wave 5's demonstration passes; its leftover is the "Limits as holds" row. **Only two
remaining reshapes drop campaigns** (the limits, and the holder line leaving the cycle ledger), and they can share
one wipe. The box log wipes the jobs dir only.

## 1. Status

| Wave | Item | Verdict | What decides it |
|---|---|---|---|
| 2 | one opener for accounts | PARTIAL | `account.py::local_stores`, `stores.py::tenant_stores`, `api/deps.py::build_stores_from_identity` stand over `build_stores`; callers 28/15 |
| 3 | the box log | **NOT BUILT** | a job is `jobs/<id>.json` + `ended/` + `refused/` + `queued/` + `.live-jobs` + `unswept/` + `.landing` + `producers/*.lock`: `registry.py::JobRegistry._persist`, `_end`, `file_ask`, `record_pass`; `interlock.py::AdmissionGate`; `holders.py::in_flight` |
| 3 | one fold engine for account commands | PASSES | `command_log.py::_State` / `CommandBook`; `dispatcher.py` is the sole filer |
| 3 | resume as the first iteration | PARTIAL [U] | a resume-only plan path stands (`mint.py::resolve_resume`, `resumed_session`, `bench/resume.py::resume_with_divergence_check`); the loop itself re-enters. Low value, no chain proposed |
| 3 | one send door | PASSES | `spend_book.py::admitted` is the only settler (`ChargeBook.settle` has one caller); five clients enter it. The 12-03b plan's SENDDOOR is left with only the clients' `answered(` / `replied(` wording, no demonstration |
| 3 | declared wire | PASSES | landed as `50d282f5a` |
| 3 | **demo: "what is job X doing" is one log** | **RED** | the eight files and locks above, plus the cycle ledger's holder line |
| 4 | one worker entry, one run entry | **NOT BUILT** | two `__main__` workers (`runner/entry.py`, `queued_launch.py`); `run_watched`, `run_held`, `run_job`, `_run_opened` |
| 4 | launch carriers gone | **NOT BUILT** | `JobSpec` 9/3, `LaunchedAs` 9/3, `QueuedLaunch` 12/6, `HeldLaunch` 23/5, `LaunchRequest\|MintAsk\|ForkAsk\|Inline` 64/10 |
| 4 | forks as two records | PARTIAL | the two records exist (`lineage.py::CycleMintedRecord` carries `parent`, `forked_at_offset`, `cut_round`, `fork`; `CycleSupersededRecord`). Standing: the two-phase `opening.py::ForkCut` (31/7) and `launching.py::parse_cycle_start` (6/3) |
| 4 | **demo: a detached run needs a job id** | **RED** | `held.py::JobSpec` rides stdin with identity, hop, mode, budget, jobs dir and four roots |
| 5 | holds, claims, ceilings on the book; billed once | PASSES | `ChargeBook.file`; `campaign_store.py::read_ceiling`, `cycle_claim`; `MoneyFold._file`; `jobs/holds.py` is gone |
| 5 | admission is one pure function | PASSES | `money_admit.py::admit`, one caller (`admission.py::admit_money`) |
| 5 | **demo: one book record per admission** | PASSES, two caveats | one `charges.file(*lines)` write of N lines (`test_an_admission_on_a_cycle_is_one_book_write_and_no_ledger_line`). (a) A fresh mint writes the book more than once: `admit_money`, then `move_campaign_money` (from `open_cycle.py`), then `land_job`'s claim (read, not run). (b) `admit` is fed limits read beside the book (`campaign_share`, `_landed`, `read_account_wallet`): the debt row |
| 5 | home and install read once | PARTIAL | `home_from_env(` 8/5; `settings.X` 47/28 |
| 6 | holds as leases | **NOT BUILT** | a cycle's holder is the last `Hold.holder` line on its **cycle ledger** (`campaign_store.py::file_holder`, `cycle_state.py::CYCLE_HOLDS`), joined to the job file and two OS locks (`holders.py::holder_of`) |
| 6 | **demo: a delete under a held cycle refuses, from the box log alone** | behaviour PASSES, source RED | `opening.py::destroying` → `refuse_taken_cycle` refuses; it reads the ledger, a job file, a queued file and two locks |

## 2. Parked branches

None rebases: `git merge-tree` reports 33 to 229 conflicts each. None needs to. Checked by content (each
unlanded-looking commit's tests and symbols, looked up at tip with `git grep` and `git log -S`):

| Branch | Landed | Left | Path |
|---|---|---|---|
| `arc/v2b-dead`, `-m0`, `-j`, `-p` | all (`2ea33a954`, `3c1a31e68`, `c2895fbe2`, `7d7db809c`) | nothing; three test names were reworded by later tip commits (`6316fc9f3`, `9f6566fd9`), two never landed under their first wording | delete |
| `hold/book` (contains `hold/lease`) | all: `311773f07`, then x22 holds and x23 book | nothing found; `spawner_ended` is at tip with a test | delete last |
| `hold/lease` (private) | its behaviour is at tip | nothing to land | needs only the operator's word to delete; the bundle in `.scratch/wave-2/backup/` stays |
| `hold/queued-identity` (private) | its one own commit is superseded by the queue design at tip | one of its checks has no same-named test at tip: read once before deleting [U] | no landing |

## 3. The remaining work, as chains

| Chain | Wave | Wipe | [est] ± |
|---|---|---|---|
| A1 BOXLOG | 3 | the jobs dir only | +300 / −450 |
| A2 LIMITS + HOLDER | 5 (row "Limits as holds") and wave 6's ledger half | `charges.jsonl` and every cycle ledger, so every campaign and draft | +280 / −450 |
| A3 REVIEW | row "The review rides…" | none: `round.py::OptimizerFact` (key, label, text, value, kind) already carries such rows | +40 / −60 |
| B1 LEASE | 6 | none once A2 took the holder line off the ledger | +60 / −120 |
| B2 WORKER | 4 | queued asks only | +250 / −550 |
| C ENVDOOR, ACCT | 5 and 2 leftovers | none | −70 net [U] |

**Shared files.** `maintenance/landing_key.json` is rebuilt by every reshape: it is the landing's, no chain commits
it. `data_root.py`: A1 alone (its Host rows). `opening.py`: A2 `land_job`; B1 `refuse_taken_cycle`,
`slotless_opening`; B2 `ForkCut`. `admission.py`: A2 alone. `campaign_store.py`: A2 alone in batch A.

**A1 BOXLOG.** Owns `application/jobs/{registry,reaper,interlock,machine_status}.py`, `infrastructure/producer_lock.py`,
`holders.py` (`job_path`, `queued_path`, `refused_path`, `ended_path`, `read_job`, `in_flight`), `domain/job.py`,
`config/paths.py`, the Host rows of `data_root.py::INSTALL_KINDS`, new `domain/records/box.py`. Readers to keep
working, reported not edited: `maintenance/{landing,reset}.py`, `notices.py`, `run_phase_control.py`,
`infrastructure/run_state.py`, `main.py`.
- Moves: each `LAUNCH_MOVES` move is an appended line and `Job` is its fold; the side dirs, `.live-jobs` and
  `.landing` become events; `JobRegistry`'s public methods keep their names; each launch line carries its command id.
- Trap: `job` and `live-jobs index` are **SURVIVOR** rows, so an old job file refuses the landing as a file no row
  names. The operator's choice: clear the jobs dir by hand before the landing (counted, no live job), or the chain
  ships a row that drops them. The daily launch quota restarts either way.
- Red at base (`tests/test_security.py`, beside the registry's tests): a launch that queues, promotes, runs and
  ends; the lines naming its job id in `jobs/box.jsonl` read asked, queued, claimed, admitted, landed, started, ended
  in order, and the jobs dir holds no per-job file.

**A2 LIMITS + HOLDER.** Owns `domain/{money_admit,money_fold}.py`, `records/money.py`, `llm/{spend_book,wallet}.py`,
`store/{wallet_store,account_spend,campaign_store}.py`, `jobs/quota.py`, `admission.py`, `holders.py::holder_of` and
`hold_released`, `cycle_state.py::CYCLE_HOLDS`, `opening.py::land_job`.
- Moves: ceiling, share, reserve and quota are holds on the book and `admit(money, ask)` reads nothing else; a
  mint's ceiling and claim join the admission's one write.
- **Proposed, to spare a second wipe:** the cycle's holder is read from its claim on the book
  (`campaign_store.py::cycle_claim` already names the job and the ledger), and `Hold.holder` leaves the cycle
  ledger here. [U: a slotless job files a holder without `land_job`; the brief must give it a claim.]
  `grant.json` stays as it is: the row names charges and ledgers only.
- Red at base (`tests/test_spend.py`): a fresh mint appends to `charges.jsonl` exactly once from ask to LAND;
  `def held_wallet` 1 → 0; `file_holder(` 5/3 → 0.

**A3 REVIEW.** Owns `optimizer_contract.py::Reviewer`, `views/readout.py`, `runner/round.py::close_round`, potter's
`round_facts`. Red (`tests/test_scoring.py` [U]): the round-1 verdict is among the served round's facts;
`class Reviewer` 1 → 0. It belongs to no wave. L4 reads these checks, so it is worth having before the weekend.

**B1 LEASE** (on A1 + A2). Owns `opening.py::refuse_taken_cycle`, `slotless_opening`; `ChargeBook.money`'s liveness
read; `holders.py`. Red (beside `test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it`): with a held
cycle's book claim and job file hidden from the reader, the delete still refuses off the box fold; once the holder's
process is killed the fold shows the lease ended and the delete goes through.

**B2 WORKER** (on A1). Owns `runner/entry.py`, `initialization/stages.py`, `jobs/launcher/held.py`,
`queued_launch.py`, `jobs/spawning.py`, `commands/launching.py`, `command_events.py::QueuedLaunch`, `bench/fork.py`,
`domain/fork.py`, `opening.py::ForkCut`, `embedded_run.py`.
- Every `JobSpec` field already has a filed home, so no ledger moves: hop on the job; who asked and the run mode on
  the launch's command (A1 gives the job its command id); the admitted budget and the share on the book; the
  standing axes and the round allowance on the cycle's `StandingBudgetRecord`; the roots are the install's.
- Red at base (`tests/test_world_edges.py`): the worker module started with only a job id runs the admitted launch
  (today `JobSpec.model_validate_json` refuses it), and a promoted queued launch enters by the same module.

**C.** ENVDOOR owns the five `home_from_env(` readers (`pricing.py` 3, `capabilities.py`, `model_catalogue.py`);
red: a process whose environment changes after entry answers as before. ACCT owns the three openers; red: one
`def` opens stores. Neither wipes.

## 4. Ordering for the weekend

- **What a ledger wipe takes:** a run file that no longer loads goes with its whole campaign or draft
  (`data_root.py::run_unit`); `charges.jsonl` goes as a file. The measurement archive and the reuse caches are CACHE
  rows and stay.
- **Before L4:** A2, the only campaign wipe if it carries the holder line. If the operator declines that link, B1
  wipes the ledgers again and must land before L4 too, which pulls A1 in front of it.
- **L4 needs none of the chains to run.** It needs them not to land during it: `JobRegistry.close_for_landing`
  holds a landing off while a live job runs older code.
- **Can wait until after L4:** A1 and B1 (jobs dir only, taken with no run in flight), B2, C.
- **One day of cloud chains:** A1 ∥ A2 ∥ A3, one gated landing, one landing key. B1 and B2 follow on that tip if
  time allows. **The floor is A2 alone**, with A3 beside it for L4's sake.

## 5. Symptoms (a state the system can enter and not report)

1. **A hold with no admission.** `admit_money` files the book, then stamps ADMIT on the job file. A crash between
   them leaves money held under a job that reads unadmitted, and `CycleHolder.run` answers `None` for it.
2. **An unloadable job file holds its cycle and money for good** (`holders.py::hold_released`) and is left out of
   every listing (`JobRegistry._loaded`), so capacity undercounts it. Only `machine-status` names it.
3. **A promoted queued launch has no log** (`registry.py::promote`, `log=None`): a death before adoption is filed as
   "refused before its admission", with no cause.
4. **Two cleanup faults ride an exception note only:** an undeclared stop (`Opening.__exit__`) and a fork stub that
   was kept (`ForkCut.withdraw`).
5. **A job's history ends after seven days:** `reap_orphans` deletes the ended file and its refusal.
6. **A mint is admitted before it claims its cycle** (§ 1, wave 5 caveat a): under the gate, but a crash there
   leaves a job hold with no claim and no ceiling.
