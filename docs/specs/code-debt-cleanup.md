# Code-Debt Cleanup — Backlog

**Only work that is blocked or multi-arc** — including every shape a pass noticed off its task (root
`CLAUDE.md` `<situational-awareness>`). Anything one edit closes is fixed in the pass that found it; never
the root of a patch just shipped (root `CLAUDE.md` `<root-fix>`). An item ships by being deleted. Rows are
grouped by area, the 14 areas of the cleanup map; each section opens with the area's Target and the modules
no row yet examines. Each entry: `file::symbol` — the defect — the action — **Rides with:** the chain that
reaches it ([`roadmap.md`](roadmap.md) § The cleanup chains (wave 4)), or **Held:** why none can yet (a
digest, a decision, a mechanism, a served change, a survivor) — **Re-test:** the command or question that
says it still stands. Run the re-test before acting. A chain re-tests its rows in its census and deletes each
row it closes. A root closes the rows it names by title without restating them; each goes when its own re-test
passes. Counts are `git grep -cE` hits/files over `promptpotter/` unless a path is named.

## 01 · Records spine and the round envelope

**Target:** A round is a neutral envelope: PROPOSE, MEASURE, SELECT, ADAPT, the headline derived, no field
naming a layer, a critique or an elimination rule (§0). Every ledger fact is a `CycleRecord` in a module of
its own under `domain/records/`, read by kind; a pass that measures is one record with an arm; no record holds
a value another derives; no field without a reader. No I/O, no async; a rename wipes run data, so shapes
settle before L4 spends.

**Unexamined:** none (w11-records2 read `results_health.py`, `arm_reading.py`, `wire_record.py`,
`export.py`, `candidate_diff.py` and `shared/errors.py`; what it found is a row below). Of the 51 models a
`RoundStatement` nests, 2 name a reader on themselves and 43 are read in several modules.

- **The data-root spec names dataclass fields, not wire keys** (w11-spend2, 11-28):
  `docs/specs/data-root.generated.json` prints `pipeline` where the file holds `pipeline_data`, and prints
  `StepUsage.tokens` where the wire lays it flat. A survivor's migration is written against that spec.
  Root: the generator reads the wire record (`WireRecord.of`). **Rides with:** area 01's chain.
  **Re-test:** each spec key appears in the file the offline run writes.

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
A line's fold is stated once and read by one keyed read `(hop, scope, fold)`. Survivors migrate, everything
else is wiped at a landing. The store holds no money rule and no served shape.

**Unexamined:** `maintenance/archive_maintenance.py` (w11-store2 read every module under `store/**`
and `landing_key.py`; what it found is a row below).

- **The scope's ledger has three states** (b5-scope, 11-29): `RunScope.ledger` is a handle, a bound `None`
  (a probe render mutes it) or `run_scope.py::UNBOUND`, an enum only `ledger.py::bound_ledger` reads. Root: a
  probe render binds a muted log, so `None` alone means unbound. **Re-test:** `git grep -c UNBOUND --
  promptpotter` is 0.
- **The feed's version spans a whole store**: a campaign is a subject its writers stamp
  (`io.py::stamp`), and a subtree reads its family's campaigns alone (`Stores.stamps`), but every
  evidence and cells view still reads its store's whole stamp; the feed's tick lists each store's cycle
  hops to find its sandboxes (`cycle_reads.py::_store_stats`), and a `store:`-subject read re-runs
  `feed_versions` over all stores (`presentation/api/routers/reads.py::_endpoint`);
  `reads.ts::draftRead` follows bare `store:` beside `account`, since Start's refusal reads the wallet
  every ledger's bill moves, so an inner sandbox's append re-asks it; `cycle_reads.py::_COUNTING` is
  one lock over every account's walk. Action: a view keys on its campaign's stamp, and a sandbox is
  found off its owner's stamp, never a walk. Beside it, an install or research definition edit
  ticks no feed (those tiers sit off every stamp); the cells ETag does move
  (`dataset_access.py::definition_version`). **Rides with:** a version chain of its own.
  **Re-test:** `draftRead`'s subject is not `store:`.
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
- **A line's walks are a flat list every reader re-scans per individual** (w11-reads, 11-28):
  `read_model.py::line_walks` returns `list[IndividualWalk]`, and `pass_kinds.py::individual_cells` filters
  it per individual, called from `bench/held_out.py::read_verify`, `closed_rounds.py`, `round.py` and
  `line.py`. Root: `line_walks` serves the walks keyed by individual. **Re-test:**
  `git grep -c "walk.individual_id == individual_id" -- promptpotter` is 0.
- **A sandbox whose owner file does not parse is kept and reported nowhere** (w11-store2, 11-28):
  `promptpotter/infrastructure/store/layout.py::read_sandbox_owner` logs the parse error and reads
  `None`, which every caller takes as "keep"; the trail and the delete skip it, so its spend and its
  disk stand under no surface. Root: an unreadable owner is a typed row the storage report lists —
  **Rides with:** `area 02's chain` — **Re-test:** a sandbox with a corrupt owner file appears in
  `storage_report.py`'s report.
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
- **A dry-run landing writes into the data root** (v0.9.0 prep, 11-30): `land-data --dry-run` on a copy of the
  box left one `.cache/ledger-folds/*.pickle`, so a second dry-run proved 808 files where the first proved 807.
  A ledger read under the landing snapshots its fold. Root: a dry-run's reads write nothing. **Re-test:** a
  dry-run leaves the data root's file list unchanged.
- **A cell that stops a walk files no `sample_scored` line** (read 12-02, capo/gated and potter/crossed): it is in
  `round_closed.cells` and the archive only, so a reader of the line by kind misses it. **Re-test:** every cell a
  round holds is one line of one kind.

## 03 · Runner, round, bench

**Target:** The bench walks a manifest's `default` once per round and `initial_population` in a round entered
with no population; it decides nothing an optimizer owns and imports none. Init writes a frozen `Session`, the
runner only `Session.state`; one `RunScope`; a stop is a `StopReason` declared at one door; resume and fork
read standing rounds off the ledger.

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
- **A run that ran and kept nothing reads SUCCESS** (EP 08, 12-02): a capo run kept 0 of 16 offspring and ended
  SUCCESS; where SUCCESS is decided is [U]. Root: a run's ending names what it kept. **Re-test:** a run whose
  rounds keep no child ends on a stop that says so.
- **A spend halt after a round's arms are measured closes no election** (EP 08, 12-02): a levi run halted on its
  cap after all of round 2's arms were measured; no SELECTED or HELD line was filed, and the stop's hard samples
  named only round 1's cells, so round 2's spend appears nowhere in the stop. Owner [U]. Root: a halt closes the
  round it stopped in. **Re-test:** a halt after the last arm is measured files the round's election and its cells.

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
- **`BenchStatus.state` spans `read`** (spine4, 11-27):
  `promptpotter/domain/bench.py::BenchStatus` — `state: ReadingState` includes `READ`, so
  `bench/line.py`'s unread branch asserts it away (`a read bench carries its pair`) — the
  unread status is its own type without `READ` — **Rides with:** `area 03's chain` —
  **Re-test:** `git grep -n "a read bench carries its pair" -- promptpotter` is empty.
- **A block race files an `ArmRecord` per arm per turn** (rk-dec, 11-13):
  `promptpotter/application/runner/measure.py::_walk_population` — its `on_turn` appends an
  `ArmRecord` per arm per cell taken (block_size=1), so a block's ledger grows with cells — the
  root: an arm's state is filed at the decision that moves it, not at every turn — **Rides with:**
  `area 03's chain` — **Re-test:** `git grep -n "ArmRecord(" -- promptpotter/application/runner/measure.py`
  shows `on_turn` filing one; a block_size=1 race's ledger holds one per arm per cell.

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

## 04 · Scoring, fitness, statistics

**Target:** One scoring gateway (`search_point_scorer.py`); a cell is a fact, never a grade; fitness is
formula- and mode-relative and served, never recomputed; one tenant δ ruler; two θ differenced only through
`comparable_to` / `lift_over`; no retry of a (sample, candidate) pair; the bench set is held out from every
optimizer node.

