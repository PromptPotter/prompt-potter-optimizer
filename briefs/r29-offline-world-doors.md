# r29: the offline world owns its clock and order and has a door for every fact (R29, whole)

**BASE:** `8b05fe366` (= `origin/release/next`; if `git merge-base --is-ancestor 8b05fe366 origin/release/next`
fails, stop). Every file:line and count below was read there with `git grep` / `git show`; nothing was run on the
planner's tree. Recount in your census. `common.md` binds you; where it differs, this brief wins. **It differs on
data:** no wipe; a reshape ships ONE step in `application/maintenance/steps.py::STEPS` (operator, 12-04). This
chain ships none. `gate.py --against` takes a revision, no `/tmp/hb` home. **No xdist, no WSL gate** (operator,
12-10).
**Keys at BASE:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`
(`scripts/offline_world.py:64`); landing `9ab505120376e654` (stays).
**Keys that may move, named:** `WORLD` 5 → 6, AT MOST ONCE, in link 1 or link 2, and only if a straight run's
decisions or requests move there (`gate.py --against 8b05fe366` says). A `WORLD` bump re-keys all five
fingerprints and the estimator, and `domain/l4/cells.py::cell_key` reads it: every banked L4 outer cell and seat
is void (last paid: two C0s $0.83; an authored origin ~$0.36). That is the root's stated cost, not a reason to
stop. If nothing moves, `WORLD` stays 5 and you say so. Every other link: every key UNMOVED. A new leg in a
subdirectory moves no fingerprint (`offline_run.py::unrun` :2136 reads the straight run's ran-lines alone,
`recursive=False`); any edit to `offline_run.py` re-keys the leg store's entries, never a behaviour key.
**ROOT (the invariant):** the offline world owns its clock and its order, so no decision, warning or ran-line
reads the box's load; it has a door for every fact, so no test seats a record, a cycle state, a registry or an
`Opening` by hand; and a leg files what it read, so a fact judges it.
**ROWS IT CLOSES (21, ledger titles):** § 14 **A fact the world has no door for is hand-seated** · **An operator's
act is atomic in the offline world** · **Two unhealed legs move under load** · **A child's ran-lines differ between
two runs of one tree** · **capo's skip twin moved once on the Windows desk** [reading] · **A security fact reads
another worker's draft under parallel load** [reading] · **`tests/edges/test_run_bill.py` holds the walk's tests**
· **Six leg asserts still fail inside the builder** · **`optimizer-plugin` no longer judges the example's straight
run** · **An offline-run invariant may say nothing** · **30 edges files carry `pytestmark =
usefixtures("served_home")`** · **Identity's edges pay `offline` and `optimizing_memory` through a module mark** ·
**The offline world dispatches a layer's reply on its wire class name** · § 02 **Tests build a box outside any
home** · § 03 **A max-press resume replays on timing** [reading] · § 04 **Held re-tests need world legs** · § 05
**The live round's per-arm spend is proven by no leg** · **The L4 leg's 429 hold is counted, never placed** · § 06
**A host's resumed run has no fact for its program** · **Two test sites hand-build an `Opening`** · § 09 **CAPO's
settled race path runs in no offline leg**. Plus the orphan nit § 14 **A test helper named for a production act it
does not do** (`tests/edges/test_reset.py::_pass_started`: your file, one edit).
**WHAT STAYS OPEN OF THIS ROOT:** no code. Three Re-tests are desk readings (16-core Windows): the unhealed legs
beside a busy pytest, capo's skip twin five times, the legs at press max. You close each on 4-core Linux with a
deterministic fact (link 1) and hand the lander the command (§ Report); a desk reading that still moves leaves
that ONE row open under R29, rewritten with what moved. Say so in the report's first line.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**Model:** Fable (links 1 and 3 are design-bearing).

## Why
- `backbone-v2.md`: "a run is a worker that reads its fold … a crash and a resume are the same thing." The proof of
  that is the offline world. Where the world lacks a door a fact seats state by hand, and a hand-seated record
  survives every reshape of the run that would have written it (`tests/CLAUDE.md` § Three tiers: "no fact seats a
  cycle by hand"; "a fact a leg cannot carry yet is a leg added, never a pytest stand-in").
- Where the world reads the wall clock, a leg's verdict is the desk's load: `equals-main` cannot pin it and a
  behaviour key built from `unrun` moves on noise (ledger-roots § Friction: a gate may not run beside a paid
  round; a pilot's seat is voided by a key that moved for no behaviour).
- Every lane pays this proof per link. The chain's own price is stated per link below; "takes nothing off the
  wall" is said where true.

## Census first (no commit)
Each row's Re-test at BASE, and on your box (name it): `python scripts/gate.py --only pytest` wall and
`cpu_secs`, three runs; `pytest --durations=25`; the six `World.vanished` children's spawn → first line; two
`python scripts/offline_run.py` runs of one tree, their ran-lines diffed per child (the row filed 3 of 57).
Read at BASE, unrun, for you to confirm:
- **CAPO's settled race path: read as CLOSED.** `LOCKS_IN = ("capo",)` (`offline_run.py:317`), its `seed-1` leg
  (:2436–2437, landed `2f8af2a40`), and `tests/journeys/test_straight.py:33–43` asserts `settled_arms` nonzero.
  The Re-test as worded cannot pass (`--coverage` prints package totals, :2266–2283). Confirm on a built entry's
  ran-lines that `optimizers/race.py:321–323` ran in `capo/seed-1`; delete the row.
- **A security fact reads another worker's draft:** its Re-test is `-n 16`; no xdist exists or will. Read
  `tests/edges/test_host_surface.py:127–137` and `tests/conftest.py:187–188`: if the session's one `stdio_host`
  child and tenant let two facts of ONE process share a draft, the fact takes a tenant of its own (link 4);
  if nothing in one process shares it, delete the row, saying "no second worker exists".

## Links (one commit each, in this order)
**Doors:** every fact reaches a run through `tests/world.py::World` (`campaign` :229, `walking` :274, `vanished`
:322, `minted` :355, `resume` :392, `fork` :412, `head_to_head` :458, `opened` :492) or a stored leg
(`tests/journeys/conftest.py::legs` :47). No route, served shape or record moves.

### 1. The world's clock and order are its own [`WORLD` may bump here; else no key]
- **Wrong, by holder:**
  - `scoring/walk.py:363` `self.launched_at[sample.id] = time.time()` becomes `FlightWaiting.since`
    (`turns.py:711`), filed through `run_phase_control.py:56`: where a flight record lands depends on the wall,
    and ran-lines differ run to run (3 of 57 children).
  - `read_model.py::LedgerIndex.shielded` (:1055–1066) catches `OSError` and files `derived_file_stale`; the
    store's `write_lock` raises `TimeoutError`, an `OSError`, at `LOCK_TIMEOUT` 5.0 s (`io.py:1245–1253`,
    `settings.py:110`). So a lock held long under load reads as a stale derived file: a round warning, in the
    trace (`offline_run.py:1728, 1818`). The suspect of **Two unhealed legs move under load**, unbuilt since 11-28.
  - `offline_world.py::_acted` (:924–931) runs a press or a pause whole in a one-thread executor while the run's
    loop waits (caller :852; set at `offline_run.py:648, 658`, `tests/world.py:170, 293, 310`), so no cell ever
    lands between a command's own steps; `asyncio.timeout` at :1155 is a loop-clock deadline.
  - `scoring/turns.py:579` `asyncio.wait(watched, return_when=FIRST_COMPLETED)`: which call lands first is the
    loop's order. No timed wait stands in `scoring/`, `runner/` or `run_phase_control.py` (grep `timeout=|
    wait_for\(|call_later` at BASE: 0), so the holders above are SUSPECTS, read not run.
- **Name the lines first:** diff the census's two runs' ran-lines per child; the differing lines are the holders.
  Fix what they name; where they name none of the above, say so.
- **The decision:**
  - Prove the suspect red WITHOUT load: an edge fact holds a ledger's write lock past the timeout while a read
    is shielded, and reads the warning filed. If it does not reproduce, say so and build nothing on that holder.
    If it does: a lock that timed out is not a stale file. `shielded` catches what staleness is; the timeout
    surfaces as itself. (This is one of R14's shapes, "an error swallowed into a warning"; you fix THIS def and
    name the read-model row R14 homes as still R25's.)
  - The world owns the clock a WALK reads: one clock handed down from the run's door, which the world replaces
    as it replaces the network (`install_network`), never `monkeypatch` on `time`. `LaunchClock`
    (`domain/run_handles.py:52`, carried on `run_scope().launch_clock`, `infrastructure/run_scope.py:56`, built at
    `runner/entry.py:308`) is the existing carrier and reaches `walk.py` through the scope with no edit to
    `entry.py`: reuse it, do not add a second. Arrival ORDER is fixed on the world's side (its backend releases
    one answer at a time, as `ARRIVAL` scripts); an edit at `turns.py:579` is `r13`'s: name it, do not make it.
  - The world STEPS an operator's act: the act is dispatched on the run's own loop, and the world releases the
    one cell it holds on an EVENT the act's first append sets, never a sleep. One leg lands a cell between a
    pause's two steps, on every run (`leg_table` :2415; a `run_one` knob, flags derive from its signature
    :2572–2606).
- **Probe:** two runs of one tree: children whose ran-lines differ, census → 0 · the lock fact red → green ·
  `git grep -cE "time\.(time|monotonic)\(" -- promptpotter/application/scoring` 2 lines in 2 files (`walk.py:363`,
  `judges/call.py:26`) → 1 (the judge's duration is a clock, never a decision: leave it, say so) · a leg lands a
  cell between a pause's two steps (the row's Re-test) · on the box, `gate.py --against <your link-0 tip>` beside
  four whole-suite pytest processes: every leg UNMOVED, three runs.
- **Readings closed here:** capo's skip twin, the max-press resume. For max press: `PRESS` is a fixed depth by
  decision (`offline_run.py:257–259`); run `capo/resumed` and `gepa/resumed` three times at the widest press the
  world offers after this link; UNMOVED deletes the row; no `max` leg is kept.
- **Off the changed gate's wall:** nothing. It removes reruns of a gate that went red on noise: uncounted.

### 2. The world dispatches a layer's reply on its node [`WORLD` bumps here only if link 1 did not and a request moves]
- **Wrong:** `offline_world.py::ByCallIdentity` (:475) keys four layers on `node.startswith(…)`: :591 L1Generate,
  :599 L1Critique, :621 L2Context, :632 L3Plan. A renamed reply model loses its scripted fields.
- **The decision:** the script is keyed by the layer's node as the manifest names it (the call identity already
  carries asker and node). No answer changes: prove every leg UNMOVED.
- **Probe:** `git grep -c "node.startswith(" -- scripts/offline_world.py` 4 → 0.

### 3. A door for every parked fact; no cycle, record or stop is seated by hand [no key]
- **Wrong:** `git grep -cE "state=Running\(\)|execute_round" -- tests`: 10 lines in 5 files
  (`test_command_log.py` 1, `test_served_reads.py` 1, `test_supersede.py` 1, `test_run_bill.py` 2,
  `test_run_stop.py` 5; the ledger's own grep, with `\(`, sees 3). `git grep -cE
  "\.append\([^)]*Record\(" -- tests/edges`: 41 lines in 12 files.
- **The decision, door by door (the row's list is the work list; each parked fact moves to its door or is
  deleted by a named mutation that some other fact already kills):**
  - **A cut at a named cell:** `World.campaign(budget=, cell_usd=)` gains the cell the cut lands at (the world
    already bills per cell). Serves S3, S6, S13.
  - **A connector and a layer per tier on `campaign`:** `opened` (:492) alone takes `connector=`; the moved-panel
    fact (`tests/edges/test_wiring.py`) and the knob facts name their dataset and free-tier layers.
  - **A cycle mid-walk:** `walking()` parks at a named point (it parks at RUNNING or GATE today): inside a
    bench pass (S8, S14), with a prior's catch-up out, at an authored-arms hold. `test_spend`'s mid-run ceiling
    goes through the limits command, never `StandingBudgetRecord` by hand.
  - **An L4 outer:** `edges/factories.py::l4_panel` exists; the inner stop rule is exposed as a pure function in
    `inner/spawn.py` (one def, shared with `r13`: add it, touch nothing else there) and
    `test_run_bill.py`'s `execute_round` patch becomes its table; the walk's own tests there are legs already.
  - **A host's program:** `World.campaign(program=)` and `resume` pass what `embedded_run.py::run_campaign`
    (:88, :124) takes; one `dspy_child` fact reads the program on a resume.
  - **Admission:** `tests/edges/conftest.py::shared_ceiling` (:148–183, `Opening(` :172) reaches a third
    sibling by lowering the account's concurrent-cycles quota through its command and asking
    `admission.py::request_jobs` (:166); `test_admission_races.py::_admit` (:77–81) is a race of two steps:
    its fact is a rule over the admission's pure function. `admission.py` is lane A's: read it, never edit it.
    If the door cannot express a case, name the case; do not widen the door.
  - **A registry is its home's:** the 18 `JobRegistry(tmp_path` sites (8 files: `test_admission_holds.py:377,
    444`; `test_feed_versions.py:91, 125, 192`; `test_host_surface.py:322, 342, 391`; `test_host_tasks.py:245,
    317`; `test_job_registry.py:109, 136, 159`; `test_release_notice.py:69`; `test_served_reads.py:364, 384`;
    `test_supersede.py:277, 317`) take `Root.jobs_dir` (`infrastructure/store/root.py:61–63`), as
    `conftest.py:366` does.
  - **The rest of the parked list** (I2, I3, I4, S9, S10, S12, S17, S18, S19, S20, S25): each a `run_one` knob
    and a leg, or a `World` parameter; none a pytest stand-in.
- **Probe:** the 10-line grep → 0 · `git grep -c "Opening(" -- tests` 2 → 0 · `git grep -c 'JobRegistry(tmp_path'
  -- tests` 18 → 0 · the 41 `Record(` appends → only in the files whose subject IS the store's append (list them
  in the census; `test_store_writes.py`, `test_read_model.py` are candidates), 0 elsewhere · no test in
  `test_run_bill.py` patches `execute_round`.
- **On the wall: this link ADDS.** A world run costs a run (ledger: 16.4–19.4 s through the world against
  3.4–3.5 s hand-seated, one archive file, 11-30). Hold it with `shared_run` (one run per shape, `tests/CLAUDE.md`
  § The world) and the 2 s budget per fact. **Probe:** `gate.py --only pytest` on the box, census → not above it;
  report the number either way, per door.

### 4. An edge asks for what it reads; one dead run is shared [no key]
- **Wrong:** 30 `tests/edges` files carry `pytestmark = usefixtures("served_home")` (one line each;
  `conftest.py:280` only sets `app.state.root`, and no fixture that opens a client asks for it: `token_box` :360
  does not); `test_read_model.py:27` marks `offline` + `optimizing_memory` for the module; six facts each spawn a
  child to get a dead run (`World.vanished`: `test_command_log.py:469`, `test_cycle_holds.py:254`,
  `test_exhibit.py:180`, `test_reaper.py:43, 104, 106`), each child paying a cold engine import (filed 1.2–2.0 s).
- **The decision:** one fixture opens the client and asks for the home it serves; a fact that never opens one
  asks for nothing. Each `test_read_model.py` fact names what it needs. A dead run is a shared run: built once
  (`shared_run` :534), adopted per fact (`World.adopt` :219, ~25 ms); `test_reaper.py:104–106` adopts two.
  `tests/edges/test_reset.py::_pass_started` is named for what it builds.
- **Probe:** `git grep -c 'usefixtures("served_home")' -- tests` 30 files → 0 · `git grep -c 'usefixtures("offline",
  "optimizing_memory")' -- tests` 1 → 0 · `git grep -c "def _pass_started" -- tests` 1 → 0 · children spawned by
  `vanished` per suite 6 → 1 (2 if the reaper's pair needs two processes: say which).
- **Off the wall:** four or five cold child starts: census's measured spawn → first line each (filed 1.2–2.0 s on
  4-core Linux, so 5–10 s of ~142). This is the tests' half of R30's cold-import reading (`r30` cuts the import
  itself); both report the same probe, the eight children's summed wait under 5 % of the suite.

### 5. A leg files what it read; a fact judges it [no key]
- **Wrong:** six builders judge live state and kill the leg: 4 `assert` and 23 `raise SystemExit` in
  `run_rebasing` (:944; 6), `spread_reads_the_selection` (:1035; 1), `hold_up_doors` (:1070; 3), `run_gated`
  (:1100; 7), `run_l4` (:1178; 1, and `mixed_panel` :1166), `one_family` (:1398; 9). The ledger's grep (`assert`)
  sees 4 of the 27. `spread_reads_the_selection` states "no floor on the count" (:1066) and may judge nothing.
  `run_l4` counts one `provider_hold` over every ledger (:1199–1206). `optimizer_plugin.py:60–72` judges the
  example's exit code and one probe; no journeys fact reads the example (`git grep -c example -- tests/journeys`
  0). No leg reads a live round (`served_leg.py:356` walks closed rounds).
- **The decision:** each builder files what it read beside its trace (as `SERVED` is filed); one
  `tests/journeys/` fact per rule judges the stored leg. New facts over stored legs:
  - each `ProviderHoldRecord` on its SENDER's ledger (the L4 leg);
  - the paused leg's served live arms sum, with the remainder, to the live round's bill: the leg files its
    dashboard AT its pause (`pausing_in_walk` :708);
  - `spread_reads_the_selection` over a leg that cuts an arm on a C0-only row, with a floor: broken by hand it
    fails naming the rule;
  - the origin panel under `vote: overlap`: training rows ∩ measured rows = ∅; and an edge: `world.family()`
    edits the formula, `world.resume` refits (§ 04's two held Re-tests);
  - the example plugin: the `optimizer-plugin` check runs the straight run's invariants
    (`tests/journeys/served_leg.py::INVARIANTS`) over the entry it builds in its scratch venv. `legs` (:47)
    cannot hold it (another venv, another home): the check hands the fact its entry.
- **Probe:** `git grep -cE "^\s+(assert |raise SystemExit)" -- scripts/offline_run.py` inside the six builders 27
  → 0 (the file's other `SystemExit`s are doors refusing arguments: count them apart) · breaking the example's
  straight run turns a gate check red · each new fact red on a hand-broken leg.
- **Off the wall:** nothing on a changed gate (`journeys` is landing tier). On a full gate it adds the new facts'
  read time: report it.

## Owns
`scripts/offline_world.py` whole; `tests/**` less `tests/journeys/conftest.py::legs`; `docs/developer/offline-run.md`
§ What lands where and § What is faked; `tests/CLAUDE.md` § The world; the 21 ledger rows and the one nit.
**Shared files (edit only your defs):**
- `scripts/offline_run.py` with `r30`: YOURS every `run_*`, `Harness`, `run_one` (:569) and its knobs,
  `pausing_*`/`skipping`/`pressing`/`capping`, the invariants (`spread_reads_the_selection`, `hold_up_doors`,
  `one_family`, `head_to_head_read`), `BehaviourTrace`, `leg_table`, `potter_legs` (less its ONE `L4` row :2486),
  `leg_flags`, `run_child_leg`, `unrun`, `traced`. `r30`'s: `TRACE`/`DERIVED`, `unreached`, `reached_keys`,
  `Stored`, `Workers`, `serve_legs`, `main`, `Plan`, `planned`, `unbuilt`, `build`, `run_legs`.
- `scripts/gatehouse/optimizer_plugin.py`: yours whole (link 5); the rest of `scripts/gatehouse/` is `r30`'s.
- `scoring/walk.py:363` (the one clock read) and `inner/spawn.py` (one new pure def): the files are `r13`'s.
- `infrastructure/store/read_model.py::LedgerIndex.shielded` (:1055–1066): the file is R25's.
- `docs/specs/code-debt-cleanup.md`: your rows in §§ 02, 03, 04, 05, 06, 09, 14; `r30` and `r13` edit theirs.
- `tests/**`: `r13` and `r30` ADD facts in new files or in the file named for the path they prove; they edit no
  helper, fixture or `conftest.py`. `tests/edges/test_landing_steps.py`: you remove its one mark line (:33);
  `r13` adds its step's facts there.
- `docs/developer/offline-run.md`: § The leg store and § Proving parity are `r30`'s.
**Never touch:** `promptpotter/application/optimizers/**`, potter's package, `variation/` (`race.py` included: its
un-run lines key capo, gepa and potter by AST); `maintenance/steps.py`, `data_root.py::KINDS`;
`jobs/launcher/**`, `initialization/stages.py`, `open_cycle.py`, `runner/entry.py` (read `LaunchClock`, edit
nothing: if the clock needs a line there, name it and stop the link), `command_*`, `commands/` (lane A);
`domain/records/`, `scoring/turns.py`, `run_stop.py` (`r13`); `scripts/processes.py`, `last_green.py`,
`gatehouse/graph.py` (`r30`); `webapp/`. `arc/v2-own-address` (local, unpushed) edits `scripts/offline_run.py`
(+62 lines, a conflict with BASE already): no row of yours waits on it.

## Proof
- Per link: its probe and `gate.py --changed`; the surface ledger, no row raised (`package_lines` ceiling 103992).
- At the tip: the full gate; `gate.py --against 8b05fe366`: per optimizer, decisions and requests UNMOVED, or
  the ONE named move with `WORLD` 6 and the regenerated `behaviour_keys.json` a fixpoint (one more run writes
  nothing). `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE leg home names nothing.
- Two full offline runs of the tip: byte-identical traces and ran-lines.
- A fact you add holds on Windows (`common.md`): no symlink, no rename under an open handle, no mtime as version.

## Symptoms (fix inside your files; else one line under its root; list every one you meet)
- `tests/world.py::walking` (:274–310) polls with `asyncio.sleep(0.01)` beside `tests/CLAUDE.md`'s "no test
  waits on the wall clock".
- `offline_run.py` holds 51 `raise SystemExit`: a builder, a judge and a CLI in one file of 2,940 lines.
- `tests/edges/conftest.py::token_box` (:360–367) builds its registry beside the home's.
- `--coverage` (:2266–2283) prints totals no Re-test can read a line from.

## Push / Report
**Push:** `arc/r29-world-doors`. **Report** (`out/r29-world-doors-report`, ≤400 words): first line, what stays
open and why; per link +added/−deleted and its probe before → after; `WORLD` and each key, moved or not, with the
leg that moved it; the lock fact's verdict; doors built and parked facts moved or deleted, by name; pytest's wall
and children before → after; rows closed (bold titles); gate and `--against`.
**For the lander, on the desk, verbatim in the report:**
1. `python scripts/gate.py --against <tip>` while `python scripts/gate.py --only pytest` runs beside it: every
   leg UNMOVED (the unhealed legs named).
2. `python scripts/gate.py --only offline-run` five times from a cleared `.gate_cache/legs`: `capo/skipped` and
   its twin UNMOVED each time.
