# eva: a formula calls one table of functions, a matcher being a row of it, and its language reads lists and fields

(The file's name still ends "and-templates": templates left this link for link B, see D8. The path is kept because
other briefs cite it.)

**ROOT:** the evaluator root (`briefs/evaluator-root-plan.md` § 6; its ledger number is the lander's, no ledger section
exists yet): "A campaign's evaluator is one map of expressions over the run's record: no kind, no reader with a formula
of its own, and every key reads the closures its reader reads." This is its link A: the function table and the
language. A formula's callables are one host-installed table (`FUNCTIONS`), a matcher is a row of it like `max`, its
names have one owner and its rows one binding, and the safe AST gains constant lists, one bounded generator and a
string argument to any function. It moves no key and no decision. What it does not remove: four readers still ask
whether a row grades a gold (D4), through one def. That question goes at link B, when the evaluator names its answer
reader itself.

**FILE SET** (every file this chain edits; § File set names each def and holder):
- `promptpotter/application/scoring/formula/`: `functions.py` (new), `matchers.py`, `compiler.py`
- `promptpotter/application/scoring/evaluators.py` (one import and one `NameOwner` deleted, one reworded)
- `promptpotter/application/datasets/draft_build.py`
- `promptpotter/application/pipeline_resolve.py` (the `formula.matchers` import line and `Resolution.labels`, no
  other def)
- `promptpotter/application/optimizers/potter/dispatch/injections/catalogues.py`
- `promptpotter/shared/composite.py` (`_FORMULA_BUILTINS` deleted, one comment corrected)
- `promptpotter/domain/cell_terms.py` and `promptpotter/domain/scoring.py` (one comment line each: the citation of
  `CELL_INTRINSIC_NAMES`)
- `scripts/matcher_verdicts.py`, `scripts/build_specs.py` (re-points; neither is the holdout)
- Test setup rewires and one fact's rows: `tests/rules/test_scoring_formula.py`, `tests/edges/factories.py`,
  `tests/edges/test_launch_refusals.py`, `tests/edges/test_measurement_archive.py`
- Docs: `docs/developer/stable-api.md` (§ the addressable namespace, the entry-point group),
  `docs/research/structured-output.md` (one citation), `promptpotter/application/scoring/judges/CLAUDE.md` only if
  it cites a name you delete
- Generated, by their scripts: `docs/specs/matcher-verdicts.generated.json` (must come out byte-equal),
  `scripts/complexity_ledger.py::BASELINE`
- **No hunk, though they hold the word:** `docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`,
  `promptpotter/presentation/api/served_contract.py`, `webapp/components/criterion/Criterion.tsx`,
  `promptpotter/application/datasets/draft_campaign.py`, `tests/rules/test_search_point.py` (census 1).

**ROWS IT DISSOLVES:** none at this link. The root's rows (`briefs/evaluator-root-plan.md` § 6 "Rows dissolved")
close at links C, E and F. It files no row and spawns none.

## House rules
**Model: Opus.** Two links:
1. one table: `Matcher` and `MATCHERS` become `Function` and `FUNCTIONS`, the arithmetic builtins are rows of it, one
   entry-point group, one name owner, one binding for the eval;
2. the language: constant lists, one bounded generator, strings as any function's argument, and the pure cell-time
   rows `field`, `keys`, `same`, `average`.

**BASE: `<BASE>`** = `origin/release/next` at claim; record its sha after a fresh fetch and use it everywhere. Every
`file:line` below was read at `906c28cbb` (v0.9.2). At publish, release/next = main = `60157bdea` (box and deploy
files only over `906c28cbb`), and r21c's links 1 to 3 are landing on it as one commit, so your base holds them: lines
in `pipeline_resolve.py` and `tests/edges/factories.py` have shifted. **Cite defs; recount every line and count at
your base.** `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test function, no judge hunk.** The judge is the legs as they stand. Each link proves itself by its
   probes, one printed throwaway (never committed), `gate.py --changed`, and at the tip `--against <BASE>` and
   `--digests`. Expected under `--against`: every leg's decisions, requests and derived files read UNMOVED.
   - Test hunks are setup rewires (an import, a renamed symbol or keyword), each named in its commit body. No
     assertion is ported.
   - **The one fact that grows:** `tests/rules/test_scoring_formula.py::test_a_formula_reaching_past_the_ast_allowlist_is_refused_at_compile`
     (`:226`) gains rows, no new function. The loss it is admitted for: an expression a user or the check-in writes
     runs on the multi-tenant hosted box, so a construct that reaches arbitrary code is silent and unrecoverable, and
     no leg sends one. Name it in link 2's commit body.
2. **No designed red:** every check is green at `<BASE>`. Any red at base stops you, named.
3. **You file no ledger row and edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim. `common.md`'s SPEC line does not apply: your spec is
   `briefs/evaluator-root-plan.md` § 2, § 3 and § 6, and no ledger section is yours.
   - **The one red a link may end on:** `doc-claims` on `docs/specs/code-debt-cleanup.md`'s one citation of
     `MATCHERS` / `Matcher` (`:543` at `906c28cbb`). Name it in the commit body and the report; the lander's ledger
     edit clears it. Any other red stops the link.
4. **The holdout is not yours:** never edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/` or `scripts/gate.py`. Two of them pin names here, and both pins must
   keep reading true with no hunk:
   - `scripts/gatehouse/faults.py:32-38` keys three swallowed faults by `application/scoring/formula/matchers.py::_label_match`,
     `::_json` and `::_meetings_met`. So `matchers.py` keeps its name and those three defs keep theirs.
   - `scripts/offline_run.py:181` imports `compiler.py::scoring_revisions`. It keeps its name, module and result.
5. **Entry-point parity:** every def this chain moves sits in `application/scoring/` or below a reader in
   `application/`, so all five entry points meet it on their existing channel. No adapter takes a hunk.
6. The co-author line names the model you run as.
7. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree and no `/tmp/hb` run, whatever
   `common.md` § Proof says.
8. **Data:** this chain moves no key and ships no landing step. A landing-key move is a stop (see § Keys).

**NOT LANDED** (on `origin/release/next`; otherwise say which link is there and build from the first one missing):

