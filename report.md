# r18e report: a step reads only its own files; every hashed default is stated; a home lands by the defs `land-data` runs

Base `655ae9cb9` (r16c landed, L `3249cfc19458a92d`); `origin/main` last commit date Sat Dec 12 01:54:04 2026 +0100. Arc `arc/r18e` = `60cc86738`. Partial saves on `wip/r18e`.

**Checklist.** WAITS-ON greps: TAKEN, all held. Census: TAKEN (42 pattern lines at BASE). Links 1–4 with probes: TAKEN. `gate --changed` once per link: TAKEN, green. Full gate (`gate.py`, py+web, 31 checks): TAKEN, green. `gate.py --against 655ae9cb9`: TAKEN, 101 legs `UNMOVED; derived UNMOVED`. `--digests` at base and tip: TAKEN, line-equal (8 lines). P: TAKEN (`ts-types` green). T: TAKEN. B: TAKEN (no leg reads a step). `npm ci`: TAKEN, before the full gate.

| Link | Commit | `promptpotter/` | tests | `test_lines` / `test_facts` |
|---|---|---|---|---|
| 1 | `77c3d3365` | +31/−34 | 0 | 18010→18010 / 243→243 |
| 2 | `8fd876338` | +14/−11 | +19/−12 | 18010→18009 / 243 |
| 3 | `e1e63ff71` | +53/−41 | +207 (home: 7 files, 77,216 B) | 18009 / 243 |
| 4 | `60cc86738` | +473/−226 | +26/−93 | 18009→17942 / 243 |

The chain's net under `promptpotter/` is +571/−312. `package_lines` goes from 110203 to 110462. Link 4's growth is its frozen spellings, which brief § Lines says to keep.

**L.** `3249cfc19458a92d` → `7abcb6613dbf2084`, stable, `default` keys only (movers: appendix). **Re-tests** (appendix): rows 1, 2, 3 and 5 each move as targeted; every home lands at the tip.

**Link 4 probes.**
- Byte identity vs link 3: `diff -r` (stamps and locks excluded) is empty on 8 homes. On `437e5045`, only four fork trees (`31350d97`, `3a3ee875`, `65d59aec`, `82b8b51d`) and four tombstones in `projects/default/.workspace/events.jsonl` differ.
- `_filed_codes`: 170 codes, equal at base and arc (log sha `fd5ba801…`).

**Decided in-run.**
- `_stood_at_cut` stays: `_null_levels_say_why` reads it.
- termnorm's `llm_only` prompt template is frozen (`_PROMPTED_TEMPLATES`), because base laid it from `node_templates`.
- `READOUT_POINTER` is imported from `config/paths.py`, because a typed copy breaks a doc-claims probe.

**Wipes.** None. Fact added: none.

## Appendix: L and re-tests
**L.** `3249cfc19458a92d` → `7abcb6613dbf2084`. It is stable across two builds and under PYTHONHASHSEED=777, and only `default` keys differ.
- kinds: 13 of 83 moved (archive sample_fold, check-in manifest, command log, cycle export, cycle ledger, draft, draft export, draft ledger, judge_reuse, model catalogue, optimizer manifest, optimizer_reuse, workspace ledger).
- commands: 8 of 43 moved (edit-draft-campaign, fork-cycle, head-to-head, mint-campaign, resolve-origin, start-checkin, submit-arms, verify-candidate).
- tables: 2 of 3 moved (record, state).
- members, reports, panels and charges: unmoved.

**Re-tests.**
- Row 3: a factory default moved, base vs tip.
  - members: base `4c81d26150bfb140` → `4c81d26150bfb140` (unmoved); tip `c1d0dfb1c4269c1a` → `0d2516501c5d2686` (moved).
  - kinds: base `d169cc90a3263582` → `d169cc90a3263582` (unmoved); tip `599e6b0726d8dea8` → `c723128ed1a86047` (moved).
- Row 5: `land-data` at base lands 2 of 8 homes; 6 refuse with exit 3. At the tip, all 9 land with exit 0. Step-homes test time: 1.97 s at base, 1.67 s at the tip.
- Row 1: the cold home walks "2 archive, 20 cold, 1 ledger map(s) renamed" at the tip; base walks 0 cold rows. A second walk moves nothing.
- Row 2: the import probe at the tip prints `migration` alone. The pattern probe counts 42 lines at base and 0 at the tip. Every home lands.

