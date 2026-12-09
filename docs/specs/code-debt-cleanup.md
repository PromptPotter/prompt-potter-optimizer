# Code-Debt Cleanup — Backlog

**Only work that is blocked or multi-arc** — including every shape a pass noticed off its task (root
`CLAUDE.md` `<situational-awareness>`). Anything one edit closes is fixed in the pass that found it; never
the root of a patch just shipped (root `CLAUDE.md` `<root-fix>`). An item ships by being deleted. Rows are
grouped by area, the 14 areas of the cleanup map; each section opens with the area's Target and the modules
no row yet examines. Each entry: `file::symbol` — the defect — the action — **Rides with:** the chain that
reaches it ([`backbone-v2.md`](backbone-v2.md) § How it lands), or **Held:** why none can yet (a
digest, a decision, a mechanism, a served change, a survivor) — **Re-test:** the command or question that
says it still stands. Run the re-test before acting. A chain re-tests its rows in its census and deletes each
row it closes. A root closes the rows it names by title without restating them; each goes when its own re-test
passes. Counts are `git grep -cE` hits/files over `promptpotter/` unless a path is named.

## 01 · Records spine and the round envelope

**Target:** A round is a neutral envelope: PROPOSE, MEASURE, SELECT, ADAPT, the headline derived, no field
naming a layer, a critique or an elimination rule (§0). Every ledger fact is a `CycleRecord` in a module of
its own under `domain/records/`, read by kind; a pass that measures is one record with an arm; no record holds
a value another derives; no field without a reader. No I/O, no async; a rename costs a migration step at the
landing, so shapes settle before L4 spends.

**Unexamined:** none (w11-records2 read `results_health.py`, `arm_reading.py`, `wire_record.py`,
`export.py`, `candidate_diff.py` and `shared/errors.py`; what it found is a row below). Of the 51 models a
`RoundStatement` nests, 2 name a reader on themselves and 43 are read in several modules.

- **The layering is fictional at runtime**: the package holds no function-local import and its
  runtime file graph is acyclic, but 9 `TYPE_CHECKING` imports lie on a file-level cycle, so a
  type-only block hides each knot rather than cuts it. The knots left:
  - the store hub, three: `account_trail` and `dataset_access` type `stores.Stores`, while
    `spend_book` types `campaign_store.CampaignStore`. Each takes the whole hub
    where it reads one part. A protocol per part only renames the hub (wr4-hub was built that way and
    dropped). The root is that each part is handed the part it reads, which goes with `RunScope`'s
    fields. `account_trail` cannot be handed `campaigns` (b5-scope stopped there): `workspace_lines` reads
    seven `CampaignStore` members, and `campaign_store.py` imports `account_trail.py::bank_before_removal`
    back. Its cut is `workspace_lines` moving to its one caller, `application/account.py`;
  - the node document, two: `pipeline_params` and `search_point` type `pipeline_schema`;
  - `datasets/origin_readiness.py` types `pipeline_resolve.py::Resolution`, and no move names it;
  - potter's dispatch, two: `bundle.py` types `facade.py`, and `compose.py` types `bundle.py`.

  Action: each knot is cut at its root, held by `complexity_ledger.py::_type_cycles`. **Rides with:**
  the move that owns its files. **Re-test:** the `type_cycles` row of `BASELINE` falls to 0 with no
  module added to cut it.

## 02 · Store, ledger, projections, landing

**Target:** One ingress (`CycleEventLog.append`), projections that are checkouts nothing reads back, the
archive one content-addressed tree filed by the dataset a row measured, `MeasurementArchive` its only gateway.
A line's fold is stated once and read by one keyed read `(hop, scope, fold)`. Every file migrates at a landing,
one step per landing-key move. The store holds no money rule and no served shape.

**Unexamined:** `maintenance/archive_maintenance.py` (w11-store2 read every module under `store/**`
and `landing.py::landing_key`; what it found is a row below).

- **`MutedLog` has no production binder** (x15-kern, 12-02): only tests bind `ledger.py::MutedLog`, yet
  `telemetry.py::billing_ledger` and `bench/fork.py` each raise on a muted scope. Root: if no probe render lands,
  the mute and the `None` returns of `bound_ledger` / `append_record` go. **Re-test:** `git grep -c MutedLog --
  promptpotter` is 0.
- **An install or research definition edit ticks no feed** (those tiers sit off every stamp); the cells ETag
  does move (`dataset_access.py::definition_version`). **Re-test:** a definition edit moves the dataset's feed version.
- **A sandbox deleted alone stays cached; evidence locates its subject twice** (x15-feed, 12-03):
  `cycle_reads.py::_Owned.sandboxes` keeps a sandbox until its owner's version moves, because `io.py::stamp`
  stamps no owner for a write under `.inner/`; `evidence/read.py::evidence_version` runs `_at` per subject and
  `subject_evidence` runs it again (`_Located` is not carried from the validator to the body). Root: a write under
  `.inner/` stamps its owner; the validator hands its location to the body. **Re-test:** a spy on `_at` counts one
  call per subject per read.
- **On Windows a replace is refused while a reader holds the file**: one thread looping `write_bytes`
  and four looping `read_bytes_optional` on one file for 20 s saw 86 of ~210 writes raise `PermissionError`
  past `store/io.py::_atomic_replace`'s three tries, at 6fa93bab0 (whose reads retry, 0 refused, where
  fdad7947d's refused 49). Live 2026-11-19: it cut an L4 outer cell on the desk (`multistep-wide__773fe8`
  round 1, C1.3 #000: `PermissionError: [WinError 32]` replacing an inner job file under
  `.promptpotter/jobs/`); 94 of 182 writes refused at `61fff035c`. Two fixes measured and reverted:
  reads sharing delete (a `CreateFileW` opener) alone refuse more (95 of 99), as `os.replace`
  (MoveFileEx) refuses any destination still open; adding a POSIX rename (`FileRenameInfoEx`,
  replace | posix) lands every write, but reads then see the file absent in bursts (0, 163, 167,
  382 of ~10k a 25-s run), an immediate re-open included, which is a silent wrong read. **Decided
  2026-11-27:** hold it and keep the retrying reads: both measured fixes were worse, and the box (Linux)
  is untouched.
  **Rides with:** rel 2. **Re-test:** the hammer, 0 refused writes and 0 absent reads.
- **A landing waits on every live producer on another commit, whether or not the ledger shape moved**,
  and on nothing else (`jobs/registry.py::JobRegistry.close_for_landing` reads the jobs holding spend):
  a server or read verb on other code holds no job, so `jobs/interlock.py` guards nothing against it,
  and a busy box may never land. Beside it (reported), a deploy dying mid-landing wedges every launch:
  `update.sh` dying after close-admission leaves the landing marker (`interlock.py:36-47`), so the old
  code refuses every launch with `landing`. Action: key the wait on a digest of the `CycleRecord`
  schema the code writes, held by every live process, in place of `config/settings.py::CODE_REVISION`
  through `jobs/interlock.py` and `deploy-linux/update.sh`, and back the marker by the deployer's OS
  lock. **Rides with:** rel (the landing stamp now orders by version, `landing.py::LandedStamp`); its Owns gain
  `jobs/interlock.py`, `jobs/registry.py::close_for_landing` and `deploy-linux/update.sh` (a box change:
  that hunk asks). **Re-test:** a landing that moves no record shape refuses while a run is live; a
  deploy killed after close-admission leaves no marker the next launch refuses on.
- **`write_json` writes with `indent=2`** (tw-q): `infrastructure/store/io.py::write_json` indents
  every file it writes, the dashboard's on every write included, and an indent forces json's
  pure-Python encoder. A run folder is a headless UI that people read (compact JSON is
  machine-only), against the encoder's cost on every write. **Decided 2026-11-27:** price both first; the
  run folder stays indented; only `dashboard.json`, which nothing reads back, is a candidate for compact. **Rides
  with:** wave 6. **Re-test:** a cProfile of one world run ranks `json.encoder` below tw-q's
  frame list, or the format is a decision with its reason.
- **`list_campaigns` drops an unreadable manifest into a log** (hubs-2, 11-18):
  `promptpotter/infrastructure/store/campaign_store.py::CampaignStore.list_campaigns` —
  `logger.warning` then `continue`: the account holds a campaign no surface reports — the
  survey has a typed unreadable row — **Rides with:** `area 02's chain` — **Re-test:** a
  campaign with a corrupt manifest appears in the listing as unreadable.
- **The reaper walks the sandboxes itself** (x16-acct, 12-03): `jobs/reaper.py::reclaim_orphan_sandboxes`
  is a fifth `iterdir` over `inner_sandboxes_dir` beside `store/layout.py::sandbox_owner_rows`, and keeps an
  unreadable owner unreported. Root: it reads the rows and faults the unreadable one. **Re-test:**
  `git grep -c read_sandbox_owner -- promptpotter` reads 0.
- **A sandbox with no owner file is unlisted; the storage total omits readable ones** (x16-acct, 12-03):
  `store/layout.py::sandbox_owner_row` reads `None` for a sandbox with no `owner.json` and no report lists it;
  `storage_report.py::workspace_storage`'s `total_bytes` leaves out the inner sandboxes an account owns.
  Root: every sandbox is a row counted under its owner, an ownerless one listed to the host. **Re-test:** a
  minted inner sandbox's bytes are in its owner's `total_bytes`; one with no `owner.json` is in the host's report.
- **An append into a deleted account re-makes its tree** (s2-notices, 11-28): `store/io.py::_created`
  makes missing parents up to a campaign, cycle or draft anchor, and an account workspace is no anchor,
  so a straggler write after `delete_account` re-opens a tree with no user in it. The self-delete's ack
  steps around it (`dispatcher.py::Applier.erases_filing`). Root: the workspace is an anchor that only
  an account's opening makes, and the flag goes. **Re-test:** an append into a deleted account raises
  `NotFoundError` and leaves no directory.
- **A deploy moves the live tree under the running server** (deploy gap, 11-29): `deploy-linux/update.sh`
  resets the checkout, syncs and builds, and only then stops the server. For 10–47 s the old process reads
  the new tree's assets. On 11-26 an outside user's results view answered 500 for 45 s, because the old
  server read the new `promptpotter/assets/datasets/defaults.yaml` and refused its new keys (`stored_config_invalid`).
  Root: the box installs the wheel CI already builds (plus pins exported from the lock) as a release beside
  the live one, and switches at the stop. **Re-test:** `deploy-linux/update.sh` runs no `git reset` on the live tree.
- **A read through the shared index writes a snapshot** (x15-kern, 12-02): `read_model.py::LedgerIndex._snapshot`
  writes under an opened home on a read path, so any read a landing's plan adds would bring the dry-run write back.
  Root: a snapshot is written by a writer, never a read. **Re-test:** a dry-run that reads through the index leaves
  the data root's file list unchanged.
- **A chain-lifting mint is told apart in two places** (x20-linewalk, 12-03): `cycle_state.py::CycleState.record_rounds`
  and `read_model.py::_own_record` each write `sibling_cycle_id(parent) is None`. Root: the minted record says it.
  **Re-test:** `git grep -c "sibling_cycle_id(parent) is None" -- promptpotter` 2 → 0.
- **A fork's audit of a parent round reads the parent at its head** (x20-linewalk, 12-03, a symptom):
  `read_model.py::round_audits` reads the parent's audit as it stands now, not as of the fork's cut, so a parent that
  re-ran a round after the cut audits its re-run. **Re-test:** a fork's audit of a round below its cut is unchanged
  by the parent re-running that round.
- **Single-caller store delegators stand where their caller sat outside the store chain** (x21-storeio, 12-03):
  `campaign_store.py::CampaignStore`'s `arm_acts` and `dataset_names` each have one caller
  (`evidence/head_to_head.py`, `hierarchy_listing.py`). Root: each folds into its caller. **Re-test:**
  `git grep -cE "def (arm_acts|dataset_names)\b" -- promptpotter/infrastructure/store/campaign_store.py` 2 → 0.
- **A group is declared beside its hold** (x23-initwords, 12-03, a symptom): `mint.py::_mint_all` writes the group
  file through `store/io.py::write_json` inside `campaign_store.py::CampaignStore.group_held`'s lock. Root:
  `group_held` yields a writer. **Re-test:** `git grep -c "write_json(group_path" -- promptpotter/application` 1 → 0.
- **One-statement store wrappers called from outside the store chain** (x24-journal, 12-03): `CampaignStore`'s
  `inbox`, `iter_cycle_ledgers` (`jobs/install_spend.py`), `cycle_claim` (`launcher/opening.py`), `ceiling_of`
  (`launcher/admission.py`), `run_held_cycles` (`cycle_addressing.py`) and `mark_producer_vanished`
  (`jobs/reaper.py`), and `MeasurementArchive.files_signature` (`scoring/closed_rounds.py`), each forward one
  statement to one caller outside the chain that owned the store (`arm_acts` is the row above's). Root: each folds
  into its caller, where the readability bar keeps it (a name a reader looks for stays). **Re-test:** `git grep -cE
  "def (inbox|iter_cycle_ledgers|cycle_claim|ceiling_of|run_held_cycles|mark_producer_vanished)\b" --
  promptpotter/infrastructure/store/campaign_store.py` 6 → 0.
- **A job names its workspace by an absolute path** (landing review, 12-04): the box log files `Job.workspace` as the
  home's absolute path, so `reset.py::_reaches` reads no reach on a root that moved (a restored backup, a clone), and
  a wipe there passes a queued job's workspace. The landing's proof on a clone therefore refuses any live job
  (`landing.py::_proven_on_clone`) where it should read reach. Root: a home-relative workspace, one box-line step.
  **Re-test:** a queued job in one tenant's workspace lets a step-pending proof delete another tenant's torn mint.
- **A proof's clone leaks through three edges** (landing review, 12-04): `io.py::rmtree_robust` on a `PermissionError`
  chmods through a clone's link, so the original's mode moves; an `rmtree_robust` that raises in
  `landing.py::_proven_on_clone`'s `finally` masks the proof's result; and a dry run's refusal names paths under the
  clone, gone once it ends. A write's temp file caught by a dry run over a live root reads as a file no row names.
  Root: the clone is removed without a mode change, and a proof's paths are said on the root. **Re-test:** a dry run
  over a read-only file leaves its mode, and its refusal names a path that exists.
- **The origin proof reads no served graph** (L4 pilot, 12-05): the landing reads each workspace origin beside its
  definition and scorer's form as Start does (`landing.py::_start_why` → `datasets/prompts.py::proven_origin`), but
  names the scored node off the definition alone: a served graph's (no walks of its own, a chain's last declaring no
  `prompt_info`) is said `unproven`; a node the served graph alone fires (`PipelineNode.fired_on`) it assumes absent, so
  one would be refused wrongly; and a served node's own fields (a stray, an unplaced variable) are read at Start alone.
  Root: the landing reads the graph the dataset last resolved on (its last `resolved_run`'s `PipelineRead`).
  **Re-test:** an origin setting a field its served scored node does not declare fails `land-data --dry-run`, named; one
  on a node a served node's `fired_on` displaces passes.

## 03 · Runner, round, bench

**Target:** The bench walks a manifest's `default` once per round and `initial_population` in a round entered
with no population; it decides nothing an optimizer owns and imports none. Init writes a frozen `Session`, the
runner only its span (`Launch.span`); one `RunScope`; a stop is a `StopReason` declared at one door; resume and fork
read standing rounds off the ledger.

- **A bench's state and its reading are returned apart** (x20-oneworld, 12-03): `domain/bench.py::bench_status`
  answers a state and a `vs_origin` that `state is READ` does not narrow, so `bench/line.py` asserts
  `isinstance(status, UnreadBench)` and `UnreadBench` cannot take the pair. Root: one sum type per reading, its
  state the variant. **Re-test:** mypy narrows a read bench with no `assert`.
- **An individual's walks are folded twice** (x20-pairrows, 12-03, a symptom; x21-evidence closed the `comparison.py`
  half): `domain/round.py::InRunCells.sheet` in memory and `scoring/closed_rounds.py::walks_sheet` off the archive.
  **Re-test:** `git grep -cE "individual_cells\(" -- promptpotter` 2 → 1.
- **A scorer's proof is a property read's side effect** (x18-scorer, 12-03): `initialization/open_cycle.py::open_launch`
  and `initialization/scoring_scope.py::arm_diagnostic_scoring` read `session.scoring` (`# noqa: B018`) only so
  `Resolution.proven_scorer` and the judge checks refuse before spend. Root: the proof is made where a resolution
  meets its connector, `initialization/wiring.py::bind_resolution`. **Re-test:**
  `git grep -c "noqa: B018" -- promptpotter` is 0.
