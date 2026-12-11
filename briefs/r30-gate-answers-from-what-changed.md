# r30: the gate answers from what changed (R30, whole)

**BASE:** `8b05fe366` (= `origin/release/next`; if `git merge-base --is-ancestor 8b05fe366 origin/release/next`
fails, stop). Every file:line and count below was read there with `git grep` / `git show`; NOTHING was run on the
planner's tree, so every wall, MB and "N of M checks" is the ledger's filed reading, named as such. Recount in
your census. `common.md` binds you; where it differs, this brief wins. **It differs on data:** no wipe; a reshape
ships ONE step in `application/maintenance/steps.py::STEPS` (operator, 12-04). This chain ships none.
`gate.py --against` takes a revision, no `/tmp/hb` home. **No xdist and no WSL gate** (operator, 12-10): neither
is a lever here, in any link.
**Keys at BASE (NONE moves):** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`,
gepa `7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing
`9ab505120376e654`. Link 4 is the one that could move the estimator: it proves it does not, or stops.
**ROOT (the invariant):** the gate answers from what changed. A check keys on the blobs it reads and on nothing
else; reading the leg store starts no engine; no leg is built twice; and a process that imports the engine pays
little for it.
**ROWS IT CLOSES (16, ledger titles):** § 14 **Three gate modules are read by 28 of 31 checks** · **`surface-ledger`
is fast only where its facts are kept** · **Keying the leg store starts the engine** · **The walk entry reruns
potter's L4 leg, which the full entry also runs** · **A cold gate on 4 cores is CPU-bound behind the leg pool** ·
**A second worktree's venv lacks the pinned extras** · **`shared/statistics.py` rebuilds no capo leg** · **A syntax
error in a script a check reads crashes the gate** · **The gate's cache spells each home twice** · **The legs'
trace and derived-file names are spelled twice** · **A child's stderr is filed apart from the stdout it explains**
· **Pytest is the changed gate's wall, and doubles beside the stack** [reading] · **A child's cold import is 9 % of
the suite's wall** [reading] · **The suite is 6% slower on the desk and waits on its children's cold imports**
[reading] · **Vitest's start meets load inside the gate** [reading] · § 06 **Child-process facts idle the parent
~5 s** [reading]. The four cold-import rows are ONE reading (ledger-roots § 3): close them as one.
**WHAT STAYS OPEN OF THIS ROOT:** no code. Three rows' Re-tests can only be READ on the 16-core Windows desk
(pytest's wall beside the stack; the suite's desk wall − cpu; vitest under five looping builders). You run on
4-core Linux: you close each on Linux and hand the lander the exact desk command (§ Report). A desk reading that
misses its target leaves that ONE row open under R30, rewritten in place with the cause your table measured,
never a new title. Say this in the report's first line.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**Model:** Opus (every decision is made below; link 6 is measure-then-cut under a stated rule).

## Why
- Every other chain pays this gate once per link. `gate.py --changed` on a product edit runs pytest (filed: 361 s
  alone on the desk, 753–1008 s inside the changed gate, 16 cores; 0.52 cpu/wall alone there, 0.98 on Linux)
  beside `served-values`, which pulls `offline-run` for the walk entry: potter's straight run AND the L4 leg, in a
  pool reserving 3.34 of 4 cores (`graph.py:374–385`, `offline_legs.py:56–60`).
- What is and is not known. KNOWN: a cold child import is 12.9 s of ~142 s on 4-core Linux (9 %), eight children;
  `promptpotter.main` imports in 2.6 s (`health.py` 0.82, `mcp` 0.64), the CLI in 0.45–0.68 s
  (`domain/command_kinds.py` 0.40–0.58). UNKNOWN: why pytest doubles beside the stack on the desk (the row says
  "unmeasured": CPU, disk or the memory queue). A fully free child import removes at most ~13 s of 142 on Linux
  and nothing of the 390–650 s of desk contention. No link below is claimed to remove that; link 7 measures it.
- The root in one sentence: the gate's answers are already content-keyed (`last_green.py::LastGreen.key`), but its
  own modules are three hubs, its leg store's keys need the engine, one leg is built twice, and its one ledger
  check re-counts where it could read kept facts.