## Appendix: link 4's table (lines link 3 → tip)
(b) frozen: `_STATUS_OF_CODE` +61, `_UNSUCCESSFUL_STOPS` +27, `_STOP_KEYS` +4, `_SPELLINGS_READ` +35 (−2 for the old constants), `_scored_form_node` +34, `_FORM_MATCHERS`/`_MATCHERS`/`_PHASE_WALKS`/`_PROMPTED_TEMPLATES`/`_DEFAULT_SCORING` +16, `_offered_on_the_wire` +18, hop helpers (`_hop_doc`, `_tree_name`, `_tree_owner`, `_ID_COMPONENT`, …) +22, `_cycle_path`/`_spelled`/`_ADDRESSED_KINDS` +12, `_tombstone`/`_subject`/`_pointer` +19, `_readdressed` +7, `_asked_slot` +3, `_banked_stops` +3, `_origins_…` −7, `_place_spellings` −4, `_bank_tombstones` −2, `_inner_tombstones` −2, `_wipe_cycles` −2, `_wipe_campaigns` −1, `_export_spans` −1. (a): `_keyed_as_derived` −3, `landing.py::_keyed_why` +13. (c) D1: `_start_as_asked` −49, `_start_as_filed` +13, `_held_by_a_lay` +6, `_start_off_its_line` −4, `_fork_asks_are_starts` +8.

`437e5045`'s r05 line. At BASE: "…2 cycle(s) wiped (`0de65a81` class (a), `994b9b45` class (c)), 6 cycle_minted line(s) carried, 2 of them class (b)…, 5 operator fork mint(s) translated, ask read from its filed command, 1 root…, 2 tombstone(s) filed". At the tip: "…6 cycle(s) wiped (those two, plus `31350d97`, `3a3ee875`, `65d59aec`, `82b8b51d`: its start holds what only a lay proves), 2 cycle_minted line(s) carried, 1 operator fork mint(s) translated, ask read from its filed command, 1 root…, 6 tombstone(s) filed". Pointer moves: 1 at BASE and 1 at the tip.

After r05 on that home, the counts of later `said` lines fall because the four forks' ledgers are gone. r22 goes from 12 to 4 bench reads. r21 goes from 6 to 2 fold_basis lines. r19c goes from 7/3/7 to 3/1/3. r16e2 goes from 6 to 2. Proven files go from 18 to 14. No other `said` line differs.

## Appendix: CHANGELOG
- `### Changed` An update no longer needs the code that wrote your data: every step of an update reads only your files, so a later release cannot break an earlier step.
- `### Removed` Forks you made by hand before this release whose start can no longer be checked against what you asked are removed at the update, and the update counts them.
- `### Changed` A cached measurement filed under a configuration key that no longer matches its configuration is dropped at the update, named.

## Appendix: Rows closed
**R18 rows 1, 2, 3 and 5.** Delete them. Row 4 is r16c's. R18's header becomes CLOSED and keeps its deploy lines. BASELINE raises: `package_lines` 110215 → 110462, for link 4's frozen spellings (brief § Lines). Link 3 raised it 110203 → 110215 for the cold walker.

## Appendix: Symptoms
- **Fixed by link 4:** `test_fork_mint_step.py::_as_r05_found_it` writes r05's leaving shape through today's `LaidSpan`, `PipelineParams`, `lay_nodes` and `CycleStart`. A test's setup carries the impurity row 2 removes from the steps. Root: R18 row 2.
- **Fixed by link 4:** `_keyed_as_derived` was the only check that a filed config sits under the key its chain derives to. `MeasurementArchive.config` and `_built_index` read by key alone, so a derivation drift would strand paid cells silently. The check moves to the plan. Root: R18 row 2.
- **Not fixed: help text.** `cli/main.py`'s `compact-archive` help says it moves "`hit`/`scored`/`objective` plus pipeline_data's `reasoning_trace`, `result_ranking`, `final_ranking` and `total_time`". `_compacted` moves `UNREAD_PIPELINE_KEYS`: `reasoning_trace`, `total_time`, `turns`, `step_phases`. One edit, in a file outside the set. Root: one spelling of the compacted keys.
- **Not fixed: test budget.** The step-homes test took 1.97 s at BASE and 1.67 s at the tip, against a 2 s budget. Every home adds to it. Root: the step-homes walk.
- **Not fixed, out of scope:** `data_root.py::_DEFINITION` and `_ORIGIN` hash an open dict, so a reshape of a definition or origin layer moves no key. The cold row hashes `PIPELINE_ROW` whole, though it stores four keys. Root: R18-adjacent.
