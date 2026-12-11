# r25-served-value-is-its-aggregate: a served value is its aggregate plus the live round; a checkpoint is written by a writer (R25, whole)

**BASE:** `d1526bc71` (= `origin/release/next`; if `git merge-base --is-ancestor d1526bc71 origin/release/next`
fails, stop). Every file:line and count below was read there with `git grep` / `git show`; nothing was run on the
planner's tree. Recount in your census. `common.md` binds you; where it differs, this brief wins. **It differs
three ways:** (1) data: NO wipe; a reshape ships ONE step in `application/maintenance/steps.py::STEPS` (none is
expected here, see Keys); (2) "rows to file" and "three cuts stop the chain" do not apply inside this root: a
holder of the root outside Owns is added to Owns and named; (3) no "Next pass": a link too big is split into
more links here. `gate.py --against` takes a revision, no `/tmp/hb` home.
**Keys at BASE:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing
`9ab505120376e654`.
**Keys that move:** NONE expected, and none may.
- The landing key hashes every `KINDS` row, CACHE rows included (`scripts/build_specs.py::derived_landing_key`
  :100–105). The fold checkpoint is the row `infrastructure/data_root.py:186`
  (`f"{FOLD_CHECKPOINTS_DIR}/**/*.pickle"`, `_CACHE`, `_PICKLED`, an `Opaque` shape): keep its pattern, fate and
  shape and the key stands. A checkpoint filed elsewhere, or a second cache row, moves it: then it is ONE empty
  step and you say so in the report's first line.
- A fold that gains a field changes what a checkpoint pickles: `read_model.py::_code_key` (:1220) already
  refolds a checkpoint other code wrote. That is the cache's own rule, no step.
- No behaviour key: no optimizer package is opened and no record is filed or reshaped. `--against d1526bc71`
  must read every leg's decisions and requests UNMOVED. Served shapes: `ServedDashboard.series_version` keeps
  its type and changes its VALUE (a stamp, no longer a hash of the dump): named in the served-values diff.
  That diff is a FILE (critique, 12-11): `webapp/lib/served-values.generated.ts:4940` holds a `series_version`,
  so its generator is rerun in link 2 and that one generated file is yours, `webapp/**` otherwise read-only.
**ROOT (the invariant):** a served value is an aggregate a fold already holds, plus the live round. No read
re-derives history: none dumps closed rounds to version them, re-places every cycle's line to know what is
retired, re-folds a prefix to connect, re-reads a ledger to page, or walks a family to stamp one address. And a
read writes nothing: a fold's checkpoint is filed by the process that appends, at the append.
**PROBE (none existed; this is it):**
`git grep -cE "self\._file\(\)|version = stable_hash\(|line_retired\(|iter_family_cycles\(|rmtree_robust\(kept\)" -- promptpotter/infrastructure/store/read_model.py promptpotter/application/served_dashboard.py promptpotter/application/read_params.py promptpotter/infrastructure/store/io.py`
**8 lines / 4 files at BASE** (run as written) (`read_model.py` 3: :702, :1171, :1195 · `served_dashboard.py` 3: :570, :698, :730
· `read_params.py` 1: :539 · `io.py` 1: :286) **→ the writer's `_file()` calls alone, each named in the report
(expected 1 or 2, all in `read_model.py`).** Put it in R25's heading in link 1; delete the heading with the last
row. The probe counts five spellings and a rename zeroes any of them: `_file`, `line_retired` and
`iter_family_cycles` keep their names (a rename is reported as a probe change), and the invariant is held by
the FACTS each link names (a reading process leaves the file list unchanged; a poll that holds the series
builds no closed round; a nested stamp opens no sibling store), which no rename games.
**ROWS IT CLOSES (5 of 5, and 1 nit; ledger titles):** **The live reads re-serve history per poll** · **A read
through the shared index writes a snapshot** · **An install or research definition edit ticks no feed** · **A
run's last round close may never be filed as a cut** · **A nested address's input stamp walks the whole
family** · § Nits `infrastructure/store/io.py` `move_tree`'s `rmtree_robust(kept)` → `drop_checkpoints(src)`.
**R14's row that rides (its code is the checkpoint writer you rewrite; r13's brief routes it here):** **A
checkpoint that never lands is reported nowhere**.
**WHAT STAYS OPEN OF THIS ROOT:** nothing. R25's three READINGS in `docs/operations/gate-readings.md` (a
re-score that disagrees, a cold dashboard read's race, a cold read's unpickling) are measurements, not rows:
re-take the two that link 1 changes (the race and the unpickling) and edit their numbers there.
**RUNS NOW**, beside r04, r13, r23, r29, r30 (critique, 12-11: it holds, with SIX shared files, not three, each
BY NAMED DEF below): `dashboard_fold.py` (r13 rewrites its bench bracket, r23 holds two lines), `read_model.py`
(r13 holds one reader, r29 one def), `read_params.py` (r23 holds one class), and three the first draft called
free: `hierarchy_subtree.py` and `hierarchy_listing.py` (r13's amended link 5 works in `_descent` :228–300 and
the listings' unreadable rows :561, :563; yours are `line_retired` :759–765, `store_version` :491–512 and
`entries_version`), and `tests/edges/test_read_model.py` (r29 rewrites every fact's fixtures there, :27 on:
so your facts go in a NEW file and you delete from that file only the assertions that a READ filed, each
named for the lander). You add a clause and a field in the first, rewrite the checkpoint's filing in the
second, one method in the third: none of their hunks. A desk-local branch `arc/v2-own-address` still rewrites
`hierarchy_subtree.py`: one more reason your edit there is `line_retired` and what it calls, nothing else.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH**
`HEAD:refs/heads/wip/r25-served-value-is-its-aggregate` after EVERY link and every ~30 minutes inside one (a
model limit killed four chains on 12-11 with nothing pushed). **THE BAR:** readability first. **Model:** Fable
(who writes a checkpoint across processes, and proving a stamp equal to the hash it replaces, are design).