## Census first: the readings every link is judged against (no commit)
On your box at BASE, three runs each, medians, into the report's table (name the box: cores, OS):
1. `python scripts/gate.py --only pytest` cold: `secs`, `cpu_secs`.
2. A comment added to `promptpotter/shared/statistics.py`, then `python scripts/gate.py --changed`: the whole
   wall; each check's `began`, `secs`, `cpu_secs`, peak (the `_said` lines); pytest's `secs` ÷ reading 1. Revert.
3. Warm no-op `python scripts/gate.py` (nothing moved): wall, and how many interpreters imported `promptpotter`
   (`-X importtime` on the `offline_run.py --where` door is enough: count the doors).
4. Cold `python scripts/gate.py` with `.gate_cache/legs` removed: wall; `walls.json`'s `potter/l4` and each
   straight leg.
5. `python -X importtime -c "import promptpotter.main"`, the same for `promptpotter.presentation.cli.main` and
   for `scripts/offline_world.py`'s import: the 15 largest cumulative entries each, self time beside them.
6. The eight children's spawn → first line, summed (`tests/world.py::World.vanished` ×6 at BASE:
   `test_command_log.py:469`, `test_cycle_holds.py:254`, `test_exhibit.py:180`, `test_reaper.py:43, 104, 106`;
   `tests/conftest.py::stdio_host` :188; the outage child in `edges/test_send_hold.py`), over the suite's wall.
7. How many of `CHECKS` (36 rows at BASE, `graph.py:233–507`) read each of `scripts/processes.py`,
   `gatehouse/kit.py`, `gatehouse/selection.py` (`reads(path, c.inputs())` over `CHECKS`; filed 28 of 31).

## Links (one commit each, in this order)
**Doors:** none. No route, served shape, record or stored file moves; regenerate types and specs, expect no diff.

### 1. The gate's own modules say each thing once [no key] (four rows)
- **Wrong / Holders:** (a) `kit.py::_imported` (:39–51) calls `ast.parse` (:43) on every script a check reads as
  `graph.py` is imported, so a broken `scripts/build_specs.py` is a traceback, never a red check. (b)
  `processes.py:480` `CLONE_CACHE_HOMES` spells `"legs"` and `"surface-ledger"` beside `last_green.py:31`
  `LEG_STORE` and `complexity_ledger.py:196` `_FACTS`, `:1017`. (c) `TRACE`/`DERIVED` at `offline_run.py:225, 230`
  and again at `offline_legs.py:31`. (d) `processes.py::run` (:290–295) answers `out + err`.
- **The decision:** (a) a file that does not parse is read as itself with no imports: the checks that read it run
  and their own tool names it. (b) each writer's home is defined once, where `prune_caches` (:501) reads it, and
  the writer asks for its path. (c) `last_green.py` owns both names (stdlib-only, both sides already import it).
  (d) one pipe, `stderr=STDOUT`, in `spawned` (:299) for a child whose output is read whole; a caller that reads
  the two apart is named in the census and keeps two.
- **Probe:** a syntax error in `scripts/build_specs.py` under `--changed`: traceback → a named red ·
  `git grep -cE '"legs"|"surface-ledger"' -- scripts/processes.py scripts/last_green.py scripts/complexity_ledger.py`
  4 lines in 3 files → 2 in all, each at its def · `git grep -cE "^(TRACE|DERIVED|TRACE, DERIVED) ?=" -- scripts`
  3 lines in 2 files → 2 in 1 · a child printing `out, err, out` reads in that order (a rule fact).
- **Off the changed gate's wall:** nothing. Stated.

### 2. A gate module holds one concern, so an edit selects the checks that read it [no key]
- **Wrong:** `scripts/processes.py` (604 lines) holds the job-object metering (:21–250), `run`/`spawned`/`git`
  (:290–360), the locks (:361–399), `Walls` (:400–430), `replace_changed` (:431), the cache homes and
  `prune_caches` (:455–523), the sibling queue (:531) and the RAM budget (:557–604). 32 files under `scripts/`
  import it; `kit.py` and `selection.py` 18 each. `kit.py::code` keys a check on every file it imports
  (:26–36), so one metering edit re-runs nearly every check, pytest and the leg readers included.