**Unexamined:** `scoring/sample_measurement.py`, `scoring/search_point_scorer.py`,
`scoring/formula/compiler.py`, `intelligence/indexes/axis.py`, `optimizers/row_policy.py`,
`domain/fitness_fold.py`, `scoring/walk.py`, `scoring/turns.py`, `domain/scoring.py`, `views/measurement_log.py`

- **A grade's unit is spelled twice** (x13-fold, 12-02): `fitness_fold.py::pooled_band` (`column.unit or
  sheet.fitness_unit`) and `scoring/paired.py::grade_measurands` (`scorer.fitness_unit if column.unit is None else
  column.unit`) each resolve a `GradeColumn`'s unit. Root: `GradeColumn` resolves its unit under a fitness unit.
  **Re-test:** one def reads `GradeColumn.unit`.

- **A walk's outcome repeats its rows** (wr2-pairs, 11-29): every `WalkOutcome` is built as
  `WalkOutcome(walk.results, ...)` (`scoring/turns.py`, `scoring/walk.py`), so `WalkOutcome.results` is the
  walk's own list held twice. Root: an outcome carries only how the walk ended. **Re-test:**
  `git grep -c "WalkOutcome(walk.results\|WalkOutcome(self.results" -- promptpotter` is 0.
- **An overlap top-up drops its pass's halt** (wr2-pairs, 11-29): `runner/measure.py::_measure_gaps` runs the
  OVERLAP pass and reads no `DrivenPass.halt`, so a kept cut there ends unreported, as under
  `score_search_points`. Suspected root: an overlap top-up has no stop of its own to report. **Re-test:** a cut
  kept in an overlap top-up reaches the round's stop.

- **A walk ended outside `land` names nothing it bought**: `turns.py::_ScoringPhase.discard` (a
  cancel) and a crash write no `UntakenBoughtRecord` (only the land path, `turns.py::_ScoringPhase.land`), so those
  paid cells stay the campaign's memory. Root: name the cell at its filing in `_acquire`; bb-walk
  suspects a `landed` fact on the phase, with `discard` naming the ended walks' cells and never the ones
  `keep_cut` keeps for the resume. No test door reaches an `UntakenBoughtRecord` yet. **Rides with:**
  area 04's chain. **Re-test:** a cancelled pressed walk's untaken cells are left out of its campaign's
  `SampleIndex`.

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
- **A connector's two-valued term reaches no scorer** (readings-5's report): `pipeline_resolve.py::Resolution`
  compiles from `CampaignConfig` alone, which names no connector, so a `CellTerm` or observation
  declaration cannot reach `matchers.py::fitness_scale_of`; harbor's `env_reward` is
  `float(reward)` of a panel's `reward_key`, two-valued only per task, so
  `max(0.0, min(1.0, env_reward))` still fits φ. Root: a connector declares the shape of its
  observation keys (per panel where it varies), and the scorer compiles with the campaign's
  connector. wr4-params (11-29) designed it but did not build it. Every reader must hold one
  `Scorer.two_valued`, since `CellSheet` merges refuse a mismatch, and `views/measurement_log.py::open_cell`
  holds no connector. So `Connector.two_valued_observations(experiment)` is evaluated once at the draw and
  recorded beside `verifier_graded` on `Bank` and `PartitionRecord`, and `graded_scorer(grading, bank)`
  reads it. That reshapes run data (a RUN wipe). **Re-test:** the clamp under harbor reads two-valued in
  `Scorer.two_valued`.
- **A constant paired side reads the `1/(4n)` floor, not the decided exact bound** (w11-scoring):
  `statistics.py::floored_se` is now the one constant-side rule (`_normal_posterior` and
  `difference_interval`'s graded side read it; the support bound is gone from differences), as the
  w11-scoring brief states decision 9. `briefs/decisions.md`'s 2026-11-27 header instead decides an
  exact bound on the share of cells where the pair disagrees (0/1 grades at n = 20: about ±0.17 for
  all ties, about [0.66, 1] for all wins), replacing the floor. Action: the operator names which;
  if the bound, it replaces `floored_se`'s body and the offline run names every moved pick.
  **Rides with:** area 04's chain. **Re-test:** `statistics.py` holds one constant-side rule, the one decided.
- **A bench's per-benchmark scopes have one writer and no reader** (b8-doors; merged by critique 6, 11-30):
  `BenchScope` partitions by benchmark under the word `RulerScope` owns; its `dataset` is now the benchmark's
  name, never `None`. On a bench spanning two datasets the levels above it are served null
  (`bench/line.py::_read_pass`), and `BenchScore.scopes`, the one place they are read, has no reader in the
  package, the webapp or the tests. Whether a shipped bench spans two datasets is unread. Root: the partition reads
  `RulerScope`'s word, and the webapp renders `scopes` where the levels are null, or the state is refused at
  admission. **Rides with:** area 04's chain. **Re-test:** `git grep -n "BenchScope" -- promptpotter` is empty, and
  a two-dataset bench's per-dataset levels render.
- **A hard-sample page resolves its own config** (tw-q; narrowed by w11-scoring2, 11-28): the round
  close now hands `cycle_hard_samples` its config. The one `cycle_config` call left in
  `views/measurement_log.py` is the page's own resolve. Root: the view is handed what its caller
  resolved. **Rides with:** area 04's chain. **Re-test:** the hard-sample view resolves nothing.
- **An L4 panel averages θ over its cells' own rulers** (w11-scoring2, 11-28):
  `evidence/metric_catalogue.py::merge_cells` and the `promptpotter` connector's θ terms
  (`domain/l4/proxies.py::INNER_CELL_TERMS`: `origin`, `final_lift`, `peak_lift`) pool θ across inner
  cycles, though each cycle graduates 1PL or 2PL on its own ruler (`rasch.py::graduate_ruler_model`).
  Root: `InnerCellFacts` carries its series' `calibration_model`, and a θ-unit merge or formula read
  over cells of two models refuses. **Rides with:** area 10's chain. **Re-test:** a panel of one 1PL
  and one 2PL inner cell serves no merged `final_lift`.
- **An unread pair has two builders: one memberless, one membered** (w11-scoring2, 11-28; narrowed by
  bb-pass, wr2-pairs, b8-doors): `_Paired.spec` defaults to `ROUND_LIFT_SPEC`, so no builder stamps it;
  `domain/paired_reading.py::UnreadPair.of` builds the memberless pair (`bench/line.py::read_bench`,
  `domain/origin_panel.py`, which cannot import `scoring/paired.py`), `read_pair`'s `absent` the
  membered one. Root: one builder, once the domain caller reads its pair through `read_pair`.
  **Rides with:** area 04's chain. **Re-test:** `git grep -n "UnreadPair\.of(" -- promptpotter` is empty.
- **Held re-tests need world legs** (w11-scoring2, 11-28):
  - The PoBB false-cut rate (RM592) needs an A/A leg beside capo-pobb, with identical arms and the
    cut rate read against ε.
  - The origin panel under `vote: overlap` needs a leg asserting training rows ∩ measured rows = ∅.
  - The edited-scorer refit needs a world resume after `world.family()` edits the formula.

  **Rides with:** area 14's chain. **Re-test:** each leg exists and reads its claim.

## 05 · Spend, wallet, quota

**Target:** One `Budget` at four positions (asked, admitted, standing, spent); spent is a fold of spend facts;
only the run's spend book halts a run; an L4 inner cycle spends under its root's book; a send is filed once,
on the run that sent it; the payer is resolved per cell by `wallet.py::sending_key`; spend is the provider's
bill.

**Unexamined:** `infrastructure/llm/pricing.py`, `jobs/holds.py`, `jobs/quota.py`, `spend_book.py`,
`domain/spend.py`

- **The default host pin is a trial with no verdict**: `domain/pipeline_overlay.py::pin_default_routes`
  writes each model's default host into every node config, and `bench/llm_call.py:231` pins the optimizer's
  own calls too. Decided: a model keeps its pin only where its
  realized cache share and effective $/M beat running uncached. **Rides with:** tune 3. **Re-test:**
  the `spend by node:` block at each twin's `readout.log` stop (`render/ansi.py::render_spend_breakdown`).
- **dbllmbench's cells send on the box's key read off `settings`, not `sending_key`** (w9-payer):
  `connectors/dbllmbench.py:182,205` hand the container `settings.<KEY>`, so an account's own key never
  pays a dbllmbench cell, and `holds_own_sends=False` is what holds its payer at the box. Root: the
  wallet's payer rule. Door: the container takes `sending_key(provider)`'s secret, it keys its own
  sends, and `cells_paid_by` reads it as a library's. Symptom under it:
  `infrastructure/backend.py::BackendClient.cells_paid_by` asks for the bound account even for a remote backend,
  which never reads the keys. **Re-test:** `git grep -n "api_key_attr).get_secret_value\|ANTHROPIC_API_KEY.get_secret_value" -- promptpotter/connectors`
  is empty. w11-connectors3 found the door blocked upstream: `llm/registry.py::providers()` holds no
  `anthropic`, so `host_key_attr("anthropic")` raises a `KeyError` and `wallet.py::cells_paid_by` would
  raise on an anthropic cell. Root: the wallet's providers include every provider a connector's container
  sends on, and the send is admitted in-module as `harbor.py::_installed_run` does.
- **A free account's refusal reads as a raw sentence** (w11-walk2, 11-28): on an auth-on offline world,
  a free account's `not_on_free_tier` refusal
  (`promptpotter/application/free_tier.py::outside_free_tier_refusal`) opens in lower case and spells
  both links as raw URLs. Without a box key, the same draft says only "No key for a provider", with its
  sentence behind a tap. Expected: a refusal written as a person reads it, its doors as links. Seen:
  a joined string. **Rides with:** `area 05's chain`. **Re-test:** on the walk world, a free account's
  off-tier pick reads one capitalised sentence per refusal, and both doors render as links.
