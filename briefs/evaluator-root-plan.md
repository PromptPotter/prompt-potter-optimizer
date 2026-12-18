# The evaluator root: plan v3.3 (12-18)

**v3.3 settles the fourth critique (`critique-v3.2.md`) and is the last plan round** (the lead: the critique moves
to B1's brief). Changes are marked "(v3.3)". **(v3.3 census)** `b1-surface-census.md` and `file-link-matrix.md`
(both at `b3c08fa44`) are folded in: § 4a holds the owners, the tests and the shared-file rules; lines they
changed elsewhere carry the mark.

Paths are under `promptpotter/`. Every `file:line` is `origin/release/next`: lines marked (v3.2) were read at
`b3c08fa44` (evd landed), the rest at `064d685f3` or, in files eva did not touch, at `3261b58bc`. Counts are
`git grep -cE` over `promptpotter/**/*.py`, hits / files. Keys, the ledger's letters: **L** landing key (one
`STEPS` tail step) · **T** treatment digest, cell address or bank cut · **P** potter's behaviour key · **B** a
built-in's behaviour key or `WORLD` · **SC** the served contract and generated files. "(v3.2)" marks what the
third critique (`critique-v3.1.md`), `ev1e-report.md` and r18f's brief changed.

## 1. Root sentence

**"A campaign's evaluator is one map of named expressions over the run's record. Every number a reader ranks, cuts
or reports on is a named part; a reader keeps only its choice among named values. Every key reads the closure ids
of the parts its reader names, and nothing else."**

A reader's pick, tie-break and when to look stay its own (`potter/election.py:16-25`, `:94-111`;
`domain/crowning_bar.py:87`, `:91`). What goes is every reader's private *number*.

Root probes (texts in § 9): P-kinds 199 / 27 · P-scorer 243 / 53 · P-readers 108 / 28 = 550 at `3261b58bc`, before
eva took `Matcher`/`MATCHERS` out; the lander recounts. **(v3.2) A fourth, P-grade, 208 / 54 at `b3c08fa44`.**
Without it "probe 0" is met by `Scorer` renamed with a map inside (`fitness_unit` 36 / 18, `two_valued` 80 / 19).
**(v3.3) A fifth, P-names:** `composite_fitness|ScoreSummary|CellFold` (84 / 24, the critique's count) and the
string literals `"fitness"|"objective"|"hit"|"composite"` outside `defaults.yaml` and knob defaults (62). It is 0
at F; the census assigns each hit a link. **(v3.3 census) Every probe excludes `maintenance/steps.py` and
`tests/edges/step_homes/**`:** a translator names the shape it leaves (`steps.py:573, 582` hold
`two_valued_observations`, `:2545` `scorer_id`, `:3838` `"fitness"`, all in steps already landed), and a home is
bytes old code wrote. Counted so, a probe can reach 0.

## 2. The end state: five concepts

"Evaluation time" and "scope" are not concepts: both are derived (D2, D25).

| # | Concept | What it is | Replaces (count) | Defs that go |
|---|---|---|---|---|
| 1 | **Record** | the cell's field schema: `predicted`, `ground_truth`, `question`, `error`, tokens, latency, cost, turn scalars, every key a connector reports or a pipeline observes (`retrieval_shortfall` among them); each field states its range. One table refuses a name declared twice, whoever declares it | 82 / 15 | `cell_terms.py::CellTerm`, `CELL_TERMS`, `Connector.cell_terms` (`connectors/protocol.py:279`), `NameOwner` and its helpers `cell_name_owners`, `bound_by`, `campaign_owners`, `refuse_unowned_terms`, `validate_campaign_evaluator` (`scoring/evaluators.py:89-175`), `CELL_TERM_META`, `_SAMPLE_EVALUATORS` (`:60`), `fitness` as a channel (`fitness_fold.py:52`) |
| 2 | **Function** | one host table row: `name`, `call`, `revision`, declared range, what each argument is (D25), whether it `sends` (v3.2, D1), optional `reads: AnswerContract` | 88 / 15 | `matcher_of` (`matchers.py:636`), `_matcher` (`:563`), `_emits_two_valued`'s `min`/`max` by name, `fitness_scale_of`'s "is one matcher call", `Function`'s ten flat matcher fields and `series`, `JUDGES`/`Judge`, the plugin group `promptpotter.judges` (`judges/registry.py:20`) |
| 3 | **Part** | `name: expression`. A rubric is a part whose expression is a string literal: one kind. The **Evaluator** (`domain/evaluator.py`) is the map, compiled once per run on `Resolution` | 164 / 36 | `domain/scoring.py::Scorer` (`:612`), `compile_scorer`, `ScoringBlock`, `ScoringSpec`, `split_scoring_block`, the dial defs, `MISS_COST_SHARE`, `JudgeSpec`/`JudgeStage`/`CampaignConfig.judges`, `fitness_fold.py::Evaluator`/`RoundEvaluator`/`ROUND_EVALUATORS`, `SampleEvaluator`, `DraftCriterion` |
| 4 | **Selection** | a named selection of cells in **one table, each row declared by its producer**: the partition (`search`, `validation`; `bench` refused to an optimizer node), the bench (`origin`), a member (`initial`, CAPO's `capo:capo_init`), the race (`minibatch`, `parent`), potter's election (`adopted`, `rivals`). A row says whether it selects the subject's own rows (`rows=`) or a counterpart paired by sample (`over=`), and whether it is live or **closed**. An aggregate over a closed selection is evaluated once and filed | 36 / 14 and 42 / 8 | `origin.py::lock_criterion` (`:161-178`), `ScoringLockedRecord`, `campaign_config.py::_locked`, `LaidSpan.scoring_lock`, `origin_anchors`, `race.py::CapoObjective.length_norm` (`:214`), `minibatch_improves` (`:391`), `clears_threshold` (`:411`), `_cell_objectives`, `CapoObjective.of`, `descriptors.py::cell_objectives`, `CrowningBar.clears`'s three statistics, `rasch.py::graded_response`'s hardcoded column |
| 5 | **Closure id** | one hash per name: its closure's text, each called function's revision, each sending call's inputs; the bound form adds the filed values of the closed selections it reads | 91 / 33 | `auto_scorer_id`, `scorer_id` fields, `scoring_revisions`/`contract_revisions`, `judge_instrument`, `two_valued_terms`, `wiring.py::JUDGE_INSTRUMENT_KEY` and `identity_layer`'s judge branch (`:256-258`), `l4/cells.py::cell_key`'s `revisions` argument |

Display readers that name a part instead of a fixed column (85 / 32): `BENCH_COLUMNS`, `DisplayMetric`,
`scoreboard_rank_key`, `Grade.field_hits`, `column_ground_truth`, the word `composite`.

**The language** is `scoring/formula/compiler.py`'s safe AST as eva landed it (one function table, constant lists,
one bounded generator capped at 256, strings to any function, `ABSENT`). B1 adds the `rows=` and `over=` keywords
and splits free names from callees (`compiler.py:175`). B2 adds constant dicts, `model`, `render` (`{name}` only,
one depth, a per-field character cap), `score_of`, `trace`. No `at(...)`, no `staged(...)`, no lambda, attribute or
subscript.

**The grade's end shape (v3.2).** Today `Grade` is seven fixed fields (`domain/scoring.py:388-403`) and a filed
`sample_scored.result` is `Grade.wire()` (`:419-431`) under a schema the landing key cannot see (`LedgerCell`,
`:500-505`, `additionalProperties: True`). The end shape is three things and no fixed name:
- `parts: {name: value}`, a part absent on this cell simply missing;
- `unscored: {name: reason}` for each part that raised;
- `readings: {part name: {key: value}}`, **one channel whose keys the producing function row declares (v3.3)**:
  a `reads` row declares span, form, rank, width (today's `Grade.span`, `answer_form`, `ground_truth_rank`,
  `n_candidates`); B2's `model` declares label and why (today's `JudgeReading`, `judges/registry.py:65-67`). B1
  types it keyed by declaration, so B2 adds a row, not a field. `is_answer_collapsed` (`:803`) and
  `CellSheet.reads_right` (`:538`) read the reading of the part their caller names.

