# The evaluator root: plan v2 (design only, main 906c28cbb)

Re-planned 12-18 on the critique (`critique-evaluator.md`, all 24 fixes applied; § 8 maps them) and the operator's
three words: agnostic; "one code that works with everything"; "overengineered codebase here?". Paths under
`promptpotter/`. Counts are `Grep` over `promptpotter/**/*.py` at 906c28cbb.

## 1. For the operator

1. The evaluator is one list of named parts. A part is one expression over what a run recorded (the answer, the gold,
   tokens, a reward your backend reports). No kinds: a formula, a field match, an LLM judge, a statistic are the same.
2. An LLM judge is a model call written inside a part, like reading a field. A part's price, and what is bought
   again when it changes, follow from its calls; any other edit re-grades banked answers free.
3. Safety: a part calls only functions the host installed. Nothing you or the check-in type runs as Python on the
   shared box. Your own algorithm runs in your backend and reports a number, or the host installs it as a function.
4. Picking target columns writes one part per column and a line averaging them (a per-field weight edits that line);
   it re-keys every sample, said in the Scoring step. The check-in proposes parts; a paid one waits for your click.
5. Readers name the part they read (L1's miss rows, the headline, the ruler). The race's bars and the crown become
   expressions only at the last link; until then they read today's fixed columns.
6. 14 mechanisms go (about 550 places): the scorer's two formulas, the matcher and judge registries, two rosters, the
   dial syntax, the lock, the miss share, the per-field channel, CAPO's objective, the peers' gate statistics, the crown's three, a lens, a plugin group.

## 2. The one abstraction

`CampaignConfig.evaluator: {name: expression}`, one ordered map (a part may also be a text, e.g. a rubric, with its
own length cap). `domain/evaluator.py::Evaluator` is its compiled form, one per run on
`pipeline_resolve.py::Resolution`, proven at `session.py::Launch.on`. Three things exist besides it, and no fourth:
- **The cell's fields** (what a run recorded): `predicted`, `ground_truth`, `question`, `error`, tokens, latency,
  cost, the turn counts, every key a connector reports. This is what `cell_terms.py::CELL_TERMS` and
  `Connector.cell_terms` become: a schema, not a roster of formula terms.
- **The library**: one table of host-installed functions (span readers, normalizers, `same`, `math_equiv`, `field`,
  `render`, `score_of`, `clamp`, `average`, `mean`/`median`/`std`, `lift`, `wins`, `sign_test`, `e_process`,
  `p_best`, `model`). A row carries what readers ask of it: scale and two-valued, the reply form a span reader asks,
  its presumptions, the gold it grades (R28's contract), its revision, whether it is paid. One entry-point group.
  **In code it is `FUNCTIONS`, its row `Function`, its group `promptpotter.functions`**: "library" is taken
  (`ReadKind.LIBRARY`, the `/library` read). "The library" below is prose for that table.
- **The buying mechanics** (the race, the row policy, the ruler fit): they decide when to look; what they look at is
  a name.

**The language** is `scoring/formula/compiler.py`'s safe AST, extended in link A by exactly: the callable set and
string arguments read the library (today only builtins and matchers, and a string only argues a matcher);
constant-only lists; one bounded generator (a single `for`, its iterable capped at 256 items, only as the sole
argument of a row stating `series`); no lambda, attribute or subscript (`field()` reads JSON; today's
`SimpleNamespace` binding of a mapping report key is dead code and goes). **Link B adds** constant dicts, `render`
and `score_of`, beside `model`, their only caller (the lead's cut, 2026-12-18): `render` substitutes `{name}` and
nothing else, never `str.format`, and B states its bound.

**One language, four evaluation times** (the staged compile, link B's real work): the compiler places each subtree
by what it calls and binds the result as a constant for the next stage; each name is evaluated once per cell.
- *call*: `model(...)` at measure time, sent through today's judge path (`scoring/judges/call.py::ask`: the REPLY is
  cached by prompt, model, provider, temperature and max tokens, never the verdict), billed, heartbeated.
- *cell*: arithmetic at grade time, pure, re-run free over banked rows (the `score:F` lens depends on it).
- *rows / pair / field*: aggregates at decide time over a named row set (`search`, `validation`, `minibatch`,
  `first(k)`), against a named reference (`parent`, `adopted`) or the round's `rivals`. `bench` is refused in any
  expression an optimizer node reads. `staged(a, b)` is a form the race reads as its stage list, so stage 2's rows
  are bought only after stage 1 passes.
- *bind*: `at(moment, expr)` is evaluated once at a named moment by its reader and filed
  (`EvaluatorBoundRecord{expression id: value}`): `at(origin, median(tokens))` is today's dial anchor,
  `at(start, max(target_prompt_chars))` CAPO's length norm.
An absent value (a field its row lacks, a failed model call, an unbound `at`) is one sentinel: aggregates skip it,
arithmetic over it raises `ScoringTermMissingError`, and a cell is scored only where every name its readers read is.

Each of his cases is one expression (all refused by today's compiler; `type`, `action`, `fitness` and `any_gold`
parse and evaluate after link A, `judged` and `objective` after B, the rest after E):
```yaml
evaluator:
  type:      same(field(predicted, "type_of_document"), field(ground_truth, "type"))
  action:    same(field(predicted, "requires_action"),  field(ground_truth, "action"))
  fitness:   average(type, action)                       # per-field dial: (2*type + action) / 3
  any_gold:  average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))  # fields_match
  judged:    score_of(model("openai/gpt-5-mini", render(simpleqa_rubric, question=question, target=ground_truth,
                 predicted_answer=predicted), temperature=0), {"A": 1, "B": 0, "C": 0})
  objective: clamp(fitness * keep(tokens, 0.08, at(origin, median(tokens))))
  steady:    mean(reward) - 0.5 * std(reward)            # an RL-style return over episodes a backend reports
  accept:    staged(lift(objective, over=parent, rows=minibatch) > 0, mean(objective, rows=validation) >= 0.6)
  crown:     sign_test(fitness, over=adopted, among=rivals)
```
Held by the language but not built in this chain, each one library function a host adds later: `embed` (similarity),
`endpoint` (a verifier a connector declares), `label` (a person's rating; no label store exists), a per-turn series
(a cell banks only turn counts today, `domain/scoring.py::turn_scalars`), a replicate scope, a pairwise judge
(`model` shown `of(parent, predicted)`).

## 3. Today → end state

| Today | Becomes | Deleted |
|---|---|---|
| `domain/scoring.py::Scorer`, `compiler.py::compile_scorer`, `campaign_config.py::ScoringBlock` (`per_sample`, `per_cell`, `dials`, `matcher`) | `Evaluator`, the staged compile, `CampaignConfig.evaluator` | `Scorer`, `compile_scorer`, `ScoringSpec`, `split_scoring_block`, `scoring_matcher`, `DEFAULT_SCORER_ID`, `domain/scoring_spec.py` |
| `matchers.py::MATCHERS`, `Matcher`; `matcher_of` ("the one matcher", `None` when several are called), which the span, the reply form, `admits` and the gold contract hang off (`pipeline_resolve.py` l.537, 552, 778; `node_context.py` l.460; `prompts.py`; `startability.py`; `draft_patch.py`) | library functions with the same metadata; `Evaluator.answer` = the span function the expression applies to `predicted`; bind refuses two different readings | `MATCHERS`, `Matcher`, `matcher_of`, `drafted_matcher`'s matcher picker (its rule stays as the floor proposal), `Matcher.fields`, `Grade.field_hits`, `_fields_match` |
| Judges: `JUDGES`, `domain/judges.py::Judge`, `JudgeSpec`, `JudgeStage`, `CampaignConfig.judges`, `judge_instrument`, `two_valued_terms`, `wiring.py::JUDGE_INSTRUMENT_KEY` and `identity_layer`'s judge branch (adding a judge re-keys, so re-buys, every pipeline answer today) | `model(...)` inside a part; the three built-in judges ship as parts in `defaults.yaml`'s `evaluator:` with their rubrics as text parts; a call is keyed by its own inputs, so adding a judge re-buys nothing | all of the left column; `judges/registry.py`, `simpleqa.py`, `grounding.py` as code (`call.py::ask` stays, as the library's `model`) |
| `cell_terms.py::CellTerm` (`dial`, `primary`), `CELL_TERMS`, `Connector.cell_terms`, `fitness` as a cell channel (`fitness_fold.py` l.52) | the cell's field schema; the dial add-menu lists it | `CellTerm`, `CELL_TERMS` |
| `fitness_fold.py::Evaluator`, `RoundEvaluator`, `ROUND_EVALUATORS`; `scoring/evaluators.py` (`SampleEvaluator`, `_SAMPLE_EVALUATORS`, `NameOwner`, a collision police across four rosters) | shipped rows-scope parts (`error_rate: mean(errored)`); `retrieval_shortfall` a library function | the file and the three classes |
| Dials: `parse_dials`, `spell_dials`, `realize_dials`, `origin_anchors`, `Dial`, `anchored_criterion`; `origin.py::lock_criterion`, `ScoringLockedRecord`, `campaign_config.py::_locked`, `LaidSpan.scoring_lock`; `MISS_COST_SHARE` hidden in `_objective` | `keep(field, weight, at(origin, …))` and the miss share as text in the line; the bound record read at the lock's three sites (`pipeline_resolve.py` l.694, `campaign_store.py` l.595, `cycle_state.py` l.1387). The server serves each `keep` call's weight and anchor by address and an edit patches that address (`served_dashboard.py` l.628-693's `anchored_criterion_dials` read becomes that) | all of the left column |
| `race.py::CapoObjective.of`, `BeatsBarTest` (`minibatch_improves`, `clears_threshold`, `bar_test`, `gate_tests`), `PairedTTest`'s statistic, `descriptors.py::cell_objectives`, `crowning_bar.py::CrowningBar.clears` | library functions over pair and field scope; a bar is the expression-typed knob of the node that cuts on it (`crown: sign_test` is then a name); GEPA's `parent` binds to the bar `GepaReflect` banks, `lift` reads the cells both graded, strict `>` | the statistics' hand-written copies, the `match`, `cell_objectives` |
| θ and P(best) read `objective`, PoBB's e-process stop reads `fitness`, `hard_sample_order` and the `ability` display read the same ruler | one campaign-level ruler column (the bench's knob), which PoBB reads | `rasch.py::graded_response`'s hardcoded column |
| `arm_reading.py::DisplayMetric = fitness\|composite`, `scoreboard_rank_key(composite, fitness)`, `bench.py::BENCH_COLUMNS` | each names a part; `fitness_terms` reads the parts' means | the word `composite` (a second word for `objective`) |
| Lenses `score:<formula>` and `dials:<…>` (`domain/cycle_paths.py` l.79, `domain/fork.py`) | one edit lens, `evaluator:<name>=<expression>`, at every entry point taking `lens` | `dials:` |
| `DraftFile.column_ground_truth`; `draft_campaign.py::DraftCriterion`, `draft_patch.py::_scoring_edit`; the Scoring step's matcher picker (`Criterion.tsx` l.158-205) | `columns_ground_truth` builds the object gold; the served parts; an edit is `EditDraftPatch.config.evaluator`, laid per name, `null` dropping one | `DraftCriterion`, `_scoring_edit`, the picker |

**Check-in.** `origin_readiness.py::CHECKLIST_FIELDS` gains proposable `evaluator.<name>` fields on the
`node.<n>.model` pattern; a finding is one part, compiled before it is offered. `high` confidence applies a pure part
with no click, as findings do today; a part whose closure calls `model` is priced first (every budget axis) and never
applies without a click. No mint gap: the floor (`drafted_matcher`'s rule as a part, or one part per picked column)
always resolves `fitness`. Files: `assets/checkin/pipeline.yaml`, `bench/task_context.py`, `origin_resolve.py`.

**Contract.** Kept: "fitness is never one number: ask under which formula", "every score is served", the three
identities, "an optimizer's knobs are its nodes' config". Rewritten: architecture §0.5's "`Evaluator` and its
registry" line (now this object and the library); `judges/CLAUDE.md`'s "a judge is a MEASUREMENT, never a formula
term" (the call is still measured once and cached, but it lives inside the part).

## 4. Readers, after

| Reader | After |
|---|---|
| `Grade` | every cell-scope part by name (`Grade.parts`); `fitness` required, `objective` defaults to it |
| δ ruler, θ, PoBB, `hard_sample_order`, `ability` | the campaign's one ruler column |
| Crown, flips, pairings (`potter/election.py`, `race.py::flips_over`, `scoring/paired.py`) | the column and bar the election's knobs name |
| GEPA, CAPO, LEVI | each node's bar and column knob, today's values as defaults |
| Bench headline, `display_metric`, scoreboard | a named part each |
| L1 miss rows (`potter/dispatch/injections/panels.py::_miss_row`) | + the parts this cell failed (roadmap § L4 closure item 10) |
| Scoring step, dashboard, readout, exports, evidence | the parts with origin accuracy and price; the tree of the part read, term by term |
| Reply form on the target schema, treatment `admits` | `Evaluator.answer`'s library row |

## 5. Keys

One closure id per name, in two forms. The **declaration id** hashes the name's closure text, each called function's
revision and each `model` call's inputs; it exists before any run. The **bound id** adds the bound values.
- **Pipeline answer's archive key**: reads no part. **A model call's reply**: its own inputs (today's reply cache).
- **Sheets, δ ruler, fold rows**: the bound ids of the parts they hold. **Bench cache and the head-to-head grader**
  (`bench/held_out.py`, `evidence/head_to_head.py::comparison_grader`): `fitness`'s id alone, so two arms whose
  origins bound different anchors still compare (today, inferred not run, the grader drops one). Nothing binds
  across arms.
- **Treatment**: the declaration ids of every part a node's knobs name, hashed at bind, so a knob saying `accept`
  carries `accept`'s text.
- **L4 `cell_key`, the root cycle id**: declaration ids (the key is built in `inner/spawn.py::panel_rows` before any
  inner origin runs, so it cannot read bound values). Replaces the `revisions` argument. It closes what
  `config_map.py::measured_address` misses today: the default formula, a judge's rubric, the miss share.
- **Sample key**: unchanged; it hashes the gold, so a target-column change re-keys every sample (D3).
- A gate check holds each key's inputs to its reader's closures; that is the freeze.

## 6. The chain

**Root: "A campaign's evaluator is one map of expressions over the run's record: no kind, no reader with a formula
of its own, and every key reads the closures its reader reads."** Number: the next free (the lander's).
Root probe, the three below summed: 550 today.
- (Link A's own probe is narrower: `\bMATCHERS\b|\bMatcher\b` over `promptpotter scripts tests docs webapp`, 63 / 16
  files at `60157bdea`. `matcher_of` and the term names in P-kinds fall at B.)
- P-kinds: `\bMATCHERS\b|\bMatcher\b|matcher_of|\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|two_valued_terms|JUDGE_INSTRUMENT_KEY|\bCellTerm\b|CELL_TERMS|cell_terms\b|class (Round|Sample)?Evaluator\(|class Evaluator:|NameOwner|ROUND_EVALUATORS|_SAMPLE_EVALUATORS` 199 / 27 files.
- P-scorer: `\bScorer\b|compile_scorer|ScoringSpec|split_scoring_block|parse_dials|spell_dials|realize_dials|origin_anchors|anchored_criterion|MISS_COST_SHARE|ScoringLockedRecord|scoring_lock|DraftCriterion|scorer_id|scoring_revisions|contract_revisions|field_hits|FieldHits|column_ground_truth\b` 243 / 53 files.
- P-readers: `cell_objectives|class (BeatsBarTest|PairedTTest)|ROW_GRADES\[|graded_response|CapoObjective|minibatch_improves|clears_threshold|class CrowningBar|BENCH_COLUMNS|DisplayMetric|scoreboard_rank_key` 108 / 28 files.

**Files.** `domain/{scoring,scoring_spec,evaluator(new),cell_terms,fitness_fold,cell_fold,arm_reading,bank,
campaign_config,crowning_bar,checkin_draft,draft_edit,archive_row,judges,cycle_state,cycle_paths,fork,
dashboard_fold}.py`, `domain/records/{run_wiring,passes}.py`, `domain/l4/cells.py`; `scoring/formula/*`,
`scoring/judges/*`, `scoring/{evaluators,paired,sample_measurement,walk,round_analysis}.py`; `application/{origin,
pipeline_resolve,session,optimizer_manifest,optimizer_contract,config_map,served_dashboard,hierarchy_listing}.py`;
`initialization/{wiring,mint,open_cycle}.py`, `runner/measure.py`, `inner/spawn.py`; `intelligence/rasch.py`,
`bench/{difficulty,line,held_out,export,node_context,resume,task_context}.py`, `mask/load.py`; `optimizers/{race,
descriptors}.py`, `optimizers/{capo,gepa,levi}/members.py`, `potter/{election,knobs}.py`,
`potter/dispatch/injections/panels.py`; `datasets/*`; `evidence/*`, `views/*`; `connectors/protocol.py`;
`store/campaign_store.py`; `maintenance/steps.py`. Assets: `datasets/defaults.yaml`, `justlogic/family.yaml` (the
only two scoring blocks), `checkin/pipeline.yaml`, the four manifests. Outside: `scripts/{offline_run,build_specs,
matcher_verdicts}.py`, `scripts/gatehouse/*`; webapp `criterion/Criterion.tsx`, `ingest/IngestConversation.tsx`,
`searchpoint/PinMask.tsx`, `lib/state/scoring-mask.ts`, `lib/hooks/useServedCriterion.ts`, the generated types
(tsc reads the generated contract, so the webapp rides each link, never a lane); 14 test files and the step homes;
16 docs.

**Main lane, serial** (goal · probe · keys · legs):
- **0. Proof, nothing committed.** A throwaway staged compile over the library: both shipped blocks grade a banked
  sheet bit-equal; the simpleqa judge written as an expression re-derives the judged leg's verdicts from its cached
  replies at $0 (`offline_run.py` l.910); GEPA's bar, CAPO's cut and the sign-test crown, each one line naming
  library functions, reproduce a banked round. If any is not one line, stop. · Beside r21c.
  **Run (`origin/out/ev0-report`, `f7290df1a`): check 2 (the judge) passed; checks 1 and 3 failed for one cause
  each, both accepted by the lead 2026-12-18 and carried below at B and E. Neither is in A.**
- **A. The function table and the language** (brief `eva`). `Matcher`/`MATCHERS` become `Function`/`FUNCTIONS`,
  the arithmetic builtins rows of the same table, one entry-point group, one owner of a function's name, one
  binding of its call in `_evaluate`; constant lists, the bounded generator (only into a row stating `series`),
  strings to any function, one absent sentinel, and four pure rows (`field`, `keys`, `same`, `average`);
  `fields_match` is shown expressible and stays a row until C; readers that mean "a matcher" ask one def
  (`_matcher`, a row stating a `gold`) until B; `matcher_of` keeps its name; the builtins copy in
  `shared/composite.py` is deleted. · `\bMATCHERS\b|\bMatcher\b`, 63 hits / 16 files → 3 (the ledger's citation,
  a served auto-title and a UI label, the last two C's). · No key, no served line; a move is a stop. · Legs
  unmoved. · Beside r21d, at disjoint defs; files no row.
- **B. The object, the staged compile, the keys.** The term roster goes here, not in A (`CellTerm`, `CELL_TERMS`,
  `Connector.cell_terms`, 88 hits / 23 files), becoming the cell's field schema; `Evaluator.answer` replaces
  `matcher_of` and A's `_matcher` askers (`rr` and `fields_match` state a gold and read no answer, so the askers
  are rewritten, not re-homed); the table leaves `matchers.py`, whose name stopped describing it.
  **Cut from A to here:** `render`, `score_of`, constant dicts (a string inside one) and the bound a template
  needs; a verdict corpus for the generic rows `field`, `keys`, `same`, whose revisions B's ids hash.
  **From ev0:**
  - a block with no `per_cell` translates to `objective: fitness`, not the miss-share rule (check 1: the rule
    charged a miss 0.2 on 51 of 104 cells where today grades objective = fitness); origin cells graded before a
    lock are graded objective = fitness too (20 of 24 filed grades matched the lock's `keep`, the 4 origin cells
    are those);
  - the judge sends `predicted.strip()` and skips an empty answer (`call.py::judge_answer`); the `judged`
    expression as written does neither, so B's `model` path states both;
  - `keep(x, w, a)` is a library function § 2 used and did not list; `at(moment, expr)` is a form, inside which a
    one-column `max`/`min`/`mean`/`median` is the aggregate.

  `Evaluator` replaces `Scorer`; the four evaluation times;
  `model` replaces the judge machinery; the evaluator rosters become shipped parts; dials, lock and miss share
  become lines; closure ids, with `cell_key` and the treatment reading them; one edit lens; served parts and dial
  addresses. · P-kinds and P-scorer (less `field_hits`, `column_ground_truth`) → 0. · L, T (every id; every banked
  L4 cell, once), B, P. · Legs: decisions and requests unmoved, grades bit-equal, the judged leg re-derived from its
  cached replies; ids move. · **Base: A's landing, with r21d's if it has landed** (r21c's links 1 to 3 are in
  release/next; its links 4 and 5 are chain r21d).
- **C. Parts reach their readers.** The `fields_match` row is deleted here with its field verdicts
  (`Function.fields`, `Grade.field_hits`), filed text rewritten to the expression by this link's step.
  `Grade.parts`; several target columns, with the re-key said in the Scoring
  step; the check-in's `evaluator.<name>` fields, priced and clicked where paid; L1's miss row; the display metric,
  the scoreboard and the bench columns name parts. · `field_hits|FieldHits|column_ground_truth\b` and P-readers'
  `BENCH_COLUMNS|DisplayMetric|scoreboard_rank_key` → 0. · L, P. · Legs' requests move only where a world holds a
  multi-part cell.
- **E. Bars and the field (#94).** Pair and field scope; the statistics as library functions; bars and columns as
  knobs; `at(start, …)` for CAPO; the one ruler column; one bar-reading `Test`. · the rest of P-readers → 0. · T, B,
  P, L. · GEPA, CAPO and potter legs: decisions unmoved; two new legs, a cascade and a validation gate (needs D).
  **From ev0:**
  - **CAPO reads one length, the measured one** (the lead's call): today its norm is a render length taken at
    proposal (`capo/members.py:241`, 816) under a numerator the cells measured (1087), two lengths under one term;
  - the crown's α is written `1 - admission` (`crowning_bar.py:81` computes 0.15000000000000002; a literal `0.15`
    is not the same bar);
  - the crown's filed lift is a mean of differences, GEPA's a difference of means (0.6 against
    0.6000000000000001): signs agree, a tie in `lead` could order differently, so `lift` states which it is;
  - two functions beyond § 2's list: `losses(column, over)` (the crown) and `outscored(column, by, alpha)` (CAPO's
    cut); the crown's pick among several clearing arms stays a reader's argmax.
- **F. The freeze.** The gate check of § 5; the ledger and roadmap rows deleted; `judges/CLAUDE.md` and
  architecture §0.5 rewritten. · the root probe reads 0. · No key.

**Parallel lane D: the validation split** (brief `evd`). `domain/bench.py::DatasetSplit.validation`, required like
its siblings and stated `0` in `defaults.yaml`; `partition_bank` cuts it after bench and demo, so neither moves;
`BankPartition.validation`; `records/partition.py::PartitionRecord.validation_ids`. `optimizers/row_policy.py`
takes no hunk: the search side is derived at one site (`bench.py:116`) and every draw reads it. Its own
translating landing step. The offline run's split literal gains the key by a lander-applied patch
(`evd-holdout.patch`), never by the chain. It shares with B one file, `defaults.yaml`, at disjoint lines, and not
`initialization/mint.py`; with r21d (r21c's links 4 and 5) it shares the tail of `STEPS`, the landing key and the
served contract, re-chained and regenerated by the lander. Its step translates each `bank_partition` line and each
kept `resolve-origin` answer (the one filed whole config), nothing else.
Probe: the existing held-out-rows fact, grown by a validation side. Runs beside A-C, lands before E.

**Landing steps.** B: each filed `scoring` block and each `FiledAnswer.grading` becomes parts, text for text.
`per_sample` S → `fitness: clamp(S)` (`fitness_scale_of` sees through the clamp); `per_cell` C → `objective:
clamp(C) + 0.2 * (clamp(C1) - clamp(C))`, C1 by AST substitution of `fitness := 1`, the same operations in the same
order, `clamp` refusing a non-finite value as `evaluate` does before `_unit` today. **A block with no `per_cell`
becomes `objective: fitness`, never that rule** (ev0 check 1: today grades such a block objective = fitness, and
the rule charged a miss on 51 of 104 cells). A filed lock is already
arithmetic: its text is copied, so it is bit-equal by construction. Only an unlocked `dials:` becomes `keep(...)`,
which reproduces `round(1 - w, 9)`, `w * a / max(a, x)` in that order, both unit forms, and `round(median, 6)` over
non-errored cells with the `> 0` refusal. A `judges` entry becomes its shipped part with the entry's model; banked
verdicts are re-derived from the reply cache. Pipeline answers lose `judge_instrument` from their key: the step
re-files them under the key without it, or drops them where it cannot (run data; accepted). `scorer_id` fields take
the new ids; fold rows and rulers are caches and are re-derived. C renames `field_hits` and rewrites a filed
`fields_match(...)` to its expression. D adds `validation: 0` to each partition line's split and to each kept
`resolve-origin` answer's config, and `validation_ids: []` to each partition line, leaving filed patches and layers
as written. E drops what T voids.

**Rows dissolved.** Ledger § Nits l.801 (GEPA's unexplained composite). Roadmap: #94 with Window B's "shared
acceptance gate's knobs" and "the scorer's row weight"; § Several target columns; § L4 closure item 10; scorer
presets' remainder (#102's "every reader asks it"). Item 5's `mean lift - λ·std` and § The right winner's advance
on unchosen cells become an expression and a knob value, neither turned on. Unblocks #101 (an induced judge is a
part). Not closed, though their files are edited: R19's export row, R22's panel row, R16's judge-send row.

**Cloud briefs.** r21c's links 1 to 3 are landing on release/next (`60157bdea` at this edit) as one commit; its links 4
and 5 are chain r21d (root: the catalogue read keyed by the selection's root, not the process-global
`entered_home()`), which touches no scorer and no `judges` key and shares files, not defs, with A
(`pipeline_resolve.py`) and D (`maintenance/steps.py`'s tail, the generated files). r16j shares `maintenance/steps.py`,
`domain/narration.py`, `store/campaign_store.py`, the generated specs and the landing key: beside 0 and A, landed
before B's step.

## 7. Decisions

None is the operator's. D1-D4, the name, named readers' columns, bars in the language, the split at 0 and one plugin
group are decided and built as stated.

## 8. Critique fixes, and risks

Applied: 1 (one map, paid-ness derived: § 2) · 2 (`Evaluator.answer`; a call keyed by its own inputs: § 3, § 5) ·
3 (staged compile: § 2, link B) · 4 ("after link A": § 2) · 5 (the absent sentinel: § 2) · 6 (`rivals`, `clamp`) ·
7 (field scope, library statistics; link 0's test reworded) · 8 (GEPA's shared cells and banked parent bar) ·
9 (`at(moment, …)`) · 10 (two ids) · 11 (one closure id per name) · 12, 13 (the step) · 14 (files) · 15, 16
(readers; one ruler column) · 17 (dials served by address) · 18 (`fields_match` one expression; `CellTerm.dial`,
`.primary`, the fitness channel, the picker deleted) · 19 (the re-key said) · 20 (one part per finding, paid parts
clicked) · 21 (r21c first) · 22 (lane D; `cell_key` in B; no webapp lane) · 23 (one root, 0 → F) · 24 (§ 1).

Risks, by what makes the chain long:
- **Link B is the root's weight**: the staged compile, the judge path re-homed as `model`, the ids and the step in
  one link, because each alone would leave a reader of two shapes. Its proof is link 0; if link 0's judge
  re-derivation or bit-equality fails, the language is wrong and nothing else starts.
- **Before the bind.** Today the origin is graded on correctness, locked, then re-graded (`origin.py::lock_criterion`,
  `runner/measure.py` l.217). Under the sentinel, `objective` is absent until the bind, and `rasch.py` l.26-31
  raises on that. The brief must show no reader asks `objective` before the bind site, or stop.
- **Re-filing pipeline answers without `judge_instrument`** is the one step that touches the archive's keys; if it
  cannot be a pure translation, judged cells are dropped and re-bought on their next run.
- **Link E** re-expresses three statistics and two peers' gates with decisions unmoved; `PBestTest` files a
  `CrowningBar` in `BoundStopped` (`race.py` l.866-954), which becomes the named expression's id.
- **Not read:** `maintenance/steps.py` beyond grep, LEVI's `MapElites` beyond its two column reads, the peers'
  `pipeline.yaml` knob values, `judges/grounding.py`'s parse, `bench/line.py` and `held_out.py` around the bench
  cache, `Criterion.tsx`, r21c's link bodies.
