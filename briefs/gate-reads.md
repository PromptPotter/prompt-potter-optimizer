# gate-reads: a landing check is selected by the script it reads; pytest compiles what it reads; a cache writer asks the table

**BASE:** `4b0b7c78a` (origin/release/next). Every file:line was read at BASE. `common.md` binds you; where it differs,
this brief wins. Rows: `code-debt-cleanup.md:1524`, `:1529`, `:1323` and no other row of § 14.
**Keys:** none. No `promptpotter/` line moves (`git diff --shortstat <BASE> HEAD -- promptpotter` is empty: report the
`scripts/` +added/−deleted instead), so every behaviour key, the estimator, `WORLD` and the landing key are UNMOVED;
a move is a failed proof.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**THE GOAL (operator, standing):** CI + pytest + gate get CHEAPER overall. The desk's `gate.py --changed` on a
seven-chain stack ran all 31 checks: 1587 s wall, 3443 s of checks (12-10). A kept green must stay SOUND: every link
names the planted break that must still go red. **Decided, never proposed:** no xdist, no WSL gate.

## Why
- `graph.py::query` (:812–834) drops a landing check under `--changed` unless a changed path is under `scripts/`
  AND outside `_GATE` (:64, :830). `_GATE` holds `scripts/gatehouse/`, `last_green.py` and `processes.py`, which the
  legs run too, so an edit there leaves `journeys`, `optimizer-plugin` and `playwright` to the landing.
- `python_tools.py::pytest` compiles all of `scripts/` (:39) though its key reads only the suite's imports
  (`graph.py:367`): one tree, two answers (a kept green, a red rerun).
- Counts on the desk at BASE, by `graph.query` called with a one-path `Selection` (no gate run; checks SELECTED,
  kept and run unread): 35 `Check` rows, 31 `py`+`web`, 5 landing, 14 commit. A one-file edit selects:
  `promptpotter/domain/*.py` 20, `webapp/lib/*.ts` 11, `scripts/build_specs.py` 10, `scripts/gate.py` 8, a doc 5;
  `scripts/processes.py` 28, `gatehouse/kit.py` 28, `gatehouse/selection.py` 28, `last_green.py` 13,
  `gatehouse/offline_legs.py` 11, `gatehouse/e2e.py` 9, `offline_run.py` 15 (four landing checks).

## Where the plan is wrong
- **This chain makes no changed gate cheaper: say so in the report.** Its rows are soundness. Link 1's rule,
  simulated on the desk, moves the three small edits by nothing (20 → 20, 11 → 11, 10 → 10) and RAISES a hub edit:
  `processes.py` and `kit.py` 28 → 31, `last_green.py` 13 → 17, `offline_legs.py` 11 → 15, `e2e.py` 9 → 12 (each
  gains `journeys`, `optimizer-plugin`, `playwright`, and `vite-build` as playwright's builder). The cost the
  operator names lives where § Symptoms says; this chain measures it and files it.
- **Both rows' re-tests pass at BASE.** "An `offline_legs.py` (`processes.py`) edit selects offline-run": it does
  already, pulled as `served-values`' builder (`_with_builders` :785), building the walk entry alone (:371–373,
  :411–412; confirm). The fact that is false at BASE: the edit selects each landing check that reads it, 1 → 4.
- **"Kept by what it reads" is no reads-only rule.** Every landing check reads `ENGINE_RUNTIME` or `webapp/`
  (:385, :399, :428, :500): reads alone would run all four on every engine edit. The tier keeps its meaning
  (:120–123): the product is left to the landing, a script the check reads is not.
- **The Owns was short.** Row `:1524`'s second half is `python_tools.py::pytest` (:31–45) and `graph.py::_suite`
  (:95–97). Neither is fenced: `key-window` holds `gatehouse/layering.py` alone of the gatehouse.
- **"Each writer asks the table" has three fenced holders.** `"surface-ledger"` is `complexity_ledger.py:196, 1017`;
  `LEG_STORE` (`last_green.py:31`) is imported by `offline_run.py:51`, and `processes.py:469` spells `"legs"`
  because it cannot import `last_green`. Moving the def needs a re-export for a fenced importer: a shim, so cut.
  Link 3 closes `greens.json`, its lock and `gate.lock`; the row stays open on two homes.
- **Dropped as detours:** a pytest fact over `query` (a selection is no silent, unrecoverable loss: `tests/CLAUDE.md`'s
  three bars; the planted breaks are the proof); a `landing` flag per path; moving the table out of `processes.py`.

## Links (one commit each)
**Doors:** `gate.py`'s flags and every check's name, tier, `writes` and cap stay. `--staged`, `--only`,
`--platform-bound` and a full gate select what they select at BASE; only `--changed` moves. No doc names the rule
(`git grep -nE "graph\.py::query|_GATE\b" -- docs '*.md'` outside the ledger: 0).

### 1. A landing check is selected by the script it reads [rows :1524 first half, :1529]
- **Wrong:** "does the gate read it too" stands in for "does this check read it". Since `kit.py::code` (:26) every
  check names its own module and that module's imports, so the exemption guards nothing and hides the legs' readers.
