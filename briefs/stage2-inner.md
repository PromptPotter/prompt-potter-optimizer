# Stage 2 · inner: dataset editors, optimizer internals, tests and the offline world

Bound by `BACKBONE.md` § 9 rows 5, 7 and 8. Code read at `2e984fe58` (the tree the designs call `ff429d376`),
through `git show` / `git grep`. Paths are under `promptpotter/` unless they start with `scripts/`, `tests/`
or `docs/`. **(m)** = measured by me, command given; **(s)** = measured by an earlier report, named; **≈** =
my estimate. Move ids: **E** editors, **M** members, **T** tests. Backbone moves keep their ids (N0–N14, W).

Three subsystems share one document. Sections 1–8 each have a part A (row 5), B (row 7), C (row 8).

---

## 0. Where the code contradicts the backbone (one section, as asked)

| # | Backbone claim | What the code shows | Evidence |
|---|---|---|---|
| X1 | § 9 row 5, TD § 0: "eight of its modules are rank-A1 readers" (`loaders`, `authored`, `prompts`, `tabular_ingest`, `draft_campaign`, `startability`, `draft_build`, `origin_readiness`) | **Six and a half.** `draft_build.py` (441 lines) is a served wire: the backbone imports one 4-line function of it, `draft_task_context` (`jobs/launcher/mint_and_start.py:15`). `draft_campaign.py` is half reader (lines 28–115), half editor (`new_draft` and what follows). | (m) `git grep -nE -A8 "from promptpotter\.application\.datasets" 2e984fe58 -- promptpotter/application promptpotter/presentation promptpotter/main.py`: every other importer of `draft_build` is `commands/*`, `read_params.py` or an API router |
| X2 | TD § 0: "`datasets/` imports `scoring` (6 edges), `jobs` (4) and `pipeline_resolve` (5)" as the ladder breaks | **All six `scoring` edges are rank G** (`formula/compiler`, `formula/matchers`, `evaluators`), legal under the ladder. The four `jobs` edges and four of the five `pipeline_resolve` edges are in editor modules, which sit outside the backbone and may import it. The rightward edges that count are **7**: five import lines in `draft_build.py` (`hierarchy`, `jobs.mint`, `jobs.quota`, `pipeline_responses`, `read_workers`), one `TYPE_CHECKING` edge `origin_readiness.py:19` → `bench.task_context`, and the backbone's one import of an editor (above). | (m) the per-module import listing in § 2A |
| X3 | § 2 concept 3 and V12 count the member edges N3 cuts: `bench.node_context` 13, `replayers` 5, `bench.llm_call` 3, `run_stop` 1, `run_scope` 1, `llm.telemetry` 2, `store.io` 1 | **25 more import lines are outside the fence.** N3 owns or names 14 of them: `optimizer_manifest` 6 (`SelectedOptimizer`; the file is in N3's set), and `bb-fence.md`'s "non-G scoring" and "`config` through the face" cover `scoring.row_policy` 3, `scoring.selection` 2, `scoring.row_diagnostics` 2, `config.prompt_blocks` 1. **Eleven are named nowhere and their modules are in no N3 file set**: `intelligence.rasch` 4, `mask.backprop` 2 (`ForkDecline`), `llm.json_parse` 2, `intelligence.indexes.axis` 1, `intelligence.adaptive_queue_mechanism` 1, `bench.round_analysis` 1. `bb-fence`'s done-when grep will catch all 25, but its "goes through the face" answer fits only some. Two are potter's own modules living elsewhere: `scoring/row_policy.py` (279 lines) and `scoring/selection.py` (58) have **no importer but potter**. Four are pure (`rasch.py` imports `domain` and `shared` only; `selection.py` and `row_diagnostics.py` import `domain` only). A face method per pure function would be a callable passed so the caller steers; the root is a home inside the fence (§ 2B). | (m) `git grep -hoE "^\s*from promptpotter\.(application\|infrastructure\|config\|connectors)[.a-z_0-9]* import" 2e984fe58 -- promptpotter/application/optimizers \| sort \| uniq -c`; importers per module by `git grep -lE "application\.<module>\b"` |
| X4 | § 4 totals: "BU's D9 (≈ 520, inside `optimizers/`) is Stage 2" | **≈ 200 is inside `optimizers/`, range 110–300.** Two D9 items are refuted, three sit in N3's contract files, one is unproven (§ 4B). | § 4B, item by item |
| X5 | § 8 residual: "09 CAPO's settled race path" (tests and the offline world) | **Already closed by its own re-test**: `--coverage` runs `capo/members.py:357-363`, 12 settled cuts in the straight run. The row is stale. | (s) `w11-tests5_report.md`, link 4 |
| X6 | § 9 row 8: the offline run "must be able to diff … the bytes of derived files" | It reads `dashboard.json` once (`offline_run.py:2630`) and hashes no derived file. `BehaviourTrace` holds `decisions`, `requests`, `inner_requests` only. No door re-derives a cycle's files from its ledger (`drain()` catches up; nothing rebuilds), so the diff is between two runs and needs a canonical form. T1 builds it and **must land before N7**. | (m) `git show 2e984fe58:scripts/offline_run.py \| grep -nE "readout\.log\|dashboard\.json\|index\.json"`; `git grep -nE "def (rebuild\|reproject\|from_ledger)"` → none |

None of these changes a backbone move's root. X3 widens N3's file set by the modules it re-homes. This design
adds two predecessors to backbone moves: **T1 before N7** (X6), and **E1 before N10** (E1 re-points three
launcher files N10 deletes; if N10 lands first, E1 re-points `initialization/{mint,open_cycle}.py` instead,
with the same content).

---

## 1. Root

**A. Config and dataset editors.** `application/datasets/` is one package holding three things at two
ranks: what a run reads (a bank, a definition, a draft as filed), the gate over a draft, and the check-in
that edits a draft and serves it. The backbone reads the first two and the check-in reads the backbone, so
the package is on a cycle with `pipeline_resolve.py` and `jobs/` by construction. Its problem is placement,
not volume: almost nothing in it is duplicated.

**B. Optimizer internals.** A member's file set is not the member's code. Potter's row policy and crowning
rule live in `scoring/` with potter as their only importer, while the fence and the behaviour key both draw
the member at `optimizers/**`. So potter's behaviour is keyed on files that hold part of it, and the fence
is crossed by potter reaching for its own modules. The rest is small: one side memory (the L2 steer beside
the fold), one retired word, a few two-spellings.

**C. Tests and the offline world.** A fact's cost is the number of files its run creates, and the suite pays
it about once per fact on a filesystem where a create costs 12–45× what it costs on CI (s). Three things
multiply the creates: rules reached only through a walk, every leg run for every optimizer, and one guard
tested once per door. `offline_run.py` (3,099 lines) holds five concepts, and the judge it is cannot yet
see a derived file.

---

## 2. Concepts

### A. Datasets

| Concept | One owning module | Replaces (counts, (m)) | Reads the backbone through |
|---|---|---|---|
| Table parse | `datasets/tabular_ingest.py` | unchanged (557) | nothing; `domain.sample`, `config.settings` |
| Bank | `datasets/loaders.py` | unchanged in shape; N9 hands down `ResolvedDataset` (5 `definition_source(dataset)` re-reads go) | `store/dataset_access.py::resolve_dataset` (the dataset-file seam) |
| Authored definition and config layers | `datasets/authored.py` (`ConfigLayers`) | unchanged; N9 stamps the `defaults.yaml` layer apart | `domain/layer_fold.py`, `optimizer_manifest.select_optimizer` (A1) |
| Starting prompts | `datasets/prompts.py` | N9 makes them a `ParamLayer` (the "params are not one fold" row) | `domain/layer_fold.py` |
| What a draft's rows are, and what is offered | `datasets/startability.py` | unchanged (223) | `loaders`, the seam |
| The draft as filed (read) | `datasets/draft.py` (new) | the reader half of `draft_campaign.py` (lines 28–115: `owned_draft`, `owned_drafts`, `DraftCriterion`, `draft_criterion`, `upload_pipeline_json`, `UPLOAD_DEFINITION_KEYS`, `draft_modes`, `mode_exclusions`); 12 backbone and door importers re-point | `stores.drafts`; `scoring/formula` (G) |
| The mint gate over a draft | `datasets/origin_readiness.py` | its two `TYPE_CHECKING` edges: `OriginQuestion` (bench, A5) leaves with `checkin_questions`; `DraftPipeline` becomes N9's `Resolution`, taken as `(chain, params)`, two `domain` types, so the type cycle `pipeline_resolve → startability → origin_readiness → pipeline_resolve` closes | N9's `Resolution` (values only) |
| A draft's task context | `domain/checkin_draft.py::DraftFile.task_context()` | `draft_build.py::draft_task_context` (4 lines, 1 backbone importer) | — |
| A draft's id | `domain/checkin_draft.py` (beside `DraftFile.at`) | `draft_campaign.py::mint_draft_id`, which `jobs/mint.py:20` imports from an editor's file | — |
| **Check-in: open a draft** (editor) | `datasets/ingest.py` | `datasets/ingest.py` (206) + `new_draft`, `_seed_provenance`, `default_slug_from_filename` (≈ 60 of `draft_campaign.py`) | readers; `jobs.registry`; N9's `resolve(subject)` |
| **Check-in: edit a draft** (editor) | `datasets/draft_patch.py` | `datasets/draft_patch.py` (341); the one applier of an `EditDraftPatch` (`application/CLAUDE.md:20`) | N9's `resolve`; `scoring/formula` (G) |
| **Check-in: the origin turn** (editor) | `datasets/origin_resolve.py` | `datasets/origin_resolve.py` (277) + `checkin_questions` (18) | `bench/task_context.py` (the check-in's LLM call), `jobs/launcher/admission.paid_call` |
| **Check-in: the served draft** (editor) | `datasets/draft_build.py` | `datasets/draft_build.py` (441) less `draft_task_context` and less `_launch`'s refusal ladder (N10 gives one refusal a launch meets; the wire reads it) | N9's `Resolution`, N10's refusal, `hierarchy.draft_starts` |

**The four editors stay in `datasets/`, ranked by file.** N0's ladder maps a module "by package or by file"
(`bb-ladder.md:15`), so `_LAYERING` lists seven reader files at A1 (`tabular_ingest`, `loaders`, `authored`,
`prompts`, `startability`, `draft`, `origin_readiness`) and four editor files outside the backbone
(`ingest`, `draft_patch`, `origin_resolve`, `draft_build`), which nothing in G–A7 may import. I considered a
sibling package `application/checkin/` and dropped it: `docs/architecture.md:197` rules out a concept-first
re-hierarchy, the backbone dropped BU's new packages on that line (`DECISIONS.md:50`), the name collides
with `jobs/launcher/checkin.py` and `assets/checkin/`, and it would move ≈ 1,250 lines to delete none. The
price of staying is one package on two ranks, held by eleven `_LAYERING` rows instead of two.

Rightward edges, before → after: **7 → 0** ((m), X2).

**The carousel.** A retune never opens a check-in. Each connected target resolves through the readers:
`ConfigLayers` plus one more `Layer` (the new model, from the host's catalogue), folded like every other.
A target the new model cannot start is not a new refusal kind: `origin_readiness` returns its `FieldGap`s
(a node with no model set is already one, `origin_readiness.py:235`) and the ledger shows the target
skipped with that gap. "Per-step changes" are a diff of two `Resolution`s. So row 5 serves N13 with the
reader half only, which is why the readers must import nothing of a check-in.

### B. Optimizer internals

| Concept | One owning module | Replaces (counts, (m)) | Reads the backbone through |
|---|---|---|---|
| Potter's row policy (which rows a race sends, in what order) | `optimizers/potter/row_policy.py` | `scoring/row_policy.py` (279), imported by `potter/{knobs,pobb,race}.py` and nothing else | `scoring/race_protocol.py` (G); `rasch` once it is inside the fence (X3) |
| Potter's crowning rule | `optimizers/potter/election.py` | `scoring/selection.py` (58), imported by `potter/{election,members}.py` only | `domain/{crowning_bar,paired_reading}` |
| The L2 steer | a named layer of `l1_generate`'s config, read through `NodeContext.knobs` (W's rider, backbone § 4) | `L2Memory.steered` / `steered_layout`, `dispatch/prompts.py` (13 lines, 4 importers, 5 `node_layout(` call sites), and two of `layout.py`'s four entry functions | the contract's face (N3) and the param fold |
| A node's layout | `potter/dispatch/layout.py::laid(node, levers)` | `resolve_layout_override`, `edit_layout`, `resolve_node_layout`, `layout_levers` (4 entry functions, 9 call sites) → 2 (`laid`, `edit_layout`) | — |
| A failure shown to L1 | `potter/dispatch/injections/failures.py`, injection `l1_failures` | `injections/wounds.py`, `l1_wounds` (the "wound" row) | `domain/failures.py` |
| A whole-candidate verdict | `potter/validators.py::_collapse` with `axis=None` | `axis="variant"` placeholders | `domain/failures.py::ValidationFailure.axis` optional (W) |
| A round's stat fact | `optimizer_contract.py::OptimizerFact.stat(key, label, text, value)` | 9 `OptimizerFact(… kind="stat")` literals in 5 files | the contract |
| The injection table | `injections/registry.py::injection_table()` | nothing: it is the completing accessor of `bundle._REGISTRY`, the pattern `application/CLAUDE.md` § Registries names. BU's "second registry" is refuted | — |
| L1's reply schema | `potter/dispatch/schemas.py` (the parse model) with `l1_wire_schema.py` a provider-closing pass over it | today the emission is hand-built beside the parse model ("a rename map the two disagree on fails every parse", `l1_wire_schema.py:1`) | `bench/llm_call.wire_closed` (through the face after N3) |

Kept as they are: one `members.py` per optimizer (capo 706, gepa 486, levi 682, potter 786);
`variation/` and `pools/` as members any manifest may seat; the dispatch hub; `bundle.py`'s caps;
`PairedTRace` and `_GateRace` (their `cut` and `ruling` differ; they share a constructor shape only).

**The carousel.** Nothing optimizer-specific. Retune's "per-step changes" are `CandidateDelta` from
`loci()` (W). The one thing a member owes it: its knobs' floors must hold for a model it has not seen, which
the manifest's `model_capabilities` resolution already owns.

### C. Tests and the offline world

| Concept | One owning module | Replaces | Reads the backbone through |
|---|---|---|---|
| The trace (what a run decided, sent, **and derived**) | `scripts/offline_trace.py`: `Canon`, the `Pick` tables, `extract`, `BehaviourTrace` | `offline_run.py:1459–1860` (≈ 400 lines) + a new `derived` field | `domain/cycle_state.py` after N7 (one reader of rounds instead of `rounds/*.json` + ledger + index) |
| The behaviour key | `scripts/offline_keys.py`: `behaviour_keys`, `unrun`, `_unvouched`, `traced`, `ran_lines`, coverage | `offline_run.py:1859–2050` | `application/optimizer_identity.py` (N3) |
| A leg | `scripts/offline_legs.py`: one `Leg` row (name, the knobs of `run_one`, the leg it is read against, its reader) | 17 hidden flags (`--pause-after` … `--interrupts`) and ≈ 20 `*_leg` reader functions with their own argv plumbing | the five entry points' shared door (`embedded_run.py`) |
| The world | `scripts/offline_world.py` (unchanged owner) | gains: a step inside an operator's act; a cycle held mid-walk; a connector whose panel moves; `publish` on its backend (N13) | `connectors/protocol.py` |
| A rule's facts | a table in `tests/test_<area>.py` over a pure function in the module that decides | walks driven by hand: `execute_round(` ×7 in `test_scoring.py`, `state=Running()` ×9 in four files (m) | the function the backbone move exposes (N5 which-stop, N8 the walk's cuts, W the round close) |
| A guard's facts | one table over its doors | one test per door (`test_security.py` 154 tests, 5,458 lines; `test_identity.py` 147, 5,157) | the one choke point (after N12, the command row) |

**The carousel.** Row 8 serves it with one leg and one door (T6, after N13): `retuned` runs two targets
under one group hold, origins first, against a model the world's catalogue gains, then adopts a selection
and reads the `publish` back. Its trace is what proves "one budget" (no hold line outside the group's) and
"Adopt selected" (the adopted arm went through one held-out pass). `derived` (T1) is what lets the dated
ledger's bytes be pinned.

---

## 3. End-state module tree

Sizes today are (m): `git show 2e984fe58:<path> | wc -l`. End sizes are ≈.

```
application/datasets/                      rank A1, as a package rule            today 3,189
  tabular_ingest.py        557 → 557
  loaders.py               397 → ≈360      [N9]
  authored.py              221 → ≈210      [N9]
  prompts.py                93 → ≈60       [N9]
  startability.py          223 → ≈215      [E1]
  origin_readiness.py      255 → ≈235      [E1]
  draft.py                 new   ≈120      [E1]   (draft_campaign.py 28–115)
  draft_campaign.py        178 → 0         [E1, E2]
  --- editors, outside the backbone, ranked by file ---
  ingest.py                206 → ≈260      [E2]   (+ new_draft and its helpers)
  draft_patch.py           341 → ≈330      [E2]
  origin_resolve.py        277 → ≈300      [E2]   (+ checkin_questions; the dropped findings served)
  draft_build.py           441 → ≈400      [E2]   (− draft_task_context, − _launch's ladder)
                                           end ≈3,050, less what N9 removes

application/optimizers/                                               today 10,193 (m: every *.py)
  potter/row_policy.py     new   ≈279      [M1]   (scoring/row_policy.py, moved)
  potter/election.py       225 → ≈280      [M1]   (+ scoring/selection.py 58)
  potter/dispatch/prompts.py        13 → 0 [M2]
  potter/dispatch/layout.py        368 → ≈345 [M2]
  potter/records.py        147 → ≈130      [M2]   (L2Memory.steered, steered_layout)
  potter/dispatch/injections/wounds.py 219 → failures.py 219 [M2]
  potter/dispatch/l1_wire_schema.py 234 → ≈130 [M3, if the measure holds]
  potter/dispatch/facade.py 568 → ≈530     [M3]   (PotterView's forwards; not counted, ≈)
  capo|gepa|levi|variation/members.py     −30 over five files [M3] (OptimizerFact.stat)
application/scoring/row_policy.py  279 → 0 [M1]
application/scoring/selection.py    58 → 0 [M1]

scripts/                                                                         today 4,298
  offline_run.py          3,099 → ≈1,000   [T2]   (world config, run_one, main)
  offline_trace.py         new   ≈450      [T1, T2]
  offline_keys.py          new   ≈220      [T2]
  offline_legs.py          new   ≈1,100    [T2]
  offline_world.py        1,199 → ≈1,300   [T4, T6]
tests/                                                                          today 27,693
  test_security.py        5,458 → ≈4,000   [T5]
  test_identity.py        5,157 → ≈4,200   [T5]
  test_scoring.py         5,299 → ≈4,500   [T4]
  test_spend.py           5,753 → ≈5,200   [T4]
  test_archive.py         2,569            (kept: "a cheaper run, not fewer runs", operator 2026-11-26)
  factories.py            1,387 → ≈1,150   [T4]   (walking_cycle, run_holding and the hand-seated builders)
  world.py                  444 → ≈500     [T4, T6]
```

Test and script end sizes are the weakest numbers in this document (§ 8).

---

## 4. Deletions, largest first

**C. Tests and the offline world** (lines, ≈)

| # | Deletion | Lines | Basis |
|---|---|---|---|
| 1 | One test per door of one guard → one table per guard (`test_security.py`, `test_identity.py`) | 1,500–2,500 | **not measured**: nobody has grouped the 301 tests by the production function they reach. T0 measures it |
| 2 | Walks driven by hand, and the builders that seat them (`execute_round(` ×7, `state=Running()` ×9, `factories.py::{walking_cycle, run_holding, arm_walk}`, 27 hand-appended ledger records (s)) | 800–1,300 | (m) counts; (s) `tests-survey.md` § 3 |
| 3 | `offline_run.py`: 17 flags and per-leg plumbing folded into a `Leg` table | 250–400 | ≈, from the argparse block and 20 `*_leg` functions |
| 4 | The 19 parked facts, each moved to a leg's reader or deleted by a named mutation | 300–500 | the row's list |

**A. Datasets** (≈ 150)

| # | Deletion | Lines |
|---|---|---|
| 1 | `draft_build.py::_launch`'s refusal ladder, once N10 serves the refusal a launch meets | ≈ 25 |
| 2 | `draft_campaign.py` as a file (split, not deleted): header and imports | ≈ 30 |
| 3 | The `TYPE_CHECKING` blocks and re-imports the split removes | ≈ 20 |
| 4 | N9's own cuts inside the readers (`definition_source` re-reads, `_apply_starting_prompts`): counted in N9's 450, not here | — |

**B. Optimizer internals: D9 re-counted** (BU claimed 520)

| D9 item | Verdict | Lines here |
|---|---|---|
| `dispatch/prompts.py` | verified: 13 lines, a steer-or-floor pick that the steer-as-layer rider removes | −13, −10 at call sites |
| `layout.py`'s 4 entry functions to 1 | verified as 4 → 2 (`layout.py:329–368`, 9 call sites) | −20 |
| `round_facts` stat rows ×8 | 8 defs, 10 `OptimizerFact(` calls, 9 with `kind="stat"` | −30 |
| `PairedTRace` / `_GateRace` shared body | **refuted**: `cut` and `ruling` differ whole; shared is a 6-line constructor (`capo/members.py:307–321`, `gepa/members.py:262–274`) | 0 |
| `bundle._REGISTRY` beside `injection_table()` | **refuted**: one registry and its completing accessor (`registry.py:33–66`) | 0 |
| `l1_wire_schema.py`'s hand-built schema | real two-spelling; the saving is unproven until the two schemas are diffed (§ 8) | −100 or 0 |
| `PotterView`'s one-line forwards | exist (`facade.py:250–330` shows 4 in 80 lines); not counted | ≈ −40 |
| Coupling shapes 3 → 1; `SelectedOptimizer`'s forwards; sampler size computed twice ×3 | all three are shapes of `optimizer_contract.py` / `optimizer_manifest.py`, **N3's files**. The third is real: `capo/members.py:229–231` and `:252–260` do one arithmetic twice, as do gepa and levi | 0 here |
| Not in D9: `L2Memory.steered`, `steered_layout` | W rider | −17 |
| **Total inside `optimizers/`** | | **≈ 130 certain, ≈ 230 with the wire schema; honest range 110–300** |

Moved, not deleted: `scoring/row_policy.py` and `scoring/selection.py` (337 lines) into potter's package.

**Deleted lines, all three:** production ≈ 280–450 (150 + 130–300). Tests and scripts ≈ 2,800–4,700, of
which only ≈ 1,100–1,700 rest on a count.

---

## 5. Moves

Size: S < 300 changed lines, M < 1,000, L < 2,500.

### A. Datasets

| Move | Root | Whole file set | After | Wipe / re-key | Size | Shares files with |
|---|---|---|---|---|---|---|
| **E1** | A reader imports nothing above A1, and the backbone imports no editor. | `datasets/{draft_campaign,draft,origin_readiness,startability,draft_build}.py`, `domain/checkin_draft.py` (`task_context`, the id), import lines in `pipeline_resolve.py`, `jobs/mint.py`, `jobs/launcher/{mint_and_start,checkin}.py`, `hierarchy.py`, `library.py`, `commands/{dispatcher,draft_editing,launching,origin_resolving}.py`, `presentation/cli/commands/launch.py`, `scripts/gate.py::_LAYERING` (the `datasets/` package rule), `application/CLAUDE.md:20` | **N9** (it owns `authored`, `draft_patch`, `draft_campaign`, `startability`, `prompts`, `loaders` and turns `DraftPipeline` into `Resolution`); N4 (it touches `origin_readiness.py`) | no / no (no member imports `datasets/`, (m) the X3 grep) | S (≈ −50) | N9 (`draft_campaign.py`, `startability.py`): E1 lands right after it. **N10** deletes `jobs/mint.py`, `mint_and_start.py`, `checkin.py`: E1 lands **before** N10 so N10 carries the right imports into `initialization/`. N0: one `_LAYERING` row and one `BASELINE` line |
| **E2** | An editor says everything it decided, and decides nothing the backbone already did: a dropped origin finding is served with its reason (`raised_commands` returns the dropped ones beside the refused ones, into `degraded_cause`); the served draft reads N10's one refusal instead of re-walking admit's then mint's routes (`draft_build.py::_launch`); `new_draft` and its helpers join the one module that opens a draft; `draft_campaign.py` is gone. | `datasets/{draft_campaign,ingest,origin_resolve,draft_build}.py`, `scripts/gate.py::_LAYERING` (the four editor rows), `tests/test_{identity,security,spend}.py` (imports), `application/CLAUDE.md:20` | E1; **N10** (the refusal) | no / no | S (≈ −100) | the served-reads subsystem, if it claims `draft_build.py`'s wire (then E2 hands it the file whole) |
| E3 (rider on **W**) | A draft records what opened it, so a plain pick never reopens an origin-opened draft (`ingest.py::_open_checkin_of`). `DraftFile` gains the field; a draft is `Fate.RUN` (`data_root.py:551`, (m)), so it wipes with W. | `domain/checkin_draft.py`, `datasets/ingest.py` | E2 | **rides W's wipe** / no | S | W (`domain/`), nothing else |

### B. Optimizer internals: one chain, **built on W's branch as its fifth chain, "W(e) members"**

Every move below changes a member file outside a run line, or adds a file to a member package, so each moves
potter's key even where requests and decisions stay put. Read from `offline_run.py:1885–1936`: a statement
outside a function body keys by its AST, a statement inside keys by AST only where the run never reached it,
and `unrun` walks every `*.py` of the member's packages. `bb-fence` (N2+N3) is running now and owns every
file under `optimizers/`, so the first re-key landing is closed to this chain. W already owns
`optimizers/potter/**` for the wound, the steer and the validators; this chain is those three riders plus
the rest, one owner for the files.

| Move | Root | Whole file set | After | Wipe / re-key | Size |
|---|---|---|---|---|---|
| **M1** | A member's behaviour lives in its package. | `scoring/{row_policy,selection}.py` → `optimizers/potter/{row_policy,election}.py`, `potter/{knobs,pobb,race,members}.py` (imports), `tests/test_scoring.py` (imports), `tests/CLAUDE.md` (its model rule names `scoring/row_policy.py::send_rows`), `assets/behaviour_keys.json` | N3 (and X3's answer for `rasch`: `row_policy.py:17` imports it) | no / **key-only move** (new files join `unrun`; requests and decisions must read UNMOVED) | S (337 moved) |
| **M2** | The backbone's three W riders in member files: the steer is a layer; "wound" goes; a whole-candidate verdict names no axis. | `potter/{records,l1,members,validators}.py`, `potter/dispatch/{prompts,layout,facade}.py`, `potter/dispatch/injections/{wounds,layer_state,registry}.py`, `assets/optimizers/potter/resolved_schemas.json` (regenerated; it names `l1_wounds`, as `layout.py` does 3 times), `domain/failures.py` | N9 (the steer's layer rides `NodeContext.knobs` and the fold) | **rides W's wipe** (L2's rendered failure JSON moves) / **re-key**: the row says so; whether the name reaches a request, so the trace moves too, is the offline run's to say | M (≈ −60) |
| **M3** | D9's verified residue: `OptimizerFact.stat`; `PotterView`'s forwards; L1's wire schema derived from the parse model. | `optimizer_contract.py` (one classmethod), `{capo,gepa,levi,variation}/members.py`, `potter/l1.py`, `potter/dispatch/{facade,l1_wire_schema,schemas}.py` | M2; the wire-schema link only if § 8's diff reads identical | no / key-only (the schema link is a trace move if a byte of the emitted schema differs, and is then cut) | S–M (≈ −70 to −170) |