- **A lapse's bound is written and read by nothing** (11-30): a send that ends with no bill costs
  nothing, so `domain/records/money.py::Lapse.bound`, `spend_book.py::ReportedSpend.unknown`,
  `scoring/sample_measurement.py::_unreported_attempts` and `wallet_store.py::ChargeBook.settle`'s
  `unknown` (the `Lapse` it writes) carry a bound no fold reads. `charges.jsonl` is folded whole at
  a landing, so reshaping `Lapse` alone would drop every live account's book. Action: `Lapse` loses
  `bound` (or becomes a `Release`) and the three carriers go. **Rides with:** backbone-v2 wave 2,
  "one money position", under the counted charge-book wipe that reshape names. **Re-test:**
  `git grep -n "unknown=\|_unreported_attempts\|bound=unknown" -- promptpotter` is empty.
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

## 06 · Jobs, launch, commands

**Target:** Every loop start admits through one seam (`admission.py::request_jobs`); a full box queues; a
launch moves only by a `LAUNCH_MOVES` row through `JobRegistry.move`; an entry point hands data, never a
callable; every command is a `CommandRecord` filed by the sole `CommandDispatcher`; a job file is a survivor,
written under the gate.

**Unexamined:** `initialization/mint.py`, `commands/launching.py`, `commands/dispatcher.py`,
`jobs/reaper.py`, `store/command_log.py`, `domain/command_kinds.py`,
`jobs/launcher/admission.py`

- **A fork cannot narrow a dead param axis**: `ForkProposal.unlock_schema_field_rename` is the sole config
  a rebase applies. **Decided 2026-11-27:** a narrowed `param_allowed_values` is fork-only: one
  `ForkProposal` member mapped to one `ConfigOverrides` edit. **Rides with:** tune 1. **Re-test:**
  `git grep -n "class ForkProposal" -A20 -- promptpotter`.
- **A fork's ask and its start are two kinds** (wr2-twins, 11-29): `domain/command_payloads.py::ForkStart` is the
  operator's ask: null clears, untyped wire strings and drawn `ParamIntent` rows.
  `commands/launching.py::parse_cycle_start` freezes it against the served pipeline into
  `domain/records/lineage.py::CycleStart`. One kind needs a pure "as asked" layer that `CycleConfig.laid`
  resolves without I/O, which means the served row menu is frozen on the mint. Data: a wipe of `cycle_minted`.
  **Re-test:** `git grep -n "def parse_cycle_start" -- promptpotter` is 0.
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
- **A promoted launch's stderr is discarded until its cycle exists** (w10-jobs): `JobRegistry.promote`
  spawns its child with `log=None`, so a child dying before `held.py::spawn_job` opens the cycle's job log
  says nothing. Root: the child's output has a home from its spawn, named by its job. **Rides with:**
  area 06's chain. **Re-test:** `git grep -n "log=None" -- promptpotter/application/jobs` is empty.