## Why
- `backbone-v2.md` § The spine: "State is a pure fold of its log" and "Views are projections. A surface puts
  them into words and decides nothing." A read that re-derives its history is a second fold; a read that writes
  is a writer nobody declared.
- `eb40b1b33` made the checkpoint hold what its head names and survive a copied home; it left the filing on the
  read path (`_refresh` → `_file`) and off the append path (`_take` never files). Two rows are that one
  mechanism: a dry-run that reads through the index writes under the home, and a run's last close waits in
  `_pending` for a read that may never come.
- The live dashboard is polled: each poll at BASE dumps every closed round and arm to JSON to hash one string,
  and re-places every cycle's line to learn which arms a supersede retired.

## Census first (no commit)
- Each row's Re-test at BASE, as a fact that is red (or, if green, the row is closed at BASE: name it, delete
  it in link 1, build nothing for it). The feed row is the likeliest half-closed: `hierarchy_listing.py::store_version`
  (:491–512) already folds `definition_version` for every dataset a store's campaigns name (:500).
- Costs to beat, measured on the offline L4 walk home (`python scripts/offline_run.py`, the leg `eb40b1b33`
  measured): one dashboard poll holding the series (lines folded, closed rounds dumped, wall); one "older" ray
  page; one reconnect; one nested subtree read and the share its stamp takes (the row says 53% of 0.5 s).