- **A resumed run's cycle is emptied under it** (W parity, 11-29): at `a94f68ad0` under a loaded desk, offline
  `capo/pressed-resumed` exited 1 at `runner/entry.py::close_cycle` → `bench/line.py::bench_line` →
  `pipeline_resolve.py::drawn_partition`: "cycle_cb299c43893b holds no bank partition". The cycle's directory was
  empty while the run held it. The same leg is green at each of W's six remainder commits run alone. Suspected
  root: a resume's opening or a landing deletes a cycle it reads as a stub (`jobs/launcher/opening.py::deletable_stubs`,
  `destroying`) while the press's process still writes it. **Re-test:** the leg run 20× beside a CPU load
  stays green, and a delete under a held cycle refuses.
- **A reference read of a walking arm is no walk of its own** (x13-fold, 12-02):
  `bench/node_context.py::measure_as_parent` never announces its read, so it inherits its panel walk's ordinal; x13-fold
  stopped it re-filing that walk's cells, not the borrowed ordinal. Root: the reference read is a walk with its own
  ordinal. **Re-test:** a re-proposed parent's reference read files lines under an ordinal no panel walk holds.
- **A pass's standing cell is chosen by line order** (x13-fold, 12-02): `domain/cycle_state.py::StandingRounds.passes`
  keeps `WalkedCell`s with no grade, so the last line wins, not `CellSheet.filled_from`. Root: passes are narrated as
  graded rows like an arm's. **Re-test:** a pass cell refiled with a worse grade later stands on the graded fill.
- **An arm's label is reused across a fork's branches** (EP 08, 12-02): `domain/arms.py::arm_name` labels
  `C{round}.{index}` by position in the cycle, so two branches of one line both hold a "C11.3". Root: a label is
  unique per line, not per cycle. **Re-test:** no two arms of one line share a label.
- **A spend halt after a round's arms are measured closes no election** (EP 08, 12-02): a levi run halted on its
  cap after all of round 2's arms were measured; no SELECTED or HELD line was filed, and the stop's hard samples
  named only round 1's cells, so round 2's spend appears nowhere in the stop. x19-endings swept levi over 17 caps
  and gepa over 14 on the offline world: every cut inside a pass left a walk short, and a cut just past the last
  arm's last cell already closes the round at base (`loop.py`'s boundary reads `budget_stop`). So its fix
  (`turns.py::run_walks` keeping a cut once every walk is decided) is held, unproven. Owner [U]. **Re-test:** a
  real capped levi or gepa run's `rounds/round_NNNN.json` against its `round_entered` records.
- **`StopOutcome.SUCCESS` names two facts** (x19-endings, 12-03): "concluded on its own terms", which seven
  readers read (`l4/proxies.py`, `bench/cycle.py`, `command_reading.py`, the teleprompter, `domain/bench.py`,
  `account_trail.py`, `views/readout.py`), and "found something". `NOTHING_KEPT` is the first and not the second,
  so its warn tone is `phases.py::stop_mark`'s one per-reason exception. Root: split the outcome once a second stop
  needs that shape. **Re-test:** `git grep -n "is StopReason.NOTHING_KEPT" -- promptpotter` stays at 1.
- **A pass's kept cut is said in two places and can be dropped** (x19-endings, 12-03, a symptom):
  `turns.py::run_walks`' keep reads `keep_cut` OR'd with the pass kind's `keeps` in `drive_pass`, and
  `bench/node_context.py` and `bench/held_out.py` drop `DrivenPass.end`, leaning on the boundary's `budget_stop` or
  the next send's refusal. Root: the pass kind owns "keeps a cut" whole, and `DrivenPass` makes a dropped stop
  unrepresentable. **Re-test:** one keep input; no caller discards `.end`.
- **A round's walk is a tuple its readers decode by position** (x27-seat, 12-04, a symptom):
  `optimizer_contract.py::RoundWalk.walked` returns `(seeds, proposers, seated)`, which `runner/round.py` reads as
  `walk.walked[2]` and unpacks with `_`. Root: `walked` returns a model with named fields. **Re-test:**
  `git grep -cE "walked\[[0-9]\]" -- promptpotter` 1 → 0.

**Unexamined:** `runner/round.py`, `initialization/scoring_scope.py`, `embedded_run.py`,
`session.py`, `bench/export.py`, `domain/activity.py`,
`bench/resume.py`, `origin.py`, `bench/node_context.py`, `bench/cycle.py`,
`bench/line.py`

- **A resume's wait is unattributed**: on the box a resume takes up to 72 s to be applied, while
  offline its `open_launch`, `open_cycle` and `close_init` total about 0.3 s and the landing stamps once
  per schema, so the wait sits on the backend's network edges (every symbol is present, but the box
  half is unchecked; bac873699, landing 41, changed the TermNorm term push, so that candidate's cost may
  have moved). A detached resume opens its session once now, in its own process (w8-launch4,
  `stages.py::HeldLaunch`). Action: time `probe_backend`,
  `served_pipeline`, `ensure_model_capabilities` and the term push on the box for one paused cycle, then
  drop whichever one a resume re-does. **Rides with:** box (it needs the box measured), whose Owns gain
  `initialization/open_cycle.py` and `initialization/wiring.py`. **Re-test:** time `start-run` → its `applied`
  ack on a paused cycle.
- **A max-press resume replays on timing** (ml-7): at press max the offline run's `capo/resumed` and
  `gepa/resumed` legs differ run to run on the base itself (capo-only rerun 3×: 3 of 3 moved), so
  equals-main at max cannot pin them; at max a 1-SIGINT `new` can also finish before the signal lands
  (`offline_run.py`'s capo signal leg exits 0, not 130). Root: a resume replays the reads the run filed,
  whatever the press. **Held:** unreproduced at ml-8 (4-core cloud: 0 of 3 moved at press 16, 0 of 3
  at 64); reproduce it first. **Re-test:** three runs at press max leave `capo/resumed` and
  `gepa/resumed` UNMOVED against each other.
- **`ScoreboardRow.rank` is read by no one** (x14-recs, 12-02): every caller of `Round.ranked` reads
  `.reading`. Root: `ranked()` returns the readings and `ScoreboardRow` goes (its holder `scripts/offline_run.py`
  too). **Re-test:** `git grep -c ScoreboardRow -- promptpotter scripts` is 0.
- **A walk's window type is spelled twice** (x14-recs, 12-02): `scoring/walk.py::Armed` beside
  `store/command_log.py::LookaheadWindow`. Root: `LookaheadWindow` carries `expires`, set where the command log
  folds the press. **Re-test:** `git grep -c "class Armed" -- promptpotter` is 0.
- **A held scoring phase polls the command log per tick** (x14-recs, 12-02): `scoring/turns.py::_ScoringPhase.wait`
  re-reads `_armed` every `HELD_POLL_S`. Root: a press signals the phase that waits on it. **Re-test:** a held wait
  reads the command log once per press.

- **A dataset-level measurement log grades under its definition's unlocked criterion** (w11-runner
  census, 11-28; wr-scorer, 11-29): `promptpotter/application/views/measurement_log.py::_leaderboard_page`
  builds `Resolution(config, …)` off the definition's config when the scope names no cycle, so a dials
  definition is graded by the scorer no campaign ran, and there is no `ScoringLockedRecord` to read: each
  campaign locks its own. The root is a decision of which scorer a cycleless read serves — **Rides
  with:** W — **Re-test:** `git grep -n "Resolution(config" -- promptpotter/application` is empty.
- **A cold dashboard read races its facts' first write** (wr-scorer, 11-29): `served_dashboard.py`'s
  `ServedDashboard(**banked | …)` raised 34 `extra_forbidden` errors for `DashboardFacts` on a launch's
  dashboard read while starting up, and `webapp/e2e/cold/launch.spec.ts` saw a 500 on `/dashboard` once; both
  green on rerun. Suspected root: a read of a half-written banked file, or a model built before its class
  completes. **Rides with:** area 11's chain. **Re-test:** a dashboard read during a launch's first write
  answers the starting state, never a 500. wr2-fold: not reproduced offline, and the fold does not touch
  it; the half-written-file suspect is `served_dashboard.py`'s.