- **The decision:** split by what a CHECK runs against what the SCHEDULE runs. A check's closure holds: spawning
  a child and reading it; the argv helpers; the `Selection` it is handed (the dataclass alone). The schedule's
  alone: metering, RAM, walls, the queue, cache pruning, and `Selection.build` (reading git, `selection.py:28–44`).
  New module names are yours; grep for collisions; one module per concern, no re-export left in `processes.py`.
  `last_green.py` stays stdlib-only. Weigh `kit.py` the same way (`code`/`_imported` against `py`/`node`/`rewrote`
  /`probe`) and split it only if census 7 says a check reads a half it never calls.
- **Probe:** census 7 per module → after: an edit to the metering, the RAM budget, `Walls`, the queue or
  `Selection.build` selects 0 checks under `--changed` beyond the linters; an edit to `run` still selects every
  check that spawns (honest: it runs in each). Print the table before and after.
- **Off the wall:** on a gate-script edit only: the whole gate → the linters. Nothing on a product edit.

### 3. The leg store is keyed, planned and read without the engine [no key]
- **Wrong:** `offline_run.py::reached_keys` (:2331–2337) needs `unreached` (:2285–2322), which imports the
  registries (`NODE_MEMBERS`, `select_optimizer`, `optimizer_names(Root.from_env())`) to learn which member
  packages an optimizer reaches. So `planned` (:2740), `unbuilt` (:2756) and the `--where` door all live in the
  engine's script, and every reader spawns an interpreter that imports `promptpotter` to learn a path:
  `offline_legs.py::_door` (:34) from `walk_world_of` (:46), `offline_run` (:56), `served_values` (:63),
  `equals_main` (:79), and `tests/journeys/conftest.py` (:12, :61).
- **The decision:** which packages an optimizer reaches is a FILED fact, keyed by the blobs that decide it (the
  optimizers package, the shipped manifests, the example plugin): computed by the engine once, read by content
  after. `Stored`, `Plan`, `planned`, `unbuilt`, `reached_keys`, `STORE_KEPT`/`KEPT`/`BUILT` move to an
  engine-free module beside `last_green.py`; `offline_legs.py` and the journeys' `legs` read the store in
  process; `offline_run.py` is spawned only to BUILD. `--where` goes if nothing spawns it. A reach fact the store
  lacks is built by the one builder, never guessed: an unknown reach is unknown, and a reader refuses, named.
- **And the changed gate (row `shared/statistics.py` rebuilds no capo leg):** `graph.py::query` (:821–826) keeps
  a landing check only on a `scripts/` path, so an engine edit builds the walk entry alone and a behaviour move
  shows at no link. With keys free to ask: under `--changed`, `offline-run` builds the STRAIGHT entry of every
  optimizer whose key moved, in the pool that already builds potter's, and writes the keys; full and controlled
  entries stay the landing's. **Build link 4 before this half:** `behaviour_keys` (:2075–2127) reads each
  fingerprint off a full entry's straight workspace and the estimator off the FULL entry's `potter/l4` (:2101),
  and `main` writes keys only under default flags (`keying`, :2719–2721). After link 4 the estimator's leg is the
  walk's, which a changed gate builds; then `behaviour_keys` takes the straight entries and the walk, and
  `keying` is "every built-in's straight entry and the walk stand", a named change to `main`. **This link ADDS wall to a
  product edit's changed gate:** four straight legs (capo, capo-pobb, gepa, levi). Report the add (census 4's
  walls, then measured) beside what this link and link 4 remove. Decided, not asked: a move seen at its link is
  worth the legs; the number goes in the report's first table.
- **Holders:** the defs above; `graph.py:73–77, 374–385, 408–416, 807–828`; `Selection.products`
  (`selection.py:22–24`); `docs/developer/offline-run.md` § The leg store (same commit).
- **Probe:** census 3: a warm no-op gate's interpreters importing `promptpotter` N → 0 (the row's Re-test) ·
  `git grep -c "def reached_keys\|def unreached\|class Stored\|def planned" -- scripts/offline_run.py` 4 → 0–1
  (the reach computation may stay, engine side) · an edit to `promptpotter/shared/statistics.py` alone under
  `--changed` rebuilds capo's straight entry and reports its key (the row's Re-test).
