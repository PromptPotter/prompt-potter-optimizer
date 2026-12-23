# Gate readings — measurements, flakes and sightings

One line each: the command, the platform, the reading, what is owed. Nothing here is debt: a reading enters
[`code-debt-cleanup.md`](../specs/code-debt-cleanup.md) only when a root is named (its rule 5); a line that names a
root (R<n>) is that root's evidence. The per-test budgets are [`tests/CLAUDE.md`](../../tests/CLAUDE.md) § Budget per
test. A line goes when its owed reading is taken and acted on; a line's "Rides with: area NN's chain" tag names
the old area sections and is superseded by the root it names, or by none.

## The gate and the suite

- **The step-homes walk is its own check** (r30j link 10, 12-17; R30): `gate.py --only step-homes` · 4-core Linux
  (cloud) · 8.6 s cold, 0.2 s kept on a second run; peak 184 MB (`wait4`'s max resident set), so `mb=230`; the fact
  alone 3.5 s at BASE and at the tip. Its reads: the homes and 25 files (`python_tools.py::STEP_HOMES_READS`;
  `--noconftest` fails it on the install's home). `gate.py --changed` after a one-line engine docstring edit: 99 s at
  `e18698ae4`, 70 s at r30j's link 10 (step-homes 10.3 s beside pytest 56.4 s), 76.9 s at r30k's tip (step-homes
  9.8 s beside pytest 57.1 s, the cloud's reading). The walk reruns on an engine edit by design: it proves the walked
  root loads (12-17), off the wall; what keeps its key the engine's is R18's · owed: the desk's reading.

- **Pytest is the changed gate's wall, and doubles beside the stack** (gate-hubs draft, 12-11; R30): `gate.py --only
  pytest` · desk, 16 cores · 361 s alone, 753–1008 s inside a changed gate; each test file's import closure reaches
  88–91% of the package's 439 modules, so no sound narrowing exists on a product edit · owed: what pytest contends
  on beside the other checks (CPU, disk or the memory budget's queue) · 4-core Linux (r30b, 12-11, cloud, medians):
  it does not double there, 169.2 s inside ÷ 173.9 s alone = 0.97 at `8b05fe366`, 173.9 ÷ 175.0 = 0.99 at r30b's
  tip, where the changed gate builds the nested entry's two legs as at `8b05fe366`. **Re-test (the lander's, on the desk):**
  pytest's wall inside a changed gate is within a quarter of its wall alone. Desk, 12-11 (i5-1340P: 4 fast cores
  and 8 slow, 28 W): 401, 419 and 473 s inside changed gates with a 78–99 s leg build beside; 1088 s once, beside a
  whole leg rebuild (539 s there, 281–369 s alone), then journeys and playwright. Six edge files alone, the same
  facts each run: 75 s on the mains at 159 % processor performance, 135 s on the mains at 127 %, 187–390 s on the
  battery at 79–96 % (`Get-Counter '\Processor Information(_Total)\% Processor Performance'`); pinned to the slow
  cores 385 s, to the fast ones 218 s, both on the battery. So the desk's power source and throttle move one
  wall 2.5× and more, and no reading above says which state it was taken in; the gate's last line now says
  `on battery` (`metering.py::on_battery`). The rebuild's company re-read on the mains, the desk in use (a video
  playing): two changed gates of 15 checks, 1601 and 1470 s; offline-run 788 and 614 s at 4.55 and 4.83 cpu/wall,
  pytest 924 and 926 s from the 676th and 544th second, journeys 188 and 224 s, playwright 342 and 368 s. Sampled
  every 10 s across the second: free memory 1.0 GB at its lowest and 2.3 on average, `Pages Input/sec` 136 on
  average, no disk queue, 16–65 % of the 16 threads busy, processor performance 92–136 %. So neither memory nor
  a full box: the clock falls as more cores work, and the same facts cost more CPU-s beside the stack (the
  rebuild 1953 alone → 2965, pytest ~400 → 852). Pytest alone the same hour: 602 s. The desk idle, on the mains
  (12-12, `aec673faf`): the whole gate with the legs rebuilt, as scheduled, 707 s; offline-run 401 s at 6.44
  cpu/wall, pytest 702 s at 0.96, journeys 182 s, playwright 229 s; `pytest tests/edges tests/rules` alone 304 s.
  So the desk's use and its battery made the 1470–1601 s walls, and the schedule did not: the rebuild alone
  (281 s) then pytest alone (361 s) is 642 s before journeys and playwright start, no shorter than the two
  together, so the rebuild admitted alone was not run. Pytest still doubles beside the rebuild on an idle desk
  while holding a whole thread. A leg pool of six, not eight, does not give it back: 692 s, offline-run 422 s at
  5.03, pytest 687 s; so a narrower pool is no fix, nor is re-reserving 0.84 of a slot per process on an engine
  edit, built and cut (r30b, 4 cores: 202.6–203.7 s over 4 runs against 180.3–206.6 s at `8b05fe366`,
  interleaved, inside the box's drift), and which core pytest runs on was not read. The gate's wall
  on this desk is its work: what shortens it is less of pytest, or a desk with more fast cores.
- **A child's cold import is 9 % of the suite's wall** (tests-ask-what-they-read, 12-11; R30): the suite · 4-core
  Linux · six `World.vanished` children, the outage child and `stdio_host` wait 12.9 s of ~142 s on spawn → first
  line, each ~1.2–2.0 s of engine import · owed: the engine's cold import (`promptpotter/`), or the dead-run facts
  (`test_reaper.py:104, :106`, `test_exhibit.py:180`) reading one shared dead run. **Re-test:** the eight children's
  wait, summed, under 5 % of the suite's wall. Measured (r30, 12-11, 4-core Linux): 13.6 s of 206.7 s (6.6 %); a
  child's `import offline_world` is 1.07 s, its third-party share httpx 0.09 s (`offline_world.py`'s own) and numpy
  0.06 s (`shared/statistics.py`, called, and a cut there moves capo's key); the rest is the package's own modules
  (they stay at module scope) under `maintenance/landing.py` 0.89 s, `command_payloads` 0.09 s self (R01) and
  `health.py` 0.19 s (R20). `mcp` (0.45 s) loads only under `promptpotter.main`, whose API serves it. Remaining
  root: the shared dead run (`r29`).
- **The suite is 6% slower on the desk and waits on its children's cold imports** (desk verdict and g4, 12-10; R30):
  `gate.py --only pytest`, cold · desk: 341 s at main, 361 s at release/next (3 runs each), 0.52 cpu/wall · Linux:
  the facts' own time equal (120 vs 119 s), 0.98 cpu/wall, 8 facts idle 14 s, each on a child paying ~1.2 s of
  engine import (`world.py::World.vanished` ×5, a stdio MCP host, `edges/test_send_hold.py`) · half
  the desk's wall is waiting; root unmeasured on Windows · owed, **Re-test:** per-fact wall − cpu on the desk, at
  both trees.
- **Child-process facts idle the parent ~5 s** (tw-v, tw-v2; R30): `-X importtime` · the API-start child (2.7 s) and
  the stdio host (2.4 s) run serially (`tests/conftest.py::dspy_child` now starts at collection's end and runs
  beside the first facts); each peaks at 160–165 MB, so overlapping them breaks pytest's 435 MB cap; no extra is
  loaded by a boot that never calls it: `promptpotter.main` takes 2.6 s (`application/health.py` 0.82 s, `mcp`
  mounted at `/mcp` 0.64 s), and the CLI 0.45–0.68 s (`domain/command_kinds.py` 0.40–0.58 s) · door: fewer models
  built at import. **Rides with:** wave 6. **Re-test:** each child's wall is under 1.5 s.
- **Vitest's start meets load inside the gate** (w7-gate; ed555eb60 dropped its in-gate guard; R30): `npm test` ·
  Windows desk · outside a gate it queues behind the clone's lock (`scripts/queue_then.py`); inside the gate its
  workers meet vitest's hard-coded 90 s start under every other check's load · suspected root: a foreign timeout,
  which the gate lifts where it is set, as g3-schedule took out Playwright's `webServer`; never a hold on cores. Read
  (r30, 12-11): vitest 4.1.12 hard-codes `START_TIMEOUT = 6e4` and `WORKER_START_TIMEOUT = 9e4`
  (`dist/chunks/cli-api.*.js`), and no option lifts either, so the gate has nothing to pass. **Re-test (the lander's,
  on the desk):** five looping builders plus one gate on the Windows desk reap none.
- **The suite's memory peak rose 70 MB with the tier filing** (t1-test-tiers' landing, 12-09): pytest's peak ·
  desk: 488 MB (412–426 MB at the three gates before), so `gatehouse/graph.py`'s pytest cap went 460 → 540 · second
  reading (t1-tiers-2, cloud, 4 cores): 411 MB at base and at tip, so the move of the last area files adds nothing
  · third (g4, cloud): the suspect (session-scoped `edges/conftest.py` fixtures `line`, `displaced`, `origin_forks`)
  is refuted, every session fixture holds 0.3 MB at the suite's end (deep size) · the desk verdict (12-10): 417 →
  440 MB, main against release/next · owed: the peak per fixture scope, by `tracemalloc` over `pytest tests/edges`,
  and the cap re-derived from it. **Re-test:** `tracemalloc` top allocations at the last fact.
- **The desk's pytest peak is unmeasured since the checkpoint's writer was bounded** (launch-lines landing, 12-10):
  the desk's full pytest peak rose 481 → 541 MB across s3c and the cap went 540 → 595 (`scripts/gatehouse/graph.py`);
  the writer now holds only what its head names (`read_model.py::_Frames._keep`), which took a cold read of the
  offline nested home from 68.5 to 43.8 MB · owed, **Re-test:** the desk's pytest peak returns near 481 and the cap
  with it.
- **The nested entry's build peak rose ~60 MB unexplained** (s2a-arm-spend, 12-05): `offline_run.py --optimizer=potter
  --straight --l4` · its cap's comment recorded 237 MB, but its runs at e20868a21 (off 4664e9b0b, before the arm
  fold) peaked at 298 and 299 MB against the 300 MB cap; the arm fold added ~3 MB (301–302), and the cap went to 375
  · root unmeasured: no commit between the 237 measure and 4664e9b0b is named · owed, **Re-test:** bisect the peak
  between the 237 measure's commit and 4664e9b0b; the cap returns to 1.25× the peak once the rise is named.
- **Most caps are Windows commit charge, reserved on Linux as resident set** (g5, 12-10): 17 checks, and
  offline-run's line (`metering.py::_OFFLINE_RUN_CHILD_MB`), were read only on Windows; `journeys` and
  `served-values` only on Linux, so the desk reserves them and names the reading owed
  (`scripts/gatehouse/graph.py::owed_readings`) · root: one measured line per platform where they differ · owed,
  **Re-test:** each check's peak beside its cap on both platforms.
- **An ad-hoc `mypy` run poisoned the gate's `.mypy_cache`** (fx-night-d, 12-10): the gate's next mypy read
  `gatehouse has no attribute doors` until the cache was cleared; the gate's mypy now owns its cache
  (`scripts/gatehouse/python_tools.py::mypy`) · Linux (gate-probes, 12-10): never reproduced (bare `mypy scripts`,
  `mypy scripts/gatehouse/kit.py` and `mypy gate.py` from `scripts/`, then `gate.py --only mypy`, green at the base)
  · owed, **Re-test:** on the desk, a bare `mypy scripts` run, then `gate.py --only mypy`, is green.
- **Three wall-budget tests are a security walk's cost** (x14-gate, 12-02): `pytest --durations=10` · 4-core Linux ·
  four security edge facts (`tests/edges/test_host_surface.py`, `tests/edges/test_reaper.py`, …) take 2.3–3.2 s (the
  capabilities offer, the reap's temporary write, the stdio host, the reaper's once) against the 2 s budget, and
  nine tests exceed 60 lines · root unmeasured: each walks `world.walking()` / `vanished()` in full. **Re-test:**
  `pytest --durations=10` lists none over 2 s.
- **A torn-bill fact takes 3.08 s** (w11-tests2): `test_a_ledger_index_read_in_a_race_with_its_writer_sees_no_torn_bill`
  · desk: 3.08 s, over the 2 s budget · 4-core Linux (w11-tests5): 0.02 s, so the 3.08 s is a desk reading; the
  spinning reader's switch interval is the suspect · owed: re-test on the Windows desk. **Rides with:** area 14's
  chain. **Re-test:** `pytest --durations=10` does not list it.
- **A world run costs a production run's price, and the suite pays it per fact** (a12e02762's CI, tw-v, b7-io; merged
  by critique 6, 11-30): `test_archive.py`'s world facts took 16.4–19.4 s against 3.4–3.5 s hand-seated (`line`,
  `displaced`, `family_tree`, `origin_forks` and `gated` fork apart, so no shape merges); b7-tests-2 cut every slow
  phase to what its fact needs, and `line`'s setup still read 2.12 s on CI's Linux `check` job, where b8-home-3's
  held reads and the spend book's `money_on` total about 0.2 s, so neither is its cost; the ceiling (`6089e67`'s
  hunks in `scripts/gate.py` and `tests/CLAUDE.md` § Budget per test) was taken back out · desk (cProfile, 40 s
  profiled at `f7b60b8a7`): appends 10.4 s, opening a read (now inside `io.py::_retried`) 6.3 s, `read_tail` 5.6 s ·
  stats per write: `_stamped` fstats the handle and `_names_its_file` stats the path (11.4k of the budget-cut test's
  32.3k stats); an append fstats its file in `write_lock`, `_append_held` and `_landed` (about 9.3k); b8-home-3
  refuted both one-stat roots: the path stat catches another process's move, and the pre-write fstat decides
  whether `io.py::_append_held` cuts an unterminated tail · operator, 2026-11-26: close it once the indirections are
  removed, never by adding complexity for seconds; door: a cheaper run, not fewer runs · Linux (r30c, 12-12, cloud,
  4 cores, the whole suite under cProfile at `f57e41520`, 606 s profiled; `line`'s build alone unread): top
  cumulative a run's job 126.8 s, `read_model.py::Log.append` 94.0, `io.py::Listening.until` 87.0, `behaviour_key` 36.5,
  `io.py::_placed` 27.8 · r30c read each module's code once per text and placed a path by its own parents:
  `gate.py --only pytest` cold 216.8–218.6 s (median 218.0) → 210.5–213.1 s (212.1), three runs each;
  `import_walk.py::import_closure` 9 calls, 36.3 → 10.4 s cumulative (1,749 → 181 `normalized_tree`s); `_placed`
  235.8k calls, 27.8 → 1.4 s cumulative, its 95.3 million `str.startswith`s gone. **Re-test:** the archive's edge files'
  wall (`tests/edges/test_measurement_archive.py` and its five siblings off `test_archive.py`: store_writes, rewind,
  fork, supersede, family_tree) is under 8 s, and with `6089e67`'s hunks re-applied `CI=1 python scripts/gate.py
  --only pytest` on CI reads no phase over 2.0 s.
- **Smells the test-shape split left** (reported by its builders): w7-tests opened the peer facts through real run
  init, and the pytest wall went from 77.8 s to 87 s; w7-tests2 shared the bench line and binds each fact's account
  in `tests/conftest.py::own_home`, buying back about half (65.8 s on 4-core Linux at w10-tests); left: a CAPO round
  on 16 rows walks in ~0.7 s, a tenth of it one `fsync` of `charges.jsonl` per send · action: a round costs what its
  cells cost, found in the run's write path, never by the test. **Rides with:** the chain owning
  `application/runner/`. **Re-test:** `pytest --durations=10` lists no peer fact over 2 s.
- **The offline world's label hits all came through the fallback** (x13-form, 12-02): at its base, all 9,756
  `label_match` hits on the offline legs came from `extract_last_bold`'s last-line fallback, because the world
  answered bare labels (it now answers the form, `WORLD` 3); evidence about the world, not models: it decides
  nothing about keeping the fallback; a slot-asked reply reads its form off `PipelineData.reply_slot`, never the
  fallback, and the L4 pilot's 60/60 justlogic `fell_back` (12-05) was that defect, not evidence · owed: count
  `answer_form=fell_back` on a paid TEXT-asked run's hits before deciding. **Re-test:** a run's readout counts its
  hits by `answer_form`.

## Flakes and unreproduced sightings

- **Both SIGINT legs' `resume` once exited 1 with no output** (s0b-wake, 12-09, symptom): one `gate.py --changed`
  after a clean finish; three reruns did not reproduce it. **Re-test:** the legs' exits are logged with their
  stderr.
- **A cold dashboard read races its facts' first write** (wr-scorer, 11-29; R25): `served_dashboard.py`'s
  `ServedDashboard(**banked | …)` raised 34 `extra_forbidden` errors for `DashboardFacts` on a launch's dashboard
  read while starting up, and the browser walk (since deleted) saw a 500 on `/dashboard` once; both green on rerun.
  Suspected root: a read of a half-written banked file, or a model built before its class completes; wr2-fold: not
  reproduced offline, and the fold does not touch it; the half-written-file suspect is `served_dashboard.py`'s.
  r25 (12-11): not reproduced, a replay of every line of the offline straight and nested homes' 24 ledgers (7 651
  dashboard reads) raised none, and a read files nothing now, so the half-written-file suspect is no read's.
  **Rides with:** area 11's chain. **Re-test:** a dashboard read during a launch's first write answers the starting
  state, never a 500.
- **A re-score under the served formula disagrees with the served tree** (S1, 12-04, PLAUSIBLE, root unmeasured;
  R25): `lens=score:fitness`, the served formula, flipped one candidate's divergent mark in the same measurement.
  Owner: `mask/tree_lens.py::lensed`. **Re-test:** under `lens=score:<served formula>`, every candidate's value and
  divergent mark equal the unlensed read's.
- **A wiped campaign answers two failure kinds**: after the landing, a still-open tab asked
  `/campaigns/<wiped>/pipeline` (400) beside its `/hierarchy` and `/dashboard` (404). I7's GONE stops on a 404
  alone, so that read keeps asking. Door: an absent campaign is a 404 at every read. **Held:** unreproduced at
  `2c7dff34e` (w7-small: `/campaigns/gone/pipeline` answers 404 with and without `at=`, over every hop shape); if
  the 400 recurs, capture the exact `at` the stale tab sent. **Re-test:** each campaign read of a deleted campaign
  answers 404.
- **The running indicator hides behind another element** (EP 08, operator on air, 12-02). Which element is [U]:
  x15-pageui's recon at 390 px (built page, served fixtures, a running cycle) found both the dock dot and the
  state figure's dot on top at their own centre, so it did not reproduce. Next: the operator's own screen, the page
  and width he saw it on. **Re-test:** a running cycle's dot is visible on its own page at 390 px.
- **An uploaded draft's roots are not priced until its dataset lands** (x18-unread, 12-03, a symptom): the draft's slug
  names no dataset directory yet. Suspected root: the price reads the archive by dataset name, not by the draft's
  hash. **Re-test:** an uploaded draft's roots are priced before it is committed.
- **Unverified, for the next change to each file**: `shell/CriticalAlertBanner` builds `Said` rows in the browser
  from `BACKEND_REACHABILITY_INFO` and orders them by `TONES`; `cycle_files.list_cycle_files` walks all of
  `.runtime/` and filters after; a `/hierarchy` 200 replaces every entry object
  `lib/hooks/useRegistry.ts::useRegistry` indexes. The anti-rot pass re-finds them. **Rides with:** rel 3.
- **An `l1_critique` spent its whole output budget before any content** (r27, 12-11, a reading, no root named): one
  inner call on `minimax/minimax-m3.1-flash` ended `finish=length` with 16,000 output tokens, 0 visible chars and
  `reasoning_chars` 63,020, then a full `clean_reask`; 1 of 466 critique calls on the desk home
  (`.promptpotter/.inner/…trec…`, the `llm_call` record's `schema_repair_errors`). No list ran, so no wire bound
  ends it. **Re-test:** none; a second sighting names its node, model and `reasoning_chars` here.
- **The L4 legs' `derived MOVED readout.log` is the landing's own move, never a flake** (r30g, 12-16; R30): cloud
  Linux, 4 cores · `rm -rf .gate_cache/legs; python scripts/offline_run.py` six times at `838b8db73` plus link 1
  (builds 4-6 beside one busy loop a core), each store paired with build 1's by `derived.json` path: 0 of 90 legs
  moved in 5 of 5 pairs; `waiting —` 0 and `calls outside every phase` 1 (`potter/capped`) in every build. The
  sightings, `--straight --l4` and `--l4=pin` built cold at r15b's landing `a9203c8a1` twice and its parent
  `8baa95678`, at r30f's `20b1bdf9a` twice and `ffcb2e14a`: a landing against itself unmoved; against its parent
  `nested/potter/l4` `readout.log` moved, both landings, both flags, one entry a side, first moved entry
  `Initialized bench=1 cycle=cycle_4a171b fitness=— held origin out samples=4 ✓` → `… cycle=cycle_b5e28f …`
  (read by each tree's own `derived` with `stable_hash` as the identity, its digests re-derived; this tree's reader
  refuses those homes' inner ledgers, `basis.chain.declared`). The id is content-addressed
  (`promptpotter/application/initialization/mint.py::root_cycle_id_of`), which
  `promptpotter/application/views/render/ansi.py::_render_init_exit` now prints whole (r30i); `Canon` labels the
  whole id as its cycle and refuses any cut (`scripts/offline_run.py::Canon.cycle`), so a landing that moves the
  L4 outer's origin or measured knobs moves no derived file by the id.

## Run and store timings

- **On Windows a replace is refused while a reader holds the file**: the hammer (one thread looping `write_bytes`
  and four looping `read_bytes_optional` on one file for 20 s) · Windows · 86 of ~210 writes raise
  `PermissionError` past `store/io.py::_atomic_replace`'s three tries, at 6fa93bab0 (whose reads retry, 0 refused,
  where fdad7947d's refused 49); 94 of 182 writes refused at `61fff035c`. Live 2026-11-19: it cut an L4 outer cell
  on the desk (`multistep-wide__773fe8` round 1, C1.3 #000: `PermissionError: [WinError 32]` replacing an inner job
  file under `.promptpotter/jobs/`). Two fixes measured and reverted: reads sharing delete (a `CreateFileW` opener)
  alone refuse more (95 of 99), as `os.replace` (MoveFileEx) refuses any destination still open; adding a POSIX
  rename (`FileRenameInfoEx`, replace | posix) lands every write, but reads then see the file absent in bursts (0,
  163, 167, 382 of ~10k a 25-s run), an immediate re-open included, which is a silent wrong read. **Decided
  2026-11-27:** hold it and keep the retrying reads: both measured fixes were worse, and the box (Linux) is
  untouched. **Rides with:** rel 2. **Re-test:** the hammer, 0 refused writes and 0 absent reads.
- **`write_json` writes with `indent=2`** (tw-q): `infrastructure/store/io.py::write_json` indents every file it
  writes, the dashboard's on every write included, and an indent forces json's pure-Python encoder. A run folder is
  a headless UI that people read (compact JSON is machine-only), against the encoder's cost on every write.
  **Decided 2026-11-27:** price both first; the run folder stays indented; only `dashboard.json`, which nothing
  reads back, is a candidate for compact. **Rides with:** wave 6. **Re-test:** a cProfile of one world run ranks
  `json.encoder` below tw-q's frame list, or the format is a decision with its reason.
- **A resume's wait is unattributed**: `start-run` → its `applied` ack · the box · a resume takes up to 72 s to be
  applied, while offline its `open_launch`, `open_cycle` and `close_init` total about 0.3 s and the landing stamps
  once per schema, so the wait sits on the backend's network edges (every symbol is present, but the box half is
  unchecked; bac873699, landing 41, changed the TermNorm term push, so that candidate's cost may have moved). Every
  resume opens its session once, in the process that runs its job (`commands/launching.py::job_act`); a fork opens its child
  once more, before its take · owed: time `probe_backend`, `served_pipeline`, `ensure_model_capabilities` and the
  term push on the box for one paused cycle, then drop whichever one a resume re-does. **Rides with:** box (it needs
  the box measured), whose Owns gain `initialization/open_cycle.py` and `initialization/wiring.py`. **Re-test:**
  time `start-run` → its `applied` ack on a paused cycle.
- **The first verify after a pause started 38 s late (2026-11-06, live)**: the click shows from admission now (the
  pass's slot serves `starting` then `running`, and an unended command reads `working`), so no `accepted` ack is
  owed: that status is a loop's standing command. Between the slot's START and the phase's `enter`,
  `bench/held_out.py::verify_candidate` opens the session (`open_diagnostic`), scans the archive
  (`measurements_for_config`) and fits the ruler (`judging_ruler`); a warm verify entered in 1 s · owed: time those
  three on a cold verify, then cut the one that holds it. **Held:** a live verify on a paused cycle. **Re-test:**
  time `command` → the `verify` phase's `enter` in the ledger.
- **A cold read's wall is the folds it resumes, each from its own file** (s3c-store-rowsb, 12-10; R25; r31 link 1a,
  12-12): a fold's checkpoint is `<ledger>.<fold>.pickle` (`read_model.py::_CheckpointedTail`), unpickled only when
  that fold joins · the offline nested entry's L4 home (23 ledgers and the account book), on checkpoints the sweep filed: the
  book's `money_on` resumed its whole roster file in 0.118 s at `ddc587ae1`; per fold, `MoneyFold` is 0.097 s and
  the other 20 folds 0.035 s together; the home's files are 504 against 24, 2.63 MB against 2.05 MB (+28%, the
  interned values no longer shared across folds); a run's filing per round close is 4.7 → 12.4 ms (max 31.5 ms,
  flat along the ledger: 11.2 ms in a ledger's first half, 11.5 in its second), a replay of the home's 5,726 lines
  through `Log.append` · owed, **Re-test:** a profile of the first read on the desk-sized home, by fold.
- **R30's readings on the cloud's 4-core Linux** (r30f, 2026-12-13, tip `4573b82c6`, one after another, nothing else
  running): `python -X utf8 -m pytest tests/rules tests/edges --durations=0 --durations-min=0 -p no:cacheprovider`
  191 passed in 39.45 s, 573 phases summing 38.71 s (1.88 % apart); the phases at 2 s or more are
  `test_landing_steps.py`'s `~3.6 s` fact at 3.68 s (1.02×) and `test_fork.py`'s first fact's setup, `line` ~1.7 s +
  `origin_forks` ~1.0 s, at 2.95 s (1.09×). `gate.py --only offline-run` then `python -X utf8 -m pytest tests/journeys
  …` 27 passed in 56.89 s, 81 phases summing 56.85 s (0.07 %); `otherwise_than_filed`'s setup 44.80 s against its stated
  ~53 s, `test_landing.py`'s fact 9.89 s against ~12 s. `rm -rf .gate_cache/legs` then `CI=1 python scripts/gate.py
  --only offline-run` three times: 139.8, 135.8, 137.9 s (median 137.9, spread 4.0). `CI=1 python scripts/gate.py
  --only pytest` 48.4 s at 1.03 cpu/wall (the predecessors' 43.2 s: +5.2 s); `--only journeys` 74.7 s at 0.99 (59.1 s:
  +15.6 s; the `criteria` leg and five invariants are in it). `gate.py --py --against 7f99a0a37~1` could not be taken:
  that revision's own `potter/gate-lost` leg refuses its landing ("written under landing key 145770652fd15082, which
  no step leaves"), twice; `--against 7f99a0a37` ran instead (`equals-main` 4.4 s, 175 MB cap not exceeded by its
  reading `- of 175 MB`; every decision and request `UNMOVED`, `potter/criteria` `no base`; derived `MOVED` on
  `potter/banked-arms`, `potter/gate-lost`, `potter/l4-pin` and `nested/potter/l4`, left as read). **Re-test:** the
  same commands on the lander's box.

## Trials and decided leads

- **The default host pin is a trial with no verdict**: `domain/pipeline_overlay.py::pin_default_routes` writes each
  model's default host into every node config, and `bench/llm_call.py:231` pins the optimizer's own calls too.
  Decided: a model keeps its pin only where its realized cache share and effective $/M beat running uncached.
  **Rides with:** tune 3. **Re-test:** the `spend by node:` block at each twin's `readout.log` stop
  (`render/ansi.py::render_spend_breakdown`).
- **A fork cannot narrow a dead param axis**: `ForkProposal.unlock_schema_field_rename` is the sole config a rebase
  applies. **Decided 2026-11-27:** a narrowed `param_allowed_values` is fork-only: one `ForkProposal` member mapped
  to one `ConfigOverrides` edit. **Rides with:** tune 1. **Re-test:** `git grep -n "class ForkProposal" -A20 --
  promptpotter`.