- **A line's spent rounds are spelled at three sites** (w11-store, 11-28):
  `promptpotter/application/bench/line.py::line_round_budget`, `runner/entry.py` and
  `inner/spawn.py` each sum or flatten `LineSpan.own` over a line — one function of the
  line's spans — **Rides with:** `area 03's chain` — **Re-test:**
  `git grep -c "span.own" -- promptpotter` is 1.
- **A ceiling stop cannot name the raise that lets a resume send** (read 12-02, x13-stop 12-02): a share with any
  room admits one send of any bound (`spend_book.py::_admits`), so a cap 1 token past the record's count and the
  set-aside a resume holds again (11,550) sends `l1_critique` (holds 24,691, spends 1,200) and refuses
  `l1_generate` (holds 40,229) before a cell; a dollar cap 1 cent past runs one cell. What a round spends before
  its first cell is bounded by no one hold, and the filed `StopSpend` carries no set-aside (the bench released
  it). Root: the stop files what a resumed round's sends hold before a cell. **Re-test:** a resume raised by the
  amount a stop names runs another cell, on either axis.
- **An unpriced arm's optimizer seconds read 0** (x17-benchrows, 12-03): `head_to_head_price.py::_arm_price`
  sums `calls_s` into `ArmPrice.wall_clock_s` and `serial_s` with a 0 optimizer share where the treatment never
  ran, the zero-for-unknown the arm's `usd` dropped. Root: a share no campaign measured is `None`, and so is the
  sum. **Re-test:** an unrun treatment's `wall_clock_s` is `None` (`test_spend.py`'s bench rows pin 0 now).
- **A crashed bench pass reads open forever** (x21-state, 12-03, a symptom): `cycle_state.py::BenchOpenFold` folds
  the bench bracket on the own ledger and never resets, while `dashboard_fold.py::DashboardFold`'s bracket resets at
  a wiring. A pass that dies inside its bracket leaves the cycle's bench open: a state the run can enter but not
  report. Root: one bracket on the cycle fold, closed by the next wiring. **Re-test:** a world leg whose bench pass
  crashes reads the bench closed after the resume's wiring.
- **`declare_line_bench` and `cycle_bench` read a line under two scorers** (x22-onepass, 12-03):
  `bench/line.py::declare_line_bench` grades under `session.scoring.scorer`, while `cycle_bench` (the served read:
  hierarchy listing, `held-out` admission) grades under `Resolution.scorer`. Root: one scorer per resolution, so
  `declare_line_bench` is `cycle_bench(..., launch=)`. **Re-test:** `git grep -c "def bench_under" -- promptpotter` 1 → 0.
- **A read bench's pair is carried apart from its state** (x23-readings, 12-03; narrows the two `UnreadBench`
  rows): `bench/line.py::read_bench` keeps `assert isinstance(status, UnreadBench)` because `bench_status` decides
  READ off `PassOutcome`s while `_Graded.vs_origin` is read in application (`pair_on_bench` needs `RoundPairs`).
  Root: `ReadBench` carries its `ReadPair` (or `bench_status` takes the pair and a READ selection's absent pair is
  unrepresentable). **Re-test:** `git grep -c "isinstance(status, UnreadBench)" -- promptpotter` 1 → 0.
- **A bench column's own level is read by name beside its grade map** (x23-readings, 12-03, a symptom):
  `domain/bench.py::BenchReading` reads its headline column by `getattr`, and `COLUMN_GRADE` maps the same columns to
  grades. Root: one column row carries both. **Re-test:** `git grep -n "COLUMN_GRADE\|getattr(own" -- promptpotter`.

## 04 · Scoring, fitness, statistics

**Target:** One scoring gateway (`search_point_scorer.py`); a cell is a fact, never a grade; fitness is
formula- and mode-relative and served, never recomputed; one tenant δ ruler; two θ differenced only through
`comparable_to` / `lift_over`; no retry of a (sample, candidate) pair; the bench set is held out from every
optimizer node.

**Unexamined:** `scoring/sample_measurement.py`, `scoring/search_point_scorer.py`,
`scoring/formula/compiler.py`, `intelligence/indexes/axis.py`, `optimizers/row_policy.py`,
`domain/fitness_fold.py`, `scoring/walk.py`, `scoring/turns.py`, `domain/scoring.py`, `views/measurement_log.py`

- **A scorer is a tuple in code that each reader re-rules** (a live campaign on a JSON-object gold, 12-08):
  `formula/matchers.py::MATCHERS` is a dict literal, not a `Registry` as `scoring/judges/registry.py::JUDGES` and
  `connectors/__init__.py::CONNECTORS` are, and `Matcher` declares no gold it grades, no label policy and no reading of
  its own answer forms. Each reader therefore keeps a rule of its own:
  - `assets/datasets/defaults.yaml` seeds `label_match` on every upload whatever its gold;
  - `datasets/draft_build.py` offers `sorted(MATCHERS)` with no fit to the bank;
  - `pipeline_resolve.py::Resolution.labels` enumerates any closed set, so a JSON-object gold's 26 objects, contact
    names in them, were laid in the reply form as labels;
  - `round_health.py::OriginReading.out_of_form` reads `fell_back` as out of form and never asks the hits, so an origin
    whose 23 hits and 17 misses all fell back alike halted on a "format failure";
  - the landing's origin proof and step 125c re-derive the form off `matcher_of`, which raises a bare `SyntaxError` on a
    formula it cannot parse.

  Root: a scorer is a preset as an optimizer is (decisions § 0007): a registered member a third party ships with no
  edit here. It declares its whole contract: the gold shape it grades, the reply form it asks, whether it reads one of a
  closed label set, which of its answer forms are its own readings, its field verdicts, and the grader it ports, with
  each departure from it. Every reader asks the declaration:
  - the check-in drafts the member whose gold fits the bank (an object gold → `fields_match`) and says why;
  - labels enumerate for a label reader alone;
  - the origin gate blames the form only where the form parts misses from hits;
  - the landing proves a definition against it.

  **Held:** the operator's word (12-08): it all goes to the backlog, one multi-arc root filed before it is cut. The
  gate's misread and the gold-blind default are its first cuts, never patches beside it. A NeMo Gym verifier (#100)
  and a judge induced from a dataset ([`induced-judge.md`](induced-judge.md), #101) are members under the same contract
  (#102). **Re-test:**
  `git grep -nE "MATCHERS\[|sorted\(MATCHERS\)" promptpotter` hits the registry alone; an upload whose gold is a JSON
  object drafts `fields_match` with no edit; an origin whose hits and misses fall back alike passes the gate on form.

- **A grade's unit is spelled twice** (x13-fold, 12-02): `fitness_fold.py::pooled_band` (`column.unit or
  sheet.fitness_unit`) and `scoring/paired.py::grade_measurands` (`scorer.fitness_unit if column.unit is None else
  column.unit`) each resolve a `GradeColumn`'s unit. Root: `GradeColumn` resolves its unit under a fitness unit.
  **Re-test:** one def reads `GradeColumn.unit`.

- **A crash on a connector that cannot cancel names no cell billed after it** (x19-walkend, 12-03, a symptom):
  `scoring/turns.py::_ScoringPhase.discard` names the cells its decided walks bought, but on a connector without
  `cancel_stops_billing` it waits out no call in flight, so a cell that bills later is never named. Suspected root:
  `run_walks` awaits `land` only on a pause or a budget stop. **Re-test:** a crash mid-walk on a non-cancelling
  connector names every cell its walks were billed for.

- **The first verify after a pause started 38 s late (2026-11-06, live)**: the click shows from admission now
  (the pass's slot serves `starting` then `running`, and an unended command reads `working`), so no
  `accepted` ack is owed: that status is a loop's standing command. Between the slot's START and the
  phase's `enter`, `bench/held_out.py::verify_candidate` opens the session (`open_diagnostic`), scans
  the archive (`measurements_for_config`) and fits the ruler (`judging_ruler`); a warm verify entered
  in 1 s. Action: time those three on a cold verify, then cut the one that holds it. **Held:** a live
  verify on a paused cycle. **Re-test:** time `command` → the `verify` phase's `enter` in the ledger.
- **The warm gate counts no se_δ**: θ now reads each δ under its SE (`DeltaRuler.entries`), but the
  young-ruler joint MAP still shrinks δ̂ inward (slope 0.30 at 3 individuals per cell) and the warm
  gate warms on row counts alone.
 Root: δ by MML, or the warm gate reads se_δ.
  **Rides with:** readings' successor.
- **A constant paired side reads the `1/(4n)` floor, not the decided exact bound** (w11-scoring):
  `statistics.py::floored_se` is now the one constant-side rule (`_normal_posterior` and
  `difference_interval`'s graded side read it; the support bound is gone from differences), as the
  w11-scoring brief states decision 9. `briefs/decisions.md`'s 2026-11-27 header instead decides an
  exact bound on the share of cells where the pair disagrees (0/1 grades at n = 20: about ±0.17 for
  all ties, about [0.66, 1] for all wins), replacing the floor. Action: the operator names which;
  if the bound, it replaces `floored_se`'s body and the offline run names every moved pick.
  **Rides with:** area 04's chain. **Re-test:** `statistics.py` holds one constant-side rule, the one decided.
- **A read bench with no pair is unrepresentable only by an assert** (x19-walkend, 12-03, a symptom):
  `bench/line.py`'s `assert isinstance(status, UnreadBench)`. Suspected root: `_Graded.vs_origin` is optional
  where a READ selection always pairs. **Re-test:** the assert is gone and the type carries the pair.
- **A log's scope is said twice** (x18-scorer, 12-03): `views/measurement_log.py::_leaderboard_page` branches
  on `LogUnder.rows`' type while `CellsScope.hop` says the same (an `assert hop is not None`). Root: `CellsScope`
  carries a typed scope (dataset or cycle) its `LogUnder` is built from. **Re-test:** no `assert hop is not
  None` in `measurement_log.py`.
- **A readout's stop digest reads the pre-lock resolution** (x18-scorer, 12-03, a symptom):
  `views/readout.py::ReadoutProjection._stop_digest` reads the session's resolution held since `open_readout`;
  a dials lock moves only `scoring`, so no shown value moves today. Root: it reads `cycle_config(stores, at)`
  as `_rounds` reads `resolved`. **Re-test:** `_stop_digest` holds no resolution.
- **`Narration.basis` restates `CycleState.filed_basis`** (x18-scorer, 12-03, a symptom): `domain/narration.py`
  carries it, and `forked()` deep-copies it across a fork. Root: one fold clause. **Re-test:**
  `git grep -n "basis" -- promptpotter/domain/narration.py` names no basis of its own.
- **Held re-tests need world legs** (w11-scoring2, 11-28):
  - The origin panel under `vote: overlap` needs a leg asserting training rows ∩ measured rows = ∅.
  - The edited-scorer refit needs a world resume after `world.family()` edits the formula.

  **Rides with:** area 14's chain. **Re-test:** each leg exists and reads its claim.
- **Potter's crown files nothing where its leader's pairing went unread** (x15-decided, 12-03):
  `optimizers/potter/election.py` files `None` for the deciding pair there instead of the `UnreadPair` naming why, so
  `views/render/ansi.py` keeps an "on its own draw" fallback; `domain/arm_reading.py::_count` spells `own < expected`
  beside `ArmSamples.short`. Root: potter's crown files the unread pairing's reason, as `RankingSelector.select`
  does; `_count` reads `short`. **Re-test:** `git grep -c "on its own draw" -- promptpotter/application/views` is 0.
- **A round's health grade is stamped on, not derived** (x23-readings, 12-03, a symptom):
  `results_health.py::compute_round_health` grades onto its one build by `model_copy`, while `DegradationHealth`'s
  grade follows from its counts plus `permanent`. Root: grade and cause are functions of the stamped counts.
  **Re-test:** `git grep -c "model_copy" -- promptpotter/domain/results_health.py` names no grade.

## 05 · Spend, wallet, quota

**Target:** One `Budget` at four positions (asked, admitted, standing, spent); spent is a fold of spend facts;
only the run's spend book halts a run; an L4 inner cycle spends under its root's book; a send is filed once,
on the run that sent it; the payer is resolved per cell by `wallet.py::sending_key`; spend is the provider's
bill.

**Unexamined:** `infrastructure/llm/pricing.py`, `jobs/quota.py`, `spend_book.py`,
`domain/spend.py`

- **An L4 outer cell replayed from the archive reads its arm's spend as unknown, not a measured $0** (S2a review,
  12-05).
  - An outer cell's row carries no `step_tokens` on purpose (`inner/spawn.py` ~:335): its inner sends were already
    billed.
  - So a replay of that row files no `ReplayPart` (`bench/walk.py` ~:410). The arm then has no billed row, and
    `ArmReading.spend` serves null where the brief's contract is a replayed cell's $0.
  - Root: the outer row records what its inner run billed, without `cell_billing` billing it twice, so a replay
    files its measured $0.
  - **Re-test:** an L4 outer resumed over its archive serves each replayed arm `spend` $0, never null.
- **The live round's per-arm spend is proven by no leg** (S2a fix pass, 12-05): `CurrentRound.served` fills the live
  round's arms, but every offline leg ends with no live round. Root: a paused leg reads its dashboard mid-round.
  **Re-test:** the paused leg's served live arms sum, with the remainder, to the live round's bill.
- **The default host pin is a trial with no verdict**: `domain/pipeline_overlay.py::pin_default_routes`
  writes each model's default host into every node config, and `bench/llm_call.py:231` pins the optimizer's
  own calls too. Decided: a model keeps its pin only where its
  realized cache share and effective $/M beat running uncached. **Rides with:** tune 3. **Re-test:**
  the `spend by node:` block at each twin's `readout.log` stop (`render/ansi.py::render_spend_breakdown`).
- **`BackendClient.cells_paid_by` asks for the bound account on a remote backend** (w9-payer; x18-dbpay):
  `infrastructure/backend.py::BackendClient.cells_paid_by` reads `bound_account` for every connector, though
  only a `holds_own_sends` one reads the keys. Root: the payer rule asks for stores only where the connector
  keys its own sends, as `sending_key` does. **Re-test:** `cells_paid_by` on a remote connector with no
  account bound returns `"host"`.
- **The free fence asks for every provider, not the ones the run's nodes name** (x18-dbpay, 12-03):
  `free_tier.py::free_fence` reads `cells_paid_by(stores, connector, providers())` before any node is laid,
  so a free-tier account is fenced unless it holds a key for every provider; `anthropic` joined
  `providers()` with dbllmbench's payer. Root: the fence reads the providers the laid nodes name.
  **Re-test:** a free-tier account holding keys for its task's providers, and no `anthropic` key, runs a
  dspy task unfenced.
- **A self-sending connector's raise carries a `spent` nothing reads** (x18-dbpay, 12-03):
  `dbllmbench.py::_failure` raises `CellThrottledError(spent=...)`, but `backend.py` reads `exc.spent` only
  where the backend holds the cell's admission, and a `holds_own_sends` connector bills in-module. Root:
  `CellUnscoreableError.spent` belongs to connectors whose cell is one send. **Re-test:** `git grep -n
  "spent=" -- promptpotter/connectors/dbllmbench.py` is empty.
- **An outer's served overshoot shows its own calls alone** (wr4-money, 11-29): `domain/money_fold.py` keys
  `overshot` by `call.ledger`, and `served_dashboard.py` reads the cycle's own ledger key, so an inner call
  that passes its hold shows only on the inner's dashboard. Its money is counted; only the display misses it.
  Root: the fold files an overshoot under its job chain. **Re-test:** an L4 outer's dashboard serves its
  inner calls' overshoot.
- **No offline leg throttles a provider** (wr4-money, 11-29): no `provider_hold` lands in any leg's ledger, so
  the filing rule is proven only by pytest. Root: the L4 leg's world answers one 429. **Re-test:** the L4
  leg holds at least one `ProviderHoldRecord`, each on its sender's ledger.
- **A cell is held far above its bill** (v0.9.0 preview, 11-30): all 630 cells were held at 119,112 tokens,
  against bills 57–450× smaller (median 153×). 119,112 = 3 attempts × (31,000 + 512 + 8,192): the
  `spend_bound` the backend serves on the node (read 12-01 off a run's `resolved_run`), which
  `scripts/offline_world.py` copies. Near its cap a walk therefore sends one cell at a time, and a send
  inside an L4 inner run is refused on another inner run's hold with settled room left. At Max speed
  over several arms, `turns.py::affordable` admits cells past the read on the spend settled so far: two
  latencies bill the same number of cells and read different rows (read 12-01, cells billing 93% of their
  hold). A cap lowered while a planned cell has not taken its hold ends the run early through the refused
  hold (`spend_book.py::refuse_unless_room` on a cell `turns.py` planned under the old cap), not the stop
  read: offline, $0.004 short of a $0.200 cap with 3 sends out, dearest bill $0.002 (2 of 2, timing-bound,
  so `potter/capped` lands its cells apart). **Re-test:** a cell's hold is within a small factor of its
  bill, and `potter/capped` stays green with `FakeBackend.lag` 1.
- **The quota reads one thing off the box log** (x26-limits2, 12-04): `jobs/quota.py::campaigns_today` reads
  `load_campaign` for the mint's date beside the box log's fold. Root: the box log's LAND line says whether it minted
  (`records/box.py`). **Re-test:** `git grep -c "load_campaign" -- promptpotter/application/jobs/quota.py` == 0.
- **A coupon's face is saved before its book line** (x26-money3, 12-04): `wallet_store.py::ChargeBook.grant` saves
  `grant.json` before it files `Granted`, so a crash between the two leaves the book's face stale, and
  `landing.py::_grants_on_books` restates it only where the book names none. Root: the book line first; `grant.json`
  restates it. **Re-test:** a grant whose `grant.json` write fails still reads its new face off the book.

## 06 · Jobs, launch, commands

**Target:** Every loop start admits through one seam (`admission.py::request_jobs`); a full box queues; a
launch moves only by a `LAUNCH_MOVES` row through `JobRegistry.move`; an entry point hands data, never a
callable; every command is a `CommandRecord` filed by the sole `CommandDispatcher`; a job is the fold of its
box log lines, appended under the gate.

**Unexamined:** `initialization/mint.py`, `commands/launching.py`, `commands/dispatcher.py`,
`jobs/reaper.py`, `store/command_log.py`, `domain/command_kinds.py`,
`jobs/launcher/admission.py`

- **A live job holds its cycle until it is released** (x25-limits, 12-04): `holders.py::holder_of` reads the
  book's last claim, so a job's cycle stays held until `holders.py::hold_released` (it used to free at the run's
  declare), and a superseded parent stays held while the same job runs its fork. Root: a fork's claim moves the
  job's claim to the child on the book. **Re-test:** during a fork, `holder_of` on the parent is None.
- **The box log grows without bound, and a cold start refolds all of it** (x25-boxlog, 12-04): `holders.py::BoxLog`
  keeps every job's history whole, and `holders.py::read_box` folds it from offset 0 in a fresh process. Root: the
  fold resumes from a checkpoint at an offset, so a cold read costs the lines since it. **Re-test:** a cold
  `read_box` over a 100k-line log reads only the lines after its checkpoint.

- **A pause's reason is filed and never read** (EP 08, 12-02): `pause --reason "…"` files its reason on the
  command, but `run_phase_control.py::RunControl.take_pause` words the stop `pause by {issued_by.display}`,
  so the readout's stop and the dashboard print "Paused by command: pause by default". Root: a commanded
  stop's detail is its command's reason and author. **Re-test:** a run paused with `--reason x` reads x in
  its stop.
- **A fork cannot narrow a dead param axis**: `ForkProposal.unlock_schema_field_rename` is the sole config
  a rebase applies. **Decided 2026-11-27:** a narrowed `param_allowed_values` is fork-only: one
  `ForkProposal` member mapped to one `ConfigOverrides` edit. **Rides with:** tune 1. **Re-test:**
  `git grep -n "class ForkProposal" -A20 -- promptpotter`.
- **A fork's ask and its start are two kinds** (wr2-twins, 11-29): `domain/command_payloads.py::ForkStart` is the
  operator's ask: null clears, untyped wire strings and drawn `ParamIntent` rows.
  `commands/launching.py::fork_start` freezes it against the served pipeline into
  `domain/records/lineage.py::CycleStart`. One kind needs a pure "as asked" layer that `CycleConfig.laid`
  resolves without I/O, which means the served row menu is frozen on the mint. Data: a wipe of `cycle_minted`.
  **Re-test:** `git grep -n "def fork_start" -- promptpotter` is 0.
- **A cut's ask is spelled beside its resolved edge** (wr2-twins, 11-29): `domain/fork.py::RebaseRequest` and
  `::ForkSpec` both spell `trigger, reason, issued_by`, and `bench/fork.py::cut_fork` and `::cut_run_fork` take
  them as three kwargs. Root: `ForkSpec` holds the ask and the edge `fork_edge` resolves at the cut
  (`from_candidate`). Split the two, with the edge on `CycleMintedRecord`. Potter's behaviour key may move
  (`escalation.py::rebase_request`). **Re-test:** `cut_fork` takes one ask value.
- **A cross-process wait re-reads on a clock** (tw-m; wr4-wake, 11-29). These waits poll another process's
  write, and no signal carries it:
  - `host_surface.py::_SETTLE_POLL_S` (`test_security.py::_held_at_arms_gate` patches it to 0);
  - `commands/dispatcher.py::_ACTING_POLL_S`;
  - `infrastructure/backend.py::MachineSlots._wait` and the press, on `HELD_POLL_S`;
  - `store/io.py::_poll_lock` under `take_lock(wait_s>0)`;
  - `walk.py::_CLAIM_POLL_S`;
  - `runner/round.py::_POLL_S`.

  wr4-wake built the lock half in `arc/wr4-wake`'s `669786318`: a lock wait blocks in the kernel, through
  `flock` or `LockFileEx`. It was not landed, because its Windows path is untested. A write that no
  lock spans (the press, a standing command's take, a gate hold, a job's end) needs a doorbell: each waiter
  listens on a `multiprocessing.connection` address filed under its subject, and the filer sends one byte
  after its append. Root: every cross-process wait is woken by the write it waits on. **Re-test:** none of
  the constants exists and no test patches a poll.
- **A queued launch's ending files where an unasked one does** (w10-jobs): a released queued launch
  files on its box log ended line though its ask carries its command id, and `commands/opening.py` stamps a fork
  child it then withdraws on `__exit__`. Root: a launch's ending is its command's, filed once by kind.
  **Rides with:** area 06's chain. **Re-test:** a released queued launch's ending is read off its
  command, and an opened-then-withdrawn fork leaves no child stamp.
- **Child-process facts idle the parent ~5 s** (tw-v, tw-v2): the API-start child (2.7 s) and the
  stdio host (2.4 s) run serially (`conftest.py::dspy_child` now starts at collection's end and runs
  beside the first facts). Each peaks at 160–165 MB, so
  overlapping them breaks pytest's 435 MB cap. `-X importtime` finds no extra loaded by a boot that
  never calls it: `promptpotter.main` takes 2.6 s (`application/health.py` 0.82 s, `mcp` mounted at
  `/mcp` 0.64 s), and the CLI 0.45–0.68 s (`domain/command_kinds.py` 0.40–0.58 s). Door: fewer models
  built at import. **Rides with:** wave 6. **Re-test:** each child's wall is under 1.5 s.
- **Propose reads the launch refusal, not its turn's** (x14-refuse, 12-02): a check-in's Propose is disabled
  by the draft's served `launch_refusal`, which also holds refusals that bar a launch but not a check-in turn,
  so a draft a turn could serve can read refused. Root: the draft serves its turn's own refusal beside the
  launch's. **Re-test:** a draft refused only for launch offers Propose.
- **A withdrawn launch drops its stub delete's refusal** (wr4-hub, 11-29): `jobs/launcher/opening.py::withdraw`
  ignores the `(False, reason)` a refused or OSError stub delete returns, so a kept stub carries no note.
  Only a raise beyond OSError notes it. Root: the delete's answer is a value the withdrawal reports.
  **Re-test:** a refused stub delete under a withdrawal leaves a note naming the kept stub.
- **A failed claim stamp is swallowed into a note** (b5-refusal2, 11-29): `jobs/launcher/opening.py::Opening.__exit__`
  catches a failed stamp and writes it to a note, so the claim's file says nothing about it. This is the pattern
  `refusal-design.md` already names (a fork its withdrawal kept reads untaken, `opening.py::untaken_fork`, x26-fork).
  Root: the stamp rides the release's own write (`jobs/registry.py::JobRegistry.release`, its END line). **Rides with:**
  E1. **Re-test:** a stamp that fails leaves the claim reading its failure.
- **An admission gate is per registry instance, its OS lock per open file** (x23-box, 12-03):
  `interlock.py::AdmissionGate` counts re-entry per instance, and `JobRegistry.attach` makes one per call (23
  sites); a non-launching gate taken inside another instance's on the same jobs dir, in one thread, waits forever
  on `flock`. No path does today (whole suite under a nesting probe: 0). Root: one gate per jobs dir per process.
  **Re-test:** two `attach`es on one dir, nested, return.
- **A kept refusal stores a status no door re-raises** (x23-land1, 12-03; filed by x23-land3):
  `command_events.py::KeptRefusal` keeps and serves `http_status` beside its `Refusal`, but `KeptRefusal.raised`
  has no caller, so the status is written for a re-raise that never happens. Root: the kept refusal is its
  `Refusal` alone, its status derived from its code (`shared/errors.py::served_status`) where a door serves it.
  **Re-test:** `git grep -n "def raised" -- promptpotter` names no `KeptRefusal` method.
- **A terminal payload-file reader lives among the acts** (x23-merge, 12-03): `cycle_acts.py::read_payload_file`'s
  one caller is `presentation/cli/commands/writes.py::given_fields`. Root: the reader moves into `writes.py`.
  **Re-test:** `git grep -c read_payload_file -- promptpotter/application/commands` is 0.
- **A faulted job is never filed ended** (x26-append, 12-04): `jobs/registry.py::JobRegistry.reap_orphans` skips it
  and `get` raises on it, so `machine-status` names it until a wipe, though it holds nothing. Root: the sweep ends a
  fault whose producer is gone. **Re-test:** the sweep files an end for a faulted job whose producer is gone.

## 07 · Config, pipeline, datasets

**Target:** Two seams: `resolve_dataset` answers which bytes, `pipeline_resolve.py` which values a campaign
runs, the second consuming the first. Params are one fold (`ParamLayers`); an optimizer's knobs are its nodes'
`config`; a default lives in the dataset's file, never code; one typed node document every door parses. A
dataset file is a partial laid on its chain (`dataset_access.py::definition_chain`), and the overlay is the
sole route for a backend tunable.

- **An unstartable dataset is a refused input** (x13-author, 12-02): `domain/dataset_start.py::DatasetUnstartableError`
  subclasses the refusal though `BACKEND_UNREACHABLE` / `SOURCE_UNREACHABLE` / `MISSING_EXTRA` name no value anyone
  wrote, so a mid-run `datasets/loaders.py::fetch_bank` outage stops `input_refused`. Root: unstartable is its own
  error, not a refusal. **Re-test:** a source outage at a resume stops on no `*_refused` reason.
- **One declaration mixes the backend's layer and the operator's** (x13-author, 12-02):
  `domain/pipeline_parsing.py::_refuse` refuses `served.over(local)` as the operator's. Root: each layer is parsed
  before the fold, so a refusal names the layer's author. **Re-test:** a malformed served declaration stops
  `backend_answer_refused`.

- **The node document is typed two ways**: every door now parses a
  patch through `layer_fold.py::fold_layers` (a null clears), and about 58 of
  the engine's `dict[str, Any]` sites are node-config bags (`dict[str, NodeCall]` on `CycleStart`,
  `dict[str, dict[str, Any]]` on `ForkStart`, which carries a null clear and text a `NodeCall` refuses
  before the schema types it), and schema, parsing, overlay and knobs each hold a view of the document
  (6 modules define one: `potter/records.py`, `pipeline_overlay`, `pipeline_params`, `pipeline_parsing`,
  `pipeline_schema`, `search_point`; 22 name `NodeCall`, 31 carry the bag). The untyped edges show it:
  `pipeline_parsing.py::_registered` answers `None` for a family no registry holds,
  `ManifestNode.optimizer` is a `dict[str, Any]`, and `layer_fold.py::_laid` ignores a non-list SUBSET value.
  Action: one typed node document with knobs a view on it.
  **Rides with:** area 07's chain. w11-config2 counts 24 files naming `NodeCall`, and finds an edge
  of it: `datasets/ingest.py::_open_checkin_of` cannot tell an origin-opened draft from a plain pick
  (same `DatasetBasis`), so a plain pick may reopen it; the draft does not record its opener.
  w11-config3 typed the archive carrier (`NodeChain`) and cut the rest; b5-node made an optimizer
  node's call the one `NodeCall` (`pipeline_manifest.py::checked_call`). One edge of it: `ArchiveConfig.config_key` is
  stored beside the `node_configs` it derives from.
- **The MCP door's host guard reads the CORS origins** (box landing, 11-28):
  `presentation/mcp/server.py::_manager` takes `TransportSecuritySettings.allowed_hosts` from the netlocs
  of `ALLOWED_ORIGINS`, a CORS list. The SDK checks the host by default
  (`enable_dns_rebinding_protection=True`).
  - The box's value reads `https://app.promptpotter.dev` while its public host is
    `app.promptpotter.com`, live since before that day's env merge. So an MCP client at the public host
    is likely refused (unverified).
  - CORS is its only other reader: the webapp is same-origin, and sign-in reads `oidc.json`'s
    `redirect_uri`. So `deploy-linux/README.md` § Tier 2's "sign-in stays broken until both move" is
    stale for it.

  Root: the install's public host is one fact that the guard and the CORS list both derive from, never
  a CORS key standing in for the host. **Rides with:** the next box step, the operator's: `.com`, or why
  `.dev` stays. **Re-test:** an authenticated MCP `initialize` at the public host answers 200.