- **Off the wall:** one engine import per door call (census 3 × census 5's `offline_world` import); on.

### 4. One L4 leg per cold build [no key; the estimator proven unmoved]
- **Wrong:** `potter_legs` (:2459–2495) runs `Leg("potter", L4, ("--l4",), …)` into the full entry, and
  `run_legs` (:2816) runs the same fixture again, nested into a copy of potter's straight entry, as the walk
  entry. `behaviour_keys` reads the estimator off the full entry's (`:2101`).
- **The decision:** the nested leg is the one L4 e2e leg. The full entry runs none; every reader of `potter/l4/`
  (`tests/journeys/`, `behaviour_keys`, `equals_main`'s trace walk `offline_legs.py:135`) reads the walk entry's.
  `l4-pin` stays where it is.
- **Prove before deleting:** one cold build at BASE holds both traces. Diff them through `Canon`. Byte-equal
  decisions and requests: delete the full entry's. Any difference: name it, stop the link, and the two rows stay
  open in the report with the diff (never re-key the estimator to close a gate row).
- **Probe:** L4 e2e legs per cold build 2 → 1 (`walls.json` holds one `potter/l4`) · cold gate on 4 cores:
  census 4 → lower by that leg's wall at least (the row **A cold gate on 4 cores…**'s Re-test, against YOUR
  measured BASE wall, never 414 s) · estimator `3f9308d1ccaa0e83` → the same.
- **Off the wall:** the L4 leg's wall, once per cold or full gate. Nothing on a changed gate (it builds the
  walk's alone, at BASE and after).

### 5. `surface-ledger` reads kept facts, by blob [no key]
- **Wrong (the row's five):** CI restores `.gate_cache/legs` alone (`ci.yml:68–73, 121–126`), so its check job
  counts cold and counts the merge-base too (`complexity_ledger.py::_counted_at` :1013–1040, kept per
  `{sha}-{paths}`, never evicted); `promptpotter/shared/import_walk.py::import_statements` (:38) resolves imports
  as it walks, so one added file re-reads ~450 files' imports (`_imports` :834–841); `layering.py::ladder`
  (:359–370) reads `__init__.py` and the plugin itself, spelling `examples/optimizer-plugin` beside
  `kit.py::EXAMPLE_PLUGIN_DIR`, so `_edges_against` (:871–884) keeps a second list of its reads; `check`
  (:1054–1066) reads a ceiling left above its count as unraised.
- **The decision:** a file's import fact is its RAW statements, kept by blob id (`_blob_ids` :171 exists);
  resolution runs over the kept facts; the ladder reads through `Facts`; CI's cache holds
  `.gate_cache/surface-ledger/` keyed as the legs are; kept base counts keep `_KEPT_TREES`' newest. A ceiling
  equals its count: one flag rewrites the `BASELINE` block from the counts, and the LANDER runs it at each
  landing. `--check` is never red on a ceiling above its count (a chain that shrinks a row must not fail its
  own gate, and no chain edits `BASELINE` to lower): a chain edits it only to raise, with its reason. Lower
  every row to its count in this commit (name each in the body).
- **Probe:** CI's `surface-ledger` wall on a one-file diff: read it off the last three `check` job logs → under
  10 s (the row's Re-test; you cannot run CI: state the local cold and warm walls, and the lander reads CI's) ·
  `git grep -c "examples/optimizer-plugin" -- scripts/gatehouse/layering.py` 1 → 0 · `BASELINE` rows above their
  count: count them at BASE → 0.
- **Off the wall:** the check's cold count on a tree whose facts are kept; state before → after from census 2.

### 6. A process that imports the engine pays little for it [no key] (the four cold-import rows)
- **Wrong:** census 5 and 6. Filed: eight children idle 12.9–14 s of the suite; `promptpotter.main` 2.6 s.
- **The decision rule (measure, then cut, largest first, until the probe holds):**
  - a third-party import no code path of the importing process calls (an SDK, `mcp`, a server stack) moves to its
    port's first use: `backbone-v2.md` "ports are the only I/O";
  - work a module does at import that is not a registry's own completeness (a table built from files, a schema
    built, a manifest read) moves behind the accessor that reads it. **A registry that completes at import stays**
    (`application/CLAUDE.md` § Registries complete at import), and `StrictModel` already defers its build
    (`domain/strict_model.py:12`);
  - an import of the package's OWN modules stays at module scope (`conventions.md:31`; the surface ledger counts
    function-local ones, `complexity_ledger.py:71`): the levers are third-party imports and import-time work
    alone. Never a second import path, never a cache of imported state on disk.
  - a cut in a file another chain owns (lane A's list, `r13`'s Owns, a member package) is not made: it is named
    with its seconds, as the fenced two are.