- **Settled by the critique of 12-11 from `d1526bc71` (read, not run: confirm each in one line of the census):**
  - **Every input of the string `_serve` hashes at :570–575.** `rounds` (:529) reads the dashboard fold's
    closed rounds, `graded` (the verify line `VERIFY_LEDGER`, :719, and `{}` on a replay, where `standing` is
    `None`) and `spend.by_round` (:686: `campaigns.spend(hop, LEDGER_SPEND)`, which prices the cycle ledger's
    usage lines by the ACCOUNT's charge book, another file, and holds the L4 inner runs' ledgers' spend,
    other files again: `campaign_store.py:286–295`). `closed_line` (:559–569) adds, per closed arm: `marks`,
    which are `state.verification` or `state.orphaned()` (:521–523: it turns on `campaigns.holder(hop)`, the
    producer's liveness, no ledger line), `retired` (other cycles' mints and supersedes), `owners(...)`
    (`_addresser`, :536) and the pinned `samples`. So the hash moves on SEVEN inputs, four of them outside
    this cycle's ledger. The stamp link 2 builds names every one, or the series goes stale on it.
  - **`LedgerIndex.bank` is reached from a READ:** `served_dashboard.py:686` →
    `campaign_store.py::spend` :295 → `bank`, which files (:1171). So `bank` files nothing; the banked prices
    ride the next write of that checkpoint (below).
  - **An appending RUN holds every kept fold:** its process asks `live(CycleState)` on its ledger
    (`scoring/walk.py:583`, `views/readout.py:170`), `CycleState` is screened (`domain/cycle_state.py:1251–1261`)
    and `_open` (:1185) joins every screened fold once one is asked. So the run's appends can file. An append
    to any OTHER `Log` (the charge book, the command log, the box log) feeds only the tails this process
    holds (`_FED`, :275–281): a process that appends and holds no tail files nothing, by design.
  - **Who files a checkpoint for a ledger with no appender: the sweep, never the landing and never a read.**
    `_code_key` (:1220–1228) hashes every `.py` of the package, so EVERY checkpoint is another code's after
    any code change: a finished run's ledger with no appender is the common case after each deploy, not a
    corner. The landing cannot be its writer (it runs when the landing KEY moves, `landing.py::_landed`, not
    when code does). The tree already has the writer for "what no read may write":
    `jobs/reaper.py::sweep` ("no read stamps or deletes any of it"), run by the API's tick (`main.py:98`),
    the embedded door (`embedded_run.py::enter`) and a launch (`stages.py:377, :395`). Link 1 gives it one
    more step (below). A one-shot read verb and `land-data --dry-run` never sweep, so they fold whole and
    write nothing: measure that cold read and report it; it is the price of the invariant, not a defect.
    r04, abreast, changes what the sweep ENDS (`registry.py::reap_orphans`); if it opened `reaper.py::sweep`
    too, yours is one added step line there: name it for the lander.
- **Read first, still unverified by the planner or the critique:**
  - how a dry-run is kept from writing today (`tests/edges/test_landing.py::test_a_landings_plan_refunding_a_long_charge_book_writes_nothing`
    :314): link 1 must make that fact hold with no special case;
  - what `hierarchy_subtree(stores, address, …)` reads ABOVE a nested address (link 5 stamps exactly that);
  - `family_ray_queries.py::_read_curated` and what it re-reads per page.

## Links (one commit each, in this order)
**Doors:** every read is one `ReadParams` class (`application/read_params.py`), served alike by REST, the
webapp, the host tools (MCP) and the terminal's read verbs; `embedded_run.py` and `/potter-run` read the same
defs. Every link lands in or below `application/`; no router and no component gains a rule. The webapp's
`lib/api/reads.ts:402–420` compares `series_version` for equality only: it does not change.

### 1. A checkpoint is filed by the append, never by a read [no key: the cache row stands]
- **Wrong:** `read_model.py::_CheckpointedTail._refresh` (:700–702) calls `_file` (:715–735), so any reader of a
  file grown past `CHECKPOINT_EVERY_LINES` (:220) pickles under an opened home; `LedgerIndex._open` (:1180–1195)
  files again when a fold joins. `_LineTail._take` (:311–328), the path `Log.append` (:795–811) feeds each held
  tail by, never files: a round close it folds calls `_closed` (:710–713), which queues the cut in `_pending`
  (:698) until a later `_refresh`. `_cut` (:737–755) reads a pending cut from memory, so the process that
  appended sees it and no other process ever does.
- **The decision:** `_file` runs where a line is appended: after `_take` fed the tail under its lock in
  `Log.append` and `LedgerIndex.land` (:1079–1090), the write itself still made once the lock is released
  (`_TailLock.__exit__` :768–772). A close is cut by the append that filed it. `_refresh` and `_open` file
  nothing: a reading process resumes the last checkpoint a writer filed and folds the lines past it in memory.
  A ledger no process appends to (every finished run after any code change, see the census) is folded whole
  once per reading process and kept in its registry (`_registered` :225), and its checkpoint is filed by the
  SWEEP (settled, critique 12-11): one def in `read_model.py` files, for every tail this process holds, what
  `_file` would file now (the head past `CHECKPOINT_EVERY_LINES`, each pending cut, banked prices), and
  `jobs/reaper.py::sweep` (:104) calls it as one more recorded step. A reading process that never sweeps
  writes nothing, ever; a serving process files what it read at its next tick. No landing warms anything.
  `bank` files nothing (a read reaches it): it marks the tail rebanked, and the next append or sweep carries
  the prices. `io.py::move_tree` (:285–286) calls `drop_checkpoints(src)` (:390), one drop site.