**The errored cell (v3.3).** Today it is "graded without the formula": `_ERRORED = Grade(0.0, 0.0, …)`
(`:389`, `:434`), and `GradedCell.scored` (`:462-467`, 41 sites) counts it only where the error is charged. The
rule stays a host rule, stated once in the `Evaluator`: **on an errored cell no expression is evaluated; where
the error is charged every part takes its declared lower bound (0 for every shipped part), otherwise every part
is absent.** A part with no declared lower bound is absent there, and the Scoring step says so when a knob names
one. `scored` asks whether the part its reader's knob names is present. `SampleStatus` (`:442`) reads the record's
`errored`, that presence, and the shipped `hit`. The critique's shape (the rule as map text, `0 if errored else
…`) is rejected: under a `per_cell` formula the miss share would pay a charged error above 0, so grades and
decisions would move, and a map that forgot the guard would drop its charged errors from every mean.

`fitness_unit` and `two_valued` become D2's per-part range. `RowGrade`, `CellGrade`, `ROW_GRADES`, `GradeColumn`
(`:684-745`) go: a column is a part's name. `hit` is a shipped part, `hit: fitness >= 1`, and `is_hit` goes.
`cell_formula`/`CRITERION_BASE` are the text of the part a knob names. **B1 is the carrier** (type, wire,
`LedgerCell` typed so the key sees it, step). **(v3.3) The arm-level fold follows the grade at B1:**
`ScoreSummary`/`CellFold`'s `fitness` and `composite_fitness` become `levels: {part: level}`
(`fitness_fold.py:300-318`). **`field_hits` does not survive B1 (v3.3):** the step writes one part per field
(eva proved `any_gold == fields_match` 36 / 36), and `Grade.field_hits`, `FieldHits`, `Scorer.fields`,
`Function.fields`, `_fields_match` leave with `Grade`. A reader still holding the literal `"fitness"` or
`"objective"` after B1 holds it as a name; its own link (C1, E1, E2) turns it into a knob's value (P-names).

**No part name is required by code.** `defaults.yaml` holds `objective: fitness`; a name is required only by the
knob that names it.

**Absence, by scope:** inside a cell, arithmetic over an absent value raises `ScoringTermMissingError` and the part
is absent on that cell; a rows aggregate skips absent cells and **files the n it read**; a part over a closed
selection that has not closed is absent. Nothing absent is ever 0, 1 or a default.

```yaml
evaluator:
  type:      same(field(predicted, "type_of_document"), field(ground_truth, "type"))
  action:    same(field(predicted, "requires_action"),  field(ground_truth, "action"))
  fitness:   average(type, action)                     # equal weights first (12-17)
  any_gold:  average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))
  rubric:    "Your job is to look at a question, a gold target, and a predicted answer ..."   # a text is a part
  judged:    score_of(model("openai/gpt-5-mini", render(rubric, question=question, target=ground_truth,
                 predicted_answer=answer), temperature=0, max_tokens=64), {"A": 1, "B": 0, "C": 0})
  objective: clamp(fitness * keep(tokens, 0.08, median(tokens, rows=origin)))
  steady:    mean(reward) - 0.5 * std(reward)          # `reward` is a run inside the cell: cell scope (D25)
  improves:  lift(objective, over=parent, rows=minibatch) > 0
  holds:     mean(objective, rows=validation) >= 0.6
  crown:     sign_test(fitness, over=rivals, admission=0.85)       # each rival paired against the adopted
  capo:      fitness - 0.05 * target_prompt_chars / max(target_prompt_chars, rows=initial)