Shared files: `optimizer_contract.py` with N3 and N5 (one classmethod, added after both). `domain/failures.py`
with N3 and W (W's chain (a) does not touch it). Everything else is inside `optimizers/`.

### C. Tests and the offline world

| Move | Root | Whole file set | After | Wipe / re-key | Size | Shares files with |
|---|---|---|---|---|---|---|
| **T0** | Measure before cutting (read-only, nothing lands). (1) Per child of the offline run, the package lines it ran that no other child of the same leg family and no straight run ran. (2) Per test of `test_security.py` and `test_identity.py`, the first production guard it reaches. (3) File creates per world campaign, by `data_root.py` kind. (4) One full gate under WSL ext4 on the desk. | none | — | — | — | — |
| **T1** | The judge sees derived files. `BehaviourTrace` gains `derived`: per cycle of the leg, a canonical digest of `index.json`, `dashboard.json`, each `rounds/*.json` and `readout.log`, through `Canon` (ids, hashes, clocks). `--against` prints it as a second verdict on the leg's line (`…: UNMOVED; derived MOVED index.json`), so a landing that moves a served shape on purpose still proves "decisions and requests unmoved". `equals-main` judges the first verdict as today and the second only when asked (`gate.py --against X --derived`, which N7 asks). Not an input of any fingerprint, so a served-shape change moves no key. Proof it is usable: two runs of one tree read `derived` UNMOVED. | `scripts/offline_run.py` (`BehaviourTrace`, `extract`, `Canon`, `moved_against`), `scripts/gate.py` (`_equals_main`, the flag), `docs/developer/offline-run.md` § Proving parity, `scripts/last_green.py` if the stamp names trace fields | **N2** (same file, one function; in flight, lands first) | no / no (kept greens are rebuilt once) | S (+120) | N2. **N7 waits for T1** (backbone § 10 item 1). `bb-folds` measures the fold equivalence beside it |
| **T2** | `offline_run.py` names one concept per file; a leg is a row. | `scripts/{offline_run,offline_trace,offline_keys,offline_legs,last_green,gate}.py` (`OFFLINE_RUN_READS`), `tests/world.py` and `tests/factories.py` (imports), `webapp/e2e/serve_app.py` (imports), `docs/developer/offline-run.md` | T1; **after N2+N3's landing** (they own `_unvouched`) | no / no (`WORLD` is a literal, `offline_world.py:73`; the split moves no request) | L (≈ −300) | every later backbone move that edits a leg's reader: they edit `offline_legs.py` afterwards. Run it between backbone batches, never beside one |
| **T3** | Lanes fold what they build twice. (a) CI restores the gate's kept greens (`actions/cache` on `.gate_cache`, keyed as `last_green.py` keys them; today `ci.yml:98` caches only eslint's). GitHub scopes a cache to the ref that wrote it, so a push to `main` cannot read its PR's cache: the saving is a PR restoring `main`'s greens and rerunning only the optimizers whose sources moved ((s): offline-run reruns whole on every run, 81 s). **Inference**, and small while backbone moves touch every optimizer. (b) Potter's straight run is built once per gate: `walk-world` builds it traced, `offline-run` adopts it as its straight leg. w10-tests declined the other direction because `walk-world` is on playwright's critical path; this direction makes the slow check wait on the fast one. **Unverified**: `walk-world` nests its L4 run `into=` potter's home (`offline_run.py:3055`), and I have not shown the straight trace reads the same from a home that holds it. At most 50 s on the desk (s); cut the link if the traces differ. | `.github/workflows/ci.yml`, `scripts/{gate,last_green,offline_run}.py` | T2 | no / no | S | N0 (`gate.py`, disjoint rows) |
| **T4** | A rule is a table; a walk is a leg. Each rule a fact reaches only through a round is exposed as a pure function by the backbone move that owns its module, and its walk is deleted with it. The world gains the door hand-seating stands in for: a cycle held mid-walk (`world.campaign(hold_at=cell)`, by `FakeBackend`'s `Hang`, an event, never a clock). | `tests/test_{scoring,spend,security}.py`, `tests/{factories,world}.py`, `scripts/offline_world.py`; production functions land in their owners' moves: which-stop in `run_stop.py` (**N5**), the walk's budget cut and the round-file refusal (**N8**, **N7**), the inner stop rule in `inner/spawn.py` (**N11**), the round close (**W**) | each link after its backbone move; the mid-walk door after N4 (`Session` always bound) | no / no | L (≈ −800 to −1,300 of tests) | none in production: the backbone moves already carry "a pure function where the rule is decided" (`bb-shared.md` § Tests). This move deletes the walks they make redundant |
| **T5** | A guard at one choke point is tested once, over the table of its doors. | `tests/test_{security,identity}.py` | T0 (2); N12 (one row per command is the choke point for command guards) | no / no | L (≈ −1,500 to −2,500, unmeasured) | — |
| **T6** | Every parked fact is a leg's reader or is deleted by a named mutation; the world's missing doors. Legs added: an operator's act stepped between a command's two steps; an L4 outer pressed past one cell (the `UntakenBoughtRecord` row); a scoring pass paused in its bench pass (S8, S14); `replicated` with a row gone (S9, S10, S12). Doors: `World.campaign(connector=)` (moved panel); a knob layer per tier. The estimator's corpus is the L4 leg's outputs, committed under 1 MB (decided 2026-11-27). The key fixpoint: `Canon` refuses a trace value that embeds a held key. After N13: a `retuned` leg (two targets, one group hold, origins first, adopt selected, `publish` read back). | `scripts/{offline_legs,offline_world,offline_keys}.py`, `tests/world.py`, `tests/test_{identity,scoring,spend}.py`, `tests/fixtures/` (the corpus) | T2, T4; W (`inner_campaign_id` keyed by content makes the fixpoint true); N13 for its leg | no / no for the readers; **the L4 corpus re-keys the estimator** (its key then reads outputs on fixed inputs), so that link rides **W** | L | W (`assets/behaviour_keys.json`) |

**Price of T6's new legs, in gate seconds.** (s) `tests-survey.md` § E: 59 children, 5,680 child-seconds, 753 s
of span on the desk; CI's whole check is 81 s. So one more child is ≈ 96 child-seconds and ≈ 13 s of span on
the desk, ≈ 1.4 s on CI. T6 adds ≈ 4–6 children (the others extend an existing leg's reader):
**+50 to +80 s desk, +6 to +9 s CI.** T7 below must pay for it first.

| Move | Root | Whole file set | After | Wipe / re-key | Size |
|---|---|---|---|---|---|
| **T7** | A leg runs on the optimizers that add something to it. Today every leg runs for all five built-ins; the pause/press family alone is 1,701 of 5,680 child-seconds and the skipped pair 920 (s). T0 (1) says which (leg, optimizer) children run no line and take no decision the others do not. Those go. Straight, resumed and wounded stay for every optimizer. | `scripts/offline_legs.py`, `tests/CLAUDE.md` (the charter's "every optimizer at once"), `docs/developer/offline-run.md` | T0, T2; fork F2; **after W** (N7, N8 and W lean on every leg as their judge; the matrix is thinned only once they have landed) | no / no (a straight run is every key's input and stays) | S; **saves ≈ 1,000–1,500 child-seconds on the desk (130–200 s of span), ≈ 15–20 s on CI, inference until T0** |

**Order.**

```
N2+N3 ─ T1 ─ (N7 may start) ─ T2 ─ T3
N9 ─ E1 ─ N10 ─ E2
T0 (now, read-only) ─ F1, F2 ─ T5 (any time), T8 ; T7 after W
T4: one link behind each of N5, N7, N8, N11, W
W: chains (a)–(d) + W(e) = M1, M2, M3, E3, T6's corpus link
N13 ─ T6's retuned leg
```

Re-keys: none of mine adds a landing. Everything that moves a key rides W. Wipes: none of mine adds one.

---

## 6. Forks for the operator

**F1. The desk's 9×: cut in the repo only, or also move the engine lane.** (s) `tests-survey.md` A, D: on
one commit the desk takes 636 s for pytest and 753 s for the offline run where CI takes 70.6 and 81.3. A
file create on the desk's NTFS costs 12–45× ext4 on the same box; `fsync` costs the same on both; it is not
the engine's CPU (63 s against 69 s). By the operator's rule a resource limit is a repo defect, so the
defect is stated as: **a run and a fact create more files than they need.** How many is unmeasured.
- (a) Repo only: T0 (3) counts creates per world campaign and per fact's home by `data_root.py` kind, and
  **T8** cuts the largest kinds (below). T4, T5 and T7 cut how many runs there are.
- (b) (a), and the gate's engine checks also run under WSL ext4 on the desk (the repo already repairs its
  lockfile and reproduces CI flakes there). Windows keeps the web lane and one smoke leg.
- **Recommend (a) first, and decide (b) on T0's two numbers** (creates per run; one full gate under WSL).
  My expectation, an inference: (a) reaches perhaps a third of the factor, because a real run through run
  init must still write a ledger, a charge book and its round files. If T8 cannot halve the creates, (b)
  is the only way the desk gate nears CI's 273 s, and it is the operator's to choose because it changes
  which platform the desk proves.

**T8 (conditional on T0 (3)).** Root: a file is created where a fact needs it. Candidates, each kept only
if the count shows it: a fact's home starts from the bytes a fresh data root always writes, made once per
session (`conftest.py::cold_start` already pays the imports once); a cycle's derived files (`index.json`,
`dashboard.json`), which after N7 are views of one fold, are written at a round boundary and at `drain()`
where the count shows a rewrite per record. The second is a product change (the run folder is the headless
UI, `project_folder_is_headless_ui.md`), so it is built only if derived rewrites exceed half of a run's
creates, and is then asked with that number. File set: `tests/{conftest,world}.py`; for the second,
`infrastructure/projections/*` after N7. No wipe, no re-key.