- **A process's `Root` is built by hand past its door** (x16-envdoor, 12-03): `store/root.py::Root.pacings`
  defaults to an uncapped book, so `health.py::_box` builds `Root(path)` with no install caps and a book of its own (a
  job's process takes the caps through `Root.from_env`, `worker.py::work`). Root: `pacings` has no default; a door's
  `Root` rides down. **Re-test:** `git grep -n "Root(" -- promptpotter | grep -v "Root()"` reads 0 outside `root.py`
  and the doors.
- **A relocated dataset tier still reads the wheel's `defaults.yaml`** (recon 8, 11-30): `Stores.install_datasets_root`
  is relocatable (`world.py:176` asserts it differs), but `datasets/authored.py:97,300` and
  `store/dataset_access.py:190` read `defaults.yaml` at `paths.install_datasets_root()`. Root: the defaults are
  read off the tier the `Stores` names. **Re-test:** `git grep -n "install_datasets_root()" --
  promptpotter/application/datasets/authored.py promptpotter/infrastructure/store/dataset_access.py` reads 0.
- **A run's routes are assembled twice, and selection caches I/O by hand-kept stamps** (x15-admit, 12-03):
  `preflight.py::unpriced_routes` and `_unlisted_refusal` each gather the task routes plus the optimizer's llm nodes,
  both now inside `route_refusal` (x16-conn), so one gather feeds both;
  `optimizer_manifest.py::_select` is `lru_cache`d on file stamps that now carry the catalogue and the snapshot,
  because the effort floor reads them; `config_map.py::_draw_couplings` still names its coupling
  `shots_without_demo_pool`, a deleted reason. Root: `Resolution` holds the run's route roster; the floor reads the
  catalogue the check-in already loaded. **Re-test:** `git grep -c "shots_without_demo_pool" -- promptpotter` is 0
  and `_stamps` names no catalogue file.
- **An llm node is filtered from the schema twice more** (x21-manifest, 12-03): `inner/tasks.py` and
  `optimizer_contract.py::RoundWalk.proposer` each filter `NodeKind.LLM` beside `optimizer_manifest.py`'s `_llm`.
  Root: `PipelineSchema` owns an `llm_nodes` read. **Re-test:**
  `git grep -cE "is NodeKind.LLM" -- promptpotter/application` 4 → 1.
- **The draft wire restates the draft** (x21-draft, 12-03): `DraftCampaignWire` repeats ten `DraftFile` fields.
  Root: serve the held part as one nested object; `useIngestFlow` and the `ingest/` readers move with it.
  **Re-test:** `git grep -c "draft\.\(slug\|headers\)" webapp/` 4 → 0.
- **`PipelineNode`'s per-key fields are the parse-side copy of the knob table** (x23-knobtable link 2, 12-03):
  `param_keys`, `param_keys_held`, `prompt_fields_held`, `param_values_narrowed`, `param_types`,
  `param_descriptions`, `param_allowed_values` compose under `PipelineSchema.narrow` as SUBSET/UNION/REPLACE.
  Root: one key→facts map with one attribute→composition table, its readers' set views derived. Gate: potter's
  prompt bytes unmoved. **Re-test:** `git grep -cE "param_(keys_held|values_narrowed|types|descriptions|allowed_values): " -- promptpotter/domain/pipeline_schema.py`
  6 → 1 (`NodeSearchNarrowing.param_allowed_values`, the campaign's own declaration).
- **The surface ledger walks the config map through its private defs** (x23-knobtable, 12-03, a symptom):
  `scripts/complexity_ledger.py` imports `config_map._walk` and `_unwrap_optional`. Root: `config_map` serves a
  public knob walk. **Re-test:** `git grep -cE "import .*\b_(walk|unwrap_optional)" -- scripts/complexity_ledger.py` 2 → 0.
- **An upper-bound rule is an identity def** (x23-knobtable, 12-03, a symptom):
  `pipeline_schema.py::token_bound_of_bytes` returns its argument. **Re-test:**
  `git grep -n "def token_bound_of_bytes" -A2 -- promptpotter/domain/pipeline_schema.py`: gone, or it bounds.
- **A param fold's pair is indexed, not named** (x23-knobtable, 12-03, a symptom): `pipeline_resolve.py::Resolution`
  reads `_folded[0]` and `_folded[1]`. Root: `ParamLayers.fold` returns a named pair. **Re-test:**
  `git grep -c "_folded\[" -- promptpotter/application/pipeline_resolve.py` 2 → 0.
- **An authored round's reach is read off the static roster** (x27-seat, 12-04, a symptom):
  `optimizer_manifest.py::_walk` counts every member node the manifest selects as reached, so under `arm_gate:
  author` L2/L3 read as reached though `_openers_read` opens no member that fires them. Harmless now. Root: the
  closure reads the round's walk (`_round_plan`), not `selected.member_nodes`. **Re-test:** under `author`,
  potter's `_walk` holds no escalation layer (a row in `test_identity.py`'s author table).

## 08 · Connectors, backends, LLM clients

**Target:** Connectors are the only place backend identity is named; a built-in is one module binding
`CONNECTOR`; core never infers what a connector should declare; clients are `ProviderSpec` instances; provider
selection explicit.

**Unexamined:** none (w11-connectors read `connectors/harbor.py`, `connectors/dspy_module.py`,
`infrastructure/llm/openai_compat.py` and `infrastructure/llm/base.py` against the Target).

- **A resume's defaults pin is compared whole** (EP 08, 12-02): `pipeline_resolve.py::defaults_drift` compares
  `DefaultsPin(bench, treatment)` with `==`, so any moved leaf reads "manifest moved"; the one lead behind a resume
  refused that way on stream. Root: the guard compares the leaves the run laid, as `moved_leaves` does for the
  model floor. **Re-test:** a defaults pin moving a leaf the run never laid resumes.
- **An output contract laid in a dataset's overlay is frozen open; an authored one closed** (landing, 12-03):
  `draft_edit.py::NodeOutputEdit` runs `NodeOutputSchema.authored` (every field said, each object closed), but an
  `output_schema` a dataset's `pipeline_overlay` lays reaches `NodeCall` as written, so one contract has two frozen
  shapes by its door. Root: the overlay's `output_schema` takes the same rule where `NodeCall` is validated.
  **Re-test:** `test_identity.py::test_an_unnamed_answer_slot_is_the_last_field` with the overlay spelling the bare schema.

- **A remote backend's cells ask the bound account** (recovered): `infrastructure/backend.py::BackendClient.cells_paid_by`
  reads `bound_account` for a backend that sends on its own keys, harmless while every sending entry
  binds one. Root: the payer is asked only of a connector that `holds_own_sends` or is host-paid
  (`wallet.py::cells_paid_by`). **Rides with:** area 05's chain. **Re-test:** a remote cell scored under
  no bound account is admitted. w11-connectors3 cut it there: `cells_paid_by` takes `stores` eagerly,
  where it should read `bound_account` itself, only for a `holds_own_sends` connector, as `sending_key` does.

- **TermNorm serves no rewrite field**: TermNorm's `GET /pipeline` `llm_only.prompt_info` lacks
  `rewrite_field`. Action (TermNorm repo): serve `rewrite_field: instruction`, then
  `connectors/termnorm.py`'s `prompt_info` template line goes. **Re-test:**
  `git grep -n "rewrite_field" -- promptpotter/connectors/termnorm.py` is empty.
- **PromptPotter does not read TermNorm's served wire contract**: the probe reads `/status` while
  TermNorm's `xconn` branch serves `GET /version` (`{revision, contract}`); `connectors/termnorm.py`
  probes `/status` and `::_EXPECTED_REVISION` is `None`, so a co-owned backend fix replays stale results;
  on the `xconn` branch `/status` loses its version word, so `_termnorm_version_check` reads None there.
  Action: the probe reads `/version` and refuses another contract; the revision folds into TermNorm's
  answer identity. **Rides with:** xconn 3, after TermNorm's `xconn` reaches the box. **Re-test:** a
  launch against a backend one contract behind fails at the probe, naming both numbers;
  `connectors/termnorm.py` probes `/version`. The probe half is built on `hold/w11-termnorm-version`
  (87e964e05, w11-connectors). It lands once TermNorm's master serves `GET /version`: until then it
  refuses every termnorm launch.
- **TermNorm words a warning's step into its message** (`research_pipeline.py`), though `StepWarning`
  carries the step as a field. Fixed only on TermNorm's `xconn` branch (11b1dbe); master (ce4f15b) and
  the box still word it (master `research_pipeline.py:278`). Action: the message is the fault alone.
  **Rides with:** xconn 4. **Re-test:** `git grep -n "failed: {" -- backend-api/api` in the TermNorm
  checkout, on master.
- **`infrastructure/llm/send_pacing.py::SendBudget` stops at the relay's door**: TermNorm's
  `_MAX_ATTEMPTS` retries on its own (terminus-2's `_query_llm` no longer does: `connectors/harbor.py::_AgentModel`
  raises a send the budget closed again, unsent). The remedy is the upstream redesign. **Rides
  with:** xconn 4. **Re-test:** the relay's retries, not one constant: on TermNorm's `xconn` branch
  `_MAX_ATTEMPTS` becomes per-node `max_attempts` (`pipeline.json:156,232,287,325`), so a grep of
  `_MAX_ATTEMPTS` reads closed after that merge while the relay still resends; count the relay's
  resends for one 5xx instead (`grep -n "_MAX_ATTEMPTS = " <termnorm>/backend-api/core/llm_providers.py`
  on master, `max_attempts` in `pipeline.json` on `xconn`).
- **The live Signup Intake stores `account_count` as text** (box landing, 11-28; a note: micro-services
  owns it). The live n8n workflow `G766da6yCLuQS50T`'s Shape Web Signup and Normalize nodes write
  `$json.body.account_count || ''`. The repo copy (`micro-services/shared/signup-intake.n8n.json`)
  writes `Number(...) || 0`, and `infrastructure/outbound.py::forward_new_account_to_crm` sends an int.
  The fix is a guarded PUT of the repo version, carried in micro-services' own list. **Re-test:** both
  nodes of the live workflow read as the repo copy's.
- **A re-asked cell's first stop is off the connector's wire** (x17-benchrows, 12-03): `StepUsage.finish_reason`
  is the last attempt's, so a cell re-asked after an `error` or `length` cut reads as a clean one past the client
  (`LLMResponse.schema_repair_errors` holds the cut). Root: the step's usage carries its attempts' stops.
  **Re-test:** a cell whose first attempt stopped on `error` names it in its step's usage.
- **A provider's schema-parse refusal reaches us as a backend fault, not a model's miss** (L4 pilot, 12-05): 8
  justlogic arms were cut `broken: scoring_error_abort`, owner operator, each on ONE cell, a Groq-via-OpenRouter HTTP
  400 "Parsing failed. The model generated output that could not be parsed" / "Generated JSON does not match the
  expected schema". `sample_measurement.py::_OUTPUT_FAILURE_CODES` already files a model's `json_parse_failed` /
  `schema_validation_failed` as a measured MISS of its configuration, but TermNorm reports these upstream 400s as a
  generic upstream error, so they never reach that code. It cost the pilot's best inner arm (12-05 run 4, justlogic
  seat f060 R4, 0.270 → 0.486 paired, n=37, p=0.02, cut on one such cell). Root, in TermNorm's working tree and
  awaiting the operator's commit there: its `_generation_failure` (`core/llm_providers.py`) maps the provider's
  report (Groq's `json_validate_failed`, and its message relayed by OpenRouter) to `output_truncated` /
  `json_parse_failed` / `schema_validation_failed`, one 422 envelope with TermNorm's own parse
  (`_output_failure`); this row goes when that lands. **Re-test:** a cell whose provider refuses its generated JSON
  grades a miss, and its arm runs on.
- **A repair attempt files no trace of where its tokens went** (L4 pilot, 12-05): two inner `l2_context` calls
  (minimax-m3.1-flash via Together, effort low) billed their whole 8,000-token cap for 482 and 527 chars of raw
  content, reasoning reported 0; the `RepairAttempt` filed on the call (`openai_compat.py::_retried`) keeps the
  content length and the parse error, never the length of the reasoning the attempt returned
  (`_Choice.reasoning`), so returned-but-unfiled reasoning and none-returned read the same. Root: the attempt
  files its returned reasoning's length beside `chars`. A third call (run 4 round 1) ran away on BOTH rungs
  (16,000 output tokens billed, raised to the caller): its last attempt reads `reasoning_chars=0`, so the host
  returned no reasoning, and each visible JSON stops one closing `}` short with `\n  ,\n` drift between fields —
  the shape of a constrained-decoding loop emitting what the host does not return. Next: attribute one payload by
  block and send it to a second host of the model before deciding L2's route. **Re-test:** a runaway attempt's
  record says whether its tokens came back as reasoning.

## 09 · Optimizers (potter, capo, gepa, levi)

**Target:** Every optimizer is a manifest whose knobs are its nodes' `config`, registered in the one
entry-point registry, so a third party ships one with no edit here; its working state rides the round as
`optimizer_state`; potter's bad prompt is fixed in the dispatch hub; no fourth layer. The plugin contract
(`application/optimizer_contract.py`) sits below the bench; outside `optimizers/` only the landing's loader
imports an optimizer package.

- **`ReviewReading.check_ids` is read by no one** (x25-review, 12-04): `potter/l1.py::review_reading` writes it,
  and the readout's `_reviewed` that read it is gone now the review rides the round's facts. Root: drop the field
  from `optimizer_contract.py::ReviewReading` and its writer in `l1.py` (x25-potter's file). **Re-test:**
  `git grep -c "check_ids" -- promptpotter` → 0.
- **Dataset-derived text still ships as `TrustedText`** (x17-small, 12-03): `layer_state.py::_r_task_context`,
  `_r_rendered_prompt`, `catalogues.py::_r_pipeline_param_catalogue`, `_r_block_pool` / `_pool_items` and
  `panels.py::_r_answer_distribution` (`top_label`, a reply's answer) render text a dataset or a reply wrote, unfenced.
  Root: each dataset- or reply-derived string is `UntrustedText`. **Re-test:** each site reviewed and typed by source.
- **A critique that echoes a role or fence tag is not refused** (x17-small, 12-03): `l1.py::distil_critique` returns
  a `Critique` with no validation, so the tag refusal covers generate edits only. Root: the critique passes the same
  `validators.py` rule. **Re-test:** a critique reply holding `<system>` is refused `injected_markup`.
- **A skill's channel is read off the session, not the child** (x17-small, 12-03):
  `bench/node_context.py::BenchTarget.prompt_delivery` reads the session's params while harbor delivers per the
  child's, so `_r_skill_tiers` tells L1 one channel where a child steering `skill_delivery` ships another, and
  `children.py::SKILL_BODY_MAX_LINES` ties to `harbor.py::_write_skill`'s frontmatter by a test, not a shared
  constant. Root: delivery is an individual's param; harbor exports its frontmatter length. **Re-test:** a child
  steering `skill_delivery` reads its own channel.
- **A potter variant's evidence is one undeclared string, so a cited row id refuses it** (operator, EP 08
  live, 12-02): `citation_not_in_panel` refused 6+ arms across GPQA, word sorting and JustLogic, up to 2
  of 3 in one round. In every refused arm the cited text had been placed in that same call's prompt. The
  proposer added words around it:
  - 4 arms prefixed a row id (`#156 | δ=…`, `#032 MODEL REASONING:…`); one id was even the wrong row;
  - 1 arm completed a word the citable panel cuts mid-word with no marker (`panels.py`, against
    `schemas.py`'s "the marker is VISIBLE");
  - 1 arm spliced two transcript lines.

  The gate is right, because it checks exactly what was rendered: the same line resubmitted without the id
  passed. Defect: `schemas.py::VariantEvidenceGrounding` is `citation: str`, with no description and no row
  slot, so the rule lives only in `pipeline.yaml`'s prose, while every panel names rows by `[#id]` and the
  wire already types row ids in `targets_rows`. Action: the grounding declares the row as a checked id plus
  a quote, and the quote is searched within that row's item (`panels.py` items carry `quotes=`). Stripping
  the prefix in the gate is the patch. Same fact elsewhere:
  - `validators.py` cuts without a marker and tokenizes the whole panel as one stream, so joined lines pass
    although the prompt forbids them;
  - `behavior_checks.py`'s `_EVIDENCE_RE` counts `#\d+` as a citation while L1 makes it fatal;
  - `targets_rows` is never tied to the quoted row;
  - a refusal names the allowed panels but not the unmatched words.

  Other holders of the grounding: `l1.py`, `l1_wire_schema.py`, `registry.py`'s `citable=`,
  `domain/opt_search_point.py::EvidenceGrounding`, `scripts/offline_world.py`, `L1Variants.tsx`.
  **Rides with:** area 09's chain. **Re-test:** grep a fresh run's readouts for `citation_not_in_panel`:
  0 refusals whose cited text is in the rendered prompt.

- **CAPO's settled race path runs in no offline leg** (w9-pass; w11-optim2, 11-28):
  `race.py::PairedTTest.cut`'s `settled` signal is reached by no leg, so a change to it moves no
  key. **Rides with:** area 09's chain, with area 14's offline legs. **Re-test:** `offline_run.py
  --coverage` reaches it.
- **"slot" survives in the text an LLM reads** (ren's report): prompt prose, `{{slot}}` tokens and the
  `not_a_slot` / `stable_slot` names keep the word ren retired in code (arm position, prompt field,
  region). Root: the optimizer prompts say what the code says; a prompt edit is a measured change,
  so it lands with its paid comparison. **Rides with:** tune 1. **Re-test:**
  `git grep -c "slot" -- 'promptpotter/assets/optimizers/*/pipeline.yaml'` is 0. "panel" likewise
  (small-3): the prompts' "panel" means only a set of cells, never a round's arms (`RoundOutcome.proposed`).
- **`l1_critique` on minimax runs a cluster's id list to `max_tokens`** (three sightings 2026-11-18,
  `finish=length`, healed by `clean_reask` at a full call's price): ANY cluster's `sample_ids`
  repeats ids without end (outer `908474` round 1 cycles 12 ids in cluster 0; inner `1544dc`'s
  cluster 2 re-lists cluster 0's 15). potter-w1 closed both prompt facts feeding it: a cluster now
  names `mechanism` and `claim` before `sample_ids` in the layout and `schemas.py::FailureCluster`'s
  order, and each id appears once in the whole reply. Open: the paid proof. **Re-test:** the banked
  inputs (`.scratch/wave-2/bank/row111/`) re-asked under `l1_critique/1` as it now renders finish `stop`.
- **GEPA's minibatch gate is read on a composite no readout explains** (ep08 R20, 12-02): on
  `justlogic-d456-oss20b__7cfb2d` all three children tied their parent on hits over the 3-row minibatch and were cut
  on a sub-point composite gap (`0.699 ≤ parent's 0.717`, both 2/3), so the run kept no offspring. A tie fails
  Alg. 1's strict test as well. The defect: the readout's formula line
  (`fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))`, at most `fitness`) cannot yield the 0.699 printed beside
  2/3 hits, so the composite folds more than it shows. Root: the readout prints the composite the gate read, term
  by term. **Re-test:** a GEPA round's printed terms recompute the composite its gate cut on.

## 10 · L4

**Target:** L4 is PromptPotter applied to itself through the `promptpotter` connector, one level deep; the law
is `domain/l4/`, the machinery `inner/`; sandboxes a flat per-cycle registry; identity is a built-in's
behaviour key on the offline world, so a rename on a run line re-keys no cell. Goal (operator): early-round
AUC.

- **An inner seat's selection refusal is typed the operator's** (x13-author, 12-02): an arm's edits laid at an inner
  seat (`inner/spawn.py::_laid_seat`) are refused by `optimizer_manifest.py::select_optimizer` and
  `initialization/mint.py::refuse_unrunnable` as `OperatorInputError` (`optimizer_overlay`), and
  `spawn.py::_open_seat`'s catch tells them the arm's by `code`, banking a `CellUnscoreableError`. Root: the arm's
  layer carries its author into the selection, so the catch reads the type. **Re-test:**
  `git grep -c 'code != "optimizer_overlay"' -- promptpotter` is 0.

**Unexamined:** `inner/tasks.py`, `domain/l4/proxies.py`, `inner/spawn.py`

- **The paid L4 browser walk's stop was sized for one inner round** (reported):
  `research/datasets/promptpotter-self/e2e/dataset.yaml:30`'s `usd: 0.05` predates the depth-2 floor,
  and the same stop now pays the held-out seat's outer bench passes (the origin's, one per adoption),
  so `webapp/e2e/spend/l4.spec.ts` may halt on its ceiling. Action: size it from one measured depth-2
  run. **Rides with:** the next paid walk.
- **A non-L4 campaign keeps its whole edit menu** (x16-l4menu, 12-03): an L4 outer offers a field only
  where an inner cell's ledger banked a call of its node (`InnerCellFacts.nodes_called` →
  `BenchTarget.nodes_ran`), but no other cell files the fact: core stamps `step_timings` for the terminal
  alone (`scoring/sample_measurement.py`), so `nodes_ran` is `None` (unobserved) and the whole menu stays.
  Root: core stamps each in-process node it ran. **Re-test:** a two-node in-process C0 whose second node
  never fires offers none of its fields.
- **No L4 fixture buys an outer cell ahead, so an L4 outer ending is unread** (tw-j link 1):
  `turns.py::run_walks`'s endings skip `land()` when `phase.cancels`, the connector's `cancel_stops_billing`,
  which only the inner connector sets (`inner/spawn.py::CONNECTOR`). So an inner cell that
  arrived, was filed under its claim and was cut may stay the outer campaign's own memory, with no
  `UntakenBoughtRecord`. tw-j's e2e L4 fixture discarded 0 outer cells at press depth 4 and at 6
  seats: the path is unreached, not refuted. **Rides with:** wave 6 (L4). **Re-test:** an L4 leg
  pressed past one outer cell discards one, and its ledger names it untaken.
- **An inner cell's fault and an operator refusal share one string** (x23-initwords, 12-03, a symptom):
  `inner/spawn.py::_continue_inner_campaign` raises `CellUnscoreableError` with refusal prose that may reach the
  outer optimizer. Root: the fault carries a code its reader words. **Re-test:**
  `git grep -n "CellUnscoreableError(" -- promptpotter/application/inner/spawn.py`: none in it raises prose.
- **A replayed L4 cell reaches the outer critique blind** (l4-authored test, 12-04): `inner/spawn.py::_cell_transcript`
  reads only this cycle's sandbox, so a cell the archive served (an origin's C0 always, and since the babysat cap an
  authored arm too) renders `inner/transcript.py::inner_transcript`'s UNREADABLE line; on e2e-wide all 4 origin cells
  did, and one review-mode draft proposed curing that blindness, not the task. A lookup by the content-addressed
  campaign id can pair another run's transcript with these numbers (one arm ran in two sandboxes). Root: the answer
  resolves to the cycle that filed it and its sandbox is read through `inner_sandbox_store`, own cycle the same path;
  no index maps an answer to its filer yet. Author mode calls no critique, so it is unaffected. **Held:** the
  answer→filer mechanism. **Re-test:** an L4 outer replaying another cycle's cell shows that cell's `inner run`
  transcript.

## 11 · Served reads, views, evidence

**Target:** A served GET mutates nothing and resolves in `application/`; a read is a `ReadKind` row plus its
params model; run state is derived, never a freshness guess; every score is served, never recomputed in the
consumer; the lineage tree is a read model that decides nothing; a value is its aggregate plus the live round,
never a copy of history.

**Unexamined:** `views/render/phase.py`, `render/export.py`,
`render/primitives.py`, `domain/narration.py`, `served_dashboard.py`, `hierarchy_listing.py`, `hierarchy_subtree.py`

- **Evidence pairs carry no bank** (x15-key, 12-02): `evidence/read.py::_member_rows` and
  `comparison.py::pair_subjects` pass `dataset_hash=None` though the subject now holds its bank, so a served pair's
  `CellSet.dataset_hash` reads unknown (the instrument id, which prefixes the bank, already refuses a cross-bank
  pair). And `campaigns_on_dataset` pools on the manifest's spec hash while a row reports its drawn partition's.
  Root: one record of a bank; `_member_rows` takes `_CycleBasis.dataset_hash`. **Re-test:** `git grep -c
  "dataset_hash=None" -- promptpotter/application/evidence` is 0.

- **Head-to-head re-reads every pair's bench per GET** (w10-survey): `evidence/head_to_head.py::_read_apart`
  reads each pair of graded rows once per request (every guard looks its pairs up), still a full
  `bench/line.py::pair_on_bench` per pair per GET, and `_read` re-folds `standing_rounds` for the origin's
  params and the pick's election. Root: "the same bench set read alike" is a banked fact of two passes,
  filed when the later origin bench pass banks (a record kind), and the origin's params a fold clause on the
  index. **Rides with:** the next record-kind step. **Re-test:** the GET calls `pair_on_bench` 0 times.
- **The live reads re-serve history per poll** (a hot-path pass, ✓ unless reported): `snapshot_frame`
  re-folds per connect, a ray page re-folds per "older", and `served_dashboard.py::_serve` dumps every
  closed round and arm per poll to hash `series_version` and asks `line_retired`, which re-reads every
  cycle's rounds (the wire half is closed: a held series re-sends no closed round). Root: a value is its
  aggregate plus the live round, never a copy of its history: the series version and the line's
  aggregates are a dashboard fold stamped at each close. **Re-test:** a poll naming the series it holds
  reads no closed round.
- **The lineage subtree re-matches every moved locus per read**: `hierarchy_subtree.py::_descent` compares
  each candidate's moved loci with every earlier candidate's by `SequenceMatcher` (~0.7 ms a 2.6k-char
  pair), behind `_text_ratio`'s lru of 4096 that thrashes from ~90 candidates. On the offline L4 home (22
  campaigns, 68 candidates, median text locus 142 chars) `_descents` is 0.8% of a 2.7 s head read; long real
  prompts may rank it higher. Root: a candidate's gene sources are a fact filed once, on the ledger: a record kind.
  **Rides with:** the next record-kind step.
  **Re-test:** `git grep -c "lru_cache" -- promptpotter/application/hierarchy_subtree.py` is 0.
- **An L4 outer's lineage read builds a full listing entry per inner campaign** (S1b, 12-04): on the offline L4
  home, `hierarchy_listing.py::campaign_entry` is 79% of the outer's 2.8 s head read, one call per inner campaign.
  Each call computes a launch admission (15%; `hierarchy_listing.py:128` via `_run`) that an inner run, spawned and
  never launched from a row, can never offer, plus bench (17%) and verify (8%) that no outer reader draws. The
  scrub's playhead waits on this read (webapp-v2 § Plot). Root: the outer hangs each inner run as only what its host
  candidate's bars and address resolution read; the inner run's full entry is read at its own address (0.5 s since
  S1b). **Re-test:** the outer's folded read calls `campaign_entry` once. Its client half (S1c):
  `lib/state/lineage.tsx::useViewedLineage` keys the viewed read on the root campaign, so an inner run is carved out
  of the outer's 2.8 s read and S1b's nested path has no webapp caller. Root: the viewed read asks the leaf campaign's
  own address. Open first: whether an inner store's feed frame re-asks it, what a moment before the inner campaign
  existed answers, and the nested lens path (a 400 may turn 200) under `score:` and `dials:`. **Re-test:** viewing
  an inner run asks `GET /hierarchy/{inner address}` once, and an inner write re-asks it.
- **A nested address's walk is spelled twice** (land/v2-a, 12-05): `hierarchy_subtree.py::_Build.holding` and the
  descent through `_inner` each spell an inner campaign's host → asker → cycle order. Root: one walk of a nested
  address's hops, owned by `_Hang`, read by both. **Re-test:** `holding` places an inner campaign through the call
  the descent uses; `offline_run.py::nested_reads_as_top` stays green.
- **A lens equal to the viewed cycle's served criterion is still sent** (S1, 12-04, accepted then): a `;lens=`
  surviving a move into a cycle whose criterion it equals re-scores the whole deep tree (4.28 s vs 3.51 s on :8001,
  a `read_under` line on 9 cycles, `lens_value` on 22 candidates). Root: `lib/state/workspace.tsx::navigate` drops a
  lens equal to the viewed cycle's served criterion at the move. **Re-test:** the next read after such a move carries
  no `lens`.
- **A re-score under the served formula disagrees with the served tree** (S1, 12-04, PLAUSIBLE, root unmeasured):
  `lens=score:fitness`, the served formula, flipped one candidate's divergent mark in the same measurement.
  Owner: `mask/tree_lens.py::lensed`. **Re-test:** under `lens=score:<served formula>`, every candidate's value and
  divergent mark equal the unlensed read's.
- **A nested address's input stamp walks the whole family** (S1b, 12-04): `read_params.py::HierarchySubtreeParams`'
  `validated` stamps every store of the top campaign's family, which is 53% of an inner run's 0.5 s read. Root: the
  stamp covers the stores the body reads. Needs a proof that an outer-only write never serves a stale 304.
  **Re-test:** an inner read's stamp reads its own campaign's stores, and an outer write still moves the outer's.
- **An inner run's steps read as the outer's rounds** (12-04, an L4 run on :8001): the outer cycle's steps read
  (`GET /hierarchy/{cycle}/@`) interleaves 86 of 200 inner-cycle steps worded "Round 0/1/2", their inner
  ledger's rounds, among the outer's own; the candidates' time lane hangs them under their host by the served
  `parent` chain, but their words name no host. Root: an inner step's served activity names its host arm and
  its inner round. **Re-test:** no step on an outer cycle's read says "Round N" for a round the outer did not run.
- **A line's supersede chain is walked twice** (x14-reads, 12-02): `CampaignStore.line_to` reads
  `successor_of` per hop beside the tree's `hierarchy_subtree.py::_superseding`. Root: one supersede walk
  over the listed indexes. **Re-test:** `git grep -c "successor_of(" --
  promptpotter/infrastructure/store/campaign_store.py` is 0.
- **The account feed never re-asks an exhibit's reads when the host's store moves**: a follower's
  view stands still. Action: the feed's subject includes the exhibit's. **Re-test:** the host's
  round closes; the follower's dashboard moves without a reload.
- **`ActiveSessionResponse` carries `hop` and `said` together only for an exhibit**: two shapes in one
  response. Action: one shape, the follow read as its own row. **Re-test:** every
  `/sessions/active` answer has one shape.
- **A follower reads with the host's whole `Stores`** (tv-2's access review): `exhibit.py::exhibit_stores`
  serves every host store, so the exhibit's ETag folds the host's command log, drafts and every
  campaign (`application/hierarchy_listing.py::entries_version`), an activity side channel; the raw cycle and campaign
  files a follower reads carry the host's `issued_by` principal (`ForkSpec`, `RebaseRequest`). The
  descent, the moment and the root are refused off the exhibit (landing 89's fix pass), each a
  check. Action: a `Stores` narrowed to the exhibit's campaign, so no read can name another, and the
  served files carry no principal a follower may not see. **Rides with:** the next access chain.
  **Re-test:** the exhibit's hierarchy ETag holds while the host edits a draft. w11-reads (11-28): this
  row is the root of the two above it. `exhibit.py::read_stores` hands the follower the host's
  `Stores`, so the feed, the session's shape and the follow check are each spelled per reader. The
  narrowed `Stores` lives in `infrastructure/store/stores.py`, and the three rows ride it (areas 13
  and 02). x16-acct (12-03): a follower's `Account` now reaches one campaign and the exhibit's listing, load
  and `store:exhibit` feed version stand on it; open are the descent (`Account.descend` carrying `reaches`)
  and `exhibit_stores` rebuilt on every `feed_versions` read (each reads the host user and the settings).
- **A wiped campaign answers two failure kinds**: after the landing, a still-open tab asked
  `/campaigns/<wiped>/pipeline` (400) beside its `/hierarchy` and `/dashboard` (404). I7's GONE
  stops on a 404 alone, so that read keeps asking. Door: an absent campaign is a 404 at every read.
  **Held:** unreproduced at `2c7dff34e` (w7-small: `/campaigns/gone/pipeline` answers 404 with and
  without `at=`, over every hop shape); if the 400 recurs, capture the exact `at` the stale tab sent.
  **Re-test:** each campaign read of a deleted campaign answers 404.
- **A banked L1 variant reaches the browser untyped** (x15-nodeui, 12-03): `NodeOutput.response` is `Any`, and the
  audit read (`read_model.py::round_audits`, `round_audit.py::build_node_block`) sits below potter, which
  `_IMPORTS_OPTIMIZER` forbids importing, so `L1Variants.tsx::variantsOf` narrows the banked dict to the generated
  `L1Variant` and a renamed slot reads as absent. Root: an optimizer registers its node's response parser (a
  `Registry` completed in `landing.py::complete_registries`) and the audit read serves the parsed `L1Variant`.
  **Re-test:** `git grep -cE "as L1Variant" -- webapp/components` is 0.