- **Fenced:** `domain/command_kinds.py` (lane A, R01) and `application/health.py` (R20). If census 5 ranks either
  first, cut everything else, re-measure, and name what is left with its seconds: that remainder is then a row
  under R01 or R20 (an edit to their existing rows), and the probe below is judged on the rest.
- **Not yours:** the other half the row names, six dead runs each spawning a child (`World.vanished`), is `r29`'s
  (one shared dead run; `tests/world.py` is its file). Both chains report the same probe; whichever lands second
  closes the rows.
- **Probe:** the eight children's summed wait ÷ the suite's wall, 4-core Linux: census 6 (filed 9 %) → under 5 %
  · each child's spawn → first line: census 6 → under 1.5 s (§ 06's Re-test) · `import promptpotter.main`:
  census 5 → report it. A decision or request that moves: stop; `gate.py --against 8b05fe366` at the tip.
- **Off the wall:** at most census 6's sum (filed ~13 s of 142 on Linux) from pytest, and one import per leg
  worker and per engine check. This is the ceiling of what the link can give; say the measured number.

### 7. Where pytest's wall goes beside the stack: read, then the one fix the reading names [no key]
- Re-run census 1–2 at link 6's tip. **Target, a probe:** pytest's `secs` inside the changed gate ÷ alone ≤ 1.25
  (the row's Re-test), on your box.
- **If it holds on Linux:** no code. The desk reading is the lander's (§ Report).
- **If it does not, the reading picks the fix; build only the one it names:**
  - the co-running checks' measured cpu/wall sums past the cores: their `slots` are stale. Re-read each alone
    (`time gate.py --only NAME`) and correct the numbers in `graph.py`; the mechanism exists.
  - cores free, pytest's cpu/wall fallen: it waits on something else. Bisect the neighbour
    (`--only pytest,<name>` pairs), name it and what it holds (disk, a lock: `processes.py::exclusive`, the
    memory beat `_MEMORY_BEAT_S` `graph.py:777`). A lock or a queue the gate owns is fixed here. A writer in
    `promptpotter/` (an `fsync` per send is the ledger's suspect) is NOT yours: name it with its seconds as the
    row's measured cause.
- **Vitest (row):** read vitest 4.1.12's pool source in `webapp/node_modules` for its start timeout. If an option
  lifts it, `web_tools.py::vitest` (:55–60) passes it; if it is hard-coded, say so, build nothing, and the row's
  desk Re-test goes to the lander with the finding. `vitest.config.ts` already runs one thread, files serially.
- **A second worktree's venv (row):** read as CLOSED at BASE, unrun: `environment.py:17–18` keeps one venv per
  clone and `:92–101` refuses to sync from a worktree. Re-test in a fresh `git worktree`; if green, delete the row.

## Owns
`scripts/gate.py`, `scripts/processes.py`, `scripts/last_green.py`, `scripts/complexity_ledger.py`,
`scripts/gatehouse/**` (less `optimizer_plugin.py`, `r29`'s whole, and the future `step-proof` def and row, below),
`promptpotter/shared/import_walk.py::import_statements`, `.github/workflows/ci.yml` (the cache steps),
`tests/journeys/conftest.py::legs`, the import-time statements link 6's rule names (list each file in the
census), `docs/developer/offline-run.md`, `tests/CLAUDE.md` § Shape, the 16 ledger rows.
**Shared files (edit only your defs):**
- `scripts/offline_run.py` with `r29`: YOURS the store, the plan and the pool: `TRACE`, `DERIVED` (:225, :230),
  `unreached`, `reached_keys`, `Stored` (:2285–2383), `behaviour_keys` (:2075), `Workers`, `serve_legs` (:2502–2571), `main`'s door
  (:2683–2721), `Plan`, `planned`, `unbuilt`, `build`, `run_legs` (:2724–end), and ONE row of `potter_legs`
  (:2486, the `L4` leg; `r13` adds one `Leg` row there). `r29`'s: every `run_*`, `Harness`, `leg_table`, the rest of `potter_legs`, the
  invariants, `BehaviourTrace`, `unrun`, `traced`, all of `scripts/offline_world.py`, `tests/world.py`.
- `docs/specs/code-debt-cleanup.md` § 14: your 15 rows and § 06's one; `r29` edits its own rows there.
- `scripts/complexity_ledger.py::BASELINE`: every chain's raises; link 5 lowers each row to its count once.
**Never touch:** `promptpotter/application/optimizers/**`, potter's package, `variation/` (a behaviour key);
`maintenance/steps.py`, `landing.py`, `data_root.py::KINDS` (the landing key); `domain/command_kinds.py`,
`command_*`, `commands/`, `initialization/stages.py`, `open_cycle.py`, `jobs/launcher/`, `runner/entry.py`
(lane A); `application/health.py` (R20); `domain/records/`, `scoring/`, `run_stop.py` (`r13`); `tests/edges/`,
`tests/world.py`, `scripts/offline_world.py` (`r29`); `webapp/`.

## `step-proof` stays its own chain, under R18
The draft `cloud/step-proof.md` (a landing-tier check walking the `--against` revision's leg homes through the
pending steps) closes none of these 16 rows and moves none of this root's probes: it proves R18's "a step is pure
and repeatable" and ADDS a check to the landing gate. It is not folded in. It shares two files with you:
`offline_legs.py` (it adds one def reading `base_entries` :104) and `graph.py` (one `Check` row beside
`equals-main` :432). **Order: `step-proof` is dispatched after this chain lands**, re-based on its tip (its BASE
`31289e683` is stale: `TRACE`/`DERIVED`, `_door` and the store's readers move here). Leave `base_entries` a def
a later check can call in process.

## Proof
- Per link: its probe, and `gate.py --changed`. The surface ledger: no row raised (`package_lines` ceiling 103992
  at BASE; the package is barely touched: link 6 alone edits it).
- At the tip: the full gate, then `gate.py --against 8b05fe366`: every key, fingerprint, the estimator, `WORLD`
  and each leg's decisions and requests UNMOVED; `landing_key.json` unmoved; `land-data --dry-run` on a copied
  BASE leg home names nothing.
- The census table again at the tip, beside BASE's: seven readings, before → after, the box named.
- A fact you add holds on Windows (`common.md`): no symlink, no rename under an open handle, no mtime as version.

## Symptoms (fix inside your files; else one line under its root; list every one you meet)
- `python_tools.py::pytest` (:56–60) swaps `metered.group` by hand around `compileall`.
- `offline_run.py:2325–2327` asserts `LEG_OUTPUTS` at import: a registry check living in the reader.
- `graph.py:794–795` raises at import if playwright pulls no engine check: a structural rule as a module side
  effect.
- `last_green.py::file_digest` (:59–62) trusts size + mtime as a version inside one run.
- `complexity_ledger.py` imports eleven engine modules inside functions (:554–935).

## Push / Report
**Push:** `arc/r30-gate-answers`. **Report** (`out/r30-gate-answers-report`, ≤400 words): first line, what stays
open and why; the census table before → after (seven readings); per link +added/−deleted and its probe; link 3's
ADD in seconds; link 4's trace diff verdict; link 6's cuts by file with seconds, and any remainder named under R01
or R20; link 7's reading and the fix it named; rows closed (bold titles); keys unmoved; gate and `--against`.
**For the lander, on the desk, verbatim in the report:**
1. `python scripts/gate.py --only pytest` → pytest's `secs`, `cpu_secs`.
2. add a comment to `promptpotter/shared/statistics.py`; `python scripts/gate.py --changed` → pytest's `secs`;
   revert. Target: 2 ÷ 1 ≤ 1.25.
3. five looping `npm run build` in `webapp/` beside one `python scripts/gate.py --web`: none reaped.