**F2. Does every leg run for every optimizer?** The charter says "an invariant of the walk is a leg, every
optimizer at once" (`tests/CLAUDE.md`).
- (a) Keep it. The offline run stays the gate's costliest check and each new leg costs five children.
- (b) A leg runs on each optimizer that adds a line or a decision to it, decided by the run's own coverage
  and written in the leg's row; straight, resumed and wounded stay universal.
- **Recommend (b)**, after T0 (1) shows the list. The invariant a leg proves is the loop's. A built-in that
  takes the same path through it proves it twice.

Two forks only. Whether the editors get their own package is settled by `docs/architecture.md:197` (§ 2A),
and whether derived files may lag a round is asked only if T0 (3) gives a number worth asking with (T8).

---

## 7. Rows

### `## 07` (the editor rows; the others are the backbone's)

| Row | Closed by |
|---|---|
| Params are not one fold | N9 (backbone § 8) |
| A resolved dataset is resolved again past the seam | N9; E1 leaves `loaders.py` to it |
| A knob's provenance is diffed | N9; its mint field on W |
| An origin finding with an unknown row is dropped unserved | **E2** (in `datasets/origin_resolve.py`) |
| The node document is typed two ways; the L2 steer | N9; the steer **M2** on W. Its edge "the draft does not record its opener": **E3** on W. Its edges `sp_hash` answering `""` and `config_key` stored beside its inputs: W's `sp_hash` rider (backbone) |

