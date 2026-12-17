# r18e: a step reads only its own files; every hashed default is stated; a home lands by the defs `land-data` runs

## House rules
**Model: Opus** (four links; link 1 moves the landing key). **BASE: `<BASE>`** = the sha
`git rev-parse origin/release/next` prints after a fresh fetch at claim, once WAITS-ON holds. At writing it was
`ebdc81ee4` (r14c; L `e3e6a5ea63811154`, `SERVED_CONTRACT` `5417ca6f05b258d0`). r16c lands on top of it before you
start, so every value below was read at `ebdc81ee4` and is a hint: recount each at `<BASE>`. Defs are the cite, lines a
hint. `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test function (lead, 2026-12-17).** The proof is the probes, every committed home walked by the defs
   `land-data` runs, `gate.py --changed` and the tip's `--against`.
   - Link 2 rewrites `test_step_homes.py`'s one function in place.
   - Link 4 rewrites one r05 fact in place and re-spells one fixture (§ Link 4, Tests).
2. **One fenced directory is lifted for you:** `tests/edges/step_homes/`. Link 2 adds a stamp to every home. Link 3
   adds archive files to the home at `<BASE>`'s key. No other byte of a home moves.
3. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`). Their lines ride your report, verbatim.
4. **`--against <BASE>` builds the base's legs itself.** You still add a worktree of `<BASE>`, for link 3's home and
   for the byte-identity probes of links 3 and 4.
5. Every generated file and `complexity_ledger.py::BASELINE` you regenerate by its script, never by hand. The lander
   regenerates each after the cherry-pick. The co-author line names the model you run as.

**Reading a grep below.** `git grep -c <pattern> <rev> -- <path>` prints `<rev>:<path>:N`, not a bare `N`. "Prints N"
means that line ends in `:N`, and "prints nothing" means no line at all.