- **The readout words a run's blocks beside the fold** (x20-onefold, 12-03; its formula, served rounds, `Said` line
  and look-ahead (x21-printer) closed): `readout.py` keeps the block tally (`_block_racing`, `_block_decided`,
  `_blocks_of`, `_block_size`, `_headed`), `_handle_race_standing`, `on_sample_order`, `_standing_printed_for` and
  `_order_shown`. Root: `Measuring.block` is not folded once an arm concludes; the tally becomes a narration row (a
  served move the chat reads too). **Re-test:** `git grep -cE "def (_handle_\w+|on_\w+)\(" --
  promptpotter/application/views/readout.py` 14 → the handlers that lay out a served row, each named.
- **Money and fitness are still formatted by hand in places** (x20-onetext, 12-03): `maintenance/landing.py`'s
  refund lines print `${usd:.4f}` beside `usd_text` (a `test_security` fact pins `$0.2500`), and
  `shared/composite.py`, `render/ansi.py` and `optimizers/levi/members.py` format a composite fitness at `:.4f`
  beside `level_text(.., "score")`, which `shared/` cannot import. Root: the score unit's format sits below
  `domain/`. **Re-test:** `git grep -nE ':\.4f' -- promptpotter` holds only the head-to-head spend lines.
- **A subject copies its address** (x21-evidence, 12-03): `SubjectReading.{key,kind,inside,campaign_id,cycle_id}`
  restate its `Subject`. Root: serve the address once and derive `readingPath` from it. **Re-test:**
  `git grep -cE "^\s+(campaign_id|cycle_id|inside): " -- promptpotter/application/evidence/subjects.py` 3 → 0.