### `## 09`

| Row | Closed by |
|---|---|
| A whole-candidate verdict books a placeholder axis | **M2** on W |
| The plugin contract is spread over seven modules | N3. X3 adds: `optimizers/paper_templates.py` is "a built-in's package" to the example, so N3 re-homes or copies it |
| "wound" survives in potter's dispatch hub | **M2** on W |
| CAPO's settled race path runs in no offline leg | **Closed already** by its re-test (X5); delete the row |
| "slot" survives in the text an LLM reads | residual: a prompt edit lands with its paid comparison (tune 1) |
| `l1_critique` on minimax | residual: the paid proof |

### `## 10`

| Row | Closed by |
|---|---|
| The paid L4 browser walk's stop | residual: sized from a paid depth-2 run |
| The outer's edit menu offers fields of nodes that never fire | residual, a feature. After N7 "which nodes called" is a read of `CycleState`; the served-reads design owns the menu |
| No L4 fixture buys an outer cell ahead | **T6** (the pressed L4 leg) |
| The estimator has no golden corpus | **T6**'s corpus link, on W (it re-keys the estimator) |
| An inner campaign's id is keyed by the instrument | N11 builds, W lands (backbone); **T6**'s fixpoint check proves it |

### `## 14`

| Row | Closed by |
|---|---|
| The paper harness tracks no named tree | residual: one defect in `paper/`, outside these subsystems |
| Two wounded legs move under load | residual until reproduced. T1 helps: the suspect is a `derived_file_stale` warning under lock contention, which `derived` would show as a moved file instead of a moved decision |
| Smells the test-shape split left (a round costs what its cells cost) | F1 for the desk factor; **T8** for the write path, if T0 (3) shows it; **T4** for the facts |
| One guard is tested once per door | **T5** |
| The capo offline bench turns on one seed | **T2** (a leg row takes a seed list; +1 child, priced in T6's budget) |
| `tests/test_spend.py` holds the walk's tests | **T4** (the inner stop rule after N11) |
| An operator's act is atomic in the offline world | **T6** |
| No door yields a dataset with a moved panel | **T6** (`World.campaign(connector=)`) |
| A knob layer's tiers have no world example | **T6** |
| 19 parked facts wait for a world door | **T6** |
| The suite runs ~3.6 s over `7dce00a96` (archive) | residual by the operator's rule ("a cheaper run, not fewer"); F1 and T8 are the cheaper run |
| Vitest's start meets load from outside the gate lock | residual: a Windows re-test; lapses under F1 (b) |
| A vitest test's 5 s budget pays a fresh module graph | residual: the webapp's, outside these subsystems |
| capo's skip twin moved once on the Windows desk | residual until reproduced; **T2** pins a leg's pause point in its row |
| No door holds a world cycle mid-walk, a refused inner rebase or a raised mid-run ceiling | **T4** (the mid-walk door; the inner stop rule after N11); the ceiling raise's door after N10 (`jobs/holds.py`) |
| A torn-bill fact takes 3.08 s | residual: a desk reading (0.02 s on Linux); lapses under F1 (b) |
| Nothing checks that an offline run reproduces the keys it wrote | **T6**'s fixpoint check, after W |
| A rule the suite reaches only through a round | **T4** |

Backbone § 8's residual rows in these subsystems: "06 child-process facts" stays residual (no move here
changes how a child is spawned); the other three are in the tables above.

