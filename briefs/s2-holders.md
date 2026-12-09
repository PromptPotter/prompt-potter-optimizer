# s2-holders: a cycle's hold is its job's claim; every job is asked at one door

**BASE:** `a15038b00` (release/next with t1-test-tiers' first pass and g2-leg-store landed; wb1-electionb runs beside).
**Rules:** `common.md` binds you; where it differs, this brief wins.
- The box log is a SURVIVOR and moves by one pure step.
- Run data is wiped (operator, 2026-12-09).
- Users, API keys and grants are never touched.

**SPEC:** this brief and the ledger rows it names by title; delete each row you close.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

Every holder already has a job, but a cycle is held twice (claim and OS lock), three kinds are exempted by isinstance,
and each kind has its own opener in a 625-line shell.

## Links (one commit each)

Each link reaches the five doors on existing channels: the CLI and `/potter-run` verbs, REST's `launching.py` and
reads, the webapp's `machine-status` and run state, and `embedded_run.py` as a `host` launch. Probe counts were read
at `90b96d35e`; recount them at BASE.

### 1. The slot is the holder's value; one door asks every job [step]
A launch's holder states its slot:
- `machine`: a person's launch;
- `spawner`: an L4 inner run, on its spawner's slot, so it never queues and never meets `machine_busy`;
- `host`: an embedded run.

A pass takes a machine slot and a paid call none.
- **What goes:** `InnerRun` and `EmbeddedRun` fold into `CampaignLaunch`; `slotless_opening` goes.
- **Readers:** every `CampaignLaunch` site and holder isinstance reads the value (30 lines).
- **Counts:** no quota, meter, count or slot moves for any kind.
- **`machine-status`** lists every in-flight job with its slot.

Probe: `git grep -cE "slotless_opening|InnerRun\b|EmbeddedRun\b" -- 'promptpotter/*.py' 'tests/*.py'` 44 → 0.

### 2. A cycle's hold is its job's claim; the cycle and pass locks go
- **The holder** is the job whose claim the book filed last, while it is in flight on that cycle.
- **Run state** reads that job.
- **`declare_ended`** loses its lock take. Its callers (`reaper.py::_reap`, `opening.py::supersede_parent`) ask
  `holder_of` from `jobs/`.
- **`ProducerHold`** loses its lock and is renamed for what it keeps: the holder job's `RunControl`, the inbox void
  at the run boundary, and `paid_pass`'s pause.
- **A second producer** meets `refuse_taken_cycle`'s `CycleBusyError`, and `producer_live` leaves
  `shared/errors.py`'s roster.
- **What stays:** the producer token and `AdmissionGate`. The commit body states architecture §0.5's case.
- **Closes** **A live job holds its cycle until it is released**.
- **Wave 6's demo** becomes a test: a delete under a held cycle refuses, read off the claim and the box log, with no
  lock file.

Probe: `git grep -cE 'hold_cycle|release_cycle|cycle_held|hold_pass|release_pass|pass_held|ProducerHold|pass_lock|(layout|\))\.producer_lock\b|producer_lock = |producer_live' -- 'promptpotter/*.py' 'scripts/*.py' 'tests/*.py' ':!*/steps.py'`
82 → 0.

### 3. The admission shell falls to the pure rule
- **One door** asks a job of any kind:
  - its slot comes from its value;
  - its money comes from `money_admit.py::admit`, on one account read;
  - its hold and claim are filed in one write.
- **`paid_pass` and `paid_call`** stay as thin doors.

Probe: `git grep -cE "def (_arm_openings|_admit_call|_open_pass|_admit_opening|admitted_ask|admit_money|_decided)\b|class (_AdmittedCall|_OpenedPass)\b" -- 'promptpotter/*.py'`
9 → 0.

### 4. A group hold is a book line
- **What changes:** `CampaignStore.group_held`'s OS lock becomes a hold on the group on the book
  (`records/money.py::HeldOn`).
  - The act's jobs hold it, freed with them.
  - A second act meets `head_to_head_busy`.
- **Closes** **A group is declared beside its hold**.

Probe: `git grep -cE "group_held|write_json\(group_path" -- 'promptpotter/*.py'` 3 → 0.

### 5. The box log's cold read is bounded
- **The checkpoint:** `holders.py::read_box` resumes from a checkpoint at an offset, on `read_model.py`'s snapshot
  channel. A new file is a CACHE `KINDS` row.
- **It proves its prefix** without rereading it, never by mtime.
- **Nothing is cut** from the log.
- **Closes** **The box log grows without bound, and a cold start refolds all of it**.

Probe: `git grep -c "The box log grows without bound" -- docs/specs/code-debt-cleanup.md` 1 → 0.

## Standing old code (Owns: these defs and their holders)
- **Deleted:** 20 defs, 212 lines: those the link 2–3 probes spell (in `producer_lock.py` and `admission.py`), plus
  `opening.py::slotless_opening`, `job.py::InnerRun` and `EmbeddedRun`, `campaign_store.py::group_held` and
  `mint.py::_record_held`.
- **Rewritten:** 33 defs, ~610 lines.
  - `run_phase_control.py::ProducerHold`, `opening.py::supersede_parent`.
  - `holders.py::holder_of`, `CycleHolder`, `hold_released`, `BoxLog`, `read_box`.
  - `run_state.py::read_run_state`, `derive_run_state`, `producer_stamps`.
  - `campaign_store.py::declare_ended`, `reaper.py::_reap`.
  - `open_cycle.py::enter_cycle`, `arm_run_controls`.
  - `admission.py::request_jobs`, `paid_pass`, `paid_call`, `admit_arms`, `_ranked`.
  - `stages.py::admit`, `LaunchRequest.holder`.
  - `job.py::CampaignLaunch`, `launch_campaign`, `Job.holds_slot`, `Job.what`.
  - `quota.py::_slot_meter`, `check_launch_quotas`.
  - `registry.py::_counted_on`, `list_launches`, `draft_starts`.
  - `machine_status.py::MachineSlot`, `reset.py::_reaches`, `mint.py::_mint_all`.
- **Changed in part:**
  - `records/money.py::Hold`'s `on`;
  - `session.py::LaunchSpan.hold`;
  - `layout.py::CycleLayout`'s two locks;
  - `wallet_store.py::ChargeBook`, `money_fold.py`, `read_model.py`.
- **Small sites:** `launching.py`'s `InnerRun` read, and the lock reads in `cycle_addressing.py`, `bench/line.py` and
  `offline_run.py::forked_at_init`.
- **Readers:** `answers.py::machine_status`, `JobsDock.tsx` and `AccountUsageTab.tsx`.
- **Landing:** `steps.py::STEPS` and `data_root.py`'s rows.
- **The refusal code:** `shared/errors.py`'s `producer_live` entry.
- **Tests:** `factories.py::spend_book`, `_admitted_job`, `run_holding` and `claimed`, `world.py`'s lock wait, and the
  link 1–2 greps' facts (90 lines).

**Never touch:**
- `inner/`, `optimizers/` and `deploy-linux/`.
- The signatures of the launch carriers (S3's), `stages.admit` and `admitted_off_loop`.
- `cmd_close_admission`'s verdict word.

## The step
One `STEPS` row; WB1 shares it, so the lander re-keys.
- **`jobs/box.jsonl`** (SURVIVOR): each `asked` holder is re-kinded by its own fields:
  - `inner_run` becomes `spawner`;
  - `embedded_run` becomes `host`;
  - `campaign_launch` becomes `machine`.

  `scoring_pass`, `paid_call` and every other line pass unchanged. Any other kind refuses, its line named.
- **Cycles' `.runtime/producer.lock` and `pass.lock`:** removed and counted. One that a live process holds refuses.
- **`money_book.jsonl`:** the widening is additive. A line S2 does reshape is translated or refuses.
- **Wiped:** campaign and inner trees, and `groups/*.json`.

## The clock (a slot door moves L4's; the post-Window-B C0 reads this)
Report:
- **a.** The `spawner` capacity and where it is set (today `spawn.py`'s `max_cells_in_flight=4`).
- **b.** That no inner job counts in `occupied`, `list_running`, `concurrent_running` or the daily count.
- **c.** Inner asks refused or queued (0), and the peak concurrent inner jobs.
- **d.** Gate entries per inner seat, at BASE and at the tip.
- **e.** The offline L4 leg's wall per cell, at BASE and at the tip.

If a–e are unmoved, L3's clock stands. Otherwise the C0 re-reads it.

## Fences
- **T1:**
  - **Why:** most test holders sit in files T1 moves, and an edit across a split cannot land. So S2 builds on T1's
    first pass and edits those facts at their new paths.
  - **The unmoved three:** `test_security`, `test_identity` and `test_scoring` are edited in place, and T1's second
    pass waits on S2.
- **WB1b and G2:** G2 landed; `wb1-electionb` runs now from the same base and lands first.
  - **`offline_run.py`:** S2 edits only `forked_at_init`; WB1b edits the rest of the file but not that function.
  - **`test_scoring` and the archive facts:** S2 edits only its holders' facts; WB1b edits the election's.
  - **The landing key:** both move it; the lander chains the two steps.
  - **Timing:** S2 lands before WB1's seat C0 or after its authored round.
- **S3:** S2 makes `ProducerHold` and `LaunchSpan.hold` lock-free; S3 replaces them.

## Symptoms (root-fix or file)
- **The grant row:** `data_root.py`'s `grant` row is RUN, but `_grants_on_books` says every wipe keeps it.
- **The book:** `CHARGES` is RUN, so `plan_reset` drops it, yet `claim_campaign_id` says charges outlive every wipe.
- **A stale comment:** `spawn.py::_open_seat`'s comment names the deleted door, and S3 rewords it.
- **An admission gate is per registry instance.**

## Proof
- **Per link:** each probe and `gate.py --changed`; `piece_edges` by pair, none raised.
- **At the tip:**
  - the full gate with `--against`, per `common.md`: every leg's decisions, requests, digests and fingerprints
    UNMOVED;
  - if it refuses on the box shape, name the refusal and leave G2's comparer alone.
- **The landing:** `land-data --dry-run` on BASE's world home, its L4 leg included, names the re-kinded lines and
  locks.
- **The seats:** each L4 pin seat's `source_pin.instrument`, equal at BASE and at the tip.

## Docs, same commit
`application/CLAUDE.md` § Run admission, the `holders.py` docstring, `persistence-and-state.md` § Phase and liveness,
`access-model.md`'s slot line, `backbone-v2.md` waves 5–6, the closed rows, and § 06's Target.

**Push:** `arc/s2-holders`. **Report** (`out/s2-holders-report`): the `common.md` report, plus the step's counts, the
clock (a–e) and the seat print.
