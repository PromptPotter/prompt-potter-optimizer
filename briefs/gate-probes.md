# gate-probes: six engine probes answer from one process; the gate's mypy owns its cache; the cache names its homes

**BASE:** `529c5856a` (origin/release/next). Every file:line was read at BASE. `common.md` binds you; where it differs,
this brief wins. Rows: `code-debt-cleanup.md:1272`, `:1280`, `:1315` and no other row of § 14 (`:1287`, the leg
store's keying, and `:1275`, the leg pool's budget, are `offline_run.py`'s: another chain's).
**Keys:** none. No `promptpotter/` line moves (`git diff --shortstat <BASE> HEAD -- promptpotter` is empty: report the
`scripts/` +added/−deleted instead), so every behaviour key, the estimator, `WORLD` and the landing key
(`b8dc6f35352bd8bf`) are UNMOVED; a move is a failed proof.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**THE GOAL (operator, standing):** CI + pytest + gate get CHEAPER overall, in wall clock and in memory. A link that
makes the gate dearer on your box (4 cores, Linux) is not landed: say what you measured and stop that link.
**Decided, never proposed:** no xdist, no WSL gate.

## Why
- Seven checks each start an interpreter and import the engine: `help-imports`, `handler-tables`, `refusal-words`,
  `schema-builds` (`engine_probes.py:177–180`), `ts-types`, `optimizer-schemas`, `specs` (`regenerators.py:5, 7, 8`),
  all through `kit.py::probe` (:114). On file: 53 s on the desk (`perf-critic-C` 6, its kind unstated); their caps
  sum to 1,000 MB over 791 MB read on Windows (`graph.py:265–267, 293, 318, 337, 341`, the comments undated). None of
  the seven has a wall in the desk's `legs/walls.json`.
- A cold gate on 4 cores is CPU-bound behind the leg pool: `offline-run` holds `0.84 × 4` slots (`graph.py:365`) and
  reserves `1.25 × (452 + 4 × 228)` = 1,705 MB (`processes.py:528–537`); the cloud's cold gate read 414 → 448 s at G6
  (`:1277`). Every CPU-s the probes spend importing is taken from that one free lane.
- `python_tools.py::mypy` (:78–87) keeps its native pass in the default `.mypy_cache/`, which any ad-hoc `mypy`
  shares, and only the foreign pass in a named one (:83). Its cap is 715 MB over 570 read on Windows (`graph.py:246`).
- The desk's `.gate_cache` holds six entries no code at BASE writes: `offline-run` (784 MB), `served-values` (155),
  `offline-run-controlled` (37), `walk-world` (17), a root `walls.json` and its `.lock`: 993 MB beside 1,265 of `legs/`.