- **Machine status and install spend word their jobs shapes by hand** (x21-printer, 12-03): the `machine-status`
  and `install-spend` renderers word `application/jobs/` shapes that carry no `Said` row, so no record printer can
  print them. Root: each jobs shape serves its `Said` rows. **Re-test:** both renderers lay out served `Said` only.
- **`ProjectionEnvelope.sequence` is served and read by no one** (x22-tree, 12-03): the step window's description
  promised that a live frame de-duplicates on (cycle, offset), but no client does this. Root: the stream envelope
  serves a field no reader uses. Either the webapp de-duplicates on it, or the field goes; served values stay
  served until the final-shape UI (operator). **Re-test:** `complexity_ledger.py`'s `p_unread_fields` back to 17.
- **`RankAgreement` serves two fields nothing reads** (x24-readings2b, 12-03, a symptom):
  `evidence/comparison.py::RankAgreement` serves `df` and `kendall_w`, which no webapp or package reader names; only
  its constructor's `read.df` / `read.kendall_w` keep `p_unread_fields` from counting them. Root: serve what a reader
  shows, or show them. **Re-test:** `git grep -n "kendall_w" -- webapp ':!*.generated.ts'` is non-empty, or the
  fields are gone.

## 12 · Surfaces: CLI, REST API, MCP, webapp

**Target:** Five entry points share one orchestration layer; no business logic in an adapter; a CLI verb is
one `Verb` row; every write goes through `CommandDispatcher.dispatch`; everything on stdout is also on disk;
the served contract is generated and the browser derives nothing; mobile first.

- **Spend's chart draws no key** (webapp-v2 step 1, 12-05): `dashboard/scoring/SpendPane.tsx` asks for
  `legend: { display: true }`, but `webapp/lib/chart.ts` never registers chart.js's Legend plugin, so the stacked
  kinds wear inks nothing names. Root: the Plot step's one legend from the series registry. **Re-test:** the Spend
  lane names each ink.
- **An act on an inner run asks the top campaign who files it** (webapp-v2 landing fix pass, 12-05).
  - `webapp/lib/hooks/useFiles.ts::useFiles` reads `path[0]`'s campaign. So pause, skip, fork or delete-cycle on a
    drilled-in inner run is offered, and the dispatcher refuses it (`dispatcher.py::_inner_refusal`), which breaks I3.
  - The deep read now serves a nested campaign's `filable` without the kinds whose payload declares an
    `inner_refusal` (`hierarchy_subtree.py`). Its one `filable_refusal`, though, still says "not yours to set" for
    those kinds, which is wrong for them.
  - Root: the offer and its reason are one domain rule, read by the dispatcher and the served `filable` alike. The
    refusal is served per reason, as groups of kinds with their sentence, on the account read and the deep read.
    `useFiles` reads the path's own campaign (`lineage-candidates.ts::pathCampaign`).
  - **Re-test:** on a drilled-in inner run, no control for an inner-refused kind looks operable, and each says its
    kind's own refusal.
- **The stdio MCP door's `me` never learns its release** (x27-notice, 12-04): `application/account.py::me` serves
  `release_notice.py::held_release`, which only the server's periodic step fills (`jobs/reaper.py::periodic_sweep`);
  `python -m promptpotter mcp` offers the `me` tool and runs no sweep, so its host reads unknown for the process's
  life. Root: the read owns its check where no periodic step runs, never a per-door call. **Re-test:** the stdio
  door's `me`, asked twice, reads PyPI's answer on the second.
- **A served code is a string at ~160 raise sites** (x14-refuse, 12-02): `shared/errors.py`'s table lists every
  code with its status, but a raise spells its code as a literal, so an unknown code fails at runtime with a
  `ValueError`, not at type check. Root: a `ServedCode` enum keyed by the table. **Re-test:** no raise in
  `promptpotter/` passes `code=` a string literal.
- **A raising class contradicts its code's status** (x14-refuse, 12-02): `application/account.py` and
  `infrastructure/identity/accounts.py` raise `BadRequestError` for a 401 code, `maintenance/landing.py` a
  `ConflictError` for a 503, `views/measurement_log.py` an `OperatorInputError` for a 409; the table serves the code's status, so the class
  says one status and the wire another. Root: the class is picked from the code's row. **Re-test:** a test
  fails on a raise whose class's status differs from its code's row.
- **The CLI offers `next: start` beside `refused:`** (EP 08, 12-02): `cycles` and `dashboard` print the next act
  under a refusal that bars it, and the hint brackets a literal (`application/views/render/phase.py::_spelled`).
  Root: a refusal's acts are served with it, and the render reads them. **Re-test:** a refused draft's `cycles`
  names no act its refusal bars.
- **The page offers ▶ on a campaign that refuses resume** (EP 08, 12-02): the resume button is offered from
  the campaign's phase, not its served resume refusal. Root: a refusal is a served row the button reads, as
  Start reads the draft's. **Re-test:** a campaign whose resume is refused shows ▶ disabled with that refusal.
- **A viewed campaign is pinned to a concrete cycle, so a fork strands the page** (operator, EP 08 live,
  12-02): `gpqa-diamond-oss20b__636a93` forked three times by L2/L3, and its page kept the retired
  `fork_118f1a79`: the chart and round list stopped at round 5 while the run was at round 10. The run controls
  also died (`run_declined`), and the sidebar row lost its highlight. The server stitches the line correctly:
  the live cycle's dashboard serves rounds 0..9, two forks deep. Defect:
  `webapp/lib/state/workspace.tsx`'s address store holds the cycle id, not "this campaign's line".
  `ForestRows.tsx` writes `live_cycle` as a path when a row is clicked. The view memory restored on a
  campaign switch checks only that the address exists, and a retired cycle passes. Re-targeting rides only
  on the account-wide latest-launch pointer. Other holders of the pin: `address.ts`, `view-state.ts`,
  `compare-selection.ts`, and `OptimizerPane.tsx`, which reads `successor` as a label only. Action: the
  viewed subject is the campaign line, and its leaf is derived from the served `live_cycle` on every render;
  a concrete cycle is pinned only when a person picks an old one. `address.ts::ViewedSubject` gained a
  `{ campaign }` line subject after this was filed: run the re-test before building. Same fact elsewhere:
  - `read_model.py::supersede_line` walks the chain `campaign_store.py` already owns: delete the second
    walk.
  - CLI `dashboard --campaign X` refuses `ambiguous_id` on a forked campaign (`cycle_addressing.py`), though
    its `--help` says "default: the active one".

  **Rides with:** area 12's chain. **Re-test:** open a campaign, fork it twice (an offline run), and the
  page follows to the live cycle without a reload; `dashboard --campaign` on a forked campaign answers the
  live cycle.
- **The TS row union borrows the Python deep-read union's name** (wr3-subtree, 11-29): `webapp/lib/api/types.ts`'s
  `HierarchyEntry` is the listing's row union, while `domain/hierarchy.py::HierarchyEntry` is the deep-read union
  (TS `SubtreeEntry`). Separately, `CampaignMenu.tsx` guards a null `delete` that the listing never serves,
  because `ListedCampaign` reuses the deep-read row type. Root: the TS names follow the generated Python names,
  and a listed row is typed by what the listing serves. **Re-test:** each union keeps one name in Python and TS,
  and no listing reader guards a null the listing never serves.
- **mint pays the decomposition itself, so the host door loads `bench/llm_call`** (w11-web3 census, 11-28;
  x15-kern, 12-02): the framing helpers moved below the bench, but `initialization/mint.py::_framed` still calls
  `bench/task_context.py::commit_task_framing` (mint its only caller), which imports `bench/llm_call.py`; the stdio
  host fact in `tests/test_security.py` runs near its 2 s budget. Root: the decomposition is the check-in's mode,
  priced at mint only because the cycle id hashes the framing; it could move to the check-in stage
  (`datasets/origin_resolve.py`), which moves when the call is paid. **Re-test:**
  `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` is 0.
- **A check-in says nothing on the terminal until the readout opens** (x14-term, 12-02):
  `presentation/cli/commands/launch.py::_checkin` lost its progress lines with the stderr summary, so the
  resolver's turn is silent. Root: a check-in has no readout of its own, though its turn bills the draft's cycle
  ledger. **Re-test:** a launch's resolver turn leaves lines in the draft's readout.
- **`.tone-live` and `.tone-success` are one green** (EP 08, 12-02): a live run and a finished one read alike.
  Root: design (`/design`). **Re-test:** the two tones differ.