```
A cascade is the race's knob `stages: [improves, holds]`. Held by the language, not built here: `embed`,
`endpoint`, `label`, a pairwise judge. Each is one function row later.

## 3. Decisions

Mine unless marked **(taste)** (§ 8).

- **D1 One optional `reads` contract; no flat matcher fields.** `formula/functions.py::Function` is `Matcher`
  with defaults and `matchers.py:563` `_matcher` is the kind renamed. Needs-gold and requires are derived from
  the closure. **(v3.2) Paid is a row's declared property:** a function row states that it `sends` (banked by
  its request, run in the call stage), so `embed`, `endpoint` or a plugin's judge are paid by the same rule and
  no reader asks for `model` by name. "Which matcher" is never asked again: a reader asks for the contracts of
  the functions applied to the record's `predicted` by the parts the campaign's knobs name (v3.2). Several is
  the normal case (D22): each contract's reply form is asked of the target, two that conflict on one span are
  refused at compile, and `None` for "several" (`matchers.py:636-638`) goes.
- **D2 Range is declared per function row and per record field, derived per part by one walk.**
- **D3 Selections, no `at`.** The lock and CAPO's norm are `agg(column, rows=<closed selection>)`; the reader
  that closes it files `EvaluatorBoundRecord{subexpression id: value, n}`.
- **D4 A selection's name is declared by its producer, in one table, references included.** The race declares
  `minibatch` and `parent`, potter's election `adopted` and `rivals`, a member `initial`.
- **D5 Stages are the race's knob** (`race.py:461-467`). **D6 The root sentence of § 1.** **D7 CAPO keeps its
  length; `rows=initial`**; two real splits get one edit each in E1. **D8 One `lift`: the mean of paired
  differences**; GEPA's **B** key moves once at E1.
- **D9 B lands as B1 then B2.** The seam: no shipped asset declares `judges:` or `dials:`, and a judge reaches a
  formula only as a field its send banked (`sample_measurement.py:515-522`). What B1 does at the judge path:
  1. **A `judges:` key declares a record field** (name; range from the judge's `to_score`). The one table
     refuses a doubly declared name, so `NameOwner`, its five helpers and `registry.py::two_valued_terms` go
     whole at B1 (`pipeline_resolve.py:448`, `:497`).
  2. **A part's id takes the fingerprint of each key of `grading.judges` its closure names, and no other**
     (`domain/judges.py:74-83`, `registry.py:53`); a filed answer is regraded with no session
     (`views/measurement_log.py:176`).
  3. **`retrieval_shortfall` is a record field the pipeline observes** (`sample_measurement.py:496`;
     `evaluators.py:27-38` is pure), so `_SAMPLE_EVALUATORS`, `CELL_TERM_META` and the base's five fields
     (`fitness_fold.py:170-176`) leave with B1.
  4. **What remains of `SampleEvaluator` wraps a judge's send only:** renamed `JudgeSend` (builder
     `judge_sends`), with `materialize_sample_values`, in `judges/registry.py`; `scoring/evaluators.py` goes.

  What stands for B2 is the judge send alone (`registry.py:70-90`, `measure_sample:515-522`, `judge_instrument`
  in the archive key). One judge mechanism at every commit, no data read in two shapes. **(v3.2) Four things B1
  builds are deleted at B2:** items 1, 2 and 4, and `Grading {evaluator, judges}`
  (`domain/archive_row.py:64-68`), which re-files every archive row at B1 and again at B2. Rails: (a) main
  takes nothing between B1 and B2 **(taste, Q3)**; (b) the fallback is one landing built as two pushed stages.
  **(v3.3) Edge ev1 < land(B1).** B1 builds meanwhile (ev1 is $0 and waits only on evj). ev1 green: two
  landings. ev1 red or late: B lands as one, from two pushed stages, and no transition code stands on
  release/next. Item 4's rename is kept either way: `SampleEvaluator` subclasses the base B1 deletes
  (`evaluators.py:55`), so it changes regardless.
- **D10 `Grade.parts` is B1's** (the whole end shape of § 2, v3.2).
- **D11 A call's reply lives in a reuse store; a verdict is never banked in the answer's row.** A replayed row
  never reaches a judge today (`sample_measurement.py:514`, `walk.py:240`). B2 adds a call stage after
  acquisition for fresh and replayed rows, keyed by the request alone (`judges/call.py:21-23`). The store has
  the archive's fate (`data_root.py:352-353`) and scope (`stores.py:144-146`); a reply that is gone makes the
  part absent until bought. **(v3.2) B2's step renames `judge_reuse` to `evaluator_reuse`** (`JUDGE_REUSE_DIR`,
  11 / 6): it then holds every sending function's replies. It is never the loop's `optimizer_reuse`.
- **D12 (v3.2, re-decided on ev1e's FAIL) A part over a selection that has not closed is absent, and the read
  that closes the selection states its own fold.** Today `domain/scoring.py:646` falls back to `fitness`, and
  two readers ask `objective` before the lock: `narration.py:575` on every origin `sample_scored` append, and
  `narration.py:562` → `:419` → `fitness_fold.py:313` for the origin's Measured line, which
  `node_context.py:201` files before `origin.py:174` files the lock. The second is **a wrong number shipped
  today**: the ray serves "C0 | 0.71", the fitness mean, while the round close files 0.7714. With the part
  simply nulled, `_stamped` raises and the cycle is unreadable. **Lines are not re-filed:** a reference read's
  scored cell is "never filed again" (`node_context.py:173-174`), and a second line per cell would put the
  per-append level over rows of which only some hold the part, the same raise. One order and one rule:
  1. **The read that closes a selection files its Measured record after the bound record, and that record
     states its fold**, as the round close states each arm's (`narration.py:413-414`, `held.stated.fold`); the
     fold is the one `origin.py:177` computes. `lock_criterion` moves inside the reference read
     (`node_context.py::measure_reference`), the selection's producer. (v3.3) The statement rides the Measured
     record, the one route: `domain/narration.py` cannot regrade (`FoldBasis.sheet` only wraps filed grades,
     `fitness_fold.py:373-374`). The read has three callers (`runner/measure.py:218`, `:226`,
     `node_context.py:156`) and takes no flag: it asks the selection table whether its rows close a selection
     (the `origin` row names its closer, the first reference read of the cycle's adopted).
  2. **A level over a part no row holds is `None`, not a raise** (`fitness_fold.py:287`, `scoring.py:730`): a
     pre-close line reads "scoring k/14" with no level. A part held by some scored rows and not others still
     raises. Round 0's filed lines keep the part absent; later readers regrade (ev1e's census). (v3.3) This
     also covers the served lens on an open round 0 (`mask/load.py:52` `fold_cells`).

  `SampleFoldRow.graded` (`archive_queries.py:193-194`, read by nothing) is deleted. **This is B1's first pushed
  commit, on today's shapes** (the `:646` fallback goes for a scorer whose `dials` have not locked): its files
  are all B1's, so an earlier chain would be rewritten two commits later. It does not land alone: it reaches
  only a campaign that declares `dials:`, and no shipped asset does. Expected, for the `potter/criteria` leg to
  prove or refute: C0's line equals the close's, decisions unmoved.
- **D13 The freeze check is born in B1 and closed at F.**
- **D14 (v3.2) r19d lands before F, not before B1.** `_unvouched` keys an un-run statement by `ast.dump`
  (`scripts/offline_run.py:3615-3618`). B1 changes the *substance* of un-run statements in potter's member
  files (`injections/panels.py:70, 721, 815`, `catalogues.py:102`), and E1 and E2 that of the `elects_on`
  lines, so P or B moves at each link under any design r19d could choose, and "a key moved and no decision did"
  would stop each link on its own expected move. Each link's legs tell behaviour apart meanwhile. r19d buys
  what comes after the freeze: a later rename must not void L4's cells. It re-keys everything once.
- **D15 B2's step re-files archive rows without the judge key (taste, Q1).** It strips each judged value and
  `judge_readings`, re-files under the key without `judge_instrument` (`measurement_archive.py:569-570`),
  applies the archive's own rule for a held key (`:334` `file_answers`; not read, ev1 c states it), and drops
  `judge_instrument` from each filed `PartitionRecord.cell_identity` (`records/partition.py:24`; compared at
  `mint.py:315`, `:355`, `open_cycle.py:212`). (v3.2) Cold rows move with the cells: a cold row's `k` carries
  the cell file key. The dry run prints re-filed, stripped, dropped.
- **D16 A step holds its own literals** (R18's second row; `steps.py:1172` does so already).
- **D17 Each link that moves a holdout file names its lander-applied patch.** B1: `scripts/offline_run.py:181`,
  `:3398`; `scripts/gatehouse/faults.py:32-38`; `bench/node_context.py`'s import.
- **D18 All four shipped judges become parts** (`registry.py:23`). Their text lives in the map of each dataset
  that uses one, written by B2's step; the rest ship as text the check-in may propose (`assets/checkin/`), never
  a table of part presets in code. Only SIMPLEQA has a banked judged leg (`scripts/offline_run.py:182`, `:910`,
  `:925`), so chain evj records the others first.
- **D19 A paid part is confirmed by one draft-patch field every entry point meets**; a lens whose closure sends
  is refused. **D20 A knob holds a part's NAME; its text is the campaign's.** **D21 A user-typed `model(...)`
  states `max_tokens`** (`domain/judges.py:19`, `call.py:104`). **D22 Equal weights first (his, 12-17).** **D23
  C is two links** (C1 after B1 and B2; C2 after C1). **D24 Sharing chains are decided whole (§ 6); R07 and R08
  are not lanes.**
- **D25 Scope is derived by the same walk as range.** A function row declares what each argument is: a value, a
  run, a paired run, or (v3.2) a family of paired runs (`over=rivals`, E2's field scope). An aggregate over a
  run inside one cell (`reward`) is cell scope; over a per-cell value it is rows scope, reading its reader's
  rows where no `rows=` is given; `over=` makes it pair scope. `stages:` refuses a part that is neither rows
  nor pair scope. No reader branches on a function's name.
- **D26 A filed lock becomes a bound record, never copied text.** `ScoringLockedRecord.locked` holds the anchors
  as literals, laid per hop by `LaidSpan.scoring_lock` (`campaign_config.py:603-604`,
  `campaign_store.py:604-619`); copying it would keep a per-hop override of the map beside D3's record. B1's
  step writes `EvaluatorBoundRecord{id: anchor}` from each filed lock with **n unknown**, and the declared map
  keeps `median(..., rows=origin)`. A lock the step's frozen reader cannot read refuses the landing, named.
- **D27 (v3.2) The validation side has two owners.** The gate is no special case: a part over any declared
  selection is a stage a node may name (D5), E1's mechanism. `validation` is declared by its producer, the
  validation pass, so until that exists `rows=validation` is refused at compile as any undeclared selection is,
  and no unpriced pass can be entered. The pass is bench-side: chain **r22g** under R22, with R22's panel row
  (a closed selection filed once, `runner/measure.py:51`, `:77`, `domain/origin_panel.py:127`), closing R22.
- **D28 The freeze is the last key-moving landing.** (v3.2) r22g, r16h, r16f and r24g can each move **B** or
  **SC**: each lands before F or after L4's first pilots, never between, and F waits on none. R06 runs after
  L4's first pilots. (v3.3) Those pilots are disposable by his 12-11 rule (small pilots beside coding, big runs
  wait): a **B** move after them voids their cells, said at that landing; no big L4 run starts until the four
  have landed.
- **D30 (v3.3) B1 ships every function row ev0 proved, and the scope walk.** `lift`, `wins`, `losses`,
  `outscored` (pair), `sign_test`, `e_process`, `p_best` (field), `keep`. Each row calls the one pure def of its
  statistic in `shared/statistics.py` (`paired_mean_t` `:177` and `sign_test_p` `:226` are there today); a
  statistic whose body lives inside a reader (`race.py:391` `minibatch_improves`, `crowning_bar.py:83-91`) is
  moved there at B1 and its old holder calls it, so no math is written twice. E1 and E2 then switch readers to
  parts and own no line of `scoring/formula/*`; B2 alone owns it in stage 3. Proof: ev0's `proof.py` harness on
  the built rows. The census confirms where `e_process` and `p_best` live.
- **D31 (v3.3) E1 owns the whole elected-part move.** `type DisplayMetric = Literal["fitness", "composite"]`
  (`domain/arm_reading.py:67`) has five declarers (`capo/members.py:294`, `gepa:216`, `levi:336`,
  `potter/members.py:354`, `application/origin.py:64`), a contract (`optimizer_contract.py:888`,
  `optimizer_manifest.py:366`) and filed and served values (`domain/round.py:72`, `cycle_index.py:73`,
  `hierarchy.py:251, 379`, `dashboard_fold.py:275`; all but the declarers on the critique's cite). E1 makes
  every declarer return a part's name, types the contract a name, translates each filed `"composite"` in its
  step, and deletes `DisplayMetric`. Edge **E1 < C1**; potter's **P** moves at E1; r16f is never across E1
  (`evidence/head_to_head.py`, `HeadToHeadVerdict.tsx` hold the type).
- **D29 (v3.2) One owner per row where r24g's brief and this plan both claimed one.** r24g's brief (`:84-87`)
  gives r24i R24's "money and fitness formatted by hand", "GEPA's minibatch gate is read on a composite no
  readout explains" and the Nit `views/render/evidence.py::_model_lines`. r24i keeps all three and runs after
  C1 and E1 land (E1 removes the cause of the GEPA row; r24i deletes the row). "A cap-ended arm serves no end"
  (ledger `:734-737`) is r24i's too: its root is the cap's end served on the arm, not this root; its re-test
  runs on the `potter/capped` leg (v3.3), not run here.

## 4. Links

Each: goal · files (defs) · keys · step · proof ($0 unless said) · waits on.

**Done.** ev0 (`origin/out/ev0-report`; its two fails are waived and recorded in § 9). eva, landed `064d685f3`,
potter's **P** `876ac2af`. evd, landed `b3c08fa44` (v3.2): L `bab7c413`, SC `56190b21`. ev1e, FAIL (v3.2): D12.

**evj. Judged legs on today's code.** A holdout chain, $0 (the offline world answers the grader): legs for
sealqa, the grounding pair (multi-stage, a trace in the cell), one whitespace and one empty answer
(`call.py:65-67` strips and skips), and one judged-decision leg (v3.2). Files: `scripts/offline_run.py` (leg
rows), `scripts/offline_world.py` (a turn trace, if the world lacks one). Keys: **B** (`WORLD`, if the world
gains a door). Stop-if: the world cannot fake a grounding trace without a recorded paid reply; the price is
reported, not spent, and (v3.2) B1 does not wait: its proof then rests on SIMPLEQA's judged leg and ev1 (b)
runs the other three judges on one real home copy's cached replies. Lands before B1 lands.

**ev1. Proof for B2, nothing committed.** Each a stop for B2 only:
- (a) on `potter/capped-graded` the request stream under a call stage after acquisition is the filed one, hash
  for hash and in order, the two cap-refused rows included; a second pass that adds a part to banked answers
  sends only that part's calls;
- (b) each of the four judges written as a part re-derives its filed verdicts from the reuse store, on evj's
  legs, the whitespace and empty answers included;
- (c) D15's step on a copy of a real home, walked twice, the archive's held-key rule stated, cold rows and the
  store's rename included (v3.2);
- (d) a filed decision of a judged round replays with the store present, and with it removed refuses by name.

Waits on: evj. **(v3.3) ev1 < land(B1):** green, B lands as B1 then B2; red or late, as one (D9).

**B1. The object: cell time, closed selections, ids.**
- Goal: `CampaignConfig.evaluator`; `domain/evaluator.py::Evaluator` replaces `Scorer`; the grade's end shape
  (§ 2, v3.2); the Record's one table (D9.1, D9.3); the `reads` contract and D1's rule replace `matcher_of` and
  its askers (`matchers.py:572, 625, 632`, `compiler.py:473`; `datasets/prompts.py:64`, `startability.py:111`,
  `pipeline_resolve.py:543, 558, 784`, `draft_patch.py:141`, `draft_campaign.py:84`); range and scope derived
  (D2, D25); the selection table with `rows=`/`over=` (D4); the miss share and dials as text; the lock as the
  closed `origin` selection's filed aggregate (D3, D12, D26); `fitness_fold.py`'s `ROUND_EVALUATORS` go: three
  are plain parts (`error_rate: mean(errored)`, `degraded_rate`, `mean_retrieval_shortfall`), the three per-node
  ones (`:109-133`) become two function rows taking a node name, one part shipped per running node as
  `_concrete_round_entries` (`:228-241`) expands them today; names split from callees; per-name ids read by
  `cell_key`, the treatment, sheets, the ruler and the bench cache; the one edit lens
  `evaluator:<name>=<expression>`; the served parts and dial addresses; the matcher picker goes (v3.2: B1
  deletes the config key it writes); the freeze check's first version; a verdict corpus for `field`, `keys`,
  `same`. **(v3.3)** The errored-cell rule and the one `readings` channel (§ 2); the arm fold's `levels`;
  `field_hits` and the `fields_match` row gone; D30's rows and scope walk; `SampleStatus`, `reads_right`,
  `is_answer_collapsed` read the part their caller names. **What drafts an evaluator between B1 and C2:**
  `matchers.py:593` `drafted_matcher` (called at `draft_patch.py:139-143`) becomes the draft of one `fitness`
  part from the first fitting row, at all five doors; C2 widens it to proposable fields. Each link edits its
  own lines of `docs/architecture.md` (B1: `:74` "ONE scorer", `:247` "`Evaluator` and its registry").
- Files: **(v3.3 census) the brief's list is § 4a's derivation, 157 files (source 126, tests 14, webapp 17),
  not this paragraph and not the census's owner column** (its raw `.id`/`.fields`/`.terms` rows match other
  receivers, and it assigned `field_hits` and `DisplayMetric` by the v3.2 rule). Add `shared/statistics.py`
  and the statistic bodies moved out of `race.py` and `crowning_bar.py` (D30).
  `domain/{scoring (never a PipelineData field), scoring_spec, evaluator(new), cell_terms, fitness_fold,
  cell_fold, campaign_config, archive_row, cycle_state (:1387), cycle_paths, fork, l4/cells}.py`,
  `domain/records/run_wiring.py`; `scoring/formula/*`; `scoring/evaluators.py` (deleted);
  `scoring/judges/registry.py` (D9.1, D9.4 only); `sample_measurement.py::_observations` (`:496`, one def);
  `application/{origin, pipeline_resolve (:433-497), session, config_map, served_dashboard (:600-700)}.py`;
  `initialization/{mint, wiring (:268)}.py`; `runner/measure.py:216-219`; `inner/spawn.py:260`;
  `intelligence/rasch.py:24-40`; `mask/load.py:43`; `views/measurement_log.py:176`; `bench/{export,
  node_context, held_out, line}.py`; `evidence/metric_catalogue.py`; `datasets/{draft_patch, draft_campaign,
  draft_build, prompts, startability}.py`; `connectors/protocol.py:279`; `store/campaign_store.py:595-619`;
  `maintenance/steps.py` tail; `defaults.yaml` (gains `objective: fitness`), `justlogic/family.yaml`; the
  served shape and generated files. **(v3.2) Also, read at `b3c08fa44`:** `domain/narration.py` (D12),
  `domain/phase_acts.py:32`, `domain/cycle_index.py:65`, `bench/cycle.py:357`, `runner/entry.py:94`,
  `scoring/paired.py` by def (v3.3 census; § 4a), `views/readout.py:493`, potter's
  `injections/panels.py:70, 721, 815` and `catalogues.py:102`, `presentation/cli/main.py:451`, the webapp's
  picker (`components/criterion/Criterion.tsx`, `components/ingest/IngestConversation.tsx`, `lib/terms.ts`).
- Probe: P-grade → 0 (v3.2); P-scorer less `column_ground_truth` → 0 (v3.3: the field names go here); P-kinds →
  0 except `\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|JUDGE_INSTRUMENT_KEY`; of P-names,
  `composite_fitness|ScoreSummary|CellFold` → 0 (v3.3).
- Keys: **L**, **T** (every id; every banked L4 cell, once), **P**, **B**, **SC** (the Scoring step's shape, the
  graded cell's served shape, the picker's removal).
- Step (one), naming all five shapes `split_scoring_block` reads (`compiler.py:447-467`): none (the default) →
  the defaults' map; a bare string S and `per_sample` alone → `fitness: clamp(S)`, `objective: fitness`;
  `matcher: M` → `fitness: clamp(M(predicted, ground_truth))`; `per_sample` with `per_cell` C → `objective:
  clamp(C) + 0.2 * (clamp(C1) - clamp(C))`, C1 by AST substitution of `fitness := 1`; `per_sample` with `dials`
  → `keep(...)` reproducing `round(1 - w, 9)`, `w * a / max(a, x)` and `round(median, 6)` over non-errored cells
  with the `> 0` refusal. A filed lock becomes a bound record (D26). `FiledAnswer.grading` goes `{scoring,
  judges}` → `{evaluator, judges}`. `judges:` is left as written. Fold rows and rulers are caches.
  **(v3.2) Every filed `sample_scored.result` is translated:** `{fitness, objective}` → `parts`; `{unscored}` →
  `unscored` under the old formula's part; the four answer fields → that part's reading; (v3.3) `field_hits` →
  one part per field, and a filed `fields_match(...)` rewritten to the averaging line; an errored cell's
  `0.0, 0.0` kept as its parts where charged; **`objective` dropped from every line filed before its cycle's
  lock** (it holds the `:646` fallback, a number the new code never produces); each `FoldBasisRecord`
  (`records/passes.py:123`: `scorer_id`, `two_valued`, `fitness_unit`, `terms`) rewritten to the evaluator's
  id. **(v3.3 census) The step names every filed holder, by record type** (tallied on one home,
  `step_homes/437e5045d3700d5a`, main cycle): beside `sample_scored` and `fold_basis`, the old names sit in
  `round_closed` (`folds.*.{fitness, composite_fitness}`, `fitness_unit`, `scorer_id`), in `bench_scored`,
  `pass_graded` and `cycle_final` (a reading's `{"fitness": {value…}, "composite": {value…}}`, the key
  `composite` holding a number, and `scorer_id`; `cycle_final` also a `measurand` of `kind: grade`), and
  in `bank_partition.two_valued_observations`. Each is translated, or dropped where D2 derives it.
  `decision` holds the names too; its fields were not read. Left alone at B1: `round_closed.elects_on`,
  `run_wiring.{elects_on, display_metric}`, `resolved_run.display_metric` and a reading's
  `"headline": "fitness"` (values that name a column: E1's step, or C1's for `headline`); an `llm_call`
  payload that spells `composite_fitness` (a sent prompt, its bytes never move); `index.json` and
  `export.json` if the brief finds them rebuilt, translated if not. Also translated: an account
  `dataset.yaml` whose `campaign` states a reshaped knob (r18f's brief `:136-137`: the landing refuses it
  until B1's step does), and `commands.jsonl` if its launch config is loaded as `CampaignConfig` (the
  brief reads `command_reading.py`). **(v3.2) Each filed `scorer_id` is stated per record:** one that reads one number
  (`domain/paired_reading.py:325`, `verification.py:33`, `records/passes.py:119`, `cycle_state.py:1026`'s key)
  takes that part's closure id and files its name beside it; one that covers a sheet (`bench.py:412, 473`,
  `campaign.py:30`, `cycle_result.py:49`, `CellSheet.scorer_id`, `scoring.py:516`) takes the evaluator's id,
  the hash of every name with its closure id; both computed from the translated map, never the old string.
- Proof: ev0's check 1 harness on the step's output over every leg store and one real home copy, 104 / 104 on
  both blocks, walked twice; legs' decisions and requests unmoved; grades bit-equal except round 0's pre-close
  lines (D12); ids moved; the freeze check green.
- Waits on: to build, r21d landed; **to land, ev1's report (v3.3)**, evj landed or its stop-if taken, and
  **r18f landed (v3.3 census:** `steps.py`'s head and `datasets/prompts.py`; B1 builds meanwhile and rebases).
  Not on r19d.
- Inside the chain (v3.2), four commits, each pushed to `wip/`: D12's order and rule on today's shapes; record
  and rosters; the map, `Evaluator` and the grade; ids and step.

**B2. The call: a judge is `model(...)`.**
- Goal: `model`, `render`, `score_of`, `trace`, constant dicts; the `sends` property (D1); the call stage in the
  walk for fresh and replayed rows, ordered by its phase (`turns.py:262` `_ScoringPhase`); a part whose closure
  holds a call files the call's label and why in the part's `readings` (v3.3: `model`'s row declares the keys;
  no second channel); D19's confirmation; D21's cap;
  the four judges as parts where D18 puts them; D15's step and D11's rename; `call.py::ask` stays as `model`'s
  send; `JudgeSend` and its builder go.
- **(v3.2) Also B2's, the R13 row r18f found:** the archive's standing answer is folded by two rules
  (`measurement_archive.py::standing`, last live, against `ReplayFeed.advance`, live first, then higher grade,
  then oldest). Root: one def orders a cell's filed answers and both read it. B2 rewrites what "higher grade"
  means in that file. A leg decision that moves is reported with the rule that moved it.
- Files: `scoring/formula/*` (v3.3: alone in stage 3, D30), `scoring/judges/*`, `domain/judges.py`,
  `scoring/{sample_measurement (measure_sample :476-523), walk
  (_acquire :230-251), turns}.py`, `domain/scoring.py::PipelineData.judge_readings`,
  `initialization/wiring.py:237-259, 281-288`, `store/measurement_archive.py` (less `COLD_ROW`, `decode_cold`),
  `store/archive_queries.py`, `application/{session, pipeline_resolve, free_tier, optimizer_manifest
  (model_calls), preflight (:299 only, v3.2)}.py`, `jobs/launcher/admission.py:629`,
  `injections/panels.py::_judge_verdict` (`:402`), `domain/records/llm_calls.py`, `domain/{dashboard_fold
  (:448), narration (:526)}.py` (r13h's row), `maintenance/steps.py` tail, `judges/CLAUDE.md`, the draft patch
  and its five doors; its own leg (a judged replay) in the holdout lane. **(v3.3 census) The thirteen
  `judge_reuse|judge_instrument|judge_readings` files the set did not name:** six join it
  (`datasets/draft_campaign.py`, `application/pipeline_responses.py`, `scoring/row_diagnostics.py`,
  `config/paths.py`, `infrastructure/store/stores.py`, `infrastructure/store/CLAUDE.md`); two are B1's first
  and B2's after (`mask/load.py`, `formula/compiler.py`); two are regenerated, never edited
  (`infrastructure/landing_key.json`, `webapp/lib/api/types.generated.ts`); three are tests (§ 4a).
- Fenced by name: R15 "spend halt closes no election" (`turns.py::run_walks`) is not B2's.
- Probe: the rest of P-kinds → 0. Keys: **L**, **T** (judged campaigns), **P**/**B** (the walk gains a stage),
  **SC**.