- **A queued launch's ending files where an unasked one does** (w10-jobs): a released queued launch
  files at `jobs/refused/` though its ask carries its command id, and `commands/opening.py` stamps a fork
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
- **The run dock names no act a refusal bars** (w11-walk2, 11-28): on the walk world, open
  `justlogic.d234`, a finished run where nothing was pressed. Every view's run dock pins the cycle's
  served `admission.refusal` for its next act (more rounds), worded by
  `promptpotter/shared/errors.py::NoApiKeyError`, the error a send raises. At 390×844 the pinned line
  takes about a sixth of the screen under a 4-row masthead. Expected: the refusal names the act it
  bars ("More rounds need an openrouter key"), in the dock's collapsed line. Root: a preflight refusal
  carries its act's own sentence. **Rides with:** `area 06's chain`. **Re-test:** the walk world's
  finished campaign's dock names the act its refusal bars.
- **A check-in offers Propose on a draft it would refuse, and a failed propose speaks the parser**
  (w11-walk2, 11-28): on the cold world, upload a 10-row CSV, then press "Propose it from the rows".
  - With a key held, the offline world answers 503 `resolver_failed`: "origin resolver turn failed:
    Optimizer prompt response failed Pydantic validation after 2 attempt(s): 1 errors".
    `application/commands/origin_resolving.py` wraps the exception's text
    (`infrastructure/llm/json_parse.py`).
  - With no key, the button is still offered, and pressing it answers 422 `no_api_key`. Start on the
    same draft is disabled with that refusal.

  Expected: Propose is disabled with the refusal the draft serves, and a failed turn says one operator
  sentence. Root: a paid act on a draft reads its refusal off the draft read, as Start does, and
  `resolver_failed` carries a typed cause, never the exception's text. **Rides with:** `area 06's
  chain`. **Re-test:** a keyless upload's Propose is disabled, and no served message holds "Pydantic".
- **A withdrawn launch drops its stub delete's refusal** (wr4-hub, 11-29): `jobs/launcher/opening.py::withdraw`
  ignores the `(False, reason)` a refused or OSError stub delete returns, so a kept stub carries no note.
  Only a raise beyond OSError notes it. Root: the delete's answer is a value the withdrawal reports.
  **Re-test:** a refused stub delete under a withdrawal leaves a note naming the kept stub.
- **A failed claim stamp is swallowed into a note** (b5-refusal2, 11-29): `jobs/launcher/opening.py::Opening._stamp`
  catches a failed stamp and writes it to a note, so the claim's file says nothing about it. This is the
  pattern `refusal-design.md` already names. Root: the stamp's failure is the opening's outcome. **Rides with:** E1.
  **Re-test:** a stamp that fails leaves the claim reading its failure.
- **A kept refusal is served again without its acts** (v2-K1a, 11-30): `domain/command_events.py::KeptRefusal.raised`
  rebuilds a bare `PotterError` from code, message and details, so a retry or a later door drops the
  `Refusal`'s `next_acts` and `notes`. Root: the kept `Refusal` is what a door serves, never re-raised through
  a lossy error. **Rides with:** K1. **Re-test:** a rejected act read twice serves its `next_acts` both times.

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

- **An upload's connector is a name a draft patch validates and its basis looks up again** (w11-config):
  `UploadBasis.connector` is a `str` that `datasets/draft_patch.py::plan_draft_patch` checks against the
  registry and `pipeline_resolve.py::basis_source` looks up again; a `domain/` model persisted in `draft.json`
  cannot hold the `Connector` (the ladder ranks `connectors/` above it). Root: the draft holds a validated
  connector through one door. **Re-test:** `git grep -n "connector: str" -- promptpotter/domain/checkin_draft.py`
  is empty (1 now).
- **An origin finding with an unknown row is dropped unserved** (w11-config2, 11-28):
  `datasets/origin_resolve.py::raised_commands` drops through `_coerce` a finding whose row is unknown,
  whose evidence is empty or that names an absent header, and serves none of them, while a finding
  `EditDraftPatch` refuses is now served in `degraded_cause`. Root: a dropped finding is served with its
  reason, as a refused one is. **Rides with:** area 07's chain. **Re-test:** a finding naming an absent
  header reads in `degraded_cause`.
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
- **Settings is a process global, re-read by hand** (recon 8, 11-30): `llm/registry.py::send_pacing` is an
  `lru_cache` whose limiter is built from `settings.RATE_LIMITS`, so `offline_run.py:3169` and `world.py:446,451`
  clear it by hand. `offline_run.py:3168` re-reads `BOX_KEY_FILE` from a leg's env. Root: settings is a value its
  door builds and hands down, as N6's `Root` is. **Re-test:** `git grep -n "send_pacing.cache_clear" -- scripts
  tests` reads 0.
- **A relocated dataset tier still reads the wheel's `defaults.yaml`** (recon 8, 11-30): `Stores.install_datasets_root`
  is relocatable (`world.py:176` asserts it differs), but `datasets/authored.py:97,300` and
  `store/dataset_access.py:190` read `defaults.yaml` at `paths.install_datasets_root()`. Root: the defaults are
  read off the tier the `Stores` names. **Re-test:** `git grep -n "install_datasets_root()" --
  promptpotter/application/datasets/authored.py promptpotter/infrastructure/store/dataset_access.py` reads 0.
- **The install's per-home files are read off the environment, under the send path** (b9-selection, 11-30): nine
  readers call `home_from_env()`: `identity/grants.py:70`, `llm/capabilities.py:81`, `llm/model_catalogue.py:64`,
  `llm/pricing.py:134,375,398`, `outbound.py:82,87` and `store/visit_records.py:71`. None of their callers holds a
  `Root`: the LLM send path (`llm/base.py::hold_ceiling` → `rate_ceiling`, `llm/telemetry.py::rate_priced_usd`,
  `llm/registry.py::default_routes` → `catalogue()`, `connectors/protocol.py`'s `priced_as`, `harbor.py`'s
  `context_window`), and the account and notice reads (`account.py`, `health.py::probes`, `app_visits.py`,
  `notices.py`, `browser_sign_in.py`, `admin_bot`, `operator_acts`). After b9-placer they are 565 of the 576
  `home_from_env` calls left in `test_archive.py::line`'s build (4,067 before), and a process that writes
  `rates.json` before it opens its home raises (`io.py::_durable`). `visit_records.py:71`'s store is placed only
  because another door opened the same home. Their cost is now small (about 0.6 s of the desk's build at the
  profile's 1.1 ms a call). Root: no new carrier (critique 7). `RunScope.account` is the `Stores` at its binding
  sites, read under a send by `run_scope.py::bound_account` (as `wallet.py:128` does), and `Stores.root` exists.
  **Waits on a fork** (recon at `9609a2577`): the callers split three ways. Under a send are pricing,
  capabilities and the catalogue. Holding a `Stores` or a `Resolution` are `resolve_menu`,
  `remembered_priced(res)`, `tenant_trail(stores)` and `open_cycle.py:101`. Holding neither are the reaper's
  `refresh_rates` and `refresh_route_answers`, `main.py:72` (which holds the landed `Root`), the six `account.py`
  operator verbs, `health.probes`, nine `notify_operator` callers, the visit middleware and digest, and
  `account.py:406,435`. Pricing is reached both under a send and off it (`pricing.py::route_priced` from
  `preflight.py:344`, the reaper),
  so "the bound account, else a parameter" would be a fallback chain, and a `root` parameter on about ten pricing
  defs repeats b9-selection's growth. Open: whether the API process's and the admin bot's box-level entries can
  reach the landed `Root`, and whether `default_routes`' and `refuse_below_reasoning_floor`'s callers hold a
  `Resolution`. **Re-test:** `git grep -n "home_from_env(" -- promptpotter ':!promptpotter/infrastructure/store'`
  reads 2, `home_from_env`'s docstring names them, and cProfile of `line` reads `home_from_env` calls ≤ the
  `Root`s opened.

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
- **A response schema without a response model is never validated** (x13-doors, 12-02):
  `openai_compat.py::_one_attempt` validates a reply, and so refuses a cut one, only under a `response_model`, so a
  reply cut at its ceiling under a bare `response_schema` still passes. Root: the schema guard lives on the
  schema, not the model. **Re-test:** a cut reply under a bare schema climbs to the re-ask.

- **A remote backend's cells ask the bound account** (recovered): `infrastructure/backend.py::BackendClient.cells_paid_by`
  reads `bound_account` for a backend that sends on its own keys, harmless while every sending entry
  binds one. Root: the payer is asked only of a connector that `holds_own_sends` or is host-paid
  (`wallet.py::cells_paid_by`). **Rides with:** area 05's chain. **Re-test:** a remote cell scored under
  no bound account is admitted. w11-connectors3 cut it there: `cells_paid_by` takes `stores` eagerly,
  where it should read `bound_account` itself, only for a `holds_own_sends` connector, as `sending_key` does.
- **`Endpoint.setting` restates its env block's key** (w11-connectors3, 11-28): `connectors/protocol.py::Endpoint`
  names `"TERMNORM_ENDPOINTS"` beside `TermNormEnv.ENDPOINTS`. Root: the refusal derives the name from the
  block's prefix and field. **Rides with:** area 08's chain. **Re-test:** `git grep -c 'Endpoint("' --
  promptpotter/connectors` is 0.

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

## 09 · Optimizers (potter, capo, gepa, levi)

**Target:** Every optimizer is a manifest whose knobs are its nodes' `config`, registered in the one
entry-point registry, so a third party ships one with no edit here; its working state rides the round as
`optimizer_state`; potter's bad prompt is fixed in the dispatch hub; no fourth layer. The plugin contract
(`application/optimizer_contract.py`) sits below the bench; outside `optimizers/` only the landing's loader
imports an optimizer package.

- **An L2 steer the selection refuses crashes the run** (x13-author, 12-02):
  `application/optimizer_manifest.py::steered_selection` raises `ValueError` for a steer it refuses (its docstring
  calls it the optimizer's fault), so the run ends `crashed`. Root: the refusal is an `OptimizerOutputError` there.
  **Re-test:** a refused steer stops `optimizer_output_refused`.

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
- **GEPA's sampler writes its Pareto set** (wr2-origin, 11-29): `gepa/members.py::Minibatch.draw` writes
  `ParetoSet` on its first draw (`:181`), so the set is fixed by whichever round draws first rather than by INIT.
  A draw that writes optimizer state cannot be asked twice, and a round-0 draw would fix round 1's set. Root: the
  Pareto set is seeded in `run_init`, and `draw` only reads it. **Re-test:** `Minibatch.draw` writes no
  `optimizer_state` key.
- **A catalogue lists a lever the wire withholds** (wv-judge, 11-29):
  `dispatch/injections/catalogues.py::_r_pipeline_param_catalogue` lists `output_schema_field_names` on any node
  once it is unlocked. `l1_wire_schema.py::_nested_param_property` grafts the lever only on a `NODE_LAYOUTS` node,
  so on a non-potter target an unlocked fork's L1 is told about a lever it cannot emit. Root:
  `bundle.py::offers_param` decides the rename without the node, so the catalogue and the wire disagree.
  **Re-test:** in the rebased leg, the fork's L1 request lists the lever in its catalogue only where its wire
  schema carries it.

- **potter's L1 reads its parent's params twice** (wr-delta, 11-29): `optimizers/potter/l1.py::propose_l1_population`
  hands `parse_population` `parent_point.pipeline_params` beside `lineage.parent`. Root: `Parent.point` (a job
  point) stands in for the parent individual. **Re-test:** `parse_population` takes the parent once.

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
- **A layout edit lays back to itself only on a one-region node** (read 12-02, fuzz of 9000 edits): for
  `l1_critique`, `l2_context` and `l3_plan`, `resolve_layout_override(node, spec.edit(L))` differs from an `L` laid on
  a base that is not the floor (order within a region, no breach), because
  `optimizers/potter/dispatch/layout.py::_laid` keeps a base's unmentioned panels in their region. Only `l1_generate`
  is steered today, so no run reaches it; a layer steering another node would render a layout it did not accept.
  Three sites also re-derive `resolve_node_layout(node, Calls.levers(node))` (`dispatch/facade.py`,
  `injections/layer_state.py`, `l1.py`). **Re-test:** the round trip is the identity on every node's spec.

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
- **The outer's edit menu offers fields of inner nodes that never fire**: inner `l3_plan` made 0
  calls and `l2_context` 1 across six inner runs (L4 audit C, 2026-11-15), yet both stay editable.
  Action: a field is offered only where its node ran on the measured samples, for every campaign.
  A node ran where it holds a `step_timings` key
  (`scoring/evaluators.py`), which core stamps with the terminal alone for an in-process run
  (`infrastructure/backend.py`); an inner node's calls sit on its run's ledger only
  (`inner/transcript.py`). **Decided 2026-11-27:** a node ran where its run's ledger holds a call
  of it: the ledger is the trace. **Re-test:** a C0 on `promptpotter-self/run` offers no
  `l3_plan` field until one inner run calls it.
- **No L4 fixture buys an outer cell ahead, so an L4 outer ending is unread** (tw-j link 1):
  `turns.py::run_walks`'s endings skip `land()` when `phase.cancels`, the connector's `cancel_stops_billing`,
  which only the inner connector sets (`inner/spawn.py::CONNECTOR`). So an inner cell that
  arrived, was filed under its claim and was cut may stay the outer campaign's own memory, with no
  `UntakenBoughtRecord`. tw-j's e2e L4 fixture discarded 0 outer cells at press depth 4 and at 6
  seats: the path is unreached, not refuted. **Rides with:** wave 6 (L4). **Re-test:** an L4 leg
  pressed past one outer cell discards one, and its ledger names it untaken.
- **The estimator has no golden corpus**: its key (`optimizer_contract.py::BehaviourKeys.cell_estimator`) reads the
  L4 leg's trace on the offline world, not its outputs on fixed inputs. A corpus would read each inner cell's `CycleResult` (~255 KB each) and the
  tenant ruler's response rows: over 1 MB, and its only source is account data on the box, which the
  operator may wipe. **Decided 2026-11-27:** the corpus is the offline world's L4 leg outputs, committed under 1 MB. **Re-test:** the
  estimator's entry in the behaviour-key file names its key's inputs.

## 11 · Served reads, views, evidence

**Target:** A served GET mutates nothing and resolves in `application/`; a read is a `ReadKind` row plus its
params model; run state is derived, never a freshness guess; every score is served, never recomputed in the
consumer; the lineage tree is a read model that decides nothing; a value is its aggregate plus the live round,
never a copy of history.

**Unexamined:** `views/render/phase.py`, `render/export.py`,
`render/primitives.py`, `domain/narration.py`, `served_dashboard.py`, `hierarchy_listing.py`, `hierarchy_subtree.py`

- **A population column reads the overlay as the arm** (wr-delta, 11-29): `views/render/ansi.py::render_population`
  builds an arm's column as its parent's flat map plus `arm.overlay` plus the child's prompts, so a field the
  child emptied shows the parent's text and a laid config change shows only the asked keys. Root: the column
  is `candidate_diff.py::loci_text` of the arm's individual. **Re-test:** `git grep -c "arm.overlay" --
  promptpotter/application/views/render/ansi.py` is 0.
- **Head-to-head re-reads every pair's bench per GET** (w10-survey): `evidence/head_to_head.py::_read_apart`
  reads each pair of graded rows once per request (every guard looks its pairs up), still a full
  `bench/line.py::pair_on_bench` per pair per GET, and `_read` re-folds `standing_rounds` and the spend
  scan per campaign. Root: "the same bench set read alike" is a banked fact of two passes, served from the
  line's ledger: a record kind. **Rides with:** a lineage-fold chain after w11-records2.
  **Re-test:** `git grep -c "pair_on_bench" -- promptpotter/application/evidence/head_to_head.py` is 0 (1 now).
- **The live reads re-serve history per poll** (a hot-path pass, ✓ unless reported): `snapshot_frame`
  re-folds per connect, a ray page re-folds per "older", and the server folds and hashes every closed
  round per poll to decide `served_dashboard.py::ServedDashboard.series_held` (the wire half is closed:
  a held series re-sends no closed round). `_cycle_cells` and `_campaign_edits` read each walk once
  (`scoring/closed_rounds.py::LineCells`). Root: a value is its aggregate plus the live round, never a
  copy of its history. **Re-test:** a poll naming the series it holds reads no closed round.
- **The lineage subtree sorts every candidate per candidate**: `application/hierarchy_subtree.py::earlier_measured`,
  O(n² log n) per read; reported beside it, the subtree read builds the whole top family per request,
  and `_descent` compares O(n²) pairs with `SequenceMatcher` behind an lru of 4096 that thrashes from
  ~90 candidates (`hierarchy_subtree.py:242-318`). Action: "closer to" and descent are folded once per
  candidate on the ledger: a record kind. **Rides with:** a lineage-fold chain of its own. **Re-test:** `git grep -n "def earlier_measured" -- promptpotter/application/hierarchy_subtree.py` is empty.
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
  and 02).
- **A wiped campaign answers two failure kinds**: after the landing, a still-open tab asked
  `/campaigns/<wiped>/pipeline` (400) beside its `/hierarchy` and `/dashboard` (404). I7's GONE
  stops on a 404 alone, so that read keeps asking. Door: an absent campaign is a 404 at every read.
  **Held:** unreproduced at `2c7dff34e` (w7-small: `/campaigns/gone/pipeline` answers 404 with and
  without `at=`, over every hop shape); if the 400 recurs, capture the exact `at` the stale tab sent.
  **Re-test:** each campaign read of a deleted campaign answers 404.
- **Readout words every look-ahead press as expiring** (readings-4/flight-ux, 11-18): `promptpotter/application/views/readout.py::_handle_sample_started`
  — an every-round depth is narrated "(armed — expires when this round finishes scoring)" because
  `SampleStartedRecord` carries `sample_lookahead`/`sample_abreast` but no `auto` — the record
  should carry whether the press expires, so the narration reads a fact — **Rides with:** `area 11's
  chain` — **Re-test:** `git grep -n "expires when this round" -- promptpotter`; still one hit means
  it stands. EP 08 (12-02): the look-ahead flipped between "back to sequential" and "armed" 5 times at one
  instant, and the operator asked on air that a speed set not reset after the round.
- **The node surface re-words what `domain/` serves** (w11-web3 census, 11-28): `MeasurementRun.tsx`
  hand-writes "rejected" and its teaching sentences for an `invalid` arm, beside the served
  `domain/arms.py::ARM_END_INFO`; `SchemaTreeEditor.tsx::objectOf` forces `required` on every field and
  `additionalProperties: false` over a local closed `TYPES`, beside `domain/optimizer_template.py::wire_closed`, which
  closes every schema at send. Root: the browser renders `ARM_END_INFO.invalid`, the served param says
  the editable types, and the server closes the schema. **Rides with:** area 11's chain. **Re-test:**
  `git grep -ciE "rejected|additionalProperties: false" -- webapp/components/node-surface` is 0.
- **A cycle's retirement is decided by two rules** (critique 5, 11-30):
  - `hierarchy_listing.py::cycle_entry` tags a cycle `superseded` off `CycleIndex.superseded_by`, which names only
    the latest successor and clears when the parent resumes.
  - `hierarchy_subtree.py::_place_lines` decides it from supersede-direction forks plus the rewound check, and it
    serves both the tree and `line_retired`.
  - So a resumed parent can read live in the listing and retired in the tree. Root: one verdict, the line's, read by
    both. **Rides with:** E4 (`hierarchy_listing.py`, `cycle_reads.py`).
  - **Re-test:** `git grep -n "superseded_by" -- promptpotter/application/hierarchy_listing.py` reads 0.
  - x13-doors (12-02) found that deleting `superseded_by` as a rule turns a resumed parent's line into its fork for
    good. **Decided:** the line's latest launch wins, so a resumed parent is the live leaf again and the fork reads
    retired. Both readers derive that from the line's launches; `superseded_by` stops being a second rule.
- **A wait is filed as one line per tick** (EP 08, 12-02): on a slow model, 844 of a readout's 1,760 lines were
  10-second "still waiting" heartbeats (`domain/narration.py`, which def is [U]). A reader who opens the file sees
  the heartbeats, not the round. Root: a wait is a state with a start, said once and aged by its reader, never said
  again per tick. **Re-test:** a 10-minute wait on one cell leaves at most 2 lines in `readout.log`.

## 12 · Surfaces: CLI, REST API, MCP, webapp

**Target:** Five entry points share one orchestration layer; no business logic in an adapter; a CLI verb is
one `Verb` row; every write goes through `CommandDispatcher.dispatch`; everything on stdout is also on disk;
the served contract is generated and the browser derives nothing; mobile first.

- **No door can list the refusals it serves** (v2-K1a census, 11-30): codes come from literal `code=` (160
  sites), a class default (`NotFoundError` → `not_found`), a default argument (`jobs/quota.py` `rate_limited`),
  constants and f-strings (`origin_resolving.py`, `host_surface.py`), two enums above `shared/`
  (`domain/bench.py::PassRefusal`, `config/prompt_blocks.py::PackRefusalKind`), `main.py`'s routing codes and
  `worded_refusal`. `read_only` has two holders (`domain/hierarchy.py`, `PassRefusal.READ_ONLY`). Acts are
  computed per instance at eight codes (`not_found`, `bad_request`, `diagnostic_refused`, `version_conflict`, …),
  so a row holds code, status and words, never acts. Open: where the rows are declared. **Rides with:** K1
  (backbone v2, wave 2). **Re-test:** one table lists every served code, and a test fails on a code outside it.
- **The TS row union borrows the Python deep-read union's name** (wr3-subtree, 11-29): `webapp/lib/api/types.ts`'s
  `HierarchyEntry` is the listing's row union, while `domain/hierarchy.py::HierarchyEntry` is the deep-read union
  (TS `SubtreeEntry`). Separately, `CampaignMenu.tsx` guards a null `delete` that the listing never serves,
  because `ListedCampaign` reuses the deep-read row type. Root: the TS names follow the generated Python names,
  and a listed row is typed by what the listing serves. **Re-test:** each union keeps one name in Python and TS,
  and no listing reader guards a null the listing never serves.
- **The host door's import closure loads the LLM client** (w11-web3 census, 11-28; w11-cli, 11-28):
  `host_surface.py` imports `commands/dispatcher.py`, whose `initialization/open_cycle.py` →
  `initialization/mint.py` imports `bench/task_context.py` (`campaign_framing`, `commit_task_framing`,
  `committed_task_context`), which imports `bench/llm_call.py`; so the stdio host fact in
  `tests/test_security.py` runs 2.2 s against the 2 s budget (2.4 s before `checkin_template` moved into
  `optimizer_manifest.py`). Root: the framing `initialization/mint.py` reads lives below `bench/`, beside the
  manifest it reads. **Rides with:** area 05's chain. **Re-test:**
  `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` is 0.
- **A locked act's reason is written in the browser** (w11-web3 census, 11-28):
  `RunLimitsControl.tsx:190` and `AccountPreferencesTab.tsx:34` both spell "not yours to set", because
  `lib/hooks/useFiles.ts::useFiles` answers only a boolean from `filable`. Root: the served filable answer
  carries its refusal as a `Said` row, and `useFiles` returns it. **Rides with:** area 12's chain.
  **Re-test:** `git grep -c "not yours to set" -- webapp/components` is 0.
- **A check-in says nothing on the terminal until the readout opens** (x14-term, 12-02):
  `presentation/cli/commands/launch.py::_hold_checkin` lost its progress lines with the stderr summary, so the
  resolver's turn is silent. Root: a check-in has no readout of its own, though its turn bills the draft's cycle
  ledger. **Re-test:** a launch's resolver turn leaves lines in the draft's readout.
- **A head-to-head with a crashed arm prints nothing and exits 0** (EP 08, 12-02):
  `cli/commands/launch.py::_head_to_head` drops an arm whose `launch.hop is None` and returns each arm's phase as
  text; no exit code reads it. Root: the verb's result is its arms' typed ends. **Re-test:** a head-to-head whose
  arm crashes exits non-zero, naming the arm.
- **`.tone-live` and `.tone-success` are one green** (EP 08, 12-02): a live run and a finished one read alike.
  Root: design (`/design`). **Re-test:** the two tones differ.
- **EP 08 wording** (12-02), each [U]: a JSON `--set` refusal's wording; the stop box prints the `repr` of
  `pipeline_overlay`; a `\\?\` path prefix in a printed path; "identical origin already run" on head-to-head arms;
  "0 candidates on 40 cells". Root: each is a served row worded once. **Re-test:** none of the five strings prints.
- **Adapters over a flat served shape** (webb-5's): `useCandidatesModel.ts` joins about twelve sources;
  `.facts.` is opened at many sites; liveness is re-derived at each `phaseWalks(` site. Action: the
  served rows carry what the adapters join. **Rides with:** webd. **Re-test:**
  `git grep -c "\.facts\." -- webapp/components webapp/lib`. w11-web3: `HardSamplesPreview.tsx:27`
  re-checks `walk.ids.length > 0`, though `served_dashboard.py::_walk` serves `None` when no arm walks.
- **Served fields the browser never reads**: 157 of the 926 field names in
  `webapp/lib/api/types.generated.ts` (17%) appear in no webapp source outside the generated types,
  fixtures and tests: the whole `campaign_config` (`halt_at_fitness`, `origin_gate`, `panel_gate`,
  `run_seed`, `task_framing`, `bench_trigger`, …), statistics (`se_clustered`, `kendall_w`,
  `rank_agreement`, `snr`, `theta_se`, `delta_se`, `edit_effect_sd`, …), spend detail (`cache_read`,
  `reserve_usd`, `incurred_usd_ratio`, `search_usd`, …) and refusals (`refused_efforts`,
  `indistinct_efforts`); `ReadKind.HEAD_TO_HEAD_PRICE` is the one read no webapp
  source calls, so a head-to-head launch never shows its price. Accumulated data reaches the dashboard
  (operator), so each field is shown or deleted server-side; request fields of kinds the browser does
  not press (`from_round`, …) come out of the count first. A stream frame's
  `ProjectionEnvelope.payload` is `dict[str, Any]`, outside the contract's shape, and
  `useCycleEvents.ts` reads only its `cycle_id` and `activity` (webd-3's report). Action: a gate check holds
  every served response field to a webapp reader, or to its model naming why not (as `Verb.unspelled` /
  `terminal_only` do for the CLI), on a baseline that only falls. **Rides with:** webd. **Re-test:**
  the check's baseline is 0.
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
- **The dendrogram words every unselected arm "eliminated"** (EP 08, 12-02): `DendrogramStrip.tsx` titles measured
  and refused arms alike "eliminated", a closed set worded by the client, while
  `hierarchy_listing.py::candidate_lines` serves "proposed and measured" for a refused arm. Root: each arm's end is
  served as a `Worded` row (eliminated, measured, refused), and the strip prints it. **Rides with:** root E.
  **Re-test:** `git grep -c '"eliminated"' -- webapp/components` is 0.
- **The running indicator hides behind another element** (EP 08, operator on air, 12-02). Which element is [U]: the
  recon saw only the masthead's "N running elsewhere" dot. Recon first, at 390 px. **Re-test:** a running cycle's
  dot is visible on its own page at 390 px.
- **A campaign's page does not lead with its dataset and model** (EP 08, 12-02): on air the operator reasoned about
  one benchmark while viewing another campaign's page, and dug for the run's model id. Both are served on the
  campaign. Root: the masthead names the dataset and the resolved model id, served, never composed. **Rides
  with:** root E. **Re-test:** the campaign page's first line at 390 px holds the dataset name and the model id.
- **"Rounds budget reached" beside "2 of 8"** (EP 08): the stop's words and the served round count disagree on one
  card. **Rides with:** K1, the fork's round cap. **Re-test:** the card's count and its stop reason read one cap.
- **An L4 inner campaign's line has no hash address** (x13-doors, 12-02): `address.ts::lineSubject` opens an inner
  campaign's leaf as a pin, so a rebase of an inner run strands its page. Root: a hash grammar for a nested
  campaign. **Re-test:** an inner campaign row's hash names no cycle.
- **`WorkspaceState.pinned` spans two concepts** (x13-doors, 12-02): `webapp/lib/state/workspace.tsx` now means
  "a chosen subject", a line or a cycle. Root: a rename beside `RunMasthead` and `CriticalAlertBanner`.
  **Re-test:** no flag named `pinned` holds a line subject.
- **The Candidates card derives what its reads should serve** (w11-web census, 11-27; the fork round,
  replay count and standing are served since b7-candidates): `useCandidatesModel.ts` sets the in-flight
  arms from `openCells`, and `SampleSetControl.tsx` derives the measuring rounds and `everywhere`.
  Action: the dashboard read serves the in-flight arms and per-sample coverage; the browser copies go.
  **Rides with:** root E (webd). **Re-test:** `git grep -cE "openCells\.length|everywhere" --
  webapp/components/candidates` is 0.
- **The Candidates charts re-decide what their reads serve** (w11-web3 census, 11-28):
  `Forest.tsx` counts a lane's rounds beside the served
  `rounds` figure, hand-words the `trigger` and `direction` sets and prints "undefined" on a missing
  `state` figure; `useCandidateBars.ts` finds `dash.overlap_line_round` in `rounds[]`, and its `?? null`
  reads a missing round as no overlap. Root: each reads its served field (the figures and
  `Worded` spawn rows, an overlap `panel_reading` on `dashboard.json`). **Rides with:** root E (webd).
  **Re-test:** `git grep -cE "roundCount|r\.round === lineRoundNum" --
  webapp/components` is 0.
- **The node surface decides a run's chips and a snippet's version itself** (w11-web3 census, 11-28):
  `NodeDetail.tsx` picks the model chip from the untyped `block.config["model"]` over `block.model`, adds
  `usage.input + usage.output` and hand-words "not reported"; `PromptFieldsEditor.tsx::bankEdits` matches
  typed text to library snippets (`segmentPrompt`, `snippetSupersedes`) and files one `bank-snippet` per
  edit in a loop. Root: the audit read serves the asked model, the total and the word, and the
  prompt-edit command banks its superseding versions on the server. **Rides with:** root E (webd).
  **Re-test:** `git grep -cE 'config\["model"\]|usage\.input \+ usage\.output|segmentPrompt\(' --
  webapp/components` is 0.
- **Candidates and node-surface keep words and fallbacks for served sets** (w11-web census, 11-27):
  `SnippetLibrary.tsx:40`'s `FACET_LABEL` Record, `lineage-tree.ts`'s hand-written link-note words,
  and `FitnessRankSummary.tsx:37`'s `?? PLACEHOLDER` on an index miss, because the served `lens_shift`
  holds addresses, not labels. Action: the words are `Worded` rows; a lens shift serves its labels.
  **Rides with:** area 11's chain. **Re-test:** `git grep -cE "FACET_LABEL|\?\? PLACEHOLDER" -- webapp/components` is 0.
- **The node surface diffs config in the browser** (I9; w11-web census, 11-27):
  `NodeConfigEditor.tsx:256` (`axisMenu`) marks values inert or user-added by a client diff and :110
  derives `nodeLocked`; `NodeSurface.tsx:245` counts tunables; `L1Variants.tsx:62` casts an untyped
  value to a hand-declared `Variant[]`. Action: `/pipeline?at=` serves each flag and count, and the
  variant shape is generated. **Rides with:** area 11's chain. **Re-test:** `git grep -cE "axisMenu|as Variant" -- webapp/components` is 0.
- **A read's terminal help repeats its wire fields' descriptions** (x14-term, 12-02):
  `domain/terminal_grammar.py::READ_VERBS` holds flag help for `evidence` and `cycles`, and
  `read_params.py::EvidenceParams` and `HierarchyParams` describe the same fields again; `terminal_grammar.py::Arg`
  holds argparse specs in `domain/`. Root: each read's wire fields become a `domain/` input model that `ReadParams`
  extends and the verb derives from, and `Arg` returns to `cli/`. **Re-test:** `READ_VERBS` holds no `help=` for a
  field its `ReadParams` model declares.

## 13 · Identity, accounts, access

**Target:** OIDC verified at the API trust boundary, tokens never past it; privileged identity changes ride
the operator-admin channel; a cross-user campaign is a 404; who an account is (user, API keys, tokens) is a
survivor.

**Unexamined:** none (w10-identity read `application/account.py`, `app_visits.py` and
`infrastructure/identity/` against the Target).



## 14 · Gate, offline world, tests

**Target:** A fact is proven through a door of the offline world, never a hand-seated record; a guard at one
choke point is tested once; the behaviour keys name decisions; the gate answers from what changed and fits its
budgets.

- **Two `HoverCard` placement facts fail under the gate's load and pass alone** (x12-world's chain and the desk,
  12-02): `webapp/components/ui/__tests__/HoverCard.test.tsx` "grows away from the nearer viewport edge" and
  "follows its trigger when the page moves it", on fake timers and a `getBoundingClientRect` spy on
  `Element.prototype` that the first never restores. Unread: whether the spy leaks across facts in one worker or
  the placement reads a frame the fake clock does not drive. **Re-test:** `gate.py --web` green three runs running.
- **The offline world's label hits all came through the fallback** (x13-form, 12-02): at its base, all 9,756
  `label_match` hits on the offline legs came from `extract_last_bold`'s last-line fallback, because the world
  answered bare labels (it now answers the form, `WORLD` 3). That is evidence about the world, not models: it
  decides nothing about keeping the fallback. **Next:** count `answer_form=fell_back` on a paid run's hits before
  deciding. **Re-test:** a run's readout counts its hits by `answer_form`.
- **A security fact reads another worker's draft under parallel load** (x13-form, 12-02):
  `tests/test_security.py::test_a_host_over_stdio_acts_in_the_terminals_account_as_the_in_process_door_does`
  saw a draft whose `pipeline` differs, in a parallel run only; alone and on rerun it passes. Suspected root:
  draft state shared between workers. **Re-test:** the file green under `-n 16` five runs running.
- **The e2e fake issuer's failure leaves no cause on record** (x13-health, 12-02): playwright's
  `e2e/cold/onboarding-signed-in.spec.ts` failed once with "serve.mjs exited 2" (`webapp/e2e/fake_issuer.ts`),
  none of the child's output in the gate log, and passed on rerun. Root: the issuer's child output is relayed
  nowhere, so a flake there is unexplained. **Re-test:** a forced exit of the child prints its stderr in the
  gate log.
- **A world run costs a production run's price, and the suite pays it per fact** (a12e02762's CI, tw-v, b7-io;
  merged by critique 6, 11-30). `test_archive.py`'s world facts took 16.4–19.4 s against 3.4–3.5 s hand-seated
  (`line`, `displaced`, `family_tree`, `origin_forks` and `gated` fork apart, so no shape merges). b7-tests-2 cut
  every slow phase to what its fact needs, and `line`'s setup still read 2.12 s on CI's Linux `check` job. There
  b8-home-3's held reads and the spend book's `money_on` total about 0.2 s, so neither is its cost. The ceiling
  (`6089e67`'s hunks in `scripts/gate.py` and `tests/CLAUDE.md` § Budget) was taken back out.
  - On the desk (cProfile, 40 s profiled at `f7b60b8a7`): appends 10.4 s, `_open_read` 6.3 s, and `read_tail`
    5.6 s.
  - Stats per write: `_stamped` fstats the handle and `_names_its_file` stats the path (11.4k of the budget-cut
    test's 32.3k stats); an append fstats its file in `write_lock`, `_append_held` and `_landed` (about 9.3k).
    b8-home-3 refuted both one-stat roots: the path stat catches another process's move, and the pre-write fstat
    decides `_cut_unterminated`.

  Operator, 2026-11-26: close it once the indirections are removed, never by adding complexity for seconds. Door:
  a cheaper run, not fewer runs. Root: unmeasured on Linux. **Next:** a Linux cProfile of `line`'s build names
  its top cumulative entries. **Re-test:**
  `test_archive.py`'s file wall is under 8 s, and with `6089e67`'s hunks re-applied
  `CI=1 python scripts/gate.py --only pytest` on CI reads no phase over 2.0 s.
- **A round recounts the spend book per send** (b7-tests-2, 11-30; restated by b8-holds): one send passes
  about six book doors that `scoring/turns.py` calls at different moments, with bills landing between them
  (`fits` from `turns.py::affordable`, `exhausted` from `run_stop.py::budget_stop`, `hold` from `Admission`). Each
  door reads the charge book and `read_model.py::cycle_money`: 1,855 `money_on` calls over 110 sends in `line`'s
  build. One read shared across doors would be a second fold beside `LedgerIndex`, and it would miss another
  process restating the reserve (set-limits). Its cost is small: 0.18 s on Linux with or without b8-home-3's held
  reads, and outside the desk profile's top 40. What stands is the shape: within a door, `spend_book.py::_spent`
  reads `cycle_money` on each `_count`, twice in one `_room`. Root: a door reads the money once. **Measured by
  b10-book** (stopped, `wip/b10-book` at `f3a3278e6`, unlanded): folding each door to one charge-book read and one
  `cycle_money` read takes `money_on` from 17.7 to 12.5 a send, at +62 lines. The doors per send are 6.2:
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
  through real run init, and the pytest wall went from 77.8 s to 87 s; w7-tests2 shares the bench
  line (`tests/test_scoring.py::banked_line`) and binds each fact's account in
  `tests/conftest.py::own_home`, buying back about half (65.8 s on 4-core Linux at w10-tests). Left: a
  CAPO round on 16 rows walks in ~0.7 s, a tenth of it one `fsync` of `charges.jsonl` per send (the
  budget-cut table's walk is in **A rule the suite reaches only through a round…**). Action: a round costs what its cells cost, found in the
  run's write path, never by the test. **Rides with:** the chain owning `application/runner/`.
  **Re-test:** `pytest --durations=10` lists no peer fact over 2 s.
- **`held_cycle.delete_refused` asserts inside itself** (s2-guards' landing, which tabled each guard
  whose tests repeat one setup): `tests/test_security.py::held_cycle` hands its callers a check that
  raises its own `pytest.fail`, so the taken-cycle table cannot take the delete as one more door row.
  Root: the fixture owns an assertion instead of a door. Action: it hands the door, and the table
  asserts. **Rides with:** the next chain touching `tests/test_security.py`.
- **The capo offline bench turns on one seed**: lift +0.700 or none after a draw-order change. Action: it
  reads two seeds. **Rides with:** ts-score 3.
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
- **A playwright spec went red once in a cloud gate and green on rerun** (bb-commands, 11-28, Linux):
  the chain's first full gate had one red check, `playwright`, and the rerun passed with the other 30
  cached. Which spec failed was not kept. A green rerun is a gate defect, never a pass. Root unknown:
  the gate keeps no failing spec's name across a rerun. **Re-test:** the gate's summary names the red
  spec, and a rerun of it alone reproduces or clears it.
  A second sighting has a name. Main's push CI 46139335701 at 89e4cd808 went red on
  `[touch] walk/account.spec.ts:49` on its retry too, while the PR run of the same tree was green: a
  `HoverCard` covered the ⋯ "Account tabs" fold for 60 s. Its root is fixed: content that moves under
  a resting mouse fires `pointerenter` and no `pointermove` (probed in Chromium), so a card now opens
  on a mouse that moved. Whether bb-commands' red was this spec is not known.
  A third has a name too: b5-dataset's and b5-round0's cloud gates (11-29) each timed out
  `cold/launch.spec.ts` "the resumed run is never live" under the full gate's load, on two disjoint
  diffs, so the spec, not either chain.
- **The touch walk drives a phone with a mouse** (found at main's red, 11-28): Playwright's `click()`
  sends `pointerType: "mouse"` under `hasTouch` + `isMobile`. So the `touch` project runs the mouse
  paths, never a tap's: `HoverCard`'s tap-to-open and `press.ts::ownPress` go unwalked on the
  operator's phone surface. **Re-test:** a touch walk spec opens a `Term` by `tap()` and reads its
  card.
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
- **A rule the suite reaches only through a round is decided where no table can reach it** (w10-tests
  link 1): the slowest `offline` facts walk a campaign to reach one decision, e.g.
  `tests/test_scoring.py::test_a_round_file_the_disk_refuses_is_one_warning_and_the_next_round_files_its_own`
  (1.55 s); the cut's election is `runner/round.py::panel_gate_on`, with its table; the round file's refusal (`scoring/closed_rounds.py`) and
  the formula re-read expose no pure function, and test_scoring's
  hand-driven rounds (8 lines, 4681–5421 at `42bd9ca42`) are the same root. Root: each rule becomes a
  pure function in the module that decides it (`optimizers/row_policy.py::send_rows` is the model), its
  facts a table, the walk left to a leg. **Rides with:** the chain owning `application/runner/` beside
  area 14's chain. **Re-test:** `pytest --durations=10` lists no `offline` fact over 1 s on Linux, and
  `git grep -c "execute_round(" -- tests/test_scoring.py` is 0.
- **The judge's canon passes an unknown id raw** (wr4-judge, 11-29): `scripts/offline_run.py::Canon.s` returns
  an unknown short hex unchanged (`self.short.get(m, m)`), so scorer ids such as `auto_cfba5044` reach every
  potter key raw. No key reads them today. Root: the canon places an id by what the run minted, never by its
  shape. **Re-test:** an id the run did not mint fails the canon.
- **A fact the world has no door for is hand-seated** (tw-x, tw-j2, w11-tests2, b8-doors-2; merged by critique 6,
  11-30). Root: the world holds a cycle mid-walk, cuts a budget at a cell, banks on `campaign`, and walks an L4
  outer. The doors still missing, each with what it waits on:
  - **A cell's budget:** `World.campaign(cell_usd=, budget=)` cuts a round (the cut lands somewhere in it, never at
    its nth cell), so the stop and the rounds that stood are world facts; the election is `panel_gate_on`'s table.
    Still hand-seated: the parked S3, S6, S13, which need the cut at one named cell. The door does not serve them.
  - **A bank on `campaign`:** `banked_line` (`world.campaign` declares no bench answers or bank); a dataset whose
    panel moves without its rows (`test_identity.py`'s moved-panel fact sets the workload, since no world connector
    owns an unpinned panel: the door is a `connector=` on `World.campaign`); a `campaign(knobs=)` layer per tier, so
    a knob fact names dataset and free_tier layers.
  - **A cycle mid-walk:** the authored-arms hold (it reads the live `Cycle`'s `PotterView`, `replay_priors` and
    `L3Memory`); test_spend's mid-run ceiling through `StandingBudgetRecord` and `hold_on` (set-limits clamps to the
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
  **Rides with:** b9-doors-3 (the first four doors). **Re-test:**
  `git grep -cE "state=Running\(\)|execute_round\(" -- tests` is empty.