---

## 8. Weakest points, and what to measure

1. **T5's size is a guess.** "One guard per door" has never been counted (`tests-survey.md`: "not measured,
   so not ranked"). *Measure (T0 (2)):* run the two files under `sys.monitoring` as the offline run does,
   and group tests by the first function under `shared/identity.py`, `presentation/api/deps.py` and the
   store's tenancy checks that each reaches. If no guard has more than three tests, T5 is dropped.
2. **T7's saving is an inference.** *Measure (T0 (1)):* `offline_run.py --coverage` already files ran-lines
   per process; diff them per leg family across optimizers, and diff the legs' `decisions` shape. A child
   stays if it adds a line or a decision kind.
3. **T1's canonical form may not exist cheaply.** Derived files hold clocks, durations and money rounded
   from floats. *Measure:* run one tree twice and diff the four files raw; the fields that differ are the
   mask. If `readout.log` differs in prose order, it is compared as a sorted set of lines or left out and
   named. N7 does not start on `derived` until the self-diff is empty.
4. **The wire-schema link of M3.** *Measure:* on the offline world's L1 requests, dump the schema
   `build_l1_response_schema` emits and the one derived from `build_l1_response_model(...)`; one differing
   byte makes it a trace move with no behaviour reason, and the link is cut.
5. **X3 is N3's to resolve, and M1 depends on how.** If `bb-fence` routes `send_rows` and `crowned` through
   face methods before this design is read, M1 becomes "delete two face methods and move two files", still
   on W. *Check at its landing:* `git grep -n "row_policy\|selection" -- promptpotter/application/optimizer_contract.py`.
6. **The datasets ladder is held by eleven file rows, not a package rule.** A new editor file is unranked
   until someone adds its row. *Measure:* N0's `ladder_edges` before and after E1 (expected −7), and that
   N0's check is red on a `datasets/` file with no row.
7. **F1 may not hold inside a full gate.** The 9× factor is per check, alone. *Measure (T0 (4)):* one full
   `gate.py` under WSL on the desk, against 1,000–2,300 s (m: the gate lines of fourteen `fullgate_w11*.log` runs) and CI's 273 s.
8. **Test tiers were not re-censused at the tip.** The class shares used here (102 facts on shared runs,
   249 `offline` facts, 296 pure) are the survey's at `42bd9ca42`; my own counts at `2e984fe58` are
   single-line greps (696 `def test_`), which miss multi-line signatures.