**NOT LANDED** (any false: stop):
- `git grep -c "def schemas" <BASE> -- promptpotter/domain/kinds.py` prints 1.
- `git grep -c "def _pending" <BASE> -- promptpotter/application/maintenance/landing.py` prints 1.
- `git ls-tree -r --name-only <BASE> -- tests/edges/step_homes | grep -c landed-schema` prints 0.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r18e <BASE>`. If `origin/wip/r18e` exists, continue from it
(read `git log` and `git show` on it first). ENV as `common.md`. A home's paths run long: pass `-c core.longpaths=true`
on each git command, never set it in a config file. Push only `wip/r18e`, `arc/r18e` and `out/r18e-report`. Commit as
soon as your first edit compiles, push `wip/r18e` after every commit, and a `wip:` commit at least every ~20 minutes.
No xdist, no WSL gate, no paid call. **Each link ends:** its probes read, `python scripts/gate.py --changed` green, one
commit `type(scope): title` whose body names `r18e link N` (link 1 adds the step and L old → new), then
`git push origin HEAD:refs/heads/wip/r18e`.

**WAITS-ON: r16c landed whole** (content checks at `<BASE>`; any false: stop, build nothing):
- `git grep -c "def _wipe_campaigns" <BASE> -- promptpotter/application/maintenance/steps.py` prints 1.
- `git grep -c "FoldedLines(charge_book_fold, ChargeLine)" <BASE> -- promptpotter/infrastructure/data_root.py`
  prints 1.
- `git grep -c "unread_sends" <BASE> -- promptpotter/application/maintenance/steps.py` prints at least 1.

The first two greps already hold after r16c's link 1, so they cannot tell that link from a whole landing. The third
proves r16c's link 3 is there, and link 3 here needs it.

Why it waits:
- Link 4 rewrites `_wipe_cycles`' body and the defs r16c lifts out of it (`_refuse_jobs_in_flight`, `_banked_stops`,
  `_inner_tombstones`, `_bank_tombstones`).
- Link 3 routes r16c's link-3 step through one walker.
- Link 2 stamps the homes r16c adds.
- Row 4 is r16c's.
- Beside r16c, the two chains would share `steps.py` and `step_homes/` hunk by hunk, so you run after it. You edit
  neither `data_root.py` nor `file_kinds.py`. Once r16c has landed, every def it added is yours to edit.

**RUNS BESIDE.** The lead names the chains that run beside you.
- Any of them may append a step. The `STEPS` tail and every generated file are the lander's, who re-chains your
  step's `from`.
- A home another chain lands beside you carries no stamp. Your test fails it by name, and the lander stamps it (one
  file).
- A hunk of yours outside § The file set is a stop, named.

## ROOT IT CLOSES

**R18 · every file is one `KINDS` row with a decided fate; a step is pure and repeatable; a landing waits on nothing
it does not read** (`docs/specs/code-debt-cleanup.md` § R18). This chain closes rows 1, 2, 3 and 5.

**Row 4 rides r16c** (lead, 2026-12-17). `FoldedLines.model` is the line shape a file stores, and `CHARGES` declares
`FoldedLines(charge_book_fold, ChargeLine)`. WAITS-ON's second grep checks it, so R18 closes whole with your landing.

The header's deploy lines ("Unrun until the operator's first deploy") are not rows: leave them alone.

| Row | Link | Root (the ledger's words) | Re-test |
|---|---|---|---|
| 3 | 1 | one schema generator for every hashed part | a factory default moved on a member model moves the landing key |
| 5 | 2 | one route lands a home, the plan `land-data` runs | `land-data` on a copy of every committed step home lands |
| 1 | 3 | the cold tier is a `KINDS` row a step reaches like the warm one | a step home holding a cold archive file walks its rows to the shape the warm ones reach |
| 2 | 4 | a step is pure, spelling the shape it reads, never a live model's | `git grep -c "model_validate"` over each step's body prints nothing, and every step home lands |

**Decided before you (never reopen):**
- No backward compatibility.
- Data migrates at the landing, one step per key move. A step drops what it cannot translate and never holds a
  landing (operator, 2026-12-17: "fine if any data is gone, clean beautiful codebase").
- Row 5's root is one route: `test_step_homes` lands a home by the defs `land-data` runs, never a new test beside the
  old one.
- Row 3's root is one generator for every hashed part.
- **Old operator forks are dropped, never carried** (lead, 2026-12-17, D1). r05's step drops every operator fork whose
  minted start holds a part only a lay proves, filed or not (§ Link 4, r05).

## Decided by the planner (rule-settled; build it)
1. **Row 3: one def, `_hashed(shape)`, runs every hashed part through `_FactoryDefaults`, and a clock states no
   default.**
   - Run through every hashed part as it stands, `_FactoryDefaults` makes the key differ between two builds. The
     factory of every record's `timestamp` is `shared/clock.py::utcnow_iso`. At `ebdc81ee4` that is ten
     `Field(default_factory=utcnow_iso)`: `command_events.py` ×3, `records/__init__.py`, `records/money.py` ×6.
   - So a factory that *is* `utcnow_iso` (by identity) states no default, as pydantic's own generator does for every
     factory. Every other factory that takes no data is stated by its value.
   - Why identity and not the name:
     - a rename of the clock moves no key;
     - a field moving to or from the clock still moves the key, because a constant default is stated;
     - the change stays inside `build_specs.py`, with no edit to the clock or to any record model.
   - **Residual, named:** a model factory that nests a clock field would hash "now". Link 1's two-build probe stops on
     it.
   - `KindTable.schemas()` and its cache go; `_hashed` reads `KindTable.registered()`.
2. **Row 5: every home carries its landed stamp, and the test runs the defs `land` runs.**
   - Unstamped, `land-data` reads no key, so no step walks and the plan reads the old shapes (§ trialled).
   - `land` runs this pair twice: walk the steps, then read the plan, once on the clone and once on the root. The pair
     becomes one def, which the test calls.
   - The test does not call `land()` whole, for two reasons. First, it costs twice today's test time (§ trialled),
     and today's test already takes 1.90 s of `tests/CLAUDE.md`'s 2 s budget. Second, `land()` adds only the clone,
     the live-writer refusal and the stamp write around that same pair.
3. **Row 1: one door, one walker, one home.**
   - `StepTree.lines`/`write_lines` read and write a gzip line file, through the one gzip spelling `_encode_cold`
     also uses.
   - One walker passes every filed pipeline map, cold rows included, to the mend a step gives it.
   - A home at `<BASE>`'s key holds a compacted archive, so the next step that reshapes a cold-held key bites on it.
     Today no step has ever had to: `scoring.py::UNREAD_PIPELINE_KEYS`, the keys compaction moves, is unchanged
     since September 2026.
4. **Row 2: the line runs through the import list of `steps.py`** (link 4, the rule). Each live use takes one of
   three arms:
   - (a) a check only today's code can run moves to the landing's plan, which reads today's shapes;
   - (b) a computation is spelled in raw keys or frozen literals, as the code at that key held it;
   - (c) what raw keys cannot settle is dropped (a CACHE file) or has its cycle wiped (a run's file), counted. r05's
     operator forks are the one arm (c) site the lead decided (D1).
5. **Not in scope; report each as a Symptom:**
   - `data_root.py::_DEFINITION` and `_ORIGIN` hash an open dict, so a reshape of a definition or origin layer moves
     no key and the landing's plan never refuses one. More than one edit, and no row.
   - The cold row hashes `PIPELINE_ROW` whole, though it stores four keys. Harmless: every `PIPELINE_ROW` move also
     moves `archive cells`, so no landing waits on it alone.

## The file set (by def; recount each at `<BASE>`)
- **Link 1:**
  - `scripts/build_specs.py`: a new `_hashed`; `_FactoryDefaults`, `_schema`, `member_models`, `report_models`,
    `panel_models`, `command_models`, `kind_tables`, and `landing_key_table`'s docstring.
  - `promptpotter/domain/kinds.py`: `KindTable.schemas`, `_schemas`.
  - Docstring cites of `build_specs` defs at `kinds.py`, `connectors/protocol.py` and `infrastructure/landed.py`:
    re-point only those that name `schemas`.
  - `steps.py`: one empty `Step` at the tail.
  - Generated: `infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`.
- **Link 2:**
  - `promptpotter/application/maintenance/landing.py`: `_pending` becomes `pending_steps`; a new `walked_and_read`;
    `walk_steps` becomes `_walk_steps`; plus `_proof`, `land` and `reset_refusal`.
  - `tests/edges/test_step_homes.py`.
  - `tests/edges/step_homes/*/jobs/.landed-schema`: new, one per home.
  - `tests/CLAUDE.md` § Step homes.
- **Link 3:**
  - `promptpotter/infrastructure/store/io.py`: one new gzip-lines def, level 6, `mtime=0`.
  - `measurement_archive.py::_encode_cold`: calls that def.
  - `promptpotter/application/maintenance/migration.py`: `StepTree.lines` and `StepTree.write_lines`.
  - `steps.py`: a new `_mend_pipelines`; `_outer_rows_carry_their_inner_bill`; r16c's link-3 step that walks archive
    cells and ledger `sample_scored` lines (find it with
    `git grep -n "unread_sends" -- promptpotter/application/maintenance/steps.py`).
  - `tests/edges/step_homes/<BASE's key>/`: the archive files.
- **Link 4:**
  - `steps.py`: its import block and every def in the census below.
  - `landing.py::plan_landing` and one new `_why` beside `_shadow_why`: arm (a)'s config-key check.
  - `migration.py::StepTree`: its `install_datasets_root` field and parameter go, at every holder:
    `landing.py::_walk_steps`, `test_fork_mint_step.py` (×2), `test_landing_steps.py::_tree`.
  - `tests/edges/test_fork_mint_step.py`:
    - the `forked` fixture, `_as_r05_found_it` and `_R05_DRAWN`;
    - the setup of `test_the_step_refuses_a_job_live_on_a_fork_it_wipes`;
    - `test_forks_the_leaving_code_minted_mint_as_todays_door_mints_their_ask_and_lay_as_they_ran`, rewritten in
      place;
    - the imports these alone use.
- **Read-only:**
  - `data_root.py`, `file_kinds.py`, `archive_maintenance.py`, every domain model.
  - The holdout: `tests/journeys/`, `scripts/offline_run.py`, `offline_world.py`, `leg_store.py`, `gatehouse/`,
    `gate.py`. A scratch run of `offline_run.py` (link 3) is never committed.

## Symptoms at BASE (report each verbatim, fixed or not)
- **Fixed by link 4:** `test_fork_mint_step.py::_as_r05_found_it` writes r05's leaving shape through today's
  `LaidSpan`, `PipelineParams`, `lay_nodes` and `CycleStart`. A test's setup carries the impurity row 2 removes from
  the steps.
- **Fixed by link 4:** `_keyed_as_derived` was the only check that a filed config sits under the key its chain derives
  to. `MeasurementArchive.config` and `_built_index` read by key alone, so a derivation drift would strand paid cells
  silently. The check moves to the plan.
- **Not fixed: help text.** `cli/main.py`'s `compact-archive` help says it moves "`hit`/`scored`/`objective` plus
  pipeline_data's `reasoning_trace`, `result_ranking`, `final_ranking` and `total_time`". `_compacted` moves
  `UNREAD_PIPELINE_KEYS`: `reasoning_trace`, `total_time`, `turns`, `step_phases`. One edit, in a file outside your
  set.
- **Not fixed: test budget.** The step-homes test takes 1.90 s of `tests/CLAUDE.md`'s 2 s budget at `ebdc81ee4`, and
  every home adds to it. Link 2 keeps its cost and does not fix this. Print its time at `<BASE>` and at the tip.
- **Not fixed, out of scope:** § Decided 5's two items.

## The keys
- **L moves once, at link 1:** one empty step from `<BASE>`'s key.
  - The planner's trial at `ebdc81ee4`, in-process, with no file edited: `e3e6a5ea63811154` → `3dbe09c485e549af`.
    That is the same key in one process and in two fresh ones (`PYTHONHASHSEED` 1 and 777).
  - Parts moved: `kinds` 14 of 83 (archive sample_fold, charges, check-in manifest, command log, cycle export, cycle
    ledger, draft, draft export, draft ledger, judge_reuse, model catalogue, optimizer manifest, optimizer_reuse,
    workspace ledger); `commands` 8 of 43 (edit-draft-campaign, fork-cycle, head-to-head, mint-campaign,
    resolve-origin, start-checkin, submit-arms, verify-candidate); `tables` 2 of 3 (record, state).
  - Unmoved: `members` 0 of 30, `reports` 0 of 1, `panels` 0 of 3.
  - `charges` moved at `ebdc81ee4` only because it hashed `Money`. Hashed as r16c's `ChargeLine`, it reads
    `f323e772edff9350` under both generators. So expect `charges` unmoved at `<BASE>`.
  - r16c changes these numbers. Re-measure at `<BASE>`.
- **P, T and B unmoved:**
  - P: `build_ts_types.py` does not read `build_specs.py`.
  - T: `python scripts/offline_run.py --digests` is line-equal at `<BASE>` and at the tip.
  - B: no leg reads a step.
  - Any mover stops the link, named.
- **At the tip, once:** `python scripts/gate.py --against <BASE>`. Every leg reads `UNMOVED`.

## What the planner trialled (at `ebdc81ee4`, a scratch worktree, nothing committed)
- **Row 5, the CLI route.** `land-data --dry-run --json` on a plain copy of each committed home: all six refuse, exit 3.
  - `2a9d18bc`, `4bfc9499`, `a0c717d2`, `fe2f576b`: "a run's file does not load".
  - `437e5045`: "a box log line does not load".
  - `88d7a519`: "a survivor does not load".
  - None of the six homes holds `jobs/.landed-schema` (35 files in all).
  - With a stamp at each home's own key, all six land (exit 0).
- **Row 5, the full landing.** Stamped copies under `holding_landing` with `land(writes=True)`:
  - every refusal `None`;
  - walked 5/27/7/17/23/3 steps, of which 1/9/1/10/1/1 counted;
  - re-stamped at the home's key and landed again: nothing counted and no byte moved, on all six.
  - `git check-ignore` on a home's `jobs/.landed-schema` and on `measurements/cold/*.jsonl.gz` prints nothing.
- **Row 5, the cost**, for six homes in one process on the desk:

  | Route | Time |
  |---|---|
  | today's (walk, plan, walk) | 3.90 s |
  | walk then plan, twice | 3.96 s |
  | `land(writes=True)` twice | 8.08 s |
  | `land(writes=False)` once | 3.23 s |
  | pytest's call of today's test | 1.90 s |

- **Row 3:**
  - The same harness built with the default generator reproduces `e3e6a5ea63811154` exactly: a check of the method.
  - Every part run through `_FactoryDefaults` as it stands: unstable across two builds, every difference a
    `timestamp` default.
  - Census of factories: `list` 1510, `dict` 1275, `utcnow_iso` 918, and 14 model factories (`PipelineParams`,
    `IndividualLineage`, `NodeCall`, `ConfigOverrides`, `Budget`, `TokenAccount`, …). Each of those 14 gave equal
    values on two calls.
  - With `utcnow_iso` stating no default: stable, and no `PydanticJsonSchemaWarning`.
- **Row 4, for r16c's record:**
  - With `CHARGES` hashed as `ChargeLine`, `charges` reads `f323e772edff9350` under both generators.
  - `ChargeLine`'s schema names neither `SpendRollup` nor `Money`; today's names `SpendRollup`.
- **Row 1:**
  - No `StepTree` method reads gzip.
  - No committed home holds an archive file.
  - `_compacted` moves only `UNREAD_PIPELINE_KEYS`, and only off `panel` rows.
  - `PipelineData.wire()` writes a key only where it says something, so a cold `pd` holds those keys alone.
- **D1 on home `437e5045`**, a scratch edit of `_fork_asks_are_starts` (the drop classified in its first loop; the
  filed branch translated raw):

  | Measure | Base | D1 |
  |---|---|---|
  | steps walked, counted | 27, 9 | 27, 9 |
  | r05 cycles wiped | 2: `0de65a81` (a), `994b9b45` (c) | 6: those two, plus `31350d97` (pick), `3a3ee875` (prompt), `65d59aec` (valued), `82b8b51d` (on_pick), each "its start holds what only a lay proves" |
  | `cycle_minted` lines carried | 6 | 2 |
  | operator mints translated | 5 | 1 (the filed rewind `0f8308be`) |
  | root, rebase or divergence mints translated | 1 | 1 |
  | tombstones filed | 2 | 6 |
  | active pointers moved | 1 | 1 |

  - A second landing counted nothing and moved no byte.
  - `diff -r` of the two landed copies, less the walk's writes and locks, shows exactly two things: the four forks'
    trees under `projects/default/campaigns/justlogic.d234__ba4430/cycles/`, and
    `projects/default/.workspace/events.jsonl`.
  - `test_step_homes.py` stays green, with no unbitten translator. `test_the_step_refuses_a_job_live_on_a_fork_it_wipes`
    stays green.
  - The r05 lay fact goes red, by design.

## Census (re-run at `<BASE>` before link 4; the rule decides, this list is a hint)
At `ebdc81ee4` (plus r16c's defs, read from its brief), each step's translator reaches these live names, directly or
through its helpers:

| Step (leaves → enters) | Live names it reaches |
|---|---|
| `_jobs_are_box_lines` (c88d15d3 → 547f0284) | `producer_alive`: a probe, stays |
| `_sends_name_their_arm` → `_origins_leave_the_form_to_the_scorer` (8c7e1a0b → 125c9866) | `origin_layer`, `ORIGIN_FILE`, `tenant_dataset` (→ `definition_chain`, which lays `[install_root, leaf]`), `read_dataset_definition`, `held_form` (→ `load_dataset_campaign_config` with the config model's own defaults, `exclude_nodes` among them; `reply_form(scoring_matcher(config))`, today's matcher registry, reshaped at `4ee6f5610`; `_scored_node` through `declared_pipelines`, `DEFAULT_PIPELINE`, `PHASE_PIPELINES`), `REPLY_FORM_FIELD` |
| `_cells_state_how_their_reply_was_asked` / `_asked_slot` (125c9866 → c7125c2e) | `NodeCall.model_validate`, `reply_slot`, `NodeOutputSchema`, `is_error_result`, `ArchiveFile` |
| `_filed_codes` (55b5506b → ef3160c3) | `FILED_STATUS` |
| `_fork_asks_are_starts` (3a8fc964 → 03f23c97) | through `_MintedCycle`: `CycleHop`; through `_start_as_asked`: `LaidSpan`, `PipelineRead`, `ResolvedRunRecord`, `lay_nodes`, dumps; through `_wipe_cycles` and r16c's lifted defs: `RECORDS.parse`, `BankedStop.of` (→ `phases.py::stop_reason_outcome`, `STOP_REASON_INFO`), `TombstoneRecord.banking`/`model_validate`/`model_dump`, `hop.model_dump`, `model_dump_json`, `inner_tree_owner`, `Subject` |
| `_params_are_one_map` → `_keyed_as_derived` (2fe054c2 → dafe3830) | `TypeAdapter(NodeChain).validate_python`, `config_key` |
| `_campaigns_lie_with_their_asker` (88d7a519 → 0502274c) | through `_Placing`/`_asked_by`: `CycleHop`, `CyclePath`; through `_readdressed`: `Subject.parse`/`below`/`of`, `SUBJECT_ARITY`; through `_place_spellings`: `INSTALL_KINDS`/`ACCOUNT_KINDS`, each row's name, fate and patterns |
| r10c's three steps → `_reply_filed` (4b04b9f5 → … → e1c020f8) | `offered_paths` |
| `_exports_count_their_unpriced_parts` → `_export_spans` (4bfc9499 → 6c6b8602) | `CycleHop`, `inner_tree_dir` |
| `_outer_rows_carry_their_inner_bill` → `_inner_candidates` (6c6b8602 → 2a9d18bc) | `inner_tree_dir`/`inner_tree_owner` |
| `_null_levels_say_why` (35af7c5f → e3e6a5ea) | `_MintedCycle`, `_dropped` (`inner_tree_owner`), `_wipe_cycles` |
| r16c's `_unread_replays_drop_their_campaigns` (its own key) | `inner_tree_owner`; through `_wipe_campaigns`: `TombstoneRecord`, `Subject`, `hop.model_dump` |

- **Already reshaped by a later key** (the row's minimum):
  - `_start_as_asked`'s records: by r19c's `_rosters_filed_whole` and `_launches_file_what_they_ran`, r21's
    `_params_are_one_map` and r24h's `_param_rows_state_no_stated`. r19c hit this on home `437e5045`.
  - `_wipe_cycles`' `run_phase`: by r16e2 link 1's `_stops_file_what_they_read`.
  - `_asked_slot`'s `NodeCall`: r21 added the closed-contract validator after it.
  - `_origins_…`: today's matcher registry (`4ee6f5610`) and dataset readers (`184fae1f3`, `170973ed2`, others)
    changed after the step.
- **Impure, but not yet reshaped:** every other row of the table. The root covers them too.
- **Walked by no committed home.** `_origins_…`, `_asked_slot` and `_filed_codes` lie before the oldest home
  (`437e5045`); `_jobs_are_box_lines` does too, but it does not change. The box sits at v0.9.1's key `f61d4c93`, so
  its next deploy is the first walk of these frozen copies. Only their facts, link 4's probe 3 and the lander's box
  diff prove them.

## Link 1 [L]: one generator states every hashed default (row 3)
1. **`build_specs.py`.**
   - A new `_hashed(shape)`: the schema of a `TypeAdapter`, a model class or a `KindTable` through `_FactoryDefaults`.
     A kind table's schema is `{kind: model.model_json_schema(schema_generator=_FactoryDefaults) for kind, model in
     table.registered().items()}`.
   - Every hashed part calls it: `_schema` (an `Opaque` stays `None`), `member_models`, `report_models`,
     `panel_models`, `command_models` (payload and answer) and `kind_tables`.
   - `_FactoryDefaults.get_default_value`:
     - where `schema["default_factory"] is utcnow_iso`, it returns `NoDefault` (`pydantic.json_schema`);
     - any other factory that takes no data is stated by its value, as now.
   - The docstrings of `_FactoryDefaults`, `_hashed` and `landing_key_table` say every hashed part runs through it,
     and the clock states no default, why, and the residual. `openapi`/`asyncapi` hash nothing: leave them.
2. **`kinds.py`:** delete `KindTable.schemas` and its `_schemas` cache, and re-point its docstring cite.
3. **The step:** `Step("<BASE's key>", "<new key>", "r18e: every hashed default is stated by its value, a clock's by
   none: no file's shape")` at the tail, with no translator.
4. Regenerate the generated files and `BASELINE` by their scripts.

**Probes** (before → after):
1. **Stable.** `python scripts/build_specs.py` twice; after the second run, `git status --short` prints nothing new.
   Then once more under another `PYTHONHASHSEED`: the same key.
2. **Movers.** Print `landing_key_table` per part at `<BASE>` and at the tip, and list every name that moved. Diff
   **every** moved schema: only `default` keys may differ. Any other difference stops the link, named.
3. **Row 3's re-test, on a member model** (throwaways, never committed). The trial found no factory default on any
   of the 30 member models.
   - Give one shipped member's knob model a field `probe: list[str] = Field(default_factory=list)` and rebuild; then
     make the factory `lambda: ["probe"]` and rebuild.
   - At the tip, the second build moves `members.<that member>` and the key. At `<BASE>`, the second build moves
     neither.
   - Do the same once on a `default_factory=list` field the `kinds` part reaches.
   - Revert, and print all four keys.
4. `git grep -n "\.schemas()" -- promptpotter scripts tests docs` prints nothing.
5. **One generator.** `git grep -n "model_json_schema\|json_schema(" -- scripts/build_specs.py` prints lines in
   `_hashed`, `openapi` and `asyncapi` only.

**Stop-if:**
- the key differs between two builds (a second clock, or a model factory nesting one);
- a moved schema differs in more than `default` keys;
- a `PydanticJsonSchemaWarning`;
- a factory that raises when called.

## Link 2 [none]: a home lands by the defs `land-data` runs (row 5)
1. **Stamps.** Write `jobs/.landed-schema` into every directory `tests/edges/step_homes/*` holds at `<BASE>`:
   - it is the file `apply_landing` writes, `filed_json(LandedStamp(key=<the directory's name>, version=…, at=…,
     said=()))`;
   - `version` is `pyproject.toml`'s at the commit that added the home, and `at` is that commit's ISO time with `Z`
     (`git log --diff-filter=A --format="%h %cI" -- <home> | tail -1`);
   - write each with a throwaway script calling those defs, never by hand.
2. **`landing.py`:**
   - `_pending` becomes `pending_steps`, read by `land`, `reset_refusal` and the test.
   - A new `walked_and_read(root, walk, *, reset, dropped=None) -> Landing` walks the steps and, unrefused, returns
     `_reset_counts(plan_landing(root, reset=reset), dropped)._replace(migrated=walked.migrated)`.
   - `_proof` (on the clone) and `land` (on the root, an empty walk included) call it.
   - `walk_steps` becomes `_walk_steps`, since nothing outside calls it any more.
   - Re-point the docstrings.
3. **`test_step_homes.py`:** one function, ≤ 60 lines, and still a walk-twice fact.
   - Each home is copied as now and ordered by its stamped key.
   - `landed_as_stamped(jobs_dir(…))` must hold `key == home.name`; a home with no stamp fails, named.
   - `walk = pending_steps(root)`.
   - Under the deploy lock, `once = walked_and_read(root, walk, reset=False)`: refused is `None`, and the bites come
     from `zip(walk, once.migrated)`.
   - `again = walked_and_read(root, walk, reset=False)` counts nothing and moves no byte but `_WALK_WRITES`.
   - The docstring cites `landing.py::pending_steps` and `walked_and_read`.
4. **`tests/CLAUDE.md` § Step homes:**
   - A home carries the stamp a landing writes, at its own key.
   - `edges/test_step_homes.py` lands it by `pending_steps` and `walked_and_read`, the defs `land-data` runs.
   - A home with no stamp fails by name.
   - A step that reshapes a key the archive's cold tier holds bites on the home holding a cold file (link 3).

**Probes** (before → after):
1. **Row 5's re-test, by hand, printed verbatim.**
   - For each home, a copy with `PROMPTPOTTER_HOME` pointed at it: `python -m promptpotter land-data --dry-run
     --json`, then `python -m promptpotter land-data`.
   - At the tip both exit 0 and say each step's line.
   - At `<BASE>` (no stamps) each refuses, as § trialled.
2. **Cost.** The test's call time (`--durations=1`) at `<BASE>` and at the tip. More than 10% above `<BASE>`'s: report
   it with the cut, and never trim the walk.
3. **A missing stamp** (a throwaway: delete one stamp): the test fails naming that home. Restore it.
4. `git grep -n "def _pending\|_pending(root\|walk_steps" -- promptpotter tests docs scripts` finds only `landing.py`'s
   `_walk_steps`.

**Stop-if:**
- a stamped home refuses under `land-data`;
- the walk over `()` reads the tree or writes a stamp.

## Link 3 [none]: the cold tier is a row a step reaches like the warm one (row 1)
1. **One gzip spelling.** `store/io.py` gains one def that compresses a line file's text at level 6 with `mtime=0`.
   `measurement_archive.py::_encode_cold` and `StepTree.write_lines` both call it. `mtime=0` makes a clone's walk and
   the root's write the same bytes, and no reader reads a gzip mtime.
2. **`migration.py`:** `StepTree.lines(path)` and `write_lines(path, rows)` read and write gzip where the path ends in
   `.gz`. Check that what you write loads by `decode_cold`.
3. **`steps.py`:** one walker, `_mend_pipelines(tree, mend)`.
   - It visits every filed pipeline map: archive cells rows' `pipeline_data`, archive cold rows' `pd` (glob
     `archive_glob(ArchiveFile.COLD)` under `Scope.ARCHIVE_HOME.prefixes`), and ledger `sample_scored` lines'
     `result.pipeline_data`.
   - It hands `mend` the map, the ledger path (`None` in the archive) and the tier's name, and writes a file only
     where a mend moved.
   - `_outer_rows_carry_their_inner_bill` and r16c's link-3 step walk through it.
     - Their mends find no `cell_report` or bill key in a cold row.
     - r16c's mend also counts the rows it leaves at `None`. It counts on the cells and ledger tiers only, so no cold
       row is counted a second time.
   - Whole-row mends (`_adopted_reads_named`, `_cells_state_how_their_reply_was_asked`) stay on cells: no cold row
     holds a row field.
4. **The home**, at `tests/edges/step_homes/<BASE's key>/`. Add to it if a sibling left one there.
   - In a worktree of `<BASE>`, run `python scripts/offline_run.py --optimizer potter` into a scratch home, and take a
     leg's data root.
   - On that root: `python -m promptpotter compact-archive compact` (dry), then `--apply`. Print both.
   - Trim to the smallest tree the walker reads and `land-data`'s plan proves:
     - the archive's index;
     - one config;
     - one cells file and its cold file;
     - one cycle ledger holding a `sample_scored` line, beside its `campaign.json`;
     - the stamp at `<BASE>`'s key.
   - Name the file count and bytes in the commit body.

**Probes** (before → after):
1. **Row 1's re-test** (a throwaway step, never committed): its mend renames `total_time` to `total_time_probe` in
   each map holding it.
   - Walk it with `translated(StepTree(…), (probe,))` over a copy of the home. It counts on the cells tier and on the
     cold tier, each.
   - `gzip -dc` on the cold file shows `total_time_probe`.
   - A second walk counts nothing and moves no byte.
   - At `<BASE>` the same step counts nothing in cold. Print both.
2. **Byte identity.** Land a stamped copy of every home with `land-data`, once under `<BASE>`'s code (plus link 2's
   stamps) and once under this link's.
   - `diff -r`, excluding the walk's own writes (`test_step_homes.py::_WALK_WRITES`: the landed stamp, `.stamp`, the
     deploy lock) and every `*.lock`, prints nothing.
   - Compare the two stamps' `said` lines apart from the diff: equal here.
3. `test_step_homes.py` green, the new home loaded.

**Stop-if:**
- `compact` moves nothing on every leg's root;
- `compact` refuses the leg root as an install-owned archive with no host identity
  (`archive_maintenance.py::_refuse_unowned_home`);
- a cold file a step writes fails `decode_cold`;
- probe 2 differs.

## Link 4 [none]: a step reads only its own files (row 2)
**The rule** (`steps.py`'s module docstring says it, in one sentence).
- **A step may import only:**
  - the stdlib and `migration.py`;
  - names of one place and file primitives: `config/paths.py`, `store/io.py`, `data_root.py::CHARGES.patterns` and
    `archive_glob`, `file_kinds.py`'s `Fate`/`Scope`, `measurement_archive.py::ArchiveFile`;
  - the lock probes `io.py::probe_lock` and `holders.py::producer_alive`;
  - `clock.py::epoch_seconds`, `hashing.py::stable_hash`, and `shared/errors.py`'s exception classes.
- **It imports nothing else:**
  - nothing from `promptpotter.domain` and no `pydantic`;
  - no `application` module but `migration.py`;
  - no reader (`store/dataset_access.py`, `ORIGIN_FILE` included) and no layout derivation (`store/layout.py`);
  - no table of today's: `FILED_STATUS`, `is_error_result`, `INSTALL_KINDS`/`ACCOUNT_KINDS`, `STOP_REASON_INFO`.
- **A domain constant a step reads is frozen** in `steps.py` as the literal it held at the key the step leaves, named
  for that shape: `INNER_TREES_DIR`, `PROJECTS_DIR`, `ID_COMPONENT_RE`, `REPLY_FORM_FIELD`, `SUBJECT_ARITY`,
  `ORIGIN_FILE`.
  - The precedent is `_WORKSPACES` and `_SHIPPED_KINDS`.
  - A frozen name never contains the live name, so the zero probe stays exact.
  - Print each frozen table with a throwaway at its commit; never type it.
- **No removed check vanishes silently.** Each becomes a check in the plan, a frozen spelling, or a counted drop.
- **Read the code a step mirrors** with `git show <the step's commit>:<path>`. Find the commit with
  `git log -S "<the step's def>" --format=%h -- promptpotter/application/maintenance/steps.py | tail -1`.

**Arm (a): a check only today's code can run moves to the plan.**
- `_keyed_as_derived` keeps its raw half: the stored `config_key` against the key its file is filed under, which
  refuses as now. Its derived half (`config_key` over `NodeChain`) goes from the step.
- `landing.py` gains it beside `_shadow_why`:
  - `plan_landing` checks each `archive config` file, the row in `data_root.py::ARCHIVE_KINDS`;
  - a config whose `node_configs` today's `config_key` does not derive to its filename key is unloadable;
  - its CACHE fate drops it, named in the landing's caches, per 12-17.
- The plan reads today's shapes, so this reader may use today's models.

**Arm (b): a computation is spelled in raw keys or frozen literals.**
- `_filed_codes`:
  - freeze the code → status map `shared/errors.py::FILED_STATUS` held at the key the step enters, as one literal;
  - both the refusal and the named carry stay, read off that map;
  - re-point their words to it: the `did` line's "a {today} today" and the refusal's "add it to `Retired{filed}`" now
    name the frozen map, not `shared/errors.py`;
  - report the map's size.
- `_asked_slot`: `reply_slot`/`answers_in_json` over the raw call's `answer_fields`, `output_schema` and the schema
  toggle. All three refusals stay:
  - no config;
  - "its last call does not read", which the raw spelling keeps for an empty chain or a last call that is no dict;
  - one slot only on a backend's schema.
- `is_error_result` becomes `result.get("error_category") is not None`.
- `_MintedCycle`'s hop, `_Placing`/`_asked_by` (`CycleHop`, `CyclePath`), `_export_spans`, `_inner_candidates` and
  `_dropped` (`inner_tree_dir`/`inner_tree_owner`) spell the hop and the inner path raw.
- **The wipe helpers write raw lines.** `_wipe_cycles`, `_banked_stops`, `_inner_tombstones`, `_bank_tombstones` and
  r16c's `_wipe_campaigns` path write their tombstones and banked stops as dicts, and read `run_phase` raw.
  - They run at three keys: `_fork_asks_are_starts` (enters `03f23c97`), `_null_levels_say_why` → `_dropped` (enters
    `e3e6a5ea`) and r16c's `_unread_replays_drop_their_campaigns`.
  - One shape holds at all three. Between `f57e41520` and `ebdc81ee4`, no commit touched `records/workspace.py`,
    `records/run_phase.py`, `records/__init__.py` or `cycle_paths.py` (each checked alone), and r16c touches none of
    them. Re-check that range up to `<BASE>`.
  - `BankedStop.of` reads `phases.py::stop_reason_outcome`. Freeze the set of non-success stop reasons as one literal.
    `STOP_REASON_INFO`'s entries are equal at `f57e41520` and `ebdc81ee4`; re-check at r16c's key.
- `_readdressed`: the subject's `:` spelling at 88d7a519's code.
- `_place_spellings`: freeze its `(name, fate, patterns)` list for `INSTALL_KINDS` and `ACCOUNT_KINDS` at
  `818388667`'s code.
- `_reply_filed`: `offered_paths`' `read_as=None` walk, frozen in `steps.py`.
- `_origins_leave_the_form_to_the_scorer`:
  - `origin_layer` becomes `parse_yaml` plus its mapping check, and `ORIGIN_FILE` a frozen literal;
  - the scored node and its form are read from the root's own definition layers;
  - freeze, at `051208625`'s code: the default scorer `defaults.yaml` gives an account dataset
    (`campaign.scoring: label_match(predicted, ground_truth)` at `051208625` and at `ebdc81ee4`); the
    `exclude_nodes` default; the set of matchers that declare a reply form; and `_scored_node`'s walk, with
    `DEFAULT_PIPELINE` and `PHASE_PIPELINES` as they stood;
  - the install tier supplies only that default scorer, never the scored node;
  - only a node that only the backend's graph names stays unproven, counted, as today;
  - `test_landing_steps.py::test_a_step_moves_an_origins_reply_form_into_its_scored_nodes_…` stays green and
    unedited, its `chain` row (scoring `None`) included.
- **`StepTree.install_datasets_root`** has one reader, which this link removes. Delete the field and its parameter at
  every holder (§ The file set, link 4).

**Arm (c): r05's operator forks (lead, D1).** In `_fork_asks_are_starts`:
- **Classify every drop in the first loop**, over every operator fork outside `.inner`, filed or not:
  - class (a) and class (c) as now;
  - a fork whose minted start holds a part only a lay proves (`_RESOLVED_START` or `origin_prompts`, exactly
    `_start_off_its_line`'s test) is dropped, worded "its start holds what only a lay proves";
  - a filed fork that fails the raw checks is dropped too: `config_overrides` with `budget.rounds` popped against the
    ask's, and `budget.rounds` against `keep_rounds`.
- `_on_top` then takes every cycle standing on a dropped fork, and `_wipe_cycles` banks its tombstones and moves the
  pointer. A job in flight on a dropped fork still refuses (`_refuse_jobs_in_flight`), as the base does.
- **A kept filed fork translates raw**: `{"start": <the ask's start>, "cut": {"candidate": <round and arm, or None>,
  "rows": {}, "rounds": <popped rounds>}}`.
- **Delete:**
  - `_start_as_asked` and `_stood_at_cut`;
  - the "class (b) … typed by its chain's filed pipeline" `did` line;
  - `_start_off_its_line`'s operator branch of the refusal, now unreachable;
  - their imports.
- **An inner-tree operator fork** still refuses, as now.
- **Elsewhere, what raw keys cannot settle** is dropped (a CACHE file) or has its cycle wiped (a run's file), counted
  and named in `did`.

**Tests.**
- `test_fork_mint_step.py`:
  - `test_the_step_refuses_a_job_live_on_a_fork_it_wipes` re-spells its setup on a copy of home `437e5045d3700d5a`:
    drop the `ended` line of a job whose hop names a fork the step drops. `_filed_fork_asks` reads an ask only
    through a box `landed` line, so every dropped filed fork has a job line there.
  - `forked`, `_as_r05_found_it`, `_R05_DRAWN` and their imports go.
  - `test_forks_the_leaving_code_minted_mint_as_todays_door_mints_their_ask_and_lay_as_they_ran` is rewritten in
    place:
    - its mint and lay assertions narrow to the rewind;
    - its money-book, bills, campaign-share and one-tombstone-per-wiped-fork assertions widen to every dropped fork;
    - its unfiled-rewind half reads `_r05_laid(stores, hops["rewind"])` on the filed rewind after the walk.
- `test_landing_steps.py`: list each fact whose setup writes a leaving shape through a live model, with its re-spelled
  setup. `_tree` loses `install_datasets_root`.
- Delete no other fact.

**Probes** (before → after):
1. **The zero probe.**
   - `git grep -nE "^from (pydantic|promptpotter\.(domain|application)|promptpotter\.infrastructure\.store\.(dataset_access|layout))" -- promptpotter/application/maintenance/steps.py`
     prints only `migration`.
   - `git grep -nE "model_validate|model_dump|model_construct|validate_python|TypeAdapter|origin_layer|tenant_dataset|inner_tree_dir|inner_tree_owner|FILED_STATUS|is_error_result|offered_paths|read_dataset_definition|held_form|RECORDS|INSTALL_KINDS|ACCOUNT_KINDS|stop_reason_outcome"
     -- promptpotter/application/maintenance/steps.py` prints nothing. Print its count at `<BASE>` (about 45 lines at
     `ebdc81ee4`).
2. **Byte identity.**
   - Run link 3's probe 2 with this link's code against link 3's, with the same exclusions: `diff -r` prints nothing.
   - **Except home `437e5045`.** Its r05 diff is exactly the forks D1 drops: their trees, their tombstones and banked
     stops in the workspace ledger, and the pointer. List each path. § trialled names four forks; anything else
     differing there stops the link.
   - The stamps' `said` lines may differ only in r05's line on `437e5045` and where a `did` line is re-worded. List
     each such line, old → new.
   - Run `test_landing_steps.py`, `test_fork_mint_step.py` and `test_step_homes.py`: green.
3. **`_filed_codes`, printed** (a throwaway, never committed). Walk 55b5506b → ef3160c3 over a command log holding one
   kept refusal per code of the frozen map, under `<BASE>` and under the arc: the outputs are equal.
4. **Row 2's re-test:** probe 1, plus every home landing (link 2's probe 1, re-run).

**Lines.**
- Links 1 and 2 shrink `promptpotter/`: the cache and the private walk go.
- Link 4 deletes `_start_as_asked`, `_stood_at_cut` and the dumps, but its frozen spellings may grow `steps.py`. Never
  cut a spelling to meet `common.md`'s shrink rule. Report the lines ± per site, and the chain's net under
  `promptpotter/`.

**Stop-if:**
- arm (c) fires on any committed home except D1's forks on `437e5045`: a home is what the leaving code wrote, so any
  other drop means a spelling is wrong;
- after the drop, `test_step_homes` names an unbitten translator: name any step that bit only on a dropped fork's
  ledger;
- a site fits no arm;
- the stop-reason set or the wipe helpers' record shape differs across their three keys.

## Lander's checks (on the desk; never the runner's)
- Re-chain link 1's empty step, regenerate L, and walk `test_step_homes.py` after the last landing.
- Stamp any home another chain landed without one. The cold home's directory must still name a key `STEPS` holds.
- **The box, read only.** On a copy of the box's root, run `land-data --dry-run --json` once under `<BASE>` and once
  under the arc.
  - Diff the two `said` lists, and match every difference to a row of link 4's table.
  - Read the arc's count of dropped operator forks (r05's "its start holds what only a lay proves") to the operator
    before the deploy.
  - Every step from v0.9.1's key `f61d4c93` walks that copy. Link 4 is the first time the walk runs with no live
    model.
- `git diff <BASE> -- scripts/offline_run.py tests/journeys scripts/gatehouse scripts/gate.py` prints nothing.

## Report (`report.md` on `out/r18e-report`, at most 400 words, then appendices)
- `common.md`'s report, opening with this brief's checklist, each item `TAKEN` or `NOT RUN: <why>`.
- Each commit, with:
  - +added/−deleted under `promptpotter/` and in test code;
  - `test_lines`/`test_facts` before → after;
  - for link 3, the home's file count and bytes.
- L old → new, with each part's movers. Every probe before → after. Link 2's CLI prints and both test times,
  verbatim.
- Link 4's table: each site, its arm, and lines ± per site; `437e5045`'s r05 line at `<BASE>` and at the tip.
- **CHANGELOG** (plain):
  - `### Changed` An update no longer needs the code that wrote your data: every step of an update reads only your
    files, so a later release cannot break an earlier step.
  - `### Removed` Forks you made by hand before this release whose start can no longer be checked against what you
    asked are removed at the update, and the update counts them.
  - `### Changed` A cached measurement filed under a configuration key that no longer matches its configuration is
    dropped at the update, named.
- **Ledger lines for the lander, verbatim:**
  - Delete R18's rows 1, 2, 3 and 5. Row 4 is r16c's.
  - R18's header becomes CLOSED, keeping its deploy lines.
  - Each Symptom, as § Symptoms words it, with its root named.
  - Any `BASELINE` raise, with its reason.