- Proof: ev1 a to d re-run on the built code; verdicts re-derived from cached replies, sends 0.
- Waits on: B1; ev1 green; r18f landed (v3.2: file order only; r18f owns `COLD_ROW` and `decode_cold`, and each
  carries an **L** step). r16h is never across B2.

**C1. Parts reach their readers.**
- Goal (v3.3: the display side only): several target columns in the Scoring step (one part per column and the
  averaging line, D22), the re-key said there; L1's miss row names the parts a cell failed; the scoreboard and
  the bench columns name parts; the word `composite` goes from every printer (E1 has ended its use as a value,
  D31); the P-names literals in display code become the display knob's value.
- Files: `injections/panels.py::_miss_row` (`:565`), `domain/{bench (BENCH_COLUMNS), checkin_draft,
  dashboard_fold}.py`, `shared/composite.py`, `views/*` by def (never `views/measurement_log.py:451`, r22g's),
  `datasets/draft_*`, webapp `criterion/Criterion.tsx`, `ingest/*`, `lib/hooks/useServedCriterion.ts`,
  generated types; `docs/architecture.md:255` (`scoreboard_rank_key`). Its brief lists defs and holders from
  the census, not these globs. It owns no line under `optimizers/**` except `_miss_row`. **(v3.3 census)**
  The census's 57 `DisplayMetric` hits marked `C1*` are E1's (D31), so C1 holds no `DisplayMetric` line. In
  `views/measurement_log.py` the defs are: B1 `_row_cell` (`:82`), `open_cell` (`:161`) and `_level`'s
  `Scorer` (`:546`); C1 the literal inside `_level` (`:553`), after B1; r22g `_leaderboard_page` (`:421-475`).
  C1 and r22g meet in no def, so C1 < r22g is file order, not a conflict: if r22g is ready first it lands and
  C1 rebases. Webapp column keys `measured("fitness", …)`
  (`MeasurementsPane.tsx:139`, `HardSamplesPreview.tsx:44`, `LeaderRoster.tsx:66`) are C1's.
- Probe: `column_ground_truth\b|BENCH_COLUMNS|scoreboard_rank_key` → 0. Keys: **P** (`_miss_row`), **SC**; **L**
  only if a filed display value moves. Proof: its own multi-part leg.
- Waits on: B1; **B2 landed** (a chain order: they share `injections/panels.py`, `dashboard_fold.py`,
  `optimizer_manifest.py`, `draft_patch.py`); **E1 landed (v3.3, D31)**. r24g and r24i are never across it.

**C2. The check-in proposes the evaluator.** `origin_readiness.py::CHECKLIST_FIELDS` gains proposable
`evaluator.<name>` fields; a finding is one part, compiled before it is offered; a pure part at `high`
confidence applies; a paid part waits on D19's field; the floor always resolves the part the campaign's
objective knob names (v3.3). Files:
`datasets/{origin_readiness, origin_resolve}.py`, `bench/task_context.py`, `assets/checkin/` (the proposable
judge texts, D18), the host's check-in surface (v3.3 census: `application/host_surface.py`, the matrix's
inference, shared with r24g, which lands after). Keys: **SC**. Waits on: C1; r24g never across it.