## Where the plan is wrong
- **"Seven in one host" is six.** `help-imports` proves what a fresh `python -m promptpotter --help` imports: the
  pristine interpreter IS its fact (the row's own re-test, `:1283`, says six). It keeps `kit.py::probe`.
- **The Owns was short.** Three of the six live in `regenerators.py`, the spawn is `kit.py::probe`, and
  `engine_probes.py:1` names four probes. `vendor-marks` (`regenerators.py:6`, kind `web`, no engine) is not a member.
- **Two members run Never-touch scripts.** `build_ts_types.py` and `build_optimizer_schemas.py` are reached only
  through the door they have: `main() -> int` (`:772`, `:77`), a `SystemExit`, the `wrote|unchanged` lines
  `kit.py::rewrote` judges. `rewrite-kind` edits the second (`:16–19, 37–50`): that door is the shared contract.
- **"Per-probe meters" cannot be memory.** One process sits in one `MeteredGroup` (`processes.py:117`). A member's
  wall and CPU-s are its own, read in the host; its peak is unknown, never a share of the host's.
- **The gate prints no Linux peak**: `close_group` returns none off Windows (`processes.py:230–232`), so the verdict
  line reads `-`. The instrument behind `graph.py`'s Linux lines (687, 224, 261) is not on file. Name yours beside
  every number and use the one instrument before and after.
- **One host is serial.** Today the six may overlap where cores are free. The link is judged on both the six's CPU-s
  and the cold gate's wall; cheaper CPU at a longer wall is a stop, reported.
- **`:1315`'s re-test is wrong as written** ("only `legs/` and verdicts"): `surface-ledger/` (`complexity_ledger.py:196,
  1024`), `gate.lock` (`processes.py:483`) and `greens.json` with its lock (`last_green.py:105`) are live, and link 1
  adds a home. A fresh clone holds no stale home, so the probe lays them. No code at BASE writes an unnamed home
  (`processes.py::tree_cache` has 0 callers), so link 3 is a keep-set at one def, never a walk of old shapes.
- **Dropped as detours:** a probe server outliving the gate; a fork per probe (the lander is Windows); importing the
  engine into the gate's own process (it would hold the engine for the whole run, unmetered); merging the six into one
  `Check` (it would put `schema-builds` and `specs` on the commit tier and end `--only ts-types`); CI caching mypy.

## Links (one commit each)
**Doors:** `gate.py`'s flags and every check's name, tier, `writes` and kept green stay: CI's jobs, both hooks,
`--only NAME`, `--changed` and `--staged` select what they select at BASE. A member's `reads` gain the host's code
(`kit.py::code`), or an edit to the host keeps a stale green. No doc or workflow names a moved def.

### 1. The gate's mypy owns its cache [row :1272]
- **Wrong:** the native pass shares `.mypy_cache/` with every ad-hoc run; the row reports the gate's next mypy then
  reading `gatehouse has no attribute doors` until the cache is cleared.
- **First, prove the premise:** at BASE on your box, a bare `mypy scripts`, then `gate.py --only mypy`: red, naming
  that line. If it is green, the poison is not reproduced on Linux: say so, land the decision all the same (two
  owners of one cache is the wrongness), and leave the row open with what you ran.
- **The decision:** both passes name their cache under this worktree's gate cache (`processes.py::tree_cache`, its
  first caller), one directory per platform, so the `foreign` asymmetry (:83) goes and a bare `mypy` can reach neither.
  `pyproject.toml` gains no `cache_dir`: a bare `mypy` keeps `.mypy_cache/`, which is then nobody's verdict.
- **Holders:** `python_tools.py:78–87`; `graph.py:246`; `processes.py:464–469` (docstring only); `.gitignore:67, 83`
  (both stay). `declared_extras.py:49–55` already refuses a CI cache of anything but the leg store: it stays.
- **Probe:** `git grep -c "\.mypy_cache" -- scripts` 2 → 0; `git grep -c tree_cache -- scripts/gatehouse` 0 → 2
  (`python_tools.py`'s import and call); the premise's two commands, green at the tip. Measure `gate.py --only mypy` cold and warm, BASE →
  tip. Say in the report that every clone's first gate after the landing runs mypy cold once, and that the desk's
  `.mypy_cache/{3.13,3.14,linux}` (221 MB) is left for the operator to delete.

### 2. Six probes answer from one process, each verdict its own [row :1280]
- **Wrong:** six interpreters import one engine. The schedule cannot say so: a `Check` is a verdict AND a process
  (`graph.py:105–144`, `_execute` :528), so six rows reserve six caps (945 MB) and six slots for one import's worth.
- **First, prove the premise:** per member at BASE, alone, three runs: wall, CPU-s and how much of each passes before
  its own work starts (`-X importtime`, or the member's imports timed bare). If the shared import is not the larger
  part of the six's CPU-s, the link is void: report the table, leave the row open with it, ship links 1 and 3.
- **The decision:** a check names the process that answers it. The six name one host; `schedule` starts it once, as
  one running unit (one group, one slot, one cap), with the asked members in the graph's order, and files each
  member's `Result` as its answer arrives, which releases its waiters (`tsc`, `doc-claims`, the engine readers).
  The host is one child of `kit.py::probe`'s kind: started by `sys.executable`, fed over a pipe, ended with the gate.
  - **The spawn door:** `processes.py::run` (:289–322) spawns AND waits, so no caller reads a child while it runs.
    Its opening (the group join :307–314, the Linux reaper `_Child` :193) becomes one def both `run` and the host
    use; `run` keeps its signature and every caller. Never a second spawner in `gatehouse/`.
  - A member's verdict, output, wall and CPU-s are its own; its `peak_mb` is `None`. The host's peak is judged
    once against its cap, and a peak past it reddens every verdict the host answered (provable only on the
    lander's Windows: no peak is read on Linux, and the cap is not Windows' yet. Say so, plant no fake).
  - **A rewrite ends the host.** `ts-types` rewrites `served_contract.py`, a module the host may hold imported. A
    member that printed `wrote` is red as today, and each member after it is answered by a fresh host or named
    unjudged: never green on a module read before the rewrite.
  - A member that raises or exits is that member's red; the others are still judged. `schema-builds` forces every
    model's rebuild (`engine_probes.py:73`): it runs after its readers, or you prove the rebuild inert for them.
  - No member waits on a producer outside the host (read at BASE: the only `writes` any of the six reads are another
    member's). Pin that beneath the derived edges, as `graph.py:509` pins playwright's.
- **Faithful means:** a break planted per member (a dangling handler row, a flagged refusal sentence, a model that
  cannot build, a stale generated file for each of the three regenerators) reddens that member alone with BASE's
  words, at BASE and at the tip; a green tip gate leaves `git status` clean. Report the table. Nothing committed.
- **Holders:** `engine_probes.py:1, 177–180`; `regenerators.py:1, 5, 7, 8`; `kit.py:114–121`; `graph.py:37, 46, 71–72,
  105–144, 223–225, 266–267, 289–297, 314–341, 512–557, 581–653, 661–668`; `processes.py:193–200, 289–322`; `tests/edges/test_gate.py:18`
  (`Result`, `over_cap`, `owed_readings`); `gate.py:162–171` where a `Result`'s reading moves.
- **Probe:** `git grep -cE "= probe\(" -- scripts/gatehouse` 8 → 2 (`help_imports`, `vendor_marks`); interpreters the
  seven start on a green gate, counted off the process table, 7 (read off the code, not run) → 2; `--staged` on a
  one-line `promptpotter/application` edit starts one for `ts-types` and `optimizer-schemas` where BASE starts two.
- **The cap:** the host's `mb` is its peak on your box × 1.25, with its date and instrument, `read_on=("linux",)`.
  Windows cannot be read in the cloud: there the row reserves 748 MB (the sum of the six undated Windows readings it
  replaces, labelled a reservation, never a reading), is never red, and `owed_readings` names the reading the lander
  owes. `help-imports` keeps 43 Windows. `mypy` keeps 570 Windows and gains its Linux line, as `journeys` has
  (`graph.py:376–378`). `git grep -c "read_on=" -- scripts/gatehouse/graph.py` 4 → 6.

### 3. The gate's cache holds only what a writer names [row :1315]
- **Wrong:** nothing says what `.gate_cache` holds. `clone_cache`'s docstring does (`processes.py:456–458`), and each
  writer spells its own entry, so a home whose writer was deleted stays on every clone that had it.
- **The decision:** the entries are named once, beside `clone_cache` and `tree_cache`, and the gate that holds the
  heavy lock (`gate.py:139–140`; a commit-tier gate never) removes every other entry of both caches before it
  schedules. An entry it cannot remove (Windows refuses one another handle holds) is named on stdout and left: never
  red, never silent. `legs/`'s own entries stay `offline_run.py::Stored`'s to evict.
- **Holders:** `processes.py:452–469`; `gate.py:139–141` (one call); the literals it names: `last_green.py:31, 105`,
  `processes.py:483`, `complexity_ledger.py:196, 1024` (Never touch: the table spells `surface-ledger` a second time,
  a Symptom), link 1's home.
- **Probe:** lay the desk's six entries, and a file under `legs/` and under `surface-ledger/`, in an empty cache;
  run `gate.py --only extras,mypy`: entries no writer names 6 → 0, the two laid files, `greens.json`, `gate.lock`
  and link 1's home standing. A `--staged` gate removes
  none. Rewrite the row's re-test to what holds.

## Owns
`scripts/gatehouse/engine_probes.py`, `graph.py`, `python_tools.py`, `regenerators.py`, `kit.py::probe`; by def:
`processes.py::clone_cache`, `tree_cache`, `GATE_CACHE` and the new table, `run` and `_Child` (link 2's one opening, nothing else of
them); `gate.py::main`'s one call and its
`Result` reads; `tests/edges/test_gate.py` where a moved def breaks it (no new fact: `tests/CLAUDE.md`'s three bars);
the three rows. **Shared files:**
- `docs/specs/code-debt-cleanup.md`: every chain edits its own rows; yours are `:1272–1274`, `:1280–1283`,
  `:1315–1317`, and `:1265–1269` only where a count you moved stales it ("23 checks").
- `scripts/build_optimizer_schemas.py` (`rewrite-kind` edits it) and `build_ts_types.py`: you call `main()`, edit nothing.
- `scripts/gatehouse/optimizer_plugin.py` is `rewrite-kind`'s, the one gatehouse file another chain holds (read in
  `rewrite-kind.md:114`, `knobs-model.md:130–131`, `window-c.md`: none names another).
**Never touch:** `scripts/offline_run.py`, `offline_world.py`, `gatehouse/optimizer_plugin.py`, `offline_legs.py`,
`complexity_ledger.py`, `build_ts_types.py`, `build_optimizer_schemas.py`, `last_green.py`; every other def of
`processes.py` (the meters, `held_mb`, the offline-run cap model); `.github/workflows/`, `.githooks/`, `pyproject.toml`,
`promptpotter/**`, `tests/` beside the one file. A link that needs one stops and names the def.

## Proof
- **Per link:** its probe and `gate.py --changed`; the surface ledger, none raised.
- **The cost, BASE → tip, on your box.** Take BASE's numbers in your own checkout BEFORE link 1 (a worktree has no
  `webapp/node_modules`, and `:1321` says its venv lacks the pinned extras), the tip's in the same checkout after
  link 3; `.gate_cache` and every mypy cache emptied before each cold run; the box otherwise idle; each number
  with its command and instrument:
  1. the cold full `gate.py`: wall, the summed check seconds, each check's `@start` and wall on the critical path;
  2. `gate.py --only` the seven, no kept green, three runs: wall, each member's wall and cpu/wall, summed CPU-s;
  3. `gate.py --only mypy`, cold and warm;
  4. `gate.py --staged` on a one-line `promptpotter/application` edit, with the checks it selected;
  5. peak resident set of the host, of `help-imports` and of `mypy`, beside the six BASE processes' peaks.
  The target of each is below BASE; no number is promised here.
- **At the tip:** the full gate green; `gate.py --against 529c5856a`: `equals-main` green, every key and `WORLD` unmoved.
- **Windows, owed to the lander, named in the report:** the host's commit-charge peak, mypy's first cold wall, and that
  the host starts and ends there (a pipe, no fork, no file another handle holds).

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- Linux caps are read by an instrument the gate does not hold: `Result.peak_mb` is `None` off Windows.
- 24 cap comments carry a Windows reading (`git grep -cE "# [0-9]+ Windows" -- scripts/gatehouse/graph.py`); two are
  dated (`surface-ledger` 12-04, `pytest` 12-10).
- `regenerators.py` is four one-line rows over `kit.py::probe`: after link 2 it may hold one (`vendor_marks`).
- `python_tools.py::pytest` drops and restores `metered.group` by hand around `compileall` (:39–43).
- The desk's `legs/walls.json` holds four names that are no leg (`offline-run`, `playwright`, `surface-ledger`,
  `vite-build`) and none of the seven, so `Walls.of` orders the seven as never timed. Cause unread.

## Next pass (by def)
1. **The lander's Windows readings** [none]: the host's cap becomes one measured line per platform.
2. **`help-imports` in the host** [none]: only if a pristine state is provable inside it; today its process is its fact.
3. **Each cache writer asks the table for its path** [none]: `complexity_ledger.py`'s two literals, after `knobs-model`.
4. **A Linux peak in the verdict line** [none]: `processes.py::close_group`, so `owed_readings` reads both platforms.

**Push:** `arc/gate-probes`. **Report** (`out/gate-probes-report`, ≤400 words): links +added/−deleted; each probe
before → after; **the measured gate cost before → after (Proof 1–5, with instrument)**; both premises' verdicts;
every cap old → new with platform, date and what is owed; keys unmoved; gate. Appendices (no limit): the premise and
planted-break tables, Rows, Symptoms.