- **What link 1 must not become:** a flag on the index ("this caller may write"), a context manager a read
  enters, or a parameter a caller passes to say it is a writer (`<root-fix>`: a flag passed so a caller steers
  what the callee owns). The two writers call a def; no reader knows the question exists.
- **The R14 row, here:** `_Frames.write` (:641–643) turns an `OSError` into a warning. A checkpoint is a cache,
  so its fault must not stop an append; but a home whose cache cannot be written is a box fault some surface
  reports. The decision: it is one more probe of the health roster (`application/health.py::probes`), which
  writes and removes one file under `FOLD_CHECKPOINTS_DIR` and files a `HealthRecord` on a change, as every
  probe does (`_recorded` :327–336): an existing record kind, so no key. `_Frames.write` keeps no warning that
  nothing reads. **Re-test (the row files none):** a home whose checkpoint directory refuses writes reads
  `broken` on that probe in `briefing`, and its appends still land.
- **Holders:** `read_model.py:268–328, :648–755, :758–772, :795–811, :1079–1124, :1165–1195`;
  `io.py:276–286, :390–414`; facts in `tests/edges/test_read_model.py` (:50–264 write
  `CHECKPOINT_EVERY_LINES` lines and read; several assert a READ filed) and `test_store_writes.py:398`.
- **Probe:** `git grep -c "self\._file()" -- promptpotter/infrastructure/store/read_model.py` 3 → the append
  path's, named · `git grep -c "rmtree_robust(kept)" -- promptpotter/infrastructure/store/io.py` 1 → 0 · two
  facts, red first: a process that only READS a ledger past the threshold leaves the data root's file list
  byte-for-byte unchanged (the row's re-test, and the landing fact above with its special case gone); a run
  that ends on a round close holds a cut at that close in its checkpoint file, read by a second process; and
  a third, so the sweep path is not vacuous: a ledger past the threshold whose checkpoint is another code's,
  read by a process that then sweeps, is resumed (not refolded) by the next process. Each fact asserts on the
  FILE (`iter_files`, a second `LedgerIndex` built cold), never on `_filing` or `_pending`.
- **Windows:** the checkpoint's write lock is a file another handle may hold (`drop_checkpoints`' own note);
  no fact renames or deletes under an open handle.

### 2. The closed series' version and the retired set are stamps [no key; `series_version`'s value moves]
- **Wrong:** `served_dashboard.py::_serve` builds `closed_line` for every closed round (:569), dumps every
  round and closed arm to JSON and hashes them (:570–575) on EVERY poll, to learn whether the asker's
  `held_series` still stands (:576); both `served_dashboard` branches call
  `hierarchy_subtree.py::line_retired` (:698, :730), which reads every cycle of the campaign and places every
  line (`campaign_cycle_reads`, `_place_lines`, :759–765) to return a set that only a mint or a supersede
  changes.
- **The decision:** the version is composed of stamps the folds already keep or gain ONE clause for: the
  dashboard fold stamps the offset of its last `RoundClosedRecord` and of the last pass mark on a closed arm
  (`domain/dashboard_fold.py::DashboardFold._take` :325, `_pass_graded` :407, `_mark` :434: one field on
  `LiveDashboard` (:195) or the fold, NEVER on `DashboardFacts` (:157): `ServedDashboard` subclasses that and
  `_serve` spreads its `model_fields` (:513), so a field there is served); the verify line and the money fold each answer the version of
  what they hold for closed rounds; the pinned sample ids stay in it as today. `_serve` compares that tuple to
  `held_series` BEFORE it builds any closed round or arm, and builds them only when it differs. The retired set
  is kept per campaign under `read_model.py::derived` (:1461), keyed by what a mint or a supersede moves (the
  campaign's cycle roster and each cycle's fork cut), never by what a run's append moves; `_serve` takes it as
  it takes `retired` now.