**E1. The peers' gates and the elected part.** `BeatsBarTest` (`race.py:509`) and `PairedTTest` (`:278`) read
named parts built on B1's rows (v3.3: E1 adds no function row, D30); `stages` over any declared selection (D5,
D27); the race and `capo_init` declare their selections (D4); CAPO's two splits; one `lift` (D8); LEVI's
descriptor columns named; **the whole elected-part move (v3.3, D31)**. Files: `optimizers/{race (:205-560),
descriptors}.py`, the four member files' `elects_on`, `application/origin.py:64`, `domain/arm_reading.py:67`,
the contract and the filed and served holders D31 lists, the manifests, `maintenance/steps.py` tail; its leg
rows in the holdout lane. Shared with B2 at other defs, named (v3.3): `optimizer_manifest.py` (E1 `:366`, B2
`model_calls`), `dashboard_fold.py` (E1 `:242, :275, :321-322`, B2 `:448`), and (v3.3 census)
`initialization/wiring.py` (E1 `:208-209`, B2 `:237-259, 281-288`): other defs, so they stay abreast and the
second to land rebases. **(v3.3 census) E1's set is not ten files:**
`git grep -lE 'DisplayMetric|DISPLAY_METRIC_INFO|display_metric|elects_on'` names 25 holders in the package and
16 hand-written webapp files. Deleting the type moves the served contract, so the webapp readers go in the
same landing. It is a holder count: a reader of the `display_metric` knob may change only its type, and the
brief cuts the list by def. Probe:
`cell_objectives|class (BeatsBarTest|PairedTTest)|CapoObjective|minibatch_improves|clears_threshold|
DisplayMetric|elects_on: ClassVar` → 0. Keys: **T**, **B**, **P** (potter's `elects_on`), **L**, **SC**; the
step translates each filed `"composite"` and drops what T voids. **First, $0, before its brief (v3.3):**
`max(target_prompt_chars, rows=initial)` on the banked `capo` leg. D7 and the stop-if assume 816
(`capo/members.py:241` takes `len(render_target(...))` at proposal), and ev0 saw cells read 1087; if it is not
816, D7's two splits are a stated decision move, not a stop. Proof: GEPA, CAPO and LEVI legs' decisions
unmoved. Waits on: B1.

**E2. Potter's crown, the field and the ruler (#94).** Field scope on B1's rows (v3.3, D30); the crown is a
knob naming a part, its `admission` passed as the knob has it (`crowning_bar.py:81`); potter's
election declares `adopted` and `rivals`; the ruler column is one campaign knob; `PBestTest`'s (`race.py:964`)
filed bar becomes the named part's id. Files: `domain/crowning_bar.py`, `potter/{election, knobs}.py`,
`race.py:964-`, `intelligence/rasch.py`, `scoring/{paired, round_analysis}.py`, potter's manifest, and
`evidence/comparison.py:181` (the pair's config diff, whose root is in `scoring/paired.py`, ledger `:804-809`).
Probe: P-readers 0. Keys: **T**, **P**, **SC**; a step drops what T voids. Proof: potter legs' decisions unmoved
under each crown statistic; a cascade leg (its own). Waits on: E1 (v3.3: both edit `race.py` and potter's
member file, and the crown's knob follows E1's elected-part shape).

**r22g (v3.2). The bench's two unread row sets.** Root R22, which it closes. (1) The validation pass: its price,
preflight and served count (`preflight.py` less `:299`, `head_to_head_price.py`,
`initialization/open_cycle.py`); `views/measurement_log.py:451` lists validation ids as unmeasured;
`presentation/teleprompter.py:81`'s DSPy `valset` meaning of "validation" renamed. (2) R22's panel row, on
B1's selection record. Keys: **SC**; **L** if the pass record is new. Proof: its own validation-gate leg, paid
only if the leg store cannot answer it. Waits on: B1, B2 (`preflight.py`), E1 (the gate), C1 (v3.3: `views/`);
F does not wait on it (D28). Its five files are cited from evd's report; its brief writer opens them first.

**r19d (v3.2: lands after E2 and C2, before F; D14). The behaviour key reads behaviour.** Root R19.
`scripts/offline_run.py::_unvouched`, `_bound`, `unrun`; `docs/architecture.md:227-230`. Design question for its
planner: an un-run statement that *uses* a renamed name still keys its spelling (`:3618`); one option is keying
bound names by position in the scope. Keys: **P**, **B** (every one, once). Proof: renaming a symbol a member
file imports and uses in un-run code leaves `behaviour_keys.json` as it was; a changed un-run statement still
moves it. Builds any time.

**F. The freeze.** The gate check complete, behaviour keys included; the root's ledger section and dissolved
roadmap rows deleted; `judges/CLAUDE.md`, `stable-api.md` rewritten; architecture §0 and §0.5 only checked
(v3.3: each link edited its own lines). The five probes 0. No key. Waits on (v3.2): B2, C2, E2, r19d. **After F the fingerprint is frozen and L4 may start.**

## 4a. The census fold (v3.3 census)

Read at `b3c08fa44`. What was run here and what rests on the census's word is at the end.

**B1's file set, by derivation (157).** `git grep -lE` of the texts B1 takes to 0 (P-scorer less
`column_ground_truth`, P-grade, P-kinds less the judge names, `composite_fitness|ScoreSummary|CellFold`, and
`SampleStatus|is_answer_collapsed|FoldBasisRecord|drafted_matcher|reads_right`) over `promptpotter scripts tests
webapp`, less `step_homes` and `webapp/out`: **127 files**. Plus 23 the plan names that no probe finds: 150.
Plus 5 webapp readers of the served shapes B1 moves and 2 package readers that spell no probe name
(`application/cycle_reads.py:102` `.scorer`, `potter/members.py:364` `cell.scored`; found by a second grep
for `\.scorer\b`, `cell.scored`, the answer fields and `grade\.(span|unscored)`): **157**, listed in
`b1-file-set.txt` beside this plan. Up to five fewer if `scored` stays zero-argument (below). The
matrix's 136 was the plan's list and two probes over the package only. In a file another link also names
(`capo/members.py`, `levi/members.py`, `descriptors.py`, `arm_reading.py`, `dashboard_fold.py`, `render/*`,
`shared/composite.py`, `evidence/comparison.py`, `round_analysis.py`), B1 owns its probe lines and no more.
- **Source 126:** 122 under `promptpotter/` (115 `.py`, one new, `domain/evaluator.py`, and one deleted,
  `scoring/evaluators.py`; three `CLAUDE.md`; `defaults.yaml`, `justlogic/family.yaml`, potter's
  `pipeline.yaml`; `assets/estimator_corpus.json`, a leg output the lander regenerates), `scripts/offline_run.py`
  (the lander's patch), `scripts/gatehouse/{faults, layering}.py`, `docs/architecture.md`. The freeze check
  is one more file under `scripts/gatehouse/`, named by the brief (the matrix listed all 24 because the plan
  named none).
- **Tests 14**, below. **Webapp 17**, two of them generated.

**Owners of the census's unassigned non-test files.**

| File | Owner | Lines |
|---|---|---|
| `bench/difficulty.py` | B1 | `:60` `cell.scored`, `:114, :224` `scorer.id`, `:203` |
| `domain/ruler.py` | B1 | `:190` |
| `domain/round.py` | B1; E1 `:71-72` | `:16, 161, 207, 239, 281` (`ScoreSummary`, `own.fitness`) |
| `runner/round.py` | B1 `:478`; E1 `:191, 213, 428` | the fold's `fitness`; `elects_on: DisplayMetric` |
| `mask/{record, tree_lens, divergence}.py` | B1; E1 `tree_lens.py:33` | `MaskReading.composite_fitness` (`record.py:15`, read at `tree_lens.py:186`, `divergence.py:52`); `record.py:11` |
| `scoring/search_point_scorer.py` | B1 | `:94` `ctx.scorer.sheet` |
| `domain/arms.py` | B1 | `:13, 351` `is_answer_collapsed` |
| `domain/results_health.py`, `optimizer_contract.py:911`, `scoring/turns.py:739`, `intelligence/indexes/sample.py:138`, `runner/measure.py:188` | B1 | `cell.scored` |
| `domain/round_health.py` | B1 | `:123`, a comment naming `Grade.answer_form` |
| `application/optimizer_contract.py` | E1 `:20, 888`; B1 `:911` | the critic's `optimizer_contract.py` is here, not under `domain/` |
| webapp `measurements/{MeasurementsPane (:130, :299), OpenedCell, columns (:23)}.tsx`, `chat/HardSamplesPreview.tsx:45`, `searchpoint/EvidenceDetail.tsx:78, 106`, `node-surface/MeasurementRun.tsx:96, 214`, `searchpoint/SubjectHeadline.tsx:6`, `candidates/series.ts:157`, `lib/state/{scoring-mask, workspace}`, `lib/hooks/{useServedCriterion, useConnector}.ts` | B1 | the served cell (`CellRow.fitness`), `fitness_unit`, `scorer_id`, the arm fold's `own.fitness` |
| webapp `candidates/series.ts:67-74, 156`, `lib/derivations/{headline-stats, candidate-views}.ts`, `measurements/columns.tsx:44` | E1 | `DISPLAY_METRIC_INFO`, the metric literals |
| `assets/estimator_corpus.json` | none | regenerated by the legs (`scripts/last_green.py:33`) |

**`GradedCell.scored`: open, for B1's brief to decide and its critic to test.** Today it is "fitness is
present" (`domain/scoring.py:462-467`), with about 21 true readers in the package. Two kinds read it. A value
reader (`paired.py:328`, `measurement_log.py:84`, `indexes/sample.py:138`, `capo/members.py:165`,
`descriptors.py:19`, `levi/members.py:120`) asks for its part and gets nothing where the cell holds none.
A counting reader (`ruler.py:190`, `difficulty.py:60`, `turns.py:739`, `runner/measure.py:188`,
`optimizer_contract.py:911`, `potter/members.py:364`, `race.py:252`, `node_context.py:176`) has no part of
its own, and under D12 a cell filed before the lock holds `fitness` and no `objective`, so a count by the
objective knob would empty round 0. **Recommended:** the counting readers keep a zero-argument `scored`,
meaning "the cell holds a part"; by § 2's errored-cell rule that is today's answer on every filed cell.
§ 2's sentence "`scored` = the part the reader's knob names is present" then holds for value readers only.
**Stop-if:** any leg's count of scored cells moves, round 0 included. Other records' own counts keep their
names either way: `coverage.scored`, `samples.scored`, `n_scored`, the dashboard row's `scored`,
`held.scored`.

**Not the symbol, no owner.** The census's `Scorer.id`, `.fields`, `.terms`, `.span`, `.ranking` rows are raw
attribute greps. `PipelineFlow.tsx`, `read-cache.ts`, `pipeline-layout.ts`, `scripts/complexity_ledger.py`,
`account.py`, `identity/*`, `shared/{hashing, identity}.py`, potter's `dispatch/facade.py` and the other
`.id`-only files hold no scorer. `opt_search_point.py`, `pipeline_schema.py`, `potter/l1.py`,
`records/lineage.py`, `rewrite.py`, `candidate_diff.py`, `pipeline_parsing.py` hold prompt `.fields`
(`scorer\.fields|Function\.fields|field_hits` finds only `matchers.py`, `domain/scoring.py`, `cell_fold.py`,
`render/sample.py`, all B1's). The two `.css` files hold class names.

**`scoring/paired.py`: B1 by def, then the file is E2's.** B1 deletes `ROW_GRADES`, `GradeColumn` and
`Scorer`, so it cannot leave their readers: the import block (`:39-51`), `RoundPairs` (`:166`),
`grade_measurands` (`:236-246`), `flipped_keys` (`:313`), `_graded` (`:327`), `_Reader` (`:340-342`),
`origin_floor` (`:374-379`), `_lift` (`:400`). B1 < E1 < E2 already orders them.

**Tests. No link adds one; each names what its reshape breaks.** 

- **`tests/edges/step_homes/**` is no link's to edit.** Almost every test hit of `"fitness"` (689 of 717),
  `"objective"` (509 of 511) and `scorer_id` (153 of 156) is there: filed bytes a step is proven on
  (`tests/CLAUDE.md:142`). B1's step walks all eleven. A link owes a new home only where its step bites on
  none (same line). B1's bites on every one (each holds `sample_scored`), so B1 owes none. B2 owes one unless
  a home holds a judged answer and a cold file; E1 owes one unless a home files `elects_on: "composite"` (the
  homes read are potter's and file `"fitness"`); each brief checks. The key such a home is written at is the
  one standing when the link lands, not today's `bab7c413`: r21d2 and r18f move **L** first.
- **B1, 14 files.** Three helpers are re-pointed and carry most bodies: `tests/factories.py`,
  `rules/scoring_values.py`, `edges/conftest.py`. **Deleted:** `edges/test_cell_namespace.py` whole (its one
  test is the eight-owner refusal; the one table refuses at compile); in `rules/test_scoring_formula.py`, four
  of seven: `…every_gold_a_matcher_grades…` (B1's verdict corpus replaces it), `…a_revision_moves_its_graders_id…`
  (the freeze check), `…a_connectors_declared_dial_parses_and_anchors…` (dials are text), `…a_miss_is_charged_its
  _cost…` (a line of `defaults.yaml`; the step's proof holds it). **Kept, re-pointed in place:** its allowlist
  refusal, its two-valued test (as the derived range) and its no-result test; `rules/test_fitness_fold.py`
  (one test, an absence is never a zero, onto `levels`); `rules/{test_paired_reading, test_race, test_arms,
  test_search_point, test_pipeline_overlay}.py`, `edges/{test_measurement_archive, test_wiring, test_gate}.py`,
  each only where it names a deleted type. Decided on the test names; the brief writer reads the bodies.
- **B2:** `edges/test_wiring.py`, `rules/test_scoring_formula.py`, `rules/test_search_point.py` (D11's rename).
  `…the_judge_a_cell_is_graded_by_moves_its_archive_key…` is deleted (a part's closure id, the freeze check).
- **E1:** `tests/factories.py`, `rules/test_election.py`, `rules/test_run_standing.py` re-pointed.
  **E2:** `rules/test_race.py`'s `p_best` tests re-pointed, none added.
- **The literals.** The grade's value, B1's: `sample_scored.result.{fitness, objective}`, a fold's `fitness`
  and `composite_fitness`, a `fold_basis`'s `terms`. Other records' keys, not B1's: `elects_on` and
  `display_metric` values (E1), webapp column keys (C1), `mean_fitness` and `standing_rate` on served rosters,
  a verify reading's `fitness` estimate (`VerifyReading.tsx:28-30`, receiver not read).

**`maintenance/steps.py`, one rule.** A link's step is one translator def and one `Step`, appended at the
`STEPS` tail at its landing; the lander re-chains it onto whatever landed first; no link edits another's
step. r18f is the one chain that edits the head (docstring, import block, `_INNER_PATH`, `_SPELLINGS_READ`)
and twelve mid-file defs, so it lands before every sharer still building: **r18f < B1** and **r18f < r16h**
(< r16f). r21d2 is on the critical path and is not held: if it is ready first it lands and r18f rebases, as
r18f's brief already says (`:539, :583`). B1 touches no existing step; its probe lines there are excluded.

**The holdout lane is three files.** § 5 lists them.

**Run for this fold:** the derivation above; the narrowed greps behind the owner table; one home's tally by
record type; `tests/CLAUDE.md:142`; the test names; `steps.py:573, 582, 2545, 3838, 4281`. **On the census's
or matrix's word:** every line list not quoted above, r18f's twelve defs (not checked against `:573` and
`:2545`), the holdout line numbers, C2's `host_surface.py`. **Not read:** receivers at `origin_listing.py:101`,
`scoring/arm_states.py`, `store/read_model.py`, `store/lineage_queries.py`, `VerifyReading.tsx` (five files
outside the 157 until the brief reads them); `tests/rules/test_estimator.py:110`, a formula text naming
`ground_truth_rank`; the fields of a filed `decision`; whether `MaskReading` is filed (if it is, B1's step
names it); the test bodies. `tests/journeys/served_leg.py` and `test_landing_steps.py` hold only
`answer_format`, a prompt field: not B1's.

## 5. The sequence

**Critical path to "L4 may start" (v3.3):** r21d lands → **B1** (lands on ev1's report) → {**B2**, **E1**} →
**C1 → C2**, with **E2** after E1 → **r19d** → **F**. Before B1 lands: evj, ev1, r18f (v3.3 census). Off the path:
r22g, r16h, r16f, r23f, r24i, r24g.

The stage table is `evaluator-sequence.md` § Stages. Stage 3 (after B1 lands) is E1 (`optimizers/**` and the
elected part) beside B2 (the judge path, the walk, the archive, `scoring/formula/*`), sharing three named files
at other defs (v3.3 census: `initialization/wiring.py` too) and the generated files; C1 follows both.

**Edges (v3.3), not a total order:** r21d < B1 < {B2, E1}; evj < ev1 < land(B1); ev1 green < B2;
**r18f < land(B1) and r18f < r16h (v3.3 census; replaces r18f < B2, which it implies)**;
{B2, E1} < C1 < C2; E1 < E2; {B2, E1, C1} < r22g; {C1, E1} < r24i < r24g; C2 < r24g; {E2, C2} < r19d < F;
r21d < r16h < r16f; r16h never across B1 or B2; r16f never across B1 or E1; r24g never across C1 or C2; D28's
four each before F or after L4's first pilots. Each landing with an **L** move carries one tail step and lands alone; the lander re-chains the
tail and regenerates the served contract. After each: gate green; `--against` legs as the link states;
`land-data --dry-run` on the desk home copy. **Main takes release/next only at a point where B2 has landed if
B1 has, and r22g if E1 has.**

**The holdout lane is three files (v3.3 census), serial where defs meet.** `scripts/offline_run.py`: r29c′
link 1 (the interrupt race) · evj (imports `:182`, `:343-346`, `Knobs` `:810, :886, :901-938`, `potter_legs`
`:3839`) · r16h's one line, `:933`, inside `Knobs.world` (`:917-938`), a def evj edits, so after evj · B1's
lander patch (`:181`, `:3398`) · E1's leg rows · B2's judged-replay leg · C1's multi-part leg · E2's cascade
leg · r22g's validation-gate leg · r24g's nineteen `campaign_id=` lines (`:767` to `:3397`, the last one
line above B1's `:3398`, so after B1's patch) · r19d last before F (r22g's and r24g's entries before r19d or
after L4's first pilots). `scripts/offline_world.py`: r21d's patch first (`:38`, `:288`, `:1082`) · evj
(`:78-79`, `ByCallIdentity :519-620`, `FakeBackend :817-871`, `matches :1006`) · r16h (`:340`, `:853-891`,
`:989-1001`) · r24g at `:1424-1430`, one at a time, each naming the others' hunks as not its own.
`tests/journeys/served_leg.py`: evj (`:20-73`, `:84`, `:1964-1977`) then r24g (`:278, :293, :721`); B1 has
no line there. (v3.3) A world hunk moves **B** only where it changes what an existing leg is answered, and then it bumps
`WORLD`; a door no existing leg enters (evj's, which keeps `WORLD = "5"`) moves none. Each brief says which.

The freeze check exists from B1 and grows per link. L4 cells are voided at B1 and again at E1/E2; no L4 pilot
runs between them.

## 6. The sharing chains, and the lanes

| Chain | Root | Disposition | Why (file:line) |
|---|---|---|---|
| **r21d** | R21 (closes it) | **Lands before B1** (running in the cloud) | `Resolution` at `pipeline_resolve.py:502-605` beside B1's `Resolution.scorer` (`:482`); `mint.py:209-221`; `sample_measurement.py:484`; one **L** step |
| **r16h** | R16 (six rows) | **After r21d lands; never across B1 or B2; D28's rule (v3.2)** | shares `domain/scoring.py` and `sample_measurement.py` with B1, the latter with r21d and B2. `PipelineData.replay_bound` is a method, not a new field. (v3.2) Moves **B** (its brief); its web node sits in `offline_world.py` near `:992` |
| **r16f** | R16 (six rows) | **After r16h and r21d; never across B1; D28's rule (v3.2)** | `served_dashboard.py::_serve` (`:695-704`, B1 at `:629`); `origin.py:144` beside `lock_criterion`; `bench/line.py:526-550`. (v3.2) Moves **B**, on the critique's cite. R16's stall-branch row is B2's |
| **r18f** | R18 (closes it) | **Own chain; lands before B1 lands and before r16h (v3.3 census)** | (v3.2, its brief) owns `measurement_archive.py::COLD_ROW` and `decode_cold`, the head and twelve mid-file defs of `steps.py`, `data_root.py`, `dataset_access.py`, `datasets/authored.py`, and `datasets/prompts.py` (`_authored_fields`, `origin_prompts`; B1 edits `held_form` there, another def, and rebases onto it). Its brief `:133` says "not ordered" with B1: that line is stale. **L** once |
| **r13h** | R13 | **Dissolved into B2**, with the standing-answer row (v3.2) | `LLMCallProgressRecord.inner`; one of its three call-beat sites is `judges/call.py:98-105` |
| **r23f** | R23 (cannot close) | two-valued row **folds into B1** (`wiring.py:268`); the saturation-verify and framing rows run as r23f after B2 | shares `wiring.py::bind_resolution` (`:262-292`), `held_out.py`, `origin.py`; moves no key |
| **r24g** | R24 (four rows) | **Whole, links 1-6; after r24i and C2; never across C1 or C2; D28's rule (v3.2)** | link 3 re-lays about forty components and `lib/hooks/*`, which holds `useServedCriterion.ts`, B1's and C1's too (v3.3 census: the one webapp file the matrix finds shared; no holder backs an overlap on `Criterion.tsx` or `ingest/*`, so that claim is dropped); E1's sixteen webapp files are among its components; C2 edits `host_surface.py`; `offline_world.py:1424`. Waits on his yes to Questions 1 and 2 |
| **r29c** | R29, R30 | **Brief dissolved; re-briefed as r29c′** from the ledger's seven R29 rows and R30's two | stale at `38aee02b9`. Its first link is "a terminal leg's derived files race its interrupt": `capo/interrupted` reds `equals-main` on every link, so B1's proof should not read a red it must explain |

(v3.3) Guards the sharing briefs must carry: r16h's window guard greps `class Evaluator` in
`domain/evaluator.py` (its brief `:74` reads `domain/scoring.py`, which would say "before B1" between B1 and
B2); r16f gains a B1 guard and "never across E1"; r24g gains guards for C1 and C2.

In § 4, not repeated here (v3.2): r22g (R22), r19d (R19, closed with B1's export fold), evj; r24i is D29. Also
abreast: r03b (`store/io.py::ring`, `jobs/interlock.py`, `jobs/registry.py`). Not lanes: R07, R08, R01's
refusal row (D24).

## 7. Weave-ins by link

- **B1:** R23 "a resume binds today's two-valued reading" (`wiring.py:268`) · R19 "a cycle's export names its
  campaign's mint treatment" (`bench/export.py:62`) · R24 "dashboard stamp hashes computed words"
  (`served_dashboard.py:613-618`) · (v3.2) ev1e's three: the origin's wrong number, `SampleFoldRow.graded`, the
  sample fold's index not reset at the lock (`sample.py:146-151` then rejects the file whole) · Nits:
  `column.unit` (`GradeColumn` goes whole); `campaign_store.py`'s two listings; `ruler_store.py::fold` outside the lock if B1 opens the
  file · eva's `names` symptom (`compiler.py:175`, `evidence/metric_catalogue.py:151`) · R28's heading and
  "scorer presets" (#102) · roadmap "scorer's row weight" · C2 composite fitness P2/P3. Each fold is one edit in
  a file B1 owns.
- **B2:** R16 "a judge's send parks its cell in `running`" (`sample_measurement.py:515`) · R16
  "`_ScoringPhase.wait`'s stall branch is entered by no leg" (`turns.py:627`; r16f's brief owns no `turns.py`) ·
  R13's last row · R13 "the archive's standing answer is folded by two rules" (v3.2) · roadmap C2b · unblocks
  #101 and embedding R6.
- **C1:** § Several target columns · § L4 closure item 10 · R24 "round file's fitness terms carry no served
  word" · R24 the `composite` printers. **C2:** roadmap "origin-resolution check-in: whole setup proposed" and
  "host assistant (2)", this half.
- **E1:** R29 "a crossed leg's decisions move on a knob it never reads" (`capo/members.py:86`) · roadmap "Window
  B: unseen-rows election tier", the gate half (v3.2) · Nit `is NodeKind.LLM` if r21d left it.
- **E2:** #94 · Window B's gate knobs, `field_p_best`, the ruler's statistics · § L4 closure item 5 as a part
  and a knob value, not turned on · R24 "a pair's config diff rides only scoreable pairs" (v3.2; moves **SC**) ·
  Nit `EscalationKnobs.couplings`.
- **Not folds:** r24i's four rows (D29) · R24's draft-wire row.

## 8. Risks, stop-ifs, and his questions

**Stop-ifs** (each ends the run with its report):
- any link: a key outside the link's § 4 list moves; a decision or request moves where the link says unmoved.
- B1: a judge-path edit beyond D9.1 to D9.4 · a second owner of a name survives · the step's output is not
  bit-equal on any leg store or the home copy · a filed lock the step cannot read · a `PipelineData` field must
  change · (v3.2) the `potter/criteria` leg's decisions move under D12's first commit.
- B2: any ev1 check red · the call stage reorders or adds a send on a leg with no new part · a reply missing
  from the reuse store would be read as 0.
- B1 (v3.3): `any_gold != fields_match` on any corpus row · a charged-errored cell's parts differ from today's
  `0.0, 0.0` · B1 lands ahead of ev1's report.
- E1: a GEPA decision moves under one `lift` · a validation row reaches an optimizer node · (v3.3) a filed
  `"composite"` the step cannot name a part for.
- E2: a potter leg crowns another arm under any statistic. r22g (v3.2): a leg's origin panel moves.
- F: a probe is not 0, or a key's inputs name anything but closure ids.

**Risks.**
- B1 is the root's weight (v3.3 census: 157 files, § 4a), in four pushed commits.
- (v3.3 census) E1 is the second weight: 25 package holders beside `race.py`, `descriptors.py` and the step,
  16 webapp, 3 tests. D31's price, now counted; a holder count for its brief to cut.
- (v3.3) A red ev1 makes B one landing: B1's commits wait on `wip/` for B2's, and E1, C1, C2 with them. That
  is the price of no transition code on release/next.
- (v3.3 census) Confirmed: D31's contract is `application/optimizer_contract.py:888`; on the one home tallied,
  `elects_on` is filed in `round_closed` and `run_wiring`, always as `"fitness"` (a potter home). No home
  read files the value `"composite"`; the key `composite` in a filed reading is a number, B1's. Still on the fourth critique's cite: where `e_process` and `p_best` live,
  the three callers of `measure_reference`.
- (v3.2) D28's four that miss the window before F land after L4's first pilots; R16, R22 and R24 are then
  PARTLY at the freeze, said in F's report.
- Not read for this plan (cites inherited or from reports): `steps.py` beyond grep, `Criterion.tsx`,
  `capo/members.py` beyond `:294`, `faults.py:32-38`, `shared/composite.py`, LEVI's `MapElites`, the archive's
  filing rule, `grounding.py`; (v3.2) r24g's brief `:84-87`, that r16f moves B, C1's hits in
  `dashboard_fold.py`, `optimizer_manifest.py` and `draft_patch.py`, whether a Measured state can state a fold
  (D12), r22g's five files. No brief exists for r29c′, r03b, r24i, r22g.

**For the operator (taste; recommendation first).**
Answered: (1) old judged answers at B2 are translated, a collision dropped and counted; (4) R06 runs after L4's
first pilots; r16h Decision 2 and r16f Decision 1 are yes. Open:
2. **r24g Questions 1 and 2** hold its lane.
3. **B1 and B2 land separately on release/next, and main waits for B2** (answered yes). (v3.2) The price, so he
   has it: four things B1 builds are deleted at B2 (D9) and every archive row is re-filed twice; it buys E1
   starting one landing earlier. If that reads as overbuilt, "one landing" lands B1 + B2 together.

## 9. The root's ledger section, ready to file

Table row (after R28's, lane C; the lander takes the next free number and recounts the probes on its tree):

`| C 7 | R32 | a campaign's evaluator is one map of named expressions | OPEN (ev0, eva, evd, 12-18) | five probes, 550 before eva + P-grade 208 + P-names · 12 rows | L, T, P, B | next B1; plan `.scratch/sequence-2026-12-09/evaluator-root-plan.md` |`

```markdown
## R32 · A campaign's evaluator is one map of named expressions over the run's record; a reader keeps only its choice; every key reads its parts' closure ids

Lane C, after R21 · **OPEN** (ev0's proof, `out/ev0-report`: check 2 passed; checks 1 and 3 failed and were
waived by the lead, 12-18: check 1 is the step's rule "no `per_cell` → `objective: fitness`", check 3 a proof
bug, CAPO's norm is the initial population's; eva, 12-18: one function table) · probes:
P-kinds `git grep -cE "\bMATCHERS\b|\bMatcher\b|matcher_of|\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|two_valued_terms|JUDGE_INSTRUMENT_KEY|\bCellTerm\b|CELL_TERMS|cell_terms\b|class (Round|Sample)?Evaluator\(|class Evaluator:|NameOwner|ROUND_EVALUATORS|_SAMPLE_EVALUATORS" -- 'promptpotter/**/*.py'` ·
P-scorer `"\bScorer\b|compile_scorer|ScoringSpec|split_scoring_block|parse_dials|spell_dials|realize_dials|origin_anchors|anchored_criterion|MISS_COST_SHARE|ScoringLockedRecord|scoring_lock|DraftCriterion|scorer_id|scoring_revisions|contract_revisions|field_hits|FieldHits|column_ground_truth\b"` ·
P-readers `"cell_objectives|class (BeatsBarTest|PairedTTest)|ROW_GRADES\[|graded_response|CapoObjective|minibatch_improves|clears_threshold|class CrowningBar|BENCH_COLUMNS|DisplayMetric|scoreboard_rank_key"` ·
P-grade `"fitness_unit|two_valued|\bRowGrade\b|\bCellGrade\b|GradeColumn|ROW_GRADES\b|cell_formula|CRITERION_BASE|is_hit\b|grade\.(fitness|objective)\b"` ·
P-names `"composite_fitness|ScoreSummary|CellFold"` and the string literals `"fitness"`, `"objective"`, `"hit"`, `"composite"` outside `defaults.yaml` and knob defaults · every probe with `':!promptpotter/application/maintenance/steps.py'` ·
keys: L (one step per link B1, B2, E1, E2), T (every id at B1; bars at E1, E2), P, B · files:
`domain/scoring.py`, `scoring/formula/`, `scoring/judges/`, `optimizers/race.py`, `domain/crowning_bar.py` ·
next: B1.

- **A scorer is two formulas, a matcher and a lock** (B1): `domain/scoring.py::Scorer`,
  `compiler.py::compile_scorer`, `split_scoring_block`, `origin.py::lock_criterion`. Root: one map of parts; the
  lock is an aggregate over a closed selection. **Re-test:** P-scorer less the three field names is 0.
- **A grade is seven fixed fields under a schema the landing key cannot see** (B1): `domain/scoring.py::Grade`,
  `LedgerCell`, `RowGrade`, `CellGrade`, `ROW_GRADES`, `is_hit`; `Scorer.fitness_unit`, `two_valued`,
  `cell_formula`. Root: a grade is its parts by name, an unscored reason per part, a reading per applied
  contract; a column is a part's name. **Re-test:** P-grade 0.
- **The origin's reading is filed before its criterion locks** (B1's first commit): `node_context.py:201` files
  the Measured line, `origin.py:174` the lock; the ray serves the fitness mean as the composite. Root: the read
  that closes a selection files its end after the bound record and states its fold; a part no row holds has no
  level. **Re-test:** the `potter/criteria` leg's origin line equals the round close's.
- **A function row is a matcher with defaults** (B1): `formula/functions.py::Function` carries ten fields only a
  row stating a gold fills; `matcher_of` answers "none" for several. Root: one optional `reads` contract; range
  and scope derived. **Re-test:** `git grep -cE "_matcher\(|matcher_of|_emits_two_valued" -- promptpotter` 0.
- **A cell's names have eight owners** (B1): `CellTerm`, `CELL_TERMS`, `Connector.cell_terms`, `NameOwner` and
  its helpers, `_SAMPLE_EVALUATORS`. Root: the record's one table, a name declared once. **Re-test:**
  `CellTerm|NameOwner` 0.
- **A judge is a kind, and its grader keys the answer** (B2): `JUDGES`, `Judge`, `JudgeSpec`,
  `wiring.py::JUDGE_INSTRUMENT_KEY`; a replayed row never reaches a judge (`walk.py::_acquire`). Root: a judge
  is `model(...)` inside a part, called after acquisition, keyed by its own inputs. **Re-test:** adding a part
  to banked answers sends only that part's calls.
- **A graded field's verdicts ride a private channel** (B1): `Grade.field_hits`, `Function.fields`,
  `_fields_match`. Root: one part per column. **Re-test:** `field_hits|FieldHits` 0.
- **An optimizer elects on one of two fixed columns** (E1): `DisplayMetric`, five `elects_on` declarers, the
  filed `"composite"`. Root: a declarer names a part. **Re-test:** `DisplayMetric|elects_on: ClassVar` 0.
- **A display column is a fixed name** (C1): `BENCH_COLUMNS`, `scoreboard_rank_key`, the word `composite`. Root:
  each names a part. **Re-test:** `BENCH_COLUMNS|scoreboard_rank_key` 0.
- **The check-in drafts a matcher, not an evaluator** (C2): `matchers.py::drafted_matcher`'s picker. Root:
  proposable `evaluator.<name>` fields. **Re-test:** a check-in leg proposes and applies a part.
- **A peer's gate holds its own statistic** (E1): `race.py::minibatch_improves`, `clears_threshold`,
  `CapoObjective.of`, `descriptors.py::cell_objectives`. Root: function rows over a declared selection.
  **Re-test:** those names 0.
- **The crown and the ruler read a hardcoded column** (E2): `crowning_bar.py::CrowningBar.clears`,
  `rasch.py::graded_response`. Root: a knob naming a part. **Re-test:** P-readers 0.
```

Under R22, chain r22g, beside its panel row: "**A split's validation side is held out and read by nothing**:
`domain/bench.py::DatasetSplit.validation` ships at 0 with no reader, price or served count. Root: a pass the
bench prices and serves, read by the stage E1 ships. **Re-test:** the validation-gate leg." Under R13, B2: the
standing-answer row as r18f's brief words it.

The freeze (F) is the root's zero probe plus the gate check, not a row. Under R19, chain r19d: "**An un-run
statement keys the spelling of a name it imports or uses** (`scripts/offline_run.py::_unvouched`, `_bound`): a
rename re-keys an optimizer whose decisions did not move. **Re-test:** renaming a symbol a member file imports
and uses in un-run code leaves `behaviour_keys.json` as it was; changing an un-run statement still moves it."