- **EP 08 wording** (12-02), each [U]: a JSON `--set` refusal's wording; the stop box prints the `repr` of
  `pipeline_overlay`; a `\\?\` path prefix in a printed path; "identical origin already run" on head-to-head arms;
  "0 candidates on 40 cells". Root: each is a served row worded once. **Re-test:** none of the five strings prints.
- **Served fields the browser never reads** (narrowed by x18-unread, 12-03): `p_served` counts only the
  schemas a client is served (`complexity_ledger.py::_served`, never a request body), less what the config
  map reads by path. Of the 33 fields a person acts on, 13 are shown: the readings that say unknown or refused
  (the spend count's unreported part, the unpriced-token buckets, a model's efforts, the provider cache, the
  coverage exclusions). 20 wait on the operator's call on their phone rendering, or are deleted at the server:
  θ and its ruler, an estimate's se, a winner's standing, an overlap's triggers. The rest have an engine reader
  beyond an echo, so each leaves the served view by a served model of its own or a sentence built server-side:
  `VerifySaturated.already_measured`, `ProducerReading.silent_for_s`, `RepairAttempt.broke`,
  `PairGuard.controlled`, `NoiseBand.fresh_fitness`, `PassGradedRecord`'s reserves, and the like
  (`complexity_ledger.py::_unread_fields` names some by hand). `DashboardFacts.defaults_drift` is served and
  shown nowhere: a masthead reader. **Rides with:** webd. **Re-test:** `p_served` is 0.
- **A stream frame's sequence has no client** (x18-unread, 12-03, a symptom): `useCycleEvents.ts` reads no
  `sequence`, so the gap recovery `stable-api.md` documents has no client. **Re-test:** the hook resumes from
  the last sequence it read.
- **The plan's key grammar is narrower than an arm's name** (x18-unread, 12-03): `head_to_head_plan.py`'s
  `_Key` refuses `-` where `ArmRequest.arm_key` takes it, so a typed `capo-b5` arm mints and its price refuses.
  Root: one key grammar. **Re-test:** a `capo-b5` arm is priced.
- **A draft's head-to-head price refuses until its dataset lands** (x18-unread, 12-03, a symptom): the draft's
  slug names no dataset directory yet. Suspected root: the price reads the archive by dataset name, not by the
  draft's hash. **Re-test:** a draft's arms are priced before it is committed.
- **The MCP door's claude.ai connector is unproven on the box**: the door serves Streamable HTTP at
  `/mcp/` on the account's bearer (`promptpotter/presentation/mcp/server.py::HttpDoor`). Action: the
  operator's step after the box update, a connector with the token as its `Authorization` request
  header. **Rides with:** the next box update. **Re-test:** in claude.ai, a custom connector at the
  box's MCP URL answers `tools/list`.
- **Unverified, for the next change to each file**: `shell/CriticalAlertBanner` builds `Said` rows in the
  browser from `BACKEND_REACHABILITY_INFO` and orders them by `TONES`;
  `cycle_files.list_cycle_files` walks all of `.runtime/` and filters after; a `/hierarchy` 200
  replaces every entry object `lib/hooks/useRegistry.ts::useRegistry` indexes. The anti-rot pass
  re-finds them. **Rides with:** rel 3.
- **The served contract is generated and the browser derives nothing (root E)**: re-measured at `a1329cc69`
  (recon `.scratch/wave-10/recon-served.md`). `webapp/lib/derivations` has 37 files: 1,576 source lines and 2,111
  of tests. Its 23 sources already read served facts (`facts.stands`, `facts.standing`, `main_line`, `origin`,
  `RUN_PHASE_INFO.walks`) and recompute none. 19 are presentation (1,037 lines) and 4 are mixed (539), and the
  mixed share is a surface's own:
  - `run-phase.ts::withActs` and `refusalText` word served acts "in the browser's words", as the terminal's
    `views/render/*::acts_line` does;
  - `lineage-candidates.ts::withdrawnUnder` previews the operator's unrun scenario edits (`useScenarioEdits`);
  - `node-config.ts::configRows` (`ConfigMode`) and `parseParam` lay and check an editor's rows over the served
    schema and bounds;
  - `wonOnTheta` and the run-phase act copy are gone.
  What the root still owns is the rows that ride with it: the Candidates card and charts below, **Adapters over a
  flat served shape** (with `candidate-search-point.ts::nodeConfigs`, which filters non-dict nodes out of
  `resolved_params`), and **Served fields the browser never reads**. Its Python twin, `tests/factories.py`, was
  measured and its row dropped (`.scratch/wave-10/recon-factories.md`): 5 of its 69 names build a served type, all as
  in-memory engine inputs with hand-bent fields that no served read varies. **Run data:** none. **Rides with:**
  webd. **Re-test:** the rows riding with root E are closed.
  - Riding (EP 08 and x13-doors, 12-02): `lib/hooks/useOriginEvidence.ts` and `useCompareWithOrigin.ts` pass the
    viewed path to the cycle-scoped `lineage-candidates.ts::armAt`, so a candidate inherited from below a fork's
    cut is looked up under the fork. On a fork's leader view "comparing to origin…" never resolves, the Signals
    rows show the origin's numbers under the leader, and "Open in Compare" opens the origin alone.
    `ArmReading.arm` already serves where an arm was walked.
- **The tree's crown sentences are client-worded** (x15-candui, 12-03): `DendrogramStrip.tsx` and `Forest.tsx`
  hand-word a crown ("round winner…", "the round's only arm…", "selected — its round has not closed yet"). Root: a
  crown `Said` served on `CandidateFacts`. **Re-test:** `git grep -c "the round's only arm" -- webapp/components` is 0.
- **The running indicator hides behind another element** (EP 08, operator on air, 12-02). Which element is [U]:
  x15-pageui's recon at 390 px (built page, served fixtures, a running cycle) found both the dock dot and the state
  figure's dot on top at their own centre, so it did not reproduce. Next: the operator's own screen, the page and
  width he saw it on. **Re-test:** a running cycle's dot is visible on its own page at 390 px.
- **"Rounds budget reached" beside "2 of 8"** (EP 08): the stop's words and the served round count disagree on one
  card. **Rides with:** K1, the fork's round cap. **Re-test:** the card's count and its stop reason read one cap.
- **An arm's walking cycle is not served** (x15-pageui, 12-02): `paired_reading.py::ArmName` serves round, key
  and label but not the cycle that walked the arm, so `lineage-candidates.ts::armAt` climbs `CycleSpawn.parent` to
  find an inherited arm (and `useOriginEvidence.ts` calls it twice per pick). Root: `ArmName` serves its walking
  cycle's address and `armAt` reads it; `domain/arms.py::arm_name` does not know its cycle yet. Same root, on
  the steps read: a "Cx · row N waiting" step is served `arm: null` though its words name the arm, so
  `time-ray.ts::placeSteps` files it on its round's band, not under its bar. **Re-test:**
  `git grep -c "spawn.parent" -- webapp/lib/derivations` is 0.
- **The lens movement line and rank marks are client-worded** (x15-candui, 12-03): `FitnessRankSummary.tsx` builds
  "moved up/down/unchanged" and the `MOVE_MARK` Record over served counts, and `SampleSetControl.tsx` writes
  "Measured in n/of rounds" itself. Root: `LensShift` and `SampleRounds` serve their sentences as `Said` parts.
  **Re-test:** `git grep -cE "MOVE_MARK|Measured in" -- webapp/components` is 0.
- **A lane title prints `undefined` on a missing state figure; the mint's glyph is client-side** (x15-candui,
  12-03): `Forest.tsx` reads `figureOf(cycle, "state")?.value` into its title, and `lineage-tree.ts::KIND_GLYPH`
  words the mint. Root: the state figure is a typed field (or its miss is said), and the `mint` tag serves its glyph.
  **Re-test:** `git grep -cE 'figureOf\(cycle, "state"\)\?\.value|KIND_GLYPH' -- webapp/components` is 0.
- **A steer fork's second prompt edit reverts its first** (snipfork, 12-03): `SteerForkPanel.tsx`'s apply handler seeds
  every node's editor from the static `startPrompts`, so committing a second node's prompt drops the first's edit,
  and its snippet versions follow the last patch. Root: the fork host re-seeds `point` from its own edit.
  **Re-test:** two nodes' edits committed in turn both reach `ForkStart.origin_prompts`.
- **A draft patch's versions are checked against every config string** (snipfork, 12-03):
  `draft_edit.py::EditDraftPatch.prompt_texts` walks every string of `config`, not its prompt fields, so a
  version's text passes by matching any config value. Root: the check reads the prompt keys alone.
  **Re-test:** a version whose text matches only a model id is refused.
- **A steer fork's config rows start unlocked** (x15-nodeui, 12-03): `NodeConfigEditor.tsx` (values mode) seeds
  every row `locked: false` whatever `movable_by` says, so the fork's lock glyphs and its node lock disagree. Root:
  `configRows` seeds `locked` from the served flags. **Re-test:** a steer fork's held param renders locked.
- **Candidates and node-surface keep words for served sets** (w11-web census, 11-27; x15-candui served the lens
  labels): `SnippetLibrary.tsx`'s `FACET_LABEL` Record and `lineage-tree.ts`'s hand-written link-note words. Action:
  the words are `Worded` rows. **Rides with:** NODEUI (the facets). **Re-test:** `git grep -cE "FACET_LABEL" --
  webapp/components` is 0 and `lineage-tree.ts` holds no link-note sentence.
- **A dataset-cells read holds its own address** (x20-flagfield, 12-03, a symptom; x21-payloads closed the draft id
  half into `command_payloads.py::DraftAddressed.draft_id`): `read_params.py::DatasetCellsParams` holds its own
  optional `campaign_id`/`cycle_id`/`descend` beside `CycleAddressed`, where under `descend` the ids name the walk's
  root and `scope` picks the subject. Root: `scope` and the address fuse into one subject (a wire move). **Re-test:**
  `DatasetCellsParams` declares no `campaign_id`.
- **A command kind's inner refusal and retry match ride its payload** (x21-payloads, 12-03):
  `command_payloads.py::CyclePayload.inner_refusal` and `CommandPayload.unmatched` are per-kind facts beside
  `command_kinds.py::Row`, read by `dispatcher.py::_inner_refusal`, the dispatcher's retry match and `command_log.py`.
  Root: two `Row` fields, read by `kind`. **Re-test:**
  `git grep -cE "inner_refusal: ClassVar|unmatched: ClassVar" -- promptpotter` 14 → 0.
- **A fork's start is spelled twice** (x21-payloads, 12-03): `command_payloads.py::ForkStart` mirrors
  `records/lineage.py::CycleStart`, and `launching.py::fork_start` converts one into the other. Root: one wire
  model validated into the record. **Re-test:** `git grep -c "class ForkStart" -- promptpotter` 1 → 0.
- **The terminal printer is two** (x21-evidence, 12-03): `views/render/evidence.py::_model_lines` walks a served model
  whole; a record printer is the same shape. Root: one printer in `views/render/primitives.py` over any served model,
  `evidence` its caller. **Re-test:** `git grep -c "def _model_lines" -- promptpotter` = 1, in `primitives.py`.
- **An open menu covers the masthead's glance on a 375px phone** (x21-landbc, 12-03, a symptom): the bench figure's
  served sentence ("BENCH FITNESS 0.50 → 0.50", x21-printer) wraps the glance to a fourth row, so the account view's
  tabs menu, anchored to its trigger (`components/ui/overlay.ts::useAnchored`), opens over "Open Spend", "Open Candidates" and
  "Open Leader". Root: an open menu claims the taps it covers (a scrim) or flips away from controls. **Re-test:**
  `npx playwright test e2e/walk/responsive.spec.ts:40 --project=touch` green.
- **A head-to-head's end lines name no arm key** (x23-launchverbs, 12-03): `views/render/answers.py::command` says
  each job by its `what` (campaign/cycle), so a terminal reader maps arms by campaign. Root: `LaunchedJob`/`Job.what`
  carries no arm seat. **Re-test:** `head-to-head`'s end text names each arm key.
- **The CLI's welcome branch enters twice** (x26-envdoor, 12-04): `cli/main.py` calls `landing.py::entry_root` to read
  the pointer, then a bare `promptpotter` falls through to `resume`, whose `landing.py::land_at_entry` calls it again:
  two `Root`s, two env reads. Root: `land_at_entry` takes the `Root` its caller entered. **Re-test:**
  `git grep -c "entry_root()" -- promptpotter/presentation/cli/main.py` == 1.
- **The mask panel's open state is keyed on the root campaign** (land/v2-a, 12-05):
  `candidates/useCandidatesModel.ts::useCandidatesModel` keys `maskOpen` on `viewed.root.campaignId`, so opening the
  mask on one inner run opens it on the outer and on every sibling. Root: key it on the drawn campaign
  (`pathCampaign`), as the lanes are. **Re-test:** the mask opened on inner run A reads closed on inner run B.
- **Compare's map falls back to the top campaign** (land/v2-a, 12-05): `compare/ChannelMap.tsx::ChannelMap` draws the
  subject's whole top campaign under the "cut" caption while a channel has no reading. Root: no reading draws the
  warming state (`LINEAGE_WARMING`), never a second source. **Re-test:** a channel whose reading has not landed draws
  "warming", not a forest.
- **`ReadState` reads a 404's ready-null answer as loading forever** (arc/v2-pane, 12-05): Samples routes around it
  through Pane's own read gap (`MeasurementsPane`). Root: `components/ui/states.tsx::ReadState` maps a ready-null 404
  to its gone or empty state, and the route-around goes (S1c's fix pass owns `states.tsx`). **Re-test:** a Samples
  read that 404s shows a word, never a spinner.
- **With no root cycle the Files pick does nothing** (arc/v2-pane, 12-05): `files/FileTree.tsx`'s `filePick` setter
  is silently inert. Root: the Files pane's subject is the viewed cycle, and with none it says so instead of offering
  picks. **Re-test:** Files with no viewed cycle offers no inert pick.

## 13 · Identity, accounts, access

**Target:** OIDC verified at the API trust boundary, tokens never past it; privileged identity changes ride
the operator-admin channel; a cross-user campaign is a 404; who an account is (user, API keys, tokens) is a
survivor.

**Unexamined:** none (w10-identity read `application/account.py`, `app_visits.py` and
`infrastructure/identity/` against the Target).

- **`UserStore` keeps its document by hand** (x25-store, 12-04): `user_store.py::UserStore` reads, locks and
  rewrites `user.json` beside `doc.py::Doc`, dumping `model_dump()` (not JSON mode). Root: it is a `Doc`, once its
  bytes are proven unmoved (SURVIVOR). **Re-test:** `git grep -cE "write_lock" --
  promptpotter/infrastructure/store/user_store.py` 2 → 0.


## 14 · Gate, offline world, tests

**Target:** A fact is proven through a door of the offline world, never a hand-seated record; a guard at one
choke point is tested once; the behaviour keys name decisions; the gate answers from what changed and fits its
budgets.

- **Every worktree's heavy checks write one cache and one e2e home** (webapp-v2 landing, 12-04):
  `processes.py::clone_cache` is the clone's one `.gate_cache`, and `webapp/e2e/world.ts`'s `COLD_HOME` is one
  `%TEMP%\promptpotter-e2e`. The gate hands each run its own walk home (`PP_E2E_WALK_HOME`) but not its own cold
  home. So the heavy lock is all that keeps two worktrees' offline-run, walk-world and playwright apart, and
  `PROMPTPOTTER_HEAVY_LOCK_HELD` skips it.
  - Observed: `reset_world.py`'s prune hit WinError 32 on a `promptpotter-e2e\jobs\producers\*.lock` that another
    checkout's offline server held.
  - Observed: a worktree's `--only offline-run` deleted the main tree's running `.gate_cache\offline-run\…\trace.json`,
    and walk-world hit WinError 32 on its `run.log`.
  - Root: a heavy check's cache and homes are keyed by its worktree, so the lock guards memory only, never
    correctness; then the skip variable has no reason to exist.
  - **Re-test:** two worktrees' `gate.py --only offline-run,playwright` run at once, both green.
- **A wall-clock bound fails under desk load** (S1b, 12-04):
  `tests/test_security.py::test_a_header_of_one_repeated_name_is_refused_at_once_while_a_second_tenant_is_answered`
  asserts the refusal under 1.0 s and took 1.1–1.2 s on the base and the branch alike, under 28 sibling jobs.
  Root: the fact is "refused before the parse"; bound it by what was read (rows or bytes parsed), not by seconds.
  **Re-test:** the fact green under `-n 16` beside a running offline-run.
- **`p_served` counts a read only at a path roster** (x20-onetext, 12-03): `complexity_ledger.py::_read_names`
  reads `_CLI` and `_TERMINAL_VIEWS`, so a served value worded by its own `domain/` model (`ReadPair.beside` in
  `domain/verification.py`) counts as unread, and moving a text onto its value raises the row. Root: a read is any
  site outside the declaring module. **Re-test:** `p_served` falls by one with `ReadPair.beside` unmoved.

- **`walk-world`'s peak rose ~60 MB unexplained** (s2a-arm-spend, 12-05): its cap's comment recorded 237 MB, but
  its runs at e20868a21 (off 4664e9b0b, before the arm fold) peaked at 298 and 299 MB against the 300 MB cap;
  the arm fold added ~3 MB (301–302), and the cap went to 375 to admit it. Root unmeasured: no commit between the
  237 measure and 4664e9b0b is named as the one that raised it. **Re-test:** bisect `gate.py --only walk-world`'s
  peak between the 237 measure's commit and 4664e9b0b; the cap returns to 1.25× the peak once the rise is named.
- **A steered fork is refused while its paused sibling's hold stands** (x14-gate, 12-02): `cold/launch.spec.ts:34`
  went red 1 in 3 `--web` runs, the fork refused `campaign_ceiling_held` with $0.0236 of a $0.0250 ceiling still
  held by the line's other cycle. Suspected root: a paused cycle's hold is released after the fork's admission
  reads it (`jobs/launcher/admission.py`). **Re-test:** `gate.py --web` green three runs running.
- **Three wall-budget tests are a security walk's cost** (x14-gate, 12-02): on 4-core Linux four
  `test_security.py` facts take 2.3–3.2 s (the capabilities offer, the reap's temporary write, the stdio host, the
  reaper's once) against § Budget's 2 s, and nine tests exceed 60 lines. Root unmeasured: each walks
  `world.walking()` / `vanished()` in full. **Re-test:** `pytest --durations=10` lists none over 2 s.
- **`surface-ledger` is fast only where its facts are kept** (x15-ledger, 12-03): CI's check job restores no
  `.gate_cache/surface-ledger/`, so every run pays a cold count and the merge-base's; kept counts are never evicted;
  `shared/import_walk.py::import_statements` resolves imports during the walk, so adding a file re-reads ~450 files'
  imports; `gate.py::ladder` reads `__init__.py` and the plugin itself (spelling `examples/optimizer-plugin` beside
  `_EXAMPLE_PLUGIN_DIR`), so `_ladder_edges` keeps a second list of its reads; and `check` treats a ceiling left
  above its count as unraised, so a later rise must raise it again, past the count. Root: CI caches the facts by
  blob; a file's import fact is its raw statements; the ladder reads through the kept facts; a ceiling equals its
  count. **Re-test:** CI's `surface-ledger` row under 10 s on a one-file diff.
- **A child's stderr is filed apart from the stdout it explains** (x14-gate, 12-02): `scripts/processes.py::run`
  returns `out + err`. Root: one pipe (`stderr=STDOUT`) keeps their order. **Re-test:** a child interleaving both
  reads in order.
- **A spec edit stales the build stamp** (x14-gate, 12-02): `webapp/vite.config.ts::webappTree` hashes all of
  `webapp/`, `e2e/` included, so `npm run e2e:fast` refuses to serve after a spec edit. Root: the stamp covers the
  bundle's inputs only. **Re-test:** a spec edit leaves the stamp unmoved.
- **The offline world's label hits all came through the fallback** (x13-form, 12-02): at its base, all 9,756
  `label_match` hits on the offline legs came from `extract_last_bold`'s last-line fallback, because the world
  answered bare labels (it now answers the form, `WORLD` 3). That is evidence about the world, not models: it
  decides nothing about keeping the fallback. **Next:** count `answer_form=fell_back` on a paid TEXT-asked run's
  hits before deciding. A slot-asked reply reads its form off `PipelineData.reply_slot`, never the fallback; the
  L4 pilot's 60/60 justlogic `fell_back` (12-05) was that defect, not evidence. **Re-test:** a run's readout counts
  its hits by `answer_form`.
- **A security fact reads another worker's draft under parallel load** (x13-form, 12-02):
  `tests/test_security.py::test_a_host_over_stdio_acts_in_the_terminals_account_as_the_in_process_door_does`
  saw a draft whose `pipeline` differs, in a parallel run only; alone and on rerun it passes. Suspected root:
  draft state shared between workers. **Re-test:** the file green under `-n 16` five runs running.
- **A world run costs a production run's price, and the suite pays it per fact** (a12e02762's CI, tw-v, b7-io;
  merged by critique 6, 11-30). `test_archive.py`'s world facts took 16.4–19.4 s against 3.4–3.5 s hand-seated
  (`line`, `displaced`, `family_tree`, `origin_forks` and `gated` fork apart, so no shape merges). b7-tests-2 cut
  every slow phase to what its fact needs, and `line`'s setup still read 2.12 s on CI's Linux `check` job. There
  b8-home-3's held reads and the spend book's `money_on` total about 0.2 s, so neither is its cost. The ceiling
  (`6089e67`'s hunks in `scripts/gate.py` and `tests/CLAUDE.md` § Budget) was taken back out.
  - On the desk (cProfile, 40 s profiled at `f7b60b8a7`): appends 10.4 s, opening a read (now inside
    `io.py::_retried`) 6.3 s, and `read_tail` 5.6 s.
  - Stats per write: `_stamped` fstats the handle and `_names_its_file` stats the path (11.4k of the budget-cut
    test's 32.3k stats); an append fstats its file in `write_lock`, `_append_held` and `_landed` (about 9.3k).
    b8-home-3 refuted both one-stat roots: the path stat catches another process's move, and the pre-write fstat
    decides whether `io.py::_append_held` cuts an unterminated tail.

  Operator, 2026-11-26: close it once the indirections are removed, never by adding complexity for seconds. Door:
  a cheaper run, not fewer runs. Root: unmeasured on Linux. **Next:** a Linux cProfile of `line`'s build names
  its top cumulative entries. **Re-test:**
  `test_archive.py`'s file wall is under 8 s, and with `6089e67`'s hunks re-applied
  `CI=1 python scripts/gate.py --only pytest` on CI reads no phase over 2.0 s.
- **A round recounts the spend book per send** (b7-tests-2, 11-30; restated by b8-holds): one send passes
  about six book doors that `scoring/turns.py` calls at different moments, with bills landing between them
  (`fits` from `turns.py::affordable`, `exhausted` from `run_stop.py::budget_stop`, `hold` from `Admission`). Each
  door read the charge book and the ledger's replay meters: 1,855 `money_on` calls over 110 sends in `line`'s
  build. One read shared across doors would be a second fold beside `LedgerIndex`, and it would miss another
  process restating the reserve (set-limits). Its cost is small: 0.18 s on Linux with or without b8-home-3's held
  reads, and outside the desk profile's top 40. What stands is the shape: within a door, `spend_book.py::_spent`
  read the replay meters on each `_count`, twice in one `_room`. Root: a door reads the money once. **Measured by
  b10-book** (stopped, `wip/b10-book` at `f3a3278e6`, unlanded): folding each door to one charge-book read and one
  ledger read takes `money_on` from 17.7 to 12.5 a send, at +62 lines. The doors per send are 6.2:
  `fits` 3.2 (`turns.py::affordable`, from `launch`, each `fill` and each catch-up start), `exhausted` 1.8
  (`budget_stop`) and `hold` 1. So the row's target of 6 needs the step, not the door, to read once, and a cell
  launched in the step holds nothing until the loop yields. **Waits:** its cost does not pay for the growth.
  **Re-test:** cProfile of `line`: `money_on` calls per send at most 6.

**Unexamined:** none (w10-tests read each against the Target; what it found is a row below).

- **The paper harness tracks no named tree** (small-1's landing): `paper/bbeh-comparison/bbeh_potter_runner.py:1`
  pins `promptpotter==0.8.20` while the ledger fixes it against the current API, and no gate check
  imports it: bb-resolve's first link broke its import unseen until its third. Action: the harness names
  the release it runs against, and a fix to it targets that release. **Rides with:** the next chain
  touching `paper/bbeh-comparison/`.
- **Two unhealed legs move under load** (narr-3's landing): `offline_run.py --against` read
  gepa/unhealed and levi/unhealed MOVED on `decisions.ledger.round_warnings` while `gate.py --changed`
  ran its pytest beside it on 16 cores, and 20/20 UNMOVED alone on the same tree. A round warning in
  a scripted world depends on wall time or scheduling. Root: the offline world's clock and order are
  its own, so no decision or warning reads the desk's load. **Rides with:** tests-w. **Re-test:** the
  proof run beside a busy pytest reads every leg UNMOVED (keep its `eq_*` home to diff the warning).
  w11-tests5: not reproduced beside 12 CPU spinners or a busy pytest on 4-core Linux; suspect
  `read_model.py::shielded` catching `io.py::write_lock`'s `TimeoutError` (an `OSError`) as
  `derived_file_stale` under lock contention.
- **Smells the test-shape split left** (reported by its builders): w7-tests opened the peer facts
  through real run init, and the pytest wall went from 77.8 s to 87 s; w7-tests2 shared the bench
  line and binds each fact's account in
  `tests/conftest.py::own_home`, buying back about half (65.8 s on 4-core Linux at w10-tests). Left: a
  CAPO round on 16 rows walks in ~0.7 s, a tenth of it one `fsync` of `charges.jsonl` per send. Action: a round costs what its cells cost, found in the
  run's write path, never by the test. **Rides with:** the chain owning `application/runner/`.
  **Re-test:** `pytest --durations=10` lists no peer fact over 2 s.
- **`tests/test_spend.py` holds the walk's tests**: the hand-driven walk went to the `skipped` legs
  (w8-tests3); the inner stop still patches `execute_round`. Root: it becomes an offline leg
  (`run_one`'s knobs) or a rule exposed as a pure function (`tests/CLAUDE.md` § Three tiers).
  **Re-test:** no test in `tests/test_spend.py` patches `execute_round`.
- **An operator's act is atomic in the offline world** (tw-j link 2): `offline_world.py::_acted` runs
  a press or a pause whole while the run's loop waits, so its legs repeat, and no leg lands a cell
  between a command's own steps, where tw-r2 and tw-r3 found their bugs. Root: the world steps the
  command and picks the cell that lands between two steps, by an event, never the clock. **Rides
  with:** wave 6. **Re-test:** a leg lands a cell between a pause's two steps, on every run.
- **Vitest's start meets load from outside the gate lock** (w7-gate, built, Windows re-test owed):
  inside a gate it starts beside no check (`gate.py::Check`'s `started`), and `npm test` outside one
  queues behind the clone's lock (`scripts/queue_then.py`) rather than sharing its hard-coded 90 s
  worker start; five looping builders plus one full gate reaped none on a 4-core Linux box (127
  runs). **Re-test:** five looping builders plus one gate on the Windows desk reap none.
- **A vitest test's 5 s budget pays a fresh module graph** (group M's full gate, then B6's, 2026-11-28;
  built, re-test owed): `stale-build.test.ts`'s stream test calls `vi.resetModules()` and re-imports
  `lib/api/client` and `lib/live-stream` inside the test. It timed out at 5.10 s and 5.14 s under the
  gate's load. `lib/diagnostics.ts` imported the whole `@/lib/api` barrel for two of `client.ts`'s
  names, so the re-import evaluated every API module; it imports `client` now (alone: 268 → 61–73 ms).
  **Re-test:** the file's slowest test stays under 1 s inside a full gate.
- **A child's ran-lines differ between two runs of one tree** (s2-measure, 11-28):
  `offline_run.py::traced` saw 1 to 66 lines differ in 29 of 57 children (`capo/skipped`,
  `gepa/skipped` the most). So a key built from `unrun` can move on noise. bb-fold wrote the dashboard
  on the run's boundaries, not a timer: 3 of 57 now differ (`levi/every-adoption`, `levi/skipped`,
  `capo-pobb/resumed`), in `turns.py` and where a `FlightRecord` lands (`run_phase_control.py`,
  the flight record row above). Root: what a walk runs waits on the wall clock. **Rides with:** N8,
  before any key reads `unrun`. **Re-test:** two offline runs of one tree trace identical ran-lines per child.
- **`test_identity.py` holds identity-key facts, not access guards** (s2-measure, 11-28; re-measured
  11-29): 105 of its 146 tests raise no refusal, and the 41 that do name 45 distinct (refusal, door)
  pairs, of which only 4 recur. So "one table per guard" over it mixes two concepts. Tabling the 4 pairs
  and the 11 fixture-free raising tests cuts about 100 lines, not 550; no chain is sent for it.
  **Re-test:** a table cuts at least 2% of `tests/test_identity.py` (5,187 lines).
- **capo's skip twin moved once on the Windows desk** (w8-tests3's leg, 2026-11-27): the full gate
  on 6b3f691b3 read "a skip stands at [3] cells, its twin paused inside round 1 and resumed, skip,
  decisions and cells MOVED" with every count equal; `--only offline-run` on the same tree was green.
  A green rerun is a gate or desk defect, never a pass: a twin's pause point or its replay depends on
  something the leg does not pin. **Re-test:** five desk runs of the leg read UNMOVED.
- **A torn-bill fact takes 3.08 s** (w11-tests2):
  `test_a_ledger_index_read_in_a_race_with_its_writer_sees_no_torn_bill` runs over the 2 s budget.
  **Rides with:** area 14's chain. **Re-test:** `pytest --durations=10` does not list it.
  w11-tests5: 0.02 s on 4-core Linux, so the 3.08 s is a desk reading: re-test on the Windows desk;
  the spinning reader's switch interval is the suspect.
- **The authored-round fact still walks a hand-driven round** (w10-tests link 1; the rest closed by x20-oneworld,
  12-03): `tests/test_scoring.py` calls `execute_round` once, because `runner/round.py::hold_for_operator` waits on
  a wall-clock poll, so no leg can hold a round for its arms. Suspected root: the hold awaits the draft's event.
  **Re-test:** `git grep -c "execute_round(" -- tests/test_scoring.py` is 0.
- **A fact the world has no door for is hand-seated** (tw-x, tw-j2, w11-tests2, b8-doors-2; merged by critique 6,
  11-30). Root: the world holds a cycle mid-walk, cuts a budget at a cell, and walks an L4
  outer. The doors still missing, each with what it waits on:
  - **A cell's budget:** `World.campaign(cell_usd=, budget=)` cuts a round (the cut lands somewhere in it, never at
    its nth cell), so the stop and the rounds that stood are world facts; the election is `panel_gate_on`'s table.
    Still hand-seated: the parked S3, S6, S13, which need the cut at one named cell. The door does not serve them.
  - **A door per tier:** a dataset whose
    panel moves without its rows (`test_identity.py`'s moved-panel fact sets the workload, since no world connector
    owns an unpinned panel: the door is a `connector=` on `World.campaign`); a `campaign(knobs=)` layer per tier, so
    a knob fact names dataset and free_tier layers.
  - **A cycle mid-walk:** the authored-arms hold (it reads the live `Cycle`'s `PotterView`, `replay_priors` and
    `L3Memory`); test_spend's mid-run ceiling through `StandingBudgetRecord` and a claim filed by hand (set-limits clamps to the
    account allowance); a pause during a scoring pass's bench pass, and a refusal after it (S8, S14); a Compare leg
    paused mid-walk and resumed (`search_incurred`; mutating `claim_price` leaves every leg green); a pause while a
    prior's catch-up is out past the sure rows (deleted at `af224d3bd`).
  - **An L4 outer:** `test_security.py`'s inner leaf; test_spend's `execute_round` patch (potter declines inner
    forks with no θ, so no leg reaches a refused rebase; the inner stop rule becomes a pure function in
    `inner/spawn.py`); an inner run that rebases while its provider refuses credit; an L4 leg mixing potter and
    capo (2); an L4 origin past 16k chars (I6).
  - **The rest of the parked facts:** a dataset with two prompt nodes (I2); a parent on fewer rows than its
    frontier (I3, I4); the `replicated` leg with a row gone and a replicate that stops or raises (S9, S10, S12);
    the `every-adoption` leg with a moved member and its set-aside (S17, S18); an `arm_gate=author` leg (S19); a
    GEPA round proposing two arms (S20); a world LLM naming `stand_on` (S25).

  Each parked fact stays a test until its door exists, then moves to a leg or is deleted by a named mutation.
  x14-world (12-02) built none of these doors: `world.walking()` cannot host an inner leaf (production refuses "An
  inner run is launched by the outer cell that measures it"), so the L4 door is an outer parked inside run init.
  The grep below read 3 before and after it. **Re-test:** `git grep -cE "state=Running\(\)|execute_round\(" --
  tests` is empty.
- **The offline world answers a terminating L3 as no plan** (x20-layer, 12-03, a symptom):
  `scripts/offline_world.py` keys L3 on `node.startswith("L3Plan")`, but a terminating L3's reply model is
  `L3TerminatingOutput`, so a terminating L3 fire gets no `plan`. Root: the world dispatches on the layer's node, never
  a wire class name the builder varies. **Re-test:** `git grep -n 'startswith("L3Plan")' -- scripts` = 0.
- **The surface ledger reads a field only by name** (x21-evidence, 12-03): `scripts/complexity_ledger.py::_unread_fields`
  counts every field a generic printer walks as unread, so `p_unread_fields` stands at 17 for fields
  `views/render/evidence.py` prints. Root: a model a terminal view walks whole (`model_fields`) marks its fields read.
  **Re-test:** `p_unread_fields` = 0 with `evidence.py` unchanged.
- **Imports stay as from-imports** (operator, 12-03; declined, not open): module-qualified imports measured −1,421
  lines and were sound, and the operator declined them on readability grounds: a bare name reads faster than its
  module path at every site. No survey proposes them again. **Re-test:** none; a reversal is the operator's.
- **`gate.py --changed` never regenerates the served values** (x25-potter, 12-04): a prompt move passes `--changed`
  per link and goes red only in the full gate, where `webapp/lib/served-values.generated.ts` is stale. Root: the
  changed-set map omits the served-values build. **Re-test:** a prompt move under `gate.py --changed` regenerates
  `served-values.generated.ts` or is red.