- **The decision:** under `--changed` a landing check is kept by a changed `scripts/` path it reads; `_GATE` goes.
  The comment at :822–824 and the field's at :120–123 say the rule once. No row of `CHECKS` is edited.
- **Planted breaks (nothing committed), BASE and tip, each from a tree whose full gate is green:**
  1. a `raise` opening `gatehouse/e2e.py::playwright`: BASE `--changed` green, 9 checks, playwright absent (the lie);
     tip red at `playwright`;
  2. a break in `scripts/processes.py` that a default leg runs and the walk entry does not (name the def you
     chose; if none exists, say so and use `last_green.py::FULL`'s value): tip red at `journeys` or `offline-run`;
  3. a one-line `promptpotter/domain` edit: no `journeys`, `optimizer-plugin` or `playwright`, at BASE and tip;
  4. after a green tip `--changed` on a `last_green.py` edit, the same command again: the three keyed landing
     checks read `unchanged since green`; then edit the file once more: they rerun.
- **Holders:** `graph.py:64, 120–123, 812–834`. No test names `_GATE` or `query` (`git grep -c` over `tests`: 0).
- **Probe:** `git grep -c "_GATE\b" -- scripts/gatehouse/graph.py` 2 → 0; landing checks a `processes.py` edit
  selects 1 → 4, a `gatehouse/e2e.py` edit 0 → 2, a `gatehouse/layering.py` or `graph.py` edit 0 → 0, an
  `offline_run.py` edit 4 → 4; the Why table re-read on your box, BASE → tip, every row.

### 2. pytest compiles what its key reads [row :1524 second half]
- **Wrong:** the compile step (:39, there so the suite's cap never meters the compiler) walks 38 `scripts/*.py`;
  the suite's key reads 30 of them, `journeys`' 8. The 8 the suite never imports (`build_optimizer_schemas.py`,
  `build_release.py`, `build_ts_types.py`, `build_vendor_marks.py`, `gate.py`, `queue_then.py`, `smoke_wheel.py`,
  `sweep_worktrees.py`) redden a rerun and move no key.
- **The decision:** one list is both the row's `reads` and what the check compiles: the suite's own code moves
  beside `pytest` (`_suite` and `_JOURNEYS` leave `graph.py`), and `pytest` compiles `promptpotter` and that list's
  `scripts/` files. No list is passed in from `graph.py`. A syntax error in an unimported script is `ruff-check`'s
  (`reads=_TREE`, :251–261): prove that first; if ruff is green on it, the link is void, reported.
- **Planted breaks:** a syntax error in `scripts/queue_then.py`: BASE `--only pytest` red on a tree whose kept green
  says green; tip `pytest` green fresh and kept alike, `ruff-check` red, `--changed` selecting it. A syntax error in
  `scripts/build_specs.py` (the suite imports it): `pytest` selected and red, BASE and tip.
- **Holders:** `python_tools.py:11, 31–45`; `graph.py:90–97, 367, 399–406` (two rows' `run` and `reads`
  expressions: the one edit this chain makes inside `CHECKS`). The suite's cap (:366) is re-read, not moved.
- **Probe:** scripts compiled before `pytest` 38 → 30, before `journeys` 38 → 8 (count the list, not the code);
  `git grep -c "def _suite" -- scripts/gatehouse/graph.py` 1 → 0; `--only pytest` peak and wall, BASE → tip.

### 3. A cache writer asks the table for its home [row :1323, its owned part]
- **Wrong:** `CLONE_CACHE_HOMES` (`processes.py:469`) is a tuple of literals beside which each writer spells its
  own: `"greens.json"` at `last_green.py:105`, its lock derived at :125, `"gate.lock"` at `processes.py:524`. A
  writer renamed alone is pruned by the next heavy gate (`prune_caches` :490): a clone's greens gone, silently.
- **The decision:** each home is one name beside the table, as `MYPY_CACHE` (:465) is; the tables are built from
  the names, and a writer joins its cache with the name. A lock's name is derived by one def both the table's row
  and the locker use (`Walls` derives the same suffix at :426: fold it in if it is one edit).
- **Planted break:** rename the greens' home at its def: the writer and the keep-set move together, the old file is
  removed and named on stdout, a full gate re-records. At BASE the same rename at `last_green.py:105` alone has the
  heavy gate delete the fresh `greens.json` each run: show both.
- **Holders:** `processes.py:462–471, 496–497, 524`; `last_green.py:13, 105, 125`. `tests/edges/test_docker_host.py:106`
  and `test_measurement_archive.py:249` spell `gate.lock` under `tmp_path`: theirs, untouched.
- **Probe:** `git grep -cE '"greens\.json|"gate\.lock"' -- scripts` 3 lines (`last_green.py:105`, `processes.py:469, 524`)
  → 2, each at its def; left and named: `"legs"` 2 (`last_green.py:31`, `processes.py:469`), `"surface-ledger"` 3
  path lines (`complexity_ledger.py` 2, `processes.py` 1). After one heavy gate the clone cache holds only the
  table's entries. Cut the row to those two homes.

## Owns
`scripts/gatehouse/graph.py::query`, `_GATE`, `_suite`, `_JOURNEYS`, the `tier` comment; `python_tools.py::pytest`
and the moved list; `processes.py`'s cache-home names, both tables, `prune_caches`' read of them and
`queue_behind_siblings`' one path; `scripts/last_green.py::LastGreen.of_tree` and `record`; the three rows.
**Shared files:**
- `scripts/gatehouse/graph.py`: `definitions-open` adds ONE new `Check` row to `CHECKS` and one import of its new
  gatehouse module. The table's rows are not yours: you own `query` and the keep rule, and touch `CHECKS` only at
  `pytest`'s and `journeys`' `run`/`reads` (:363–370, :391–409). Its new row reads its module through `code`, so
  link 1's rule covers it with no edit from either side.
- `docs/specs/code-debt-cleanup.md`: every chain edits its own rows; yours are `:1323–1328`, `:1524–1528`,
  `:1529–1534`. `key-window` edits the file too.
- `scripts/processes.py`: you edit :462–471, :496–497 and :524 only.
**Never touch:** `scripts/offline_run.py`, `offline_world.py`, `complexity_ledger.py`, `gatehouse/layering.py`,
`maintenance/steps.py`, every generated file, and every path of `git diff --name-only 529c5856a origin/arc/window-c`
(87) and `git diff --name-only d49f21899 origin/arc/knobs-model-2` (12) (fetch first; of `scripts/` they hold the
four above and nothing else, read 12-10); every other def of `processes.py`; `.github/workflows/`, `.githooks/`,
`pyproject.toml`, `promptpotter/**`, `tests/**`. A link that needs one stops and names the def.

## Proof
- **Per link:** its probe, its planted breaks as a table (edit, command, BASE verdict, tip verdict), and
  `gate.py --changed`; the surface ledger, none raised.
- **What a small edit reruns, BASE → tip, on your box.** In one checkout, BASE's numbers BEFORE link 1 and the tip's
  after link 3. First a green full gate on the clean tree (one extra full gate at BASE: this brief over
  `common.md`). Then per edit, reverted after: a one-line edit to one file under `promptpotter/domain`, one under
  `webapp/`, `scripts/build_specs.py`, and the hubs `scripts/processes.py`, `scripts/last_green.py`,
  `scripts/gatehouse/e2e.py`. For each, `gate.py --changed` twice running: checks selected (the verdict line's
  count), `unchanged since green`, run (the difference), wall and summed check seconds, and the names that ran.
  Report the twelve rows. The three product edits may not select more at the tip than at BASE; a hub's rise is
  link 1's, named check by check.
- **At the tip:** the full gate green; `gate.py --against 4b0b7c78a` (a revision, never `/tmp/hb`): `equals-main`
  green, every key and `WORLD` unmoved.
- **Windows, owed to the lander:** nothing platform-bound is added; `query` is a function of paths. Say so.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- **Where the changed gate's cost is** (desk, BASE, selected): `processes.py`, `kit.py` and `selection.py` are each
  read by 28 of 31 checks, since `code` reads by file and every check module imports all three.
- Five checks read `_TREE` and so answer any path (`ruff-format`, `ruff-check`, `instruction-files`, `doc-claims`,
  `undiffable`); `surface-ledger` answered every sampled edit but the doc.
- Every engine edit pulls `offline-run` through `served-values`, an edit-tier reader of the legs (:413–421).
- A landing check's own facts select nothing that runs them: an edit to `tests/journeys/conftest.py` selects 8
  checks and no `journeys`, `webapp/e2e/walk/records.spec.ts` 10 and no `playwright`,
  `examples/optimizer-plugin/README.md` 16 and no `optimizer-plugin`.
- A check's `reads` repeat a path (`journeys` names `processes.py` four times): harmless, unowned.

## Next pass (by def)
1. **The hubs split by reader** [none]: `processes.py` (the meters, the spawn door, the caches, `Walls`),
   `kit.py`, `selection.py`, so a check module imports only what it runs. The one move here that lowers the count.
2. **A landing check's own facts select it** [operator's: what the tier leaves to the landing]: `tests/journeys/`,
   `webapp/e2e/`, the example's folder.
3. **`"legs"` and `"surface-ledger"` ask the table** [none]: `offline_run.py:51`, `complexity_ledger.py:196, 1017`,
   after `key-window`.
4. **The `_TREE` readers narrow** [none]: each names what it reads; table rows, after `definitions-open`.

**Push:** `arc/gate-reads`. **Report** (`out/gate-reads-report`, ≤400 words): links +added/−deleted; each probe
before → after; **the twelve-row rerun table, BASE → tip, with wall**; the planted breaks' verdicts; link 2's
ruff premise; what stays spelled twice and whose it is; keys unmoved; gate. Appendices (no limit): the selection
table per edit, Rows, Symptoms.