| Link | Check | Prints at `906c28cbb` |
|---|---|---|
| 1 | `git grep -c "FUNCTIONS = Registry" origin/release/next -- promptpotter/application/scoring/formula/matchers.py` | nothing |
| 1 | `git grep -c "MATCHERS = Registry" origin/release/next -- promptpotter/application/scoring/formula/matchers.py` | 1 |
| 2 | `git grep -c "ast.GeneratorExp" origin/release/next -- promptpotter/application/scoring/formula/compiler.py` | nothing |

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/eva <BASE>`. If `origin/wip/eva` exists, continue from it (read
  `git log` and `git show` on it first).
- ENV as `common.md`. Push only `wip/eva`, `arc/eva` and `out/eva-report`.
- Commit as soon as your first edit compiles. Push `wip/eva` after every commit, and make a `wip:` commit at least
  every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**Each link ends** with:
1. its probes read;
2. `python scripts/gate.py --changed` green;
3. one commit whose body names `eva` and the link;
4. `git push origin HEAD:refs/heads/wip/eva`.

**WAITS-ON** (any false: stop, build nothing, say which):

| Guard | Check | Must print | At `906c28cbb` |
|---|---|---|---|
| **the proof is the one the lead read** | `git rev-parse --short=9 origin/out/ev0-report` | `f7290df1a` | - |
| **its judge check passed** | `git show origin/out/ev0-report:report.md \| grep -c "^CHECK 2: PASS$"` | 1 | - |
| **its two fails are the accepted two** | `git show origin/out/ev0-report:report.md \| grep -cE "^CHECK 1: FAIL .*a block with no .per_cell. needs\|^CHECK 3: FAIL CAPO's cut needs"` | 2 | - |
| the table stands | `git grep -c "MATCHERS = Registry" <BASE> -- promptpotter/application/scoring/formula/matchers.py` | 1 | 1 |
| the allowlist stands | `git grep -c "_CALLABLE_NAMES" <BASE> -- promptpotter/application/scoring/formula/compiler.py` | 3 | 3 |
| the holdout's pins stand | `git grep -c "formula/matchers.py::" <BASE> -- scripts/gatehouse/faults.py` | 3 | 3 |
| the name is free | `git grep -cE "\bFUNCTIONS\b\|class Function\b\|promptpotter\.functions" <BASE> -- promptpotter scripts tests docs webapp` | nothing | nothing |

(The `\|` in a table cell is a plain `|` in the command.)

The first three guards are the gate on this chain. `briefs/ev0-one-language-holds-every-shipped-grade-judge-and-bar-proven-on-banked-legs.md`
is link 0, and it has reported (`origin/out/ev0-report`, `f7290df1a`): check 2 passed, checks 1 and 3 failed, each
for one cause, and **the lead accepted both causes on 2026-12-18 because neither is in this link**:
- check 1: a scoring block with no `per_cell` grades objective = fitness today, so link B's landing rule translates
  such a block to `objective: fitness` (the plan's general rule charges it a miss share);
- check 3: CAPO's norm reads a length taken at proposal time (816) where the cells measured 1087, two lengths under
  one term; link E keeps one, the measured one.

A branch at another sha, a `CHECK 2` line that is not `PASS`, or a fail line naming another cause: build nothing,
report `NOT RUN: ev0` with the lines you read. Read the report's "Grammar added to `_ALLOWED_AST_NODES`" and
"Functions beyond § 2's list" paragraphs as a cross-check: § Link 2's rules are the decision, never a silent widening.

- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:** `landing_key.json`'s `key` (`906c28cbb`: `32e6e59479390a39`),
  `served_contract.py::SERVED_CONTRACT` (`906c28cbb`: `8a857057c18b0b79`), and `--digests`.
- **Where the landed tree contradicts a decision below, stop that link on the green prefix and name the def and the
  contradiction; never redesign it.**

**RUNS BESIDE: r21d and evd.**
- **r21c's links 1 to 3 are in your base** (`briefs/r21c-a-seat-judges-its-arm-once-as-its-author-and-a-call-key-meets-its-models-range.md`):
  `pipeline_resolve.py::laid_config`, `tests/edges/factories.py`'s `Spawner` rewire and `OptimizerChoice`'s fold are
  landed text, no longer a fence.
- **r21d** (being planned: r21c's links 4 and 5, re-rooted on "the catalogue read is keyed by the selection's root,
  not the process-global `entered_home()`"). Its file set is `infrastructure/llm/model_catalogue.py`,
  `domain/campaign.py`, `domain/pipeline_params.py`, `application/optimizer_manifest.py`, the bench node files
  (`bench/children.py` among them; you edit no file under `bench/`), `pipeline_resolve.py::Resolution.refuse_unrunnable`, the tail of
  `maintenance/steps.py`, and the generated `landing_key.json`, `openapi.generated.json`, `types.generated.ts` and
  `served_contract.py`. Against yours it shares, at disjoint defs:
  - `application/pipeline_resolve.py`: r21d owns `Resolution.refuse_unrunnable` (`:501-508`) and its import near
    `:103-104`. You own the `formula.matchers` import line (`:40`) and `Resolution.labels` (`:549-556`), nothing
    else in the file.
  - `scripts/complexity_ledger.py::BASELINE`: both may raise a row. The lander regenerates it, never merges it.
  - Nothing else. You touch none of the four generated files r21d moves (§ Keys), nor `bench/node_context.py`,
    `domain/campaign.py`, `optimizer_manifest.py`, `model_catalogue.py` or `maintenance/steps.py`. In
    `tests/edges/factories.py` you own the `formula.matchers` import (`:37`) and `revise_matcher` (`:408-412`); if
    r21d's plan names that file, it is at another def.

  **The term roster is cut from this chain, to link B** (this brief overrides `briefs/evaluator-root-plan.md` § 6
  here): `CellTerm`, `CELL_TERMS`, `Connector.cell_terms`, `INNER_CELL_TERMS` and the body of
  `domain/cell_terms.py` take no hunk, 88 hits / 23 files at `906c28cbb` that you leave. Your one line in
  `domain/cell_terms.py` is the comment at `:80` (D9). You touch neither `connectors/protocol.py` nor
  `inner/spawn.py`.
- **evd** (`briefs/evd-a-split-holds-validation-rows-no-optimizer-draws.md`): no shared source file. Both may raise
  `BASELINE`; the lander regenerates it and never merges it.
- Any other chain beside eva: the lead checks the file sets first.

## What this link decides (final)
- **D1. The name is `FUNCTIONS`, never "library".** The repo already serves a read named library
  (`read_params.py::LibraryParams`, `command_kinds.py::ReadKind.LIBRARY`, route `/library`). The plan's prose says
  "the library"; in code the table is `FUNCTIONS`, its row is `Function`, its entry-point group is
  `promptpotter.functions`. All three names print nothing at `906c28cbb`.
- **D2. Layout, one import direction: `matchers.py` imports `functions.py`, never the reverse.**
  - `formula/functions.py` (new) holds `Function`, the absent sentinel (D10) and the rows that need nothing of
    `matchers.py`: the arithmetic builtins (`compiler.py`'s `_numeric` and `_pow` move with `pow`), and link 2's
    `average`.
  - `formula/matchers.py` keeps its name, its match implementations and their rows, and gains link 2's `field`,
    `keys` and `same` (they read its `_json`, `_graded_fields` and `_field_value`, and `_json` cannot move: the
    gate's fault table pins it). It holds the table (`FUNCTIONS = Registry(...)`, loaded from both files' rows) and
    the table's readers where they stand (`fitting_matchers`, `drafted_matcher`, `refuse_gold_outside_contract`,
    `admits`, `reply_form`, `fitness_scale_of`, `contract_revisions`).
  - So no reader's import line moves, and `bench/node_context.py`, `datasets/prompts.py`,
    `datasets/startability.py` and `datasets/draft_patch.py` take no hunk. Link B re-homes the table and its readers
    onto the evaluator.
  - **No new row adds an `except`.** `scripts/gatehouse/faults.py` is the census of swallowed faults under
    `formula/`; a new one needs a row there, which is the holdout's. `field` reads through `_json` as it stands;
    `keys` uses `json.loads` as `_field_hits` does, so a gold that is no JSON refuses alike. D10's re-raise is not a
    swallow and needs no row.
- **D3. The row is flat.** `Function` is today's `Matcher` (`matchers.py:330`), `score` renamed `call`, with the
  gold-contract fields defaulting to "reads none" in the idiom two of them already use (`form: str = ""`,
  `labels: bool = False`): `gold = ""`, `grades = None`, `reads = ""`, `ports = ""`. One new flat field,
  `series: bool = False`: the row folds a run of numbers, so it may take link 2's generator. `average`, `min` and
  `max` state it, no other row. `_validate` (`:542`) keeps its three refusals for a row that states a `gold` (no
  `ports`; `labels` with no `form`; `fields` with `two_valued`), and refuses a row that states any of `grades`,
  `answer`, `form`, `labels`, `admits`, `ranking`, `fields` or `ports` without a `gold`. No sub-object, and no
  `paid` field: nothing reads paid-ness until link B's `model`.
  - **`score` → `call` is a rename with no alias.** No shipped package and no `examples/` plugin registers a
    matcher (census 3), so a third-party row is told by the CHANGELOG line and nothing else. Every in-repo holder,
    the two `score=` keywords included, is in census 1b.
- **D4. "A matcher" is a row that states a `gold`, asked through one def:
  `matchers.py::_matcher(name) -> Function | None`.** ("Grader" is taken: `evidence/head_to_head.py::Grader`,
  `::comparison_grader`. "Matcher" is the word every kept reader already uses: `scoring_matcher`, `drafted_matcher`,
  `fitting_matchers`, `Scorer.matcher`, `MATCHER_KEY`.) All ten rows of today's table state a gold (`rr`'s is "no
  gold text: the truth's rank among the backend's candidates", `:532`, though its `grades` and `answer` are `None`),
  and no builtin or new row does, so the set of matchers is exactly today's table. Four readers mean "a matcher",
  not "a function", and each asks the one def, so each returns what it returns today:
  - `_called` (`:619`), and through it `matcher_of` and `contract_revisions`;
  - `fitness_scale_of` (`:616`): `max(...)` alone is a score, never a rate;
  - `fitting_matchers` (`:563`): a builtin's `grades is None` must not list it as fitting every bank;
  - `compiler.py::split_scoring_block`'s `matcher:` key (`:456-457`): a matcher's name, never `max`.

  **`_emits_two_valued` (`:592`) is not one of them.** Two-valuedness is any row's property: it asks the called
  row's own `two_valued` (any `FUNCTIONS` row, `:605`), then the `min` / `max` clamp rule (`:607`) as today. Every
  builtin states `two_valued=False`, so every reading is unchanged; `same` states `True`, so link B's
  `fitness: same(...)` reads two-valued with no hunk there.

  **`matcher_of` keeps its name** (`answer_of` is taken: `infrastructure/store/measurement_archive.py::answer_of`),
  and its rule: the one matcher an expression calls, `None` where it calls none or several. Link B deletes it for
  `Evaluator.answer`. `compiler.py::scoring_matcher`, `Scorer.matcher`, `drafted_matcher` and `fitting_matchers`
  keep their names too: links B and C delete them, and a rename here is churn they redo.
- **D5. `fields_match` stays a row.** Link 2 proves it is expressible (`average(same(field(predicted, k),
  field(ground_truth, k)) for k in keys(ground_truth))`), printed, and deletes nothing: its field verdicts
  (`Function.fields`, `Grade.field_hits`) have readers until link C, which deletes the row with them and ships the
  step for filed text (this brief overrides the plan's link A line "`fields_match` is an expression" to that).
- **D6. `Evaluator.answer` is link B's.** The name `Evaluator` is held by `domain/fitness_fold.py::Evaluator` until B
  deletes that family.
- **D7. Ids do not move.** `contract_revisions` (`:632`) files a called matcher's revision where it is past 1, through
  `_called`. Under D4 a builtin or a new row is never "called" in that sense, so a formula holding `max(...)` keeps
  its id whatever revision that row states. The builtins and the four new rows state revision 1.
- **D8 (the lead's cut). `render`, `score_of` and constant dicts are link B's, not yours.** They serve the judge,
  which B re-homes as `model`; a template has no bound until its caller exists, and this link ships no bound it
  would have to design. So `ast.Dict` stays refused here, and ev0's check 2 (the one place the proof used a dict)
  is B's evidence, not a construct you owe.
- **D9. One owner of a function's name, one binding of its call** (link 1).
  - **Names.** `compiler.py::EVAL_BUILTIN_NAMES` is every `FUNCTIONS` row's name plus the eval's own helpers
    (`__numeric__`, link 2's cap helper). Its one owner is the `NameOwner` at `evaluators.py:102`, reworded "a
    function every formula may call". The matcher `NameOwner` (`:97`) and its import (`:8`) are deleted: two owners
    of one name refuse at import (`_validate_registry`, `:113-127`, run at `:130`).
  - **Binding.** `compiler.py::_evaluate` builds, for each call, one dict
    `{**namespace, "__builtins__": {row.name: row.call for row in FUNCTIONS.table.values()} | helpers}`, with
    `__builtins__` written last, and evals with that dict as globals and no locals. Not frozen at import:
    `tests/edges/factories.py::revise_matcher` swaps the table's loaded rows and must still reach the eval, and
    `test_launch_refusals.py`'s spy must still be called. Not bound in `cell_namespace`: `paired.py:355` and
    `evidence/read.py:658` evaluate without it. One globals dict, because a generator's body is a nested scope
    that never reads eval's locals. `cell_namespace`'s binding of matcher scores (`:232`) is deleted.
  - So `CELL_INTRINSIC_NAMES` (`:254`) equals `CELL_BOUND_NAMES`: fold it into that name (its readers at `:259` and
    `:265-269`), and re-point the two comments that cite it (`domain/cell_terms.py:80`, `domain/scoring.py:46`),
    one line each.
  - **The eval's globals keep a restricted `__builtins__`, always present**: a name that is no row and no term is
    a missing term at evaluate, as today, never Python's builtin.
- **D10. "Absent" is one sentinel, `functions.py::ABSENT`** (the plan's § 2 sentinel; link B reuses it. The name
  is free under `scoring/`; `maintenance/steps.py` holds a private `_ABSENT`, a `dict.pop` default, another
  thing). The cap helper of link 2 is `__bounded__`, beside `__numeric__`. `field` returns `ABSENT` where the value
  is no object or lacks the name. `same` over it is 0.0, as `_field_hits` scores a field the reply lacks.
  `average` over it raises as any arithmetic does: skipping an absent value is a round-time aggregate's rule
  (link E's `mean`), never a cell-time row's. `_numeric` and `_evaluate`'s `float(raw)` raise `ScoringTermMissingError` on it, and `_evaluate`
  re-raises that error ahead of its `except Exception` (`compiler.py:194`), which today re-wraps it as a plain
  `ScoringFormulaError` and loses "unscorable".

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.

1. **Every holder of the two names.**
   `git grep -cE "\bMATCHERS\b|\bMatcher\b" <BASE> -- promptpotter scripts tests docs webapp ':!tests/edges/step_homes'`:
   63 hits / 16 files at `60157bdea`:

   | File | Hits |
   |---|---|
   | `promptpotter/application/scoring/formula/matchers.py` | 27 |
   | `promptpotter/application/scoring/formula/compiler.py` | 8 |
   | `promptpotter/application/pipeline_resolve.py` | 3 (`:40`, `:551`, `:553`) |
   | `promptpotter/application/datasets/draft_build.py` | 2 (`:25`, `:238`) |
   | `promptpotter/application/optimizers/potter/dispatch/injections/catalogues.py` | 2 (`:20`, `:52`) |
   | `promptpotter/application/scoring/evaluators.py` | 2 (`:8`, `:97`) |
   | `tests/rules/test_scoring_formula.py` | 6 |
   | `tests/edges/factories.py` | 3 |
   | `tests/edges/test_launch_refusals.py`, `scripts/matcher_verdicts.py` | 2 each |
   | `scripts/build_specs.py`, `docs/developer/stable-api.md`, `docs/research/structured-output.md` | 1 each |
   | `docs/specs/code-debt-cleanup.md` | 1 (`:543`, the lander's) |
   | `docs/specs/openapi.generated.json` | 1 (`:6480`, **stays**) |
   | `webapp/components/criterion/Criterion.tsx` | 1 (`:163`, **stays**) |

   **The two that stay cite no deleted def.** `openapi.generated.json:6480` is `"title": "Matcher"`, pydantic's
   auto-title of the field `draft_campaign.py::DraftCriterion.matcher` (link C deletes that field).
   `Criterion.tsx:163` is the picker's label `name="Matcher"`, a word on screen. No served description cites
   `MATCHERS` or `Matcher`. Renaming either is renaming a served field: not this link.

   `matcher_of` keeps its name (D4), so its holders take no hunk for it: 11 hits / 5 files, `draft_campaign.py` and
   `tests/rules/test_search_point.py` among them.

   **1b. Every holder of the row's `score`,** which the regex above cannot see. Read each:
   - `.score` reads: `compiler.py:232` (deleted, D9), `scripts/matcher_verdicts.py:30`,
     `tests/rules/test_scoring_formula.py:49`, `:153`, `tests/edges/test_launch_refusals.py:25`;
   - `score=` keywords: every row of `_BUILTIN`, `tests/edges/test_launch_refusals.py:31` (`score=spied`),
     `tests/edges/test_measurement_archive.py:208` (`revise_matcher(..., score=lambda *_: 0.0)`, which
     `dataclasses.replace` refuses with a `TypeError` once the field is `call`).

   Confirm with `git grep -nE "\.score\b|\bscore=" <BASE> -- promptpotter/application/scoring/formula scripts/matcher_verdicts.py tests`,
   sorting each hit into "the row's field" or "another object's `score`". A row-field hit outside § File set is a cut.
2. **The allowlist's two sources, and the mirror.** `git grep -n "SAFE_BUILTINS" <BASE> -- promptpotter`: 4 hits / 2
   files (`compiler.py:54`, `:69`, `:110`; `shared/composite.py:80`, a comment). `_CALLABLE_NAMES` (`compiler.py:110`)
   is their union with `MATCHERS.table`; `_helper_arguments` (`:113`) lets a string argue a matcher alone.
   - **The mirror goes** (Symptom 3): `shared/composite.py::_FORMULA_BUILTINS` (`:81-99`) and its one read in
     `extract_evaluator_names` (`:108`). That def already drops every name not in `available`, and `available` is
     the round's evaluator values, which never hold a function's name (`fitness_fold.py::_channel_means` keys only
     answered channels; a term named like a function is refused at entry). Confirm it:
     `git grep -n "extract_evaluator_names\|_FORMULA_BUILTINS" <BASE> -- promptpotter scripts tests` (4 lines, all
     in `composite.py`, at `60157bdea`; no test names either). If a fact does pin the set at your base, delete that
     fact's rows with it and name it. If a caller can hand `available` a function's name, stop and name the caller.
3. **The entry-point group.** `git grep -n "promptpotter\.matchers" <BASE> -- promptpotter docs examples pyproject.toml`:
   2 hits (`matchers.py:384`, `docs/developer/stable-api.md:37`). No shipped package registers into it.
4. **The dead binding.** `git grep -n "SimpleNamespace" <BASE> -- promptpotter/application/scoring/formula/compiler.py`:
   2 hits (`:8`, `:247`, in `cell_namespace`). It wraps a mapping report key for an attribute read, and no Attribute
   node is allowed, so no formula reaches inside it. Its Python holders:
   `git grep -n "cell_namespace" <BASE> -- promptpotter scripts tests` (8 lines / 2 files: `compiler.py`'s own
   import-time asserts at `:255-270` and its two callers, `tests/edges/test_cell_namespace.py:138`). Confirm none
   reads an attribute off a bound value.
5. **The verdict corpus.** `scripts/matcher_verdicts.py::matcher_verdicts` (`:24`) reads six rows by name (`STATED`,
   `:14-21`) through `MATCHERS.get(name)`, `.score` and `.answer`; `scripts/build_specs.py:236-248` refuses a matcher
   whose digest moved under its filed revision. Its hunk is the two renamed reads (`FUNCTIONS`, `.call`), and
   `docs/specs/matcher-verdicts.generated.json` regenerates byte-equal. It holds no `fields_match` case.
6. **Every read of the table, sorted by what it means.** `git grep -n "MATCHERS\.\(table\|get\)" <BASE> -- promptpotter`:
   20 lines / 6 files at `906c28cbb`. Sort each into "any function" (`compiler.py:110`, `:117`; `matchers.py:605`,
   D4's two-valued read), "deleted by D9" (`compiler.py:232`, `:254`; `evaluators.py:97`), "a matcher, by D4's def"
   (`matchers.py:563`, `:616`, `:623`; `compiler.py:456-457`) or "a matcher already named by a caller" (`.get(name)`
   at `matchers.py:570`, `:589`, `:635`, `:650`, `:659`; `compiler.py:317`; `draft_build.py:238`; `catalogues.py:52`;
   `pipeline_resolve.py:553`). A line you cannot sort is a stop.
7. **The facts that pin the mechanism.** `git grep -n "^def test_" <BASE> -- tests/rules/test_scoring_formula.py`: 7
   functions. None pins "a matcher is a kind": each is re-pointed, none deleted. Say so, or name the one that does.
   (`:147`'s loop skips rows whose `grades` is None, so the builtins pass through it untouched.)
8. **The eval's callers and the term gates** (D9, link 2's loop name). `git grep -n "_evaluate(\|\.evaluate(" <BASE> -- promptpotter/application/scoring promptpotter/application/evidence`:
   name each evaluate that does not pass through `cell_namespace` (`paired.py:355`, `evidence/read.py:658` at
   `906c28cbb`). `git grep -n "refuse_unowned_terms\|\.terms\b" <BASE> -- promptpotter/application/pipeline_resolve.py promptpotter/application/evidence/metric_catalogue.py`:
   the two readers of a compiled formula's names (`pipeline_resolve.py:497`, `metric_catalogue.py:151`).

## File set, by link (every def changed and every holder; any other file is a cut)
**Link 1:**
- `formula/functions.py` (new): `Function` (with `series`); the arithmetic rows today's `SAFE_BUILTINS` holds,
  with `_numeric` and `_pow`; `min` and `max` state `series`.
- `formula/matchers.py`: `Matcher` deleted for `Function`; `_BUILTIN`'s rows re-typed (`score=` → `call=`);
  `ENTRY_POINT_GROUP`; `MATCHERS` → `FUNCTIONS`; `_validate`; `_matcher` (new, D4) and its three askers in this file
  (`_called`, `fitness_scale_of`, `fitting_matchers`); `_emits_two_valued` (the row's own `two_valued`, D4).
  `matcher_of` is untouched.
- `formula/compiler.py`: `SAFE_BUILTINS`, `_EVAL_BUILTINS` and `_CALLABLE_NAMES` go, their readers reading
  `FUNCTIONS`; `EVAL_BUILTIN_NAMES` (D9); `_evaluate`'s one globals dict (D9); `cell_namespace`'s binding of
  matcher scores (`:232`) deleted; `CELL_INTRINSIC_NAMES` (`:254`) folded into `CELL_BOUND_NAMES` with its readers;
  `_helper_arguments` (`:113`) keeps granting a string to a matcher alone in this link (link 2 widens it);
  `split_scoring_block`'s `matcher:` check (`:456-457`, D4).
- `scoring/evaluators.py`: `:8` and `:97` deleted, `:102` reworded (D9).
- `domain/cell_terms.py:80`, `domain/scoring.py:46`: the comment's citation, one line each.
- `datasets/draft_build.py`, `potter/dispatch/injections/catalogues.py`, `pipeline_resolve.py` (`:40`,
  `Resolution.labels`): the renamed reads.
- `shared/composite.py`: `_FORMULA_BUILTINS` (`:81-99`), its read at `:108` and the comment at `:80` deleted;
  `:20`'s "the evaluator `_REGISTRY`" corrected to the name that def has (`evaluators.py::_SAMPLE_EVALUATORS`).
- `scripts/matcher_verdicts.py`, `scripts/build_specs.py`: the renamed reads (census 5).
- `docs/developer/stable-api.md:37`: the namespace paragraph (its `SAFE_BUILTINS` citation, the one hit of D9's
  deleted names outside `promptpotter/`) and the group's name, and its stale `_REGISTRY` corrected to `_SAMPLE_EVALUATORS` in the same edit; `docs/research/structured-output.md`: one citation.
- Setup rewires: `tests/rules/test_scoring_formula.py`, `tests/edges/factories.py` (`:37`, `:408-412`),
  `tests/edges/test_launch_refusals.py` (`:25`, `:31`), `tests/edges/test_measurement_archive.py` (`:208`).

**Link 2:**
- `formula/compiler.py`: `_ALLOWED_AST_NODES` (`:75`); `_helper_arguments` (`:113`, a string argues any function);
  `validate_ast` (`:122`), the grammar's refusals; `compile_expression` (`:168`), which keeps a generator's target
  out of `names` (`:175`) and wraps its iterable in the cap helper (an AST rewrite, as `_NumericOperands` does for
  `__numeric__`); the cap helper beside `__numeric__`; `_evaluate`'s re-raise (D10); `cell_namespace` (`:226`): the
  `SimpleNamespace` wrap and its import deleted, a mapping report key bound as the mapping it is, which `field`
  reads.
- `formula/functions.py`: the absent sentinel, `average`. `formula/matchers.py`: `field`, `keys`, `same` (D2).
- `tests/rules/test_scoring_formula.py:226`: rows in the one fact.
- `docs/developer/stable-api.md`: the grammar's sentence.

**Read, never edited:** `connectors/protocol.py`, `inner/spawn.py`, `bench/node_context.py`, `domain/fitness_fold.py`,
`scoring/judges/*`, `scoring/paired.py`, `evidence/read.py`, `evidence/metric_catalogue.py`,
`infrastructure/store/measurement_archive.py`, `datasets/draft_campaign.py`, `datasets/prompts.py`,
`datasets/startability.py`, `datasets/draft_patch.py`, `maintenance/steps.py` (its `_MATCHERS` at `:1160-1172` is an
old step's own frozen roster: a step is never re-pointed), the four generated or served files of § FILE SET's last
bullet, and every holdout file. `domain/cell_terms.py` and `domain/scoring.py` beyond their one comment line.

## Symptoms at `906c28cbb`
1. **A matcher is a kind of callable.** `_CALLABLE_NAMES` unions two sources, `_helper_arguments` grants strings to
   one of them, two `NameOwner`s police the names apart, and a matcher's call is bound at one site
   (`cell_namespace`) while a builtin's is bound at another (`_EVAL_BUILTINS`). Fixed in link 1.
2. **A dead binding.** `cell_namespace` wraps a mapping report key in `SimpleNamespace` for an attribute read the
   allowlist refuses. Fixed in link 2.
3. **A mirrored table.** `shared/composite.py::_FORMULA_BUILTINS` copies the builtins "mirroring"
   `compiler.py::SAFE_BUILTINS`, for a filter `extract_evaluator_names` already makes without it. Deleted in link 1
   (census 2); no row.
4. **`**x` compiles today.** `max(**x)` passes `validate_ast` (`ast.keyword(arg=None)`). Refused in link 2.
5. **An unscorable term raised inside a call is re-wrapped.** `_evaluate`'s `except Exception` turns a
   `ScoringTermMissingError` into its parent `ScoringFormulaError`. Fixed in link 2 (D10).
6. **Stale citations** in hunks you own: `stable-api.md:37` and `composite.py:20` cite `_REGISTRY`. Fixed in link 1.

(The generic rows `field`, `keys`, `same` have no verdict corpus. Nothing reads their revision until link B hashes
it, so that is B's brief, not a row here: say it under "For link B".)

## Link 1 [no key]. One table of functions; a matcher is a row
**Probes** (each summed over files; print before and after):

| Probe | At `906c28cbb` | Target |
|---|---|---|
| `git grep -cE "\bMATCHERS\b\|\bMatcher\b" -- promptpotter scripts tests docs webapp ':!tests/edges/step_homes'` | 63 / 16 files | 3, each named: `code-debt-cleanup.md:543` (the lander's), `openapi.generated.json:6480`, `Criterion.tsx:163` (census 1) |
| `git grep -c "SAFE_BUILTINS\|_FORMULA_BUILTINS\|CELL_INTRINSIC_NAMES\|_EVAL_BUILTINS\b" -- promptpotter scripts tests docs` | print it | nothing |
| `git grep -c "NameOwner(" -- promptpotter/application/scoring/evaluators.py` | print it | one fewer |
| `git diff --stat <BASE> HEAD -- docs/specs/openapi.generated.json webapp promptpotter/presentation` | - | empty |
| `git grep -c "promptpotter\.matchers" -- promptpotter docs examples pyproject.toml` | 2 / 2 files | nothing |
| `git grep -c "promptpotter\.functions" -- promptpotter docs` | nothing | 2 |
| `git grep -c "formula/matchers.py::" -- scripts/gatehouse/faults.py` | 3 | 3, and `git diff --stat <BASE> -- scripts/gatehouse` empty |
| `python scripts/build_specs.py`, then `git diff --stat -- docs/specs/matcher-verdicts.generated.json` | - | empty |

**The printed throwaway**, run at `<BASE>` and at your tip, every line equal:
- For one formula per row of today's table (all ten, `rr` and `fields_match` among them), for both shipped blocks
  (`assets/datasets/defaults.yaml:11`, `assets/datasets/justlogic/family.yaml:68-88`, whose `per_cell` calls `max`),
  for `scripts/offline_run.py::CRITERION_DIALS`' formula, and for three that no leg runs (`max(label_match(predicted,
  ground_truth), 0)`, `label_match(predicted, ground_truth) * em_match(predicted, ground_truth)`, `min(1, 2)`):
  `matcher_of`, `contract_revisions`, `fitness_scale_of` and `_emits_two_valued` (under an empty emitter set),
  `compiler.py::auto_scorer_id`, `scoring_revisions`, and `reply_form` and `admits` of the result.
- Each of those formulas evaluated on two hand-typed cells through the real `_evaluate` by `compile_scorer`'s
  path: the same number, or the same refusal, at base and tip.
- The builtin-only formulas among them (`min(1, 2)`, and one per evaluate of census 8, written as that caller
  writes its own) evaluated by a path that never calls `cell_namespace`: the same number at base and tip. **One
  difference is expected and is not a stop:** a formula calling a matcher on such a path refuses at base (its call
  was bound in `cell_namespace` alone) and scores at tip. Print it as that, once.
- With a row swapped by `tests/edges/factories.py::revise_matcher`, the eval calls the swapped row (D9's "not
  frozen at import").
- `fitting_matchers` on three banks of golds (labels, numbers, JSON objects): the same names in the same order.
- The names `split_scoring_block` admits under `matcher:`: the same ten.
- The set of names refused as a term (every `evaluators.py` owner's names, unioned): the same set after link 1;
  after link 2, larger by exactly `field`, `keys`, `same`, `average` and the cap helper's name.

That table is the proof no campaign outside the legs changes its reply form, its presumptions or its ids.

**Stop-ifs:**
- A line of the throwaway differs between base and tip: stop; name the reader that asked "a function" where it
  meant "a matcher".
- `promptpotter` fails at import on "a name has one owner": a second owner of a function's name stands. Name it;
  do not loosen `_validate_registry`.
- `SERVED_CONTRACT` moves, or a generated served file takes a line: stop. Nothing here is served.
- `--digests` or any leg id moves: a row's revision or name has entered an id. Stop; name the def.
- `landing_key.json`'s `key` moves: a filed model changed shape. Stop; this chain ships no step.
- A holdout file needs a hunk to stay green: stop that link, name the line.
- The layout of D2 meets an import cycle or the gate's `layering` check: stop, name the edge. Do not answer it with
  a function-local import (`scripts/complexity_ledger.py` counts those) or by renaming `matchers.py`.
- A third-party row shape you cannot type under D3's flat row: stop, name the field.

## Link 2 [no key]. The language reads lists, one bounded generator and fields
**The grammar, exactly** (these rules are the decision; ev0's "Grammar added" paragraph is the cross-check):
- **Strings.** A string constant is a direct argument of a `FUNCTIONS` row, positional or by keyword, or an element
  of a list that is one. It sits nowhere else.
- **Lists.** `ast.List` whose every element is a constant, and only as a direct argument of a row.
- **One generator per expression.** `ast.GeneratorExp` with a single `for`, no `if`, and:
  - it is the sole argument of a call of a row stating `series` (D3: `average`, `min`, `max`). So
    `bool(x for k in keys(g))`, always truthy, a silent perfect score, is refused at compile;
  - its target is a plain name that names no `FUNCTIONS` row, no eval helper and no `CELL_BOUND_NAMES` name. (The
    compiler holds no term roster, so "shadows no term" cannot be asked: a connector's term of the same name is
    shadowed inside the generator alone);
  - its target is not a term: `compile_expression`'s `names` excludes it. Otherwise it reaches `Scorer.terms` and
    every formula holding a generator is refused at bind ("names ['k']") by
    `pipeline_resolve.py::refuse_unowned_terms`, and again at `metric_catalogue.py:151`;
  - **the bound:** the compiler wraps the generator's iterable in one helper beside `__numeric__`, which reads at
    most 257 items and raises `ScoringFormulaError` past 256. The helper is an eval helper: refused at compile as
    a name a formula may write, and owned by D9's one `NameOwner`.
- **Keywords.** A call's keyword with no name (`f(**x)`, `ast.keyword(arg=None)`) is refused. It compiles at base,
  and this link binds a report mapping raw, so it would splat a connector's keys into any row.
- **Still refused:** `Dict` (link B's, D8), `Attribute`, `Subscript`, `Lambda`, `NamedExpr`, list / set / dict
  comprehensions, a nested or second generator, starred arguments, f-strings.

**The four rows** (pure, cell time, revision 1, no `gold`, so none is a matcher and none enters an id):
- `field(value, name)`: the named value of a JSON object's text, read by `matchers.py`'s own `_json` (`:271`), or
  of a mapping a report key bound; the absent sentinel (D10) where *value* is no object or lacks the name.
- `keys(text)`: the graded field names of an object gold, as `_graded_fields` (`matchers.py:279`) reads them, and
  its refusal where the gold grades no field (`_field_hits`' `ValueError`).
- `same(a, b)`: 1.0 or 0.0, stating `two_valued=True`; *b* may be a gold's list of accepted spellings, compared as
  `_field_value` spells them; 0.0 where either side is absent.
- `average(...)`: the mean of its arguments, or of the one generator it is handed; it states `series`.

**Probes:**

| Probe | At `906c28cbb` | Target |
|---|---|---|
| `git grep -c "SimpleNamespace" -- promptpotter/application/scoring/formula/compiler.py` | 2 | nothing |
| `git grep -c "ast.GeneratorExp" -- promptpotter/application/scoring/formula/compiler.py` | nothing | a count |
| `git grep -c "ast.Dict\|def render\|def score_of" -- promptpotter/application/scoring/formula` | nothing | nothing (D8) |

**The printed throwaway:**
- The plan's § 2 cell-time examples (`type`, `action`, `fitness: average(type, action)`, `any_gold`) compile and
  evaluate on two hand-typed JSON pairs, **through the real `_evaluate`** (a generator's body sees a row only under
  D9's one globals dict; a stand-in eval proves nothing). The others in that block (`judged`, `objective`, `steady`,
  `accept`, `crown`) are refused here by name (`model`, `render`, `score_of`, `keep`, `at`, `clamp`, `mean`, `std`,
  `lift`, `staged`, `sign_test` are links B and E): print each refusal.
- **`any_gold` binds.** A campaign config whose scoring block holds it goes through `Resolution.proven_scorer`,
  `refuse_unowned_terms` and `metric_catalogue.py`'s read. The pass is: no refusal and no term list names the loop
  target. A refusal for another reason (a block that calls no matcher, say) is not a stop: print it under "For
  link B".
- `any_gold` equals `fields_match(predicted, ground_truth)`, `==`, on a hostile table you type and print: golds
  grading one field, several, one with a `null` (ungraded) field, one listing two accepted spellings, one grading
  none (both sides refuse alike); replies all right, one field wrong, one field missing, valid JSON that is no
  object, and no JSON. No corpus of `fields_match` cases exists (`scripts/matcher_verdicts.py` holds none). If the
  two cannot be made equal with the four rows as specified, stop: name the case and what `matchers.py::_field_hits`
  does that no row holds.
- **Absent is unscorable, not a formula error:** `field(predicted, "missing") + 1` on a cell raises
  `ScoringTermMissingError`, and `same(field(predicted, "missing"), "x")` is 0.0.
- **The bound bites:** a gold of 257 graded fields under `any_gold` raises `ScoringFormulaError`; 256 scores.
- Each refused construct above, `bool(x for k in keys(ground_truth))`, `max(**predicted)`, a target named `max`
  and one named `predicted` among them; `open("x")` and `__import__("os")` refused at compile as no function; the
  cap helper's own name written in a formula, refused.

**Stop-ifs:** link 1's, and:
- **One of the four new names is already taken.** A function's name is refused as a term, so a shipped cell term, a
  connector's reported key, a judge's term key or a per-sample evaluator named `field`, `keys`, `same` or `average`
  would be refused at entry (`scoring/evaluators.py::connector_name_refusals`, `maintenance/landing.py:136`). Read
  the rosters (`domain/cell_terms.py::CELL_TERMS`, `domain/l4/proxies.py`'s `INNER_CELL_TERMS` and
  `INNER_REPORTED_KEYS`, `evaluators.py::_SAMPLE_EVALUATORS`, `fitness_fold.py::ROUND_EVALUATORS`, every shipped
  `judges:` key and connector) before adding a row. A clash: stop, name both holders. (None at `906c28cbb`.)
- **ev0's node list is `ast.List`, `ast.Dict`, `ast.GeneratorExp`, `ast.comprehension`, `ast.Store`.** `Dict` is
  expected and refused here (D8); the other four are yours. A node beyond those five in the report at your fetch:
  stop, name it.
- A generator's loop name can reach a value the 256-item cap does not bound: stop, name the path.
- The absent sentinel reaches a filed value, a served value or a row's return that some reader takes for a number
  (a `Grade`, a ledger line): stop, name the reader. It lives inside one evaluate.

## Keys (the ledger's letters; the served contract named apart)
- **L (the landing key): none.** `Function` is never filed. A move is a stop.
- **The served contract** (`906c28cbb`: `8a857057c18b0b79`): unmoved, and `openapi.generated.json`,
  `types.generated.ts` and `served_contract.py` take no line. A move is a stop.
- **P, B (behaviour keys), T (treatment digests, cell addresses, scorer ids): none.** `--digests` at base and tip,
  line-equal. `--against <BASE>`: every leg UNMOVED.
- **What moves beside, named for the operator:**
  1. A plugin that registered a matcher under the entry-point group `promptpotter.matchers` now registers under
     `promptpotter.functions`, and its object is a `Function` whose callable is `call`, not `score`. No alias: a
     plugin on the old group or the old field stops loading. No shipped package or example is one.
  2. A scoring formula may now hold a list of constants, one generator over a function's result (at most 256
     items) and a string argument to any function. No shipped formula uses one; link B's evaluator does.
  3. A formula may no longer write `f(**x)`. No shipped formula does.
  4. Four more names are functions, so none may name a term a backend reports or a judge files: `field`, `keys`,
     `same`, `average`. A host connector or plugin that reports a key by one of those names is refused at entry
     until it renames it.

## Lander's checks
1. `git diff --stat <BASE> arc/eva` names only § FILE SET. Nothing changes under `tests/journeys`,
   `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse` or
   `scripts/gate.py`. `connectors/protocol.py`, `inner/spawn.py`, `bench/`, `webapp/`, `presentation/` and
   `docs/specs/openapi.generated.json` take no hunk.
2. `pipeline_resolve.py`'s hunks are the import line and `Resolution.labels` alone; they merge beside r21d's
   `refuse_unrunnable`. `BASELINE` is regenerated, never merged.
3. `docs/specs/matcher-verdicts.generated.json` is byte-equal to base.
4. The ledger: one citation re-pointed (`:543`, `MATCHERS` → `FUNCTIONS`); nothing filed. `docs/specs/roadmap.md`:
   nothing.
5. `CHANGELOG.md` takes the report's lines.
6. Link B's brief takes the report's "For link B", and beside it: the term roster (`CellTerm`, `CELL_TERMS`,
   `Connector.cell_terms`); `render`, `score_of`, constant dicts and the bound a template needs (D8); a verdict
   corpus for `field`, `keys`, `same`.

## Report (`report.md` on `out/eva-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON, the three ev0 lines as read; the census (eight classes, counts, new hits);
- link 1: its eight probes; the throwaway, base and tip (ids, evaluates by both paths, the swapped row);
- link 2: its three probes; the examples, the bind, the equality count, absent, the bound, each refusal;
- the tip: `--against` (legs UNMOVED, count); `--digests` at base and tip; the landing key and the served contract
  (both unmoved); the tip's diff by file.

**Then:** each commit, with +added / −deleted under `promptpotter/` and in test code; `test_lines` and `test_facts`
before → after; `package_lines`, and any `BASELINE` raise with its reason (link 2 adds grammar: growth that is the
fix's own substance, named); what was decided in-run.

**Appendices:**
- **CHANGELOG lines** (a user's view): the four of § Keys "What moves beside", reworded for a reader who has never
  seen the code.
- **Rows closed:** none.
- **Rows to file:** none, unless a cut.
- **Symptoms:** `file:line`, symptom, suspected root.
- **For link B:**
  - every site that asks `_matcher`, and what `Evaluator.answer` asks instead (`rr` and `fields_match` state a gold
    and read no answer, so B rewrites the askers, it does not re-home the def);
  - **`FUNCTIONS` lives in `matchers.py`, a file name that no longer says what it holds.** Two pins force it today:
    `scripts/gatehouse/faults.py` keys `_json` by that path, and `bench/node_context.py` imports from it. B
    re-homes the table;
  - `render`, `score_of` and constant dicts, with the bound a template needs (nested `render` doubles its output
    per level; one call with `predicted` as its template is quadratic) and a string inside a dict's key or value;
  - the generic rows `field`, `keys`, `same` have no verdict corpus, and B's ids hash their revisions.