- **The stamp covers all seven inputs the census names (critique, 12-11; the first draft named three).** For
  each, the version already kept: the fold's close and pass-mark offsets; the verify line's version; the
  money a CLOSED round holds, which moves on a late bill in the account's charge book and on an L4 inner
  run's ledger (so the stamp is the money fold's own answer for closed rounds, not this ledger's offset);
  the retired set's key; `orphaned` (the holder's liveness: a bool in the tuple); live or replay (`standing`
  is `None`: `graded` is empty); the pinned sample ids. An input left out is a stale series: numbers on
  screen nobody measured (architecture §0).
- **Soundness, the proof this link stands on (one-sided; the first draft asked for equality over one ledger's
  offsets, which four of the seven inputs never touch):** at every step where BASE's hash changes, the stamp
  changes. Steps, each driven through the door that makes it, not by replaying one file: every line of an
  offline leg's ledger; a verify grade landing after its round closed; a bill landing after its round closed;
  an inner run's usage line on an L4 leg; a supersede; the holder dying under a running pass; the same
  moment asked live and as a replay; another pinned set. The stamp MAY change where the hash did not (a
  re-send, never a wrong number): list each such step and its rate on the leg; a stamp that moves on every
  poll of a live round fails the row's re-test and is redrawn. The harness holds both and compares; it is
  run, its table pasted in the report, and DELETED with the hash in the same commit (the spy fact below is
  what stays in the gate).
- **Holders:** `served_dashboard.py:493–651, :652–734` (`_Present` :302); `domain/dashboard_fold.py:157–195,
  :280–475`; `hierarchy_subtree.py:759–765`; `domain/read_inputs.py:116–117` (the input's words);
  `tests/edges/test_served_reads.py:123–126` (asserts another pinned set moves the version: it must still);
  `webapp/lib/served-values.generated.ts:4940` (regenerated); `webapp/lib/api/reads.ts:402–420` (read,
  unchanged: it compares for equality only).
- **Probe:** `git grep -cE "version = stable_hash\(|line_retired\(" -- promptpotter/application/served_dashboard.py` 3 → 0
  · the row's re-test as a spy fact, red first: a poll naming the series it holds builds no `ServedRound` and no
  `LineArm` of a closed round, and reads no other cycle's ledger.

### 3. A connect and an "older" page read what is folded [no key]
- **Wrong:** `cycle_reads.py::_snapshot` (:190–194) serves the dashboard, then
  `projections/event_stream.py::CycleLedgerTail.snapshot_frame` (:28–38) asks `_chat(offset)` (:25–26): a
  `LedgerIndex.view(CycleState, until, …)` at an offset below the head, which is a prefix fold
  (`read_model.py::_prefix` :1197) per connect. `infrastructure/store/family_ray_queries.py::build_family_ray`
  (:95–110) calls `_read_curated` on every cycle's ledger for every page (`cycle_reads.py::FamilyRay.window`
  :372–373); its validator (`ray_validator_parts` :79–86) already knows when nothing moved.
- **The decision:** the snapshot is ONE moment: the dashboard and the frame's activity are read at the same
  head under one hold of the index, so the frame names that head and no prefix is folded; a record landing
  after it arrives as a record frame, as today. A ledger's curated rows are a line fold the index keeps
  (`read_model.py::LineFold` :161, `line_view` :1418); a page is a slice of it by cursor.
- **Probe:** two spy facts, red first: a reconnect to a cycle whose index is warm feeds no ledger line to any
  fold; a second "older" page of one ray opens no ledger file.

### 4. A definition's edit moves the feed its listing stands on [no key] (verdict first)
- **Wrong (the row):** the install and research tiers are stamped by no writer, so a definition edited on disk
  ticks no feed version (`cycle_reads.py::feed_versions` :314–333; `_Owned.stores_found` :280–296), while the
  cells ETag does move (`dataset_access.py::definition_version` :371–377).
- **Census decides:** run the Re-test for (a) a dataset a campaign of the store names (expected GREEN at BASE:
  `store_version` :500), (b) a dataset no campaign names (the listing a draft's dataset picker reads).
- **The decision for what is red:** the feed's `store:` subject already carries each named definition; the
  listing of definitions a caller is offered is a subject too, at the stats of the definition files it lists
  (`definition_version` per offered name), found once per owner under `_Owned`'s lock as the stores are, so two
  readers share one count. No watcher, no mtime compared as a version by hand: `file_sig` is the existing stat.
- **Probe:** the row's re-test, both cases, as facts in `tests/edges/test_feed_versions.py`.

### 5. A nested address stamps the stores its body reads [no key] (verdict first)
- **Wrong:** `read_params.py::HierarchySubtreeParams.validated` (:534–545) walks the TOP campaign's whole family
  (`iter_family_cycles` :539) to build `entries_version` for any address under it; its own docstring (:519–521)
  says a nested address answers about its own campaign.
- **The decision:** the stamp is taken over exactly the stores `answer` (:547–556) reads for `self.address`:
  its own campaign's and those under it, plus whatever the census found it reads above (each named in the
  code where it is read, so the stamp and the body cannot drift: one def lists them and both call it).
- **The proof the row asks for:** an outer-only write never serves a stale 304. Facts, red first where they can
  be: an inner read's stamp opens no sibling's and no enclosing campaign's store; for EACH thing the body reads
  above its address, a write to it moves the inner stamp; an outer write the body does not read leaves the
  inner stamp standing and still moves the outer's.
- **Probe:** `git grep -c "iter_family_cycles(" -- promptpotter/application/read_params.py` 1 → 0 · the nested
  read's wall before → after on the census leg.

## Owns
`promptpotter/infrastructure/store/read_model.py` (`_LineTail`, `_CheckpointedTail`, `_TailLock`, `Log.append`'s
feed, `LedgerIndex.land`, `_open`, `bank`, `derived`), `infrastructure/store/io.py::move_tree`,
`application/served_dashboard.py`, `application/cycle_reads.py` (`_snapshot`, `FamilyRay`, `_Owned`,
`feed_versions`), `infrastructure/projections/event_stream.py`, `infrastructure/store/family_ray_queries.py`,
`application/hierarchy_subtree.py::line_retired`, `application/hierarchy_listing.py` (`store_version`,
`entries_version`), `application/read_params.py::HierarchySubtreeParams`, `domain/read_inputs.py:116–117`,
`infrastructure/store/campaign_store.py::spend`'s `bank` call (:295) where link 1 changes what it files,
your facts (`tests/edges/test_read_model.py`'s read-files assertions, `test_feed_versions.py`, new files),
`docs/operations/gate-readings.md` (R25's readings), `infrastructure/store/CLAUDE.md` where it says who writes
a checkpoint, `docs/operations/persistence-and-state.md` likewise, § R25's five rows and its nit.
**Shared files (edit only the named def):**
- `domain/dashboard_fold.py`: yours `_take`'s close branch, `_pass_graded`, `_mark` and one field of
  `LiveDashboard` (not `DashboardFacts`). r13 owns the bench bracket (`_launch` :290–296, `_wiring` :365–371, `_phase` :383–405,
  `_around_bench`); r23 holds :181 and :250. Touch none of those lines.
- `infrastructure/store/read_model.py`: `line_walks` (:1362–1374) is r13's reader; `LedgerIndex.shielded`
  (:1055) is r29's. Leave both bodies.
- `application/read_params.py`: `DatasetCellsParams` is r23's.
- `application/hierarchy_subtree.py`: `line_retired` and its callees only (r13's link 5 holds `_descent`,
  `_similarity` and the unreadable rows; the desk-local `arc/v2-own-address` the rest).
- `application/hierarchy_listing.py`: `store_version` and `entries_version` only (r13's link 5 holds :561).
- `application/jobs/reaper.py::sweep`: ONE recorded step (the checkpoint filing). The rest is R03's.
- `webapp/lib/served-values.generated.ts`: its generator's output, nothing by hand.
- `infrastructure/store/dataset_access.py::definition_version`: read, called; R20 edits other defs in the file.
- `application/health.py`: one probe added to the roster `probes` builds. `r20-edge-reads-once` re-threads that
  file's `projects_root` parameters into a `Root` abreast: add the probe as its own def and one roster line.
- `tests/**` (r29 owns fixtures, `tests/world.py`, `conftest.py`): facts in NEW files
  (`tests/edges/test_checkpoint_writer.py` for link 1). In `tests/edges/test_read_model.py` (r29 rewrites its
  fixtures and marks) you delete only the assertions that a READ filed a checkpoint, each named in the report;
  its `usefixtures` nit is r29's.
- `generated`: `python scripts/build_specs.py` and `build_ts_types.py` in link 2 if a served description moves;
  the landing key must be a fixpoint.
- `docs/specs/code-debt-cleanup.md`: § R25 and its nit line.
**Never touch:** `initialization/stages.py`, `open_cycle.py`, `jobs/launcher/**`, `runner/entry.py`, `command_*`,
`application/commands/`, `jobs/registry.py`, `jobs/interlock.py` (r04); `domain/records/**`,
`domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`, `run_stop.py` (r13);
`pipeline_resolve.py`, `preflight.py`, `initialization/wiring.py` (r23); `scripts/offline_world.py`,
`scripts/offline_run.py`, `tests/world.py` (r29); `scripts/gatehouse/**`, `processes.py`,
`complexity_ledger.py` BASELINE (r30); `data_root.py::KINDS`; `steps.py::STEPS`, `landing_key.json`;
`application/optimizers/**`; `io.py::ring` (R03's doorbell row); `webapp/**` (read only, but the one generated
file above).

## Proof
- Per link: its probes, its facts red before and green after, `gate.py --changed`; the surface ledger, no row
  raised (a deleted hash and walk should leave the chain net negative; report +added/−deleted per link).
- **The gate gets no slower.** No new gate leg. The facts this chain adds (three for link 1, two spies for
  link 2, two for link 3, two each for links 4 and 5) build no run of their own: each reads a ledger a
  shared fixture already holds or writes `CHECKPOINT_EVERY_LINES` lines by hand as `test_read_model.py` does,
  and reaches "another process" by dropping the registry, never by spawning one. Together under 4 s on
  `gate.py --py`; the facts you delete from `test_read_model.py` come off that. Paste `pytest --durations=15`
  for your files. Link 2's soundness harness is run once and deleted, so it costs the gate nothing.
- At the tip: the root probe at its target; the full gate; `gate.py --against d1526bc71 --derived`: every
  behaviour key, `WORLD`, the landing key, every leg's decisions, requests and derived files UNMOVED;
  `landing_key.json` byte-equal to BASE.
- The served-values diff: `series_version` and nothing else, per leg; link 2's equivalence fact green.
- The census costs, before → after, one line each (poll, page, reconnect, nested read, cold read with and
  without a checkpoint).
- `land-data --dry-run` on a copy of a BASE offline leg's home (it holds BASE's checkpoints): the home's file
  list is identical before and after, and it names nothing to translate. Then a real read of that copy: it
  resumes BASE's checkpoints or refolds them by `_code_key`, and says which. Paste both. The lander runs the
  dry-run on the desk's real home.
- A fact you add holds on Windows (`common.md`): no symlink, no rename under an open handle, no mtime as version.

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `read_model.py::_resumed` (:676–683), `_file` (:729–730) and `_cut` (:749–751) each swallow a failure into
  `logger.warning` beside `_Frames.write`'s: say for each whether link 1's probe reports it or it is a cache
  miss that needs no report (a checkpoint other code wrote is one).
- `served_dashboard.py::_serve` takes fourteen keyword arguments and `standing: _Present | None` means "a
  replay": two reads in one def, told apart by a `None`.
- `cycle_reads.py::_OWNED` (:310) is a process-global dict keyed by a path string: a keyed subject held in a
  module global (R06's, one line under it if you do not close it).
- `hierarchy_listing.py::store_version` opens `JobRegistry.attach` per call (:496): per feed tick, per store.
- `event_stream.py::CycleLedgerTail` keeps its own byte position beside the index's mark (:23–24): two cursors
  on one file.

## Push / Report
**Push:** `arc/r25-served-value-is-its-aggregate`; `wip/r25-served-value-is-its-aggregate` after every link.
**Report** (`out/r25-served-value-is-its-aggregate-report`, ≤400 words): first line, "R25 closed, nothing open"
or what stands and why, and whether the landing key stood; per link the commit and +added/−deleted; the root
probe per term before → after; which process files a checkpoint, and what a ledger with no writer costs cold;
the equivalence fact's verdict; the census costs before → after; every key UNMOVED; both dry-run outputs; gate
and `--against`. Appendices: Rows closed (bold titles; any closed at BASE named), Symptoms (fixed or rooted),
holders added to Owns, the edited readings.
