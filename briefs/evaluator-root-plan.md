# The evaluator root: plan v3.1 (12-18)

v3 reconciled plan v2.1 (`evaluator-root-plan-v2.1.md`), the second opinion (`evaluator-second-opinion.md`), the
weave-in census, the CAPO facts and a census of the five sharing briefs. **v3.1 applies the unanchored critique of
v3 (`critique-v3.md`, 18 findings, each decided in § 3b); every change is marked "(v3.1)" in place.** The root
sentence, the link order and B's two landings stand. Paths under `promptpotter/`. Every `file:line` is
`origin/release/next` = `064d685f3` (eva landed, v3.1) unless said; lines read before eva landed are in files eva
did not touch, except `matchers.py`/`compiler.py`, re-read where cited. Counts are `git grep -cE` over
`promptpotter/**/*.py` at `3261b58bc` (before eva), hits / files. Keys, the ledger's letters: **L** landing key
(one `STEPS` tail step) · **T** treatment digest, cell address or bank cut · **P** potter's behaviour key · **B** a
built-in's behaviour key or `WORLD` · **SC** the served contract and generated files.

## 1. Root sentence

**"A campaign's evaluator is one map of named expressions over the run's record. Every number a reader ranks, cuts
or reports on is a named part; a reader keeps only its choice among named values. Every key reads the closure ids
of the parts its reader names, and nothing else."**

"No reader with a formula of its own" (v2.1) stays dropped: a reader's pick, tie-break and when to look are its own
(`potter/election.py:16-25`, `:94-111`; `domain/crowning_bar.py:87`, `:91`). What goes is every reader's private
*number*.

Root probe at `3261b58bc`: P-kinds 199 / 27 · P-scorer 243 / 53 · P-readers 108 / 28 = **550** (eva has since
taken `Matcher`/`MATCHERS` out of P-kinds; the lander recounts).

## 2. The end state: five concepts (v3.1: was six)

"Evaluation time" and "scope" are not concepts: both are derived (D2, D25).

| # | Concept | What it is | Replaces (count) | Defs that go |
|---|---|---|---|---|
| 1 | **Record** | the cell's field schema: `predicted`, `ground_truth`, `question`, `error`, tokens, latency, cost, turn scalars, every key a connector reports or a pipeline observes (`retrieval_shortfall` among them, v3.1); each field states its range. One table refuses a name declared twice, whoever declares it (v3.1) | 82 / 15 | `cell_terms.py::CellTerm`, `CELL_TERMS`, `Connector.cell_terms` (`connectors/protocol.py:279`), `NameOwner` and its helpers `cell_name_owners`, `bound_by`, `campaign_owners`, `refuse_unowned_terms`, `validate_campaign_evaluator` (`scoring/evaluators.py:89-175`), `CELL_TERM_META`, `_SAMPLE_EVALUATORS` (`:60`), `fitness` as a channel (`fitness_fold.py:52`) |
| 2 | **Function** | one host table row: `name`, `call`, `revision`, declared range, what each argument is (a value, a run, a paired run; v3.1), optional `reads: AnswerContract` | 88 / 15 | `matcher_of` (`matchers.py:636`), `_matcher` (`:563`), `_emits_two_valued`'s `min`/`max` by name, `fitness_scale_of`'s "is one matcher call", `Function`'s ten flat matcher fields and `series`, `JUDGES`/`Judge`, the plugin group `promptpotter.judges` (`judges/registry.py:20`) |
| 3 | **Part** | `name: expression`. A rubric is a part whose expression is a string literal: one kind (v3.1). The **Evaluator** (`domain/evaluator.py`) is the map, compiled once per run on `Resolution` | 164 / 36 | `domain/scoring.py::Scorer` (`:612`), `compile_scorer`, `ScoringBlock`, `ScoringSpec`, `split_scoring_block`, the dial defs, `MISS_COST_SHARE`, `JudgeSpec`/`JudgeStage`/`CampaignConfig.judges`, `fitness_fold.py::Evaluator`/`RoundEvaluator`/`ROUND_EVALUATORS`, `SampleEvaluator`, `DraftCriterion` |
| 4 | **Selection** (v3.1: row set and reference merged) | a named selection of cells in **one table, each row declared by its producer**: the partition (`search`, `validation`; `bench` refused to an optimizer node), the bench (`origin`), a member (`initial`, CAPO's `capo:capo_init`), the race (`minibatch`, `parent`), potter's election (`adopted`, `rivals`). A row says whether it selects the subject's own rows (`rows=`) or a counterpart paired by sample (`over=`), and whether it is live or **closed**. An aggregate over a closed selection is evaluated once and filed. Two keywords, `rows=` and `over=`; ev0's `among=` and `by=` are `over=` | 36 / 14 and 42 / 8 | `origin.py::lock_criterion` (`:161-178`), `ScoringLockedRecord`, `campaign_config.py::_locked`, `LaidSpan.scoring_lock`, `origin_anchors`, `race.py::CapoObjective.length_norm` (`:214`), `minibatch_improves` (`:391`), `clears_threshold` (`:411`), `_cell_objectives`, `CapoObjective.of`, `descriptors.py::cell_objectives`, `CrowningBar.clears`'s three statistics, `rasch.py::graded_response`'s hardcoded column |
| 5 | **Closure id** | one hash per name: its closure's text, each called function's revision, each `model` call's inputs; the bound form adds the filed values of the closed selections it reads | 91 / 33 | `auto_scorer_id`, `scorer_id` fields, `scoring_revisions`/`contract_revisions`, `judge_instrument`, `two_valued_terms`, `wiring.py::JUDGE_INSTRUMENT_KEY` and `identity_layer`'s judge branch (`:256-258`), `l4/cells.py::cell_key`'s `revisions` argument |

Display readers that name a part instead of a fixed column (85 / 32): `BENCH_COLUMNS`, `DisplayMetric`,
`scoreboard_rank_key`, `Grade.field_hits`, `column_ground_truth`, the word `composite`.

**The language** is `scoring/formula/compiler.py`'s safe AST as eva landed it (one function table, constant lists,
one bounded generator capped at 256, strings to any function, `ABSENT`). B1 adds the `rows=` and `over=` keywords
and splits free names from callees (`compiler.py:175`). B2 adds constant dicts, `model`, `render` (`{name}` only,
one depth, a per-field character cap), `score_of`, `trace`. No `at(...)`, no `staged(...)`, no lambda, attribute or
subscript.

**No part name is required by code (v3.1).** `defaults.yaml` holds `objective: fitness`, so the map on disk always
states it; a name is required only by the knob that names it. Until E2 the fixed readers still ask `fitness` and
`objective`.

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
  with defaults and `matchers.py:563` `_matcher` is the kind renamed. Paid, needs-gold and requires are derived
  from the closure. **(v3.1) "Which matcher" is never asked again:** a reader asks for the contracts of the
  functions `fitness`'s closure applies to the record's `predicted`. Several is the normal case (D22): each
  contract's reply form is asked of the target, two that conflict on one span are refused at compile, and
  `None` for "several" (`matchers.py:636-638`) goes.
- **D2 Range is declared per function row and per record field, derived per part by one walk.**
- **D3 Selections, no `at`.** The lock and CAPO's norm are `agg(column, rows=<closed selection>)`; the reader
  that closes it files `EvaluatorBoundRecord{subexpression id: value, n}`.
- **D4 A selection's name is declared by its producer, in one table. (v3.1) This now covers references too:**
  `parent`, `adopted`, `rivals` were three names fixed in the language beside a rule saying a fixed list is a
  kind. The race declares `minibatch` and `parent`, potter's election `adopted` and `rivals`, a member `initial`.
- **D5 Stages are the race's knob** (`race.py:461-467`).
- **D6 The root sentence of § 1.**
- **D7 CAPO keeps its length; `rows=initial`.** Two real splits get one edit each in E1.
- **D8 One `lift`: the mean of paired differences.** GEPA's **B** key moves once at E1.
- **D9 B lands as B1 then B2; the cut line moved (v3.1).** Evidence for the seam is unchanged: no shipped asset
  declares `judges:` or `dials:`, and a judge reaches a formula only as a field its send banked
  (`sample_measurement.py:515-522`). What B1 does at the judge path, all of it:
  1. **A `judges:` key declares a record field** (its name; its range from the judge's `to_score`). The
     Record's one table refuses a doubly declared name, so `NameOwner` and its five helpers go **whole at B1**,
     and `registry.py::two_valued_terms` with them (`pipeline_resolve.py:448`, `:497`).
  2. **A part's id takes the fingerprint of each key of `grading.judges` its closure names, and no other**
     (`domain/judges.py:74-83`, per term at `registry.py:53`). It is a judge line and says so; B2 deletes it
     with `Grading.judges`. v3's "generic, off `cell_identity`" is struck: the scorer's id never read
     `cell_identity` (`pipeline_resolve.py:447`), and a filed answer is regraded with no session
     (`views/measurement_log.py:176`).
  3. **`retrieval_shortfall` is a record field the pipeline observes**, written where the cell's other
     observations are (`sample_measurement.py:496`), so `_SAMPLE_EVALUATORS`, `CELL_TERM_META` and the base's
     five fields (`fitness_fold.py:170-176`) leave with B1. It is pure and reads the schema the cell ran under
     (`evaluators.py:27-38`), which `Scorer.grade` never holds (`domain/scoring.py:636`).
  4. **The name:** what remains of `SampleEvaluator` wraps a judge's send only. B1 renames it and its builder
     for what they hold (`JudgeSend`, `judge_sends`) and moves `materialize_sample_values` beside them in
     `judges/registry.py`; `scoring/evaluators.py` is deleted at B1.
  What stands for B2 is the judge send alone: `registry.py:70-90`, the send loop, `measure_sample:515-522`,
  `judge_instrument` in the archive key. One judge mechanism at every commit, no data read in two shapes, no
  second owner of a name. Rails: (a) main takes nothing between B1 and B2 **(taste, Q3)**; (b) the fallback is
  one landing built as two pushed stages, **C1 and E1 build on the pushed first stage and land after B**
  (v3.1: § 8 said they wait; they do not). **The cut is chosen with ev1 in hand**, before B1 dispatches.
- **D10 `Grade.parts` is B1's.**
- **D11 A call's reply lives in `judge_reuse`; a verdict is never banked in the answer's row.** A replayed row
  never reaches a judge today (`sample_measurement.py:514`, `walk.py:240`). B2 adds a call stage after
  acquisition for fresh and replayed rows, keyed by the request alone (`judges/call.py:21-23`). `judge_reuse`
  has the archive's fate (`data_root.py:352-353`) and scope (`stores.py:144-146`). A reply that is gone makes
  the part absent until bought.
- **D12 `objective` before its selection closes is absent.** `domain/scoring.py:646` falls back to `fitness`
  today; the lock runs after the round's population is walked (`runner/measure.py:196`, then `:217`);
  `rasch.py:26-30` raises on `None`. **(v3.1) Proven by its own run, ev1e, now, on today's tree** (it reads
  today's readers of `objective` and needs neither eva nor the language), and it is an edge of B1's brief.
  **Nothing is re-filed at the close:** round 0's `sample_scored` lines filed before it file an absent
  objective, and a reader of that round regrades the cells under the bound id, as the lock's own
  `scorer.sheet` does today (`origin.py:177`). ev1e names every reader that reads the filed line's objective
  instead; each is a B1 edit. If any reader asks before the close, the origin's read moves ahead of `:196`.
- **D13 The freeze check is born in B1 and closed at F.**
- **D14 (v3.1, reversed) The behaviour key is fixed before B1 lands: r19d < B1.** `_unvouched` keys an un-run
  statement by `ast.dump` (`scripts/offline_run.py:3615-3618`) and a scope's imports by bound names
  (`:3612-3613`, `:3621`). Left until F, the key cannot tell a rename from a behaviour change through B1, B2,
  C1, E1, E2, E3: the landings that move the most optimizer code. After r19d each brief's stop-if reads "a key
  moved and no decision or request did". B1's brief and critic rounds run meanwhile, so the edge costs the
  path nothing unless r19d's design stalls; then, said once, the fallback is v3's rule (a move on a rename is
  accepted and reported until F). eva's potter move (`876ac2af`) is already in.
- **D15 B2's step re-files archive rows without the judge key (taste, Q1).** It strips each judged value and
  `judge_readings`, re-files under the key without `judge_instrument` (`measurement_archive.py:569-570`),
  applies the archive's own rule for a held key (`:334` `file_answers`; not read, ev1 c states it), and drops
  `judge_instrument` from each filed `PartitionRecord.cell_identity` (`records/partition.py:24`; compared at
  `mint.py:315`, `:355`, `open_cycle.py:212`). The dry run prints re-filed, stripped, dropped.
- **D16 A step holds its own literals** (R18's second row; `steps.py:1172` does so already).
- **D17 Each link that moves a holdout file names its lander-applied patch.** B1: `scripts/offline_run.py:181`,
  `:3398`; `scripts/gatehouse/faults.py:32-38`; `bench/node_context.py`'s import.
- **D18 All four shipped judges become parts** (`registry.py:23`). **(v3.1) Where their text lives once
  `JUDGES` goes:** in the map of each dataset that uses one, written by B2's step; the rest ship as text the
  check-in may propose (`assets/checkin/`), never a table of part presets in code. Only SIMPLEQA has a banked
  judged leg (`scripts/offline_run.py:182`, `:910`, `:925`), so chain **evj** records the others first (§ 4).
- **D19 A paid part is confirmed by one draft-patch field every entry point meets.** A lens whose closure calls
  `model` is refused.
- **D20 A knob holds a part's NAME; its text is the campaign's.**
- **D21 A user-typed `model(...)` states `max_tokens`** (`domain/judges.py:19`, `call.py:104`).
- **D22 Equal weights first (his, 12-17).**
- **D23 C is two links** (C1 after B1; C2 after C1 and B2).
- **D24 Sharing chains are decided whole (§ 6); R07 and R08 are not lanes.**
- **D25 (v3.1) Scope is derived by the same walk as range.** Each function row declares what an argument is: a
  value, a run, or a paired run. An aggregate over a run the record holds inside one cell (`reward`, a turn
  series) is cell scope. An aggregate over a per-cell value is rows scope, and with no `rows=` it reads the
  rows its reader holds (`error_rate: mean(errored)` reads the round). `over=` makes it pair scope. `stages:`
  refuses a part that is not rows or pair scope. No reader branches on a function's name.
- **D26 (v3.1) A filed lock becomes a bound record, never copied text.** `ScoringLockedRecord.locked` holds the
  anchors as literals, laid per hop by `LaidSpan.scoring_lock` (`campaign_config.py:603-604`,
  `campaign_store.py:604-619`); copying it would keep a per-hop override of the map beside D3's record, two
  lock shapes. B1's step writes `EvaluatorBoundRecord{id: anchor}` from each filed lock with **n unknown**, and
  the declared map keeps `median(..., rows=origin)`. A lock whose text the step's frozen reader cannot read
  refuses the landing, named.
- **D27 (v3.1) The validation gate is its own link, E3.** It is a new paid pass with a price, a preflight, a
  served count and a rename; it closes no probe of P-readers.
- **D28 (v3.1) The freeze is the last key-moving landing.** R22's panel row lands before F; R06 runs after
  L4's first pilots (it crosses `optimizers/`), unless he wants it before F.

**3b. The critique's 18 findings.** 1 adopt (D9.2) · 2 adopt (D9.1) · 3 adopt (D9.3) · 4 adopt (D9.4) · 5 adopt
(D9 rail b) · 6 adopt (B1's step names all five shapes) · 7 adapt (chain evj, $0: the offline world answers the
grader, `offline_run.py:925`; no desk `judge_reuse` found, not searched past three levels) · 8 adopt (ev1e, D12) ·
9 adopt (r29c′'s first link) · 10 adopt (D26) · 11 adopt (D14) · 12 adopt (D27, E3) · 13 adopt, all six edges
(§ 5, § 6; `PBestTest` is `race.py:964`) · 14 adopt (concept 4, D4) · 15 adopt (D25) · 16 adopt (D1) · 17 adopt
(concept 3, the `defaults.yaml` line, D18) · 18 adopt (§ 7). None rejected.

## 4. Links

Each: goal · files (defs) · keys · step · proof ($0 unless said) · rows · waits on.

**ev0. DONE** (`origin/out/ev0-report`). Its two fails are waived and recorded in § 9.
**A. eva. LANDED** `064d685f3` (v3.1); potter's **P** is `876ac2af`.
**D. evd. GREEN, LANDING** (`origin/arc/evd` `60704b46a`): L `32e6e594` → `bab7c413`, served `8a857057` →
`56190b21`, the defaults pin.

**ev1e (v3.1). `objective` before the close.** A $0 run on today's tree, nothing committed, **now**. On
`potter/criteria`: (1) no reader asks `objective` between the round's first grade and the lock
(`measure.py:196` to `:217`); (2) every reader that reads a filed `sample_scored` line's `objective` for round 0,
by def. Stop for B1's brief if (1) fails. Waits on: nothing.

**evj (v3.1). Judged legs on today's code.** A holdout chain, $0 (the offline world answers the grader):
legs for sealqa, the grounding pair (multi-stage, a trace in the cell), one whitespace answer, one empty answer
(`call.py:65-67` strips and skips; ev0 says no leg cell has either). The old mechanism files the "before".
Files: `scripts/offline_run.py` (leg rows), `scripts/offline_world.py` (a turn trace, if the world lacks one).
Keys: **B** (`WORLD`, if the world gains a door). Stop-if: the world cannot fake a grounding trace without a
recorded paid reply; then the price is reported, not spent. Waits on: nothing. Edges: evj < ev1 < B2, and evj
lands before B1 lands.

**ev1. Proof for B2, nothing committed.** Each a stop for B2 only:
- (a) on `potter/capped-graded` the request stream under a call stage after acquisition is the filed one, hash
  for hash and in order, the two cap-refused rows included; a second pass that adds a part to banked answers
  sends only that part's calls;
- (b) each of the four judges written as a part re-derives its filed verdicts from `judge_reuse`, on evj's legs
  (v3.1), the whitespace and empty answers included;
- (c) D15's step on a copy of a real home, walked twice, the archive's held-key rule stated;
- (d) a filed decision of a judged round replays with `judge_reuse` present, and with it removed refuses by name.
Waits on: evj. On the critical path, since F waits on B2. Its report also decides D9's cut (v3.1).

**r19d (v3.1: before B1 lands). The behaviour key reads behaviour.** Root R19. `scripts/offline_run.py::
_unvouched`, `_bound`, `unrun`; `docs/architecture.md:227-230` (names-bound keying is stated as §0.5). Design
question for its planner: an un-run statement that *uses* a renamed name still keys its spelling (`:3618`); one
option is keying bound names by position in the scope, not spelling. Keys: **P**, **B** (every one, once).
Proof: renaming a symbol a member file imports and uses in un-run code leaves `behaviour_keys.json` as it was; a
changed un-run statement still moves it. Waits on: nothing; abreast of evj and r29c′ at other defs of the file.

**B1. The object: cell time, closed selections, ids.**
- Goal: `CampaignConfig.evaluator`; `domain/evaluator.py::Evaluator` replaces `Scorer`; `Grade.parts`; the
  Record's one table (D9.1, D9.3); the `reads` contract and D1's rule replace `matcher_of` and its askers
  (`matchers.py:572, 625, 632`, `compiler.py:473`; `datasets/prompts.py:64`, `startability.py:111`,
  `pipeline_resolve.py:543, 558, 784`, `draft_patch.py:141`, `draft_campaign.py:84`); range and scope derived
  (D2, D25); the selection table with `rows=`/`over=` (D4); the miss share and dials as text; the lock as the
  closed `origin` selection's filed aggregate (D3, D26); `fitness_fold.py::Evaluator`/`RoundEvaluator`/
  `ROUND_EVALUATORS` go: three are plain parts (`error_rate: mean(errored)`, `degraded_rate`,
  `mean_retrieval_shortfall`), the three per-node ones (`:109-133`) become two function rows taking a node name
  (`found_in(node)`, `ran(node)`), one part shipped per running node of the role as `_concrete_round_entries`
  (`:228-241`) expands them today; names split from callees; per-name ids read by `cell_key`
  (`inner/spawn.py:260`), the treatment, sheets, the ruler and the bench cache; the one edit lens
  `evaluator:<name>=<expression>`; the served parts and dial addresses; the function table leaves
  `matchers.py`; the freeze check's first version; a verdict corpus for `field`, `keys`, `same`.
- Files: `domain/{scoring (Scorer, Grade, CellSheet ids; never a PipelineData field), scoring_spec,
  evaluator(new), cell_terms, fitness_fold, cell_fold, campaign_config, archive_row (Grading), cycle_state
  (:1387), cycle_paths, fork, l4/cells}.py`, `domain/records/run_wiring.py`; `scoring/formula/*`;
  `scoring/evaluators.py` (deleted, v3.1); `scoring/judges/registry.py` (D9.1, D9.4 only, v3.1);
  **`scoring/sample_measurement.py::_observations` (`:496`, one def, v3.1)**; `application/{origin,
  pipeline_resolve (cycle_config :433, graded_scorer :439, Resolution.scorer, :497), session (:70), config_map,
  served_dashboard (:600-700)}.py`; `initialization/{mint (resolve_cycle_plan), wiring (:268)}.py`;
  `runner/measure.py:216-219`; `inner/spawn.py:260`; `intelligence/rasch.py:24-40`; `mask/load.py:43`;
  `views/measurement_log.py:176`; `bench/{export, node_context, held_out, line}.py` (scorer reads);
  `evidence/{comparison, metric_catalogue}.py`; `datasets/{draft_patch, draft_campaign, draft_build, prompts,
  startability}.py`; `connectors/protocol.py:279`; `store/campaign_store.py:595-619`; `store/ruler_store.py` if
  the re-key opens it (its nit is then fixed there, v3.1); `maintenance/steps.py` tail; `defaults.yaml` (gains
  `objective: fitness`, v3.1), `justlogic/family.yaml`; the Scoring step's served shape and generated files.
- Probe: P-scorer less `field_hits|FieldHits|column_ground_truth` → 0; P-kinds → 0 except
  `\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|JUDGE_INSTRUMENT_KEY` (v3.1: `NameOwner`, `two_valued_terms`,
  `SampleEvaluator`, `_SAMPLE_EVALUATORS` now go here).
- Keys: **L**, **T** (every id; every banked L4 cell, once), **P**, **B**, **SC** (the Scoring step's shape and
  the pair's config diff, § 7).
- Step (one), **naming all five shapes `split_scoring_block` reads (`compiler.py:447-467`, v3.1):** none (the
  default) → the defaults' map; a bare string S and `per_sample` alone → `fitness: clamp(S)`, `objective:
  fitness`; `matcher: M` → `fitness: clamp(M(predicted, ground_truth))`; `per_sample` with `per_cell` C →
  `objective: clamp(C) + 0.2 * (clamp(C1) - clamp(C))`, C1 by AST substitution of `fitness := 1`; `per_sample`
  with `dials` → `keep(...)` reproducing `round(1 - w, 9)`, `w * a / max(a, x)` and `round(median, 6)` over
  non-errored cells with the `> 0` refusal. A filed lock becomes a bound record (D26). `FiledAnswer.grading`
  goes `{scoring, judges}` → `{evaluator, judges}` here and → `{evaluator}` at B2: two steps, each one shape
  (v3.1). `judges:` is left as written. `scorer_id` fields take the new ids; fold rows and rulers are caches.
- Proof: ev0's check 1 harness on the step's output over every leg store and one real home copy, 104 / 104 on
  both blocks, walked twice; legs' decisions and requests unmoved; grades bit-equal **except round 0's
  pre-close lines** (D12); ids moved; the freeze check green.
- Rows: § 7's B1 list.
- Waits on: evd and r21d landed; ev1e; r19d landed (or D14's fallback said); evj landed; D9's cut chosen on
  ev1's report (v3.1).
- Inside the chain: three commits pushed to `wip/` each (record and rosters; the map and `Evaluator`; ids and
  step).

**B2. The call: a judge is `model(...)`.**
- Goal: `model`, `render`, `score_of`, `trace`, constant dicts; the call stage in the walk for fresh and
  replayed rows, ordered by its phase (`turns.py:262` `_ScoringPhase`); a part whose closure holds a call files
  the call's label beside its value (today's `JudgeReading`); D19's confirmation; D21's cap; the four judges
  as parts where D18 puts them; D15's step; `call.py::ask` stays as `model`'s send; `JudgeSend` and its
  builder go (v3.1).
- Files: `scoring/judges/*`, `domain/judges.py`, `scoring/{sample_measurement (measure_sample :476-523), walk
  (_acquire :230-251), turns}.py`, `domain/scoring.py::PipelineData.judge_readings`,
  `initialization/wiring.py:237-259, 281-288`, `store/measurement_archive.py`, `application/{session,
  pipeline_resolve, free_tier, optimizer_manifest (model_calls), preflight (:299)}.py`,
  `jobs/launcher/admission.py:629`, `injections/panels.py` (the judge reading), `domain/records/llm_calls.py`,
  `domain/{dashboard_fold (:448), narration (:526)}.py` (r13h's row), `maintenance/steps.py` tail,
  `judges/CLAUDE.md`, the draft patch and its five doors; its own leg (a judged replay) in the holdout lane.
- Fenced by name (v3.1): R15 "spend halt closes no election" (`turns.py::run_walks`) is not B2's.
- Probe: the rest of P-kinds → 0.
- Keys: **L**, **T** (judged campaigns), **P**/**B** (the walk gains a stage), **SC**.
- Proof: ev1 a to d re-run on the built code; verdicts re-derived from cached replies, sends 0.
- Waits on: B1, ev1 green, r18f landed (`measurement_archive.py:204` hashes `PIPELINE_ROW` whole and B2 removes
  `judge_readings`). r16h is never across B2.

**C1. Parts reach their readers.**
- Goal: several target columns (one part per column and the averaging line, D22), the re-key said in the
  Scoring step; the `fields_match` row deleted with `Function.fields`, `Grade.field_hits`, `_fields_match`;
  L1's miss row names the parts a cell failed (`injections/panels.py::_miss_row`); the display metric, the
  scoreboard and the bench columns name parts; the word `composite` goes; the matcher picker goes.
- Files: `injections/panels.py::_miss_row`, `domain/{arm_reading, bench (BENCH_COLUMNS), checkin_draft}.py`,
  `shared/composite.py`, `views/*`, `datasets/draft_*`, webapp `criterion/Criterion.tsx`, `ingest/*`,
  `lib/hooks/useServedCriterion.ts`, `lib/state/scoring-mask.ts`, generated types. **Its brief lists defs and
  holders, not these globs (v3.1).**
- Probe: `field_hits|FieldHits|column_ground_truth\b|BENCH_COLUMNS|DisplayMetric|scoreboard_rank_key` → 0.
- Keys: **L**, **P**, **SC**. Step: `field_hits` renamed; a filed `fields_match(...)` rewritten.
- Proof: `any_gold == fields_match` over the whole verdict corpus; a multi-part leg (its own, holdout lane).
- Waits on: B1; r24g landed or not started.

**C2. The check-in proposes the evaluator.** `origin_readiness.py::CHECKLIST_FIELDS` gains proposable
`evaluator.<name>` fields; a finding is one part, compiled before it is offered; a pure part at `high`
confidence applies; a paid part waits on D19's field; the floor always resolves `fitness`. Files:
`datasets/{origin_readiness, origin_resolve}.py`, `bench/task_context.py`, `assets/checkin/` (the proposable
judge texts, D18), the host's check-in surface. Keys: **SC**. Waits on: C1, B2; r24g never across it (v3.1).

**E1. The peers' gates.** Pair scope; `lift`, `wins`, `losses`, `outscored` as function rows; `BeatsBarTest`
(`race.py:509`) and `PairedTTest` (`:278`) read named parts; `stages` (D5); the race and `capo_init` declare
their selections (D4); CAPO's two splits; one `lift` (D8); LEVI's descriptor columns named. Files:
`optimizers/{race (:205-560), descriptors}.py`, `optimizers/{capo, gepa, levi}/members.py`, the three
manifests. Probe: `cell_objectives|class (BeatsBarTest|PairedTTest)|CapoObjective|minibatch_improves|
clears_threshold` → 0 as hand-written statistics. Keys: **T**, **B**; a step drops what T voids. Proof: ev0's
check 3 re-run with `rows=initial` (816); GEPA, CAPO and LEVI legs' decisions unmoved. Waits on: B1.

**E2. Potter's crown, the field and the ruler (#94).** Field scope (`sign_test`, `e_process`, `p_best`); the
crown is a knob naming a part, its `admission` passed as the knob has it (`crowning_bar.py:81`); potter's
election declares `adopted` and `rivals`; the ruler column is one campaign knob; `PBestTest`'s (`race.py:964`,
v3.1) filed bar becomes the named part's id. Files: `domain/crowning_bar.py`, `potter/{election, knobs}.py`,
`race.py:964-`, `intelligence/rasch.py`, `scoring/{paired, round_analysis}.py`, potter's manifest. Probe:
P-readers 0. Keys: **T**, **P**, **SC**; a step drops what T voids. Proof: potter legs' decisions unmoved under
each crown statistic; a cascade leg (its own). **Waits on: E1, because the crown calls E1's `lift`, `wins`,
`losses`** (v3.1: not because both edit `race.py`).

**E3 (v3.1). The validation side is read.** Root row, under this root: "a split's validation side is held out
and read by nothing" (evd shipped it at 0 with no reader). Goal: the gate `holds` as a stage a node may name;
the validation pass, its price, preflight and served count (`preflight.py`, `head_to_head_price.py`,
`initialization/open_cycle.py`); `views/measurement_log.py:451` lists validation ids as unmeasured;
`presentation/teleprompter.py:81`'s second meaning of "validation" (DSPy's `valset`) renamed. Keys: **SC**,
**L** if a pass record is new, **B**. Proof: a validation-gate leg (its own); paid only if the leg store cannot
answer it. Waits on: E1, evd. Beside E2, before F. Those five files are cited from evd's report, not opened.

**F. The freeze.** The gate check complete, behaviour keys included; the root's ledger section and dissolved
roadmap rows deleted; architecture §0.5, `judges/CLAUDE.md`, `stable-api.md` rewritten. Root probe 0. No key.
Waits on: B2, C2, E2, E3, R22's panel row (v3.1). **After F the fingerprint is frozen and L4 may start.**

## 5. The sequence

**Critical path to "L4 may start" (v3.1):** evd lands → r21d lands → **B1** → **E1 → E2** → **F**. On the path
before B1: **ev1e**, **r19d**, **evj**. Tails that join before F: **evj → ev1 → B2** with **r18f**; **C1 → C2**
(C2 after B2); **E3**.

| Stage | Main lane | Abreast (each its own root, § 6) |
|---|---|---|
| 1 now | lander: evd · **ev1e** · B1's brief (after ev1e), its unanchored critic, re-plan until no structure fault | r21d (R21 → DONE) · **evj**, **r19d**, r29c′ (holdout lane, other defs of one file) · r18f (R18 → DONE) |
| 2 | r21d lands · **ev1** (after evj) · D9's cut chosen · **B1** runs | r18f · r03b (R03 → DONE) · r16h → r16f in this window only if his decisions are in and they land before B1 dispatches |
| 3 after B1 lands | **E1** | **B2** (after ev1, r18f) · **C1** · r24i (R24; after r21d) |
| 4 | **E2** | **E3** · **C2** (after C1, B2) · r23f (after B2) · r24g (after C2) · R22's panel row · r16h → r16f here if not earlier |
| 5 | **F**, then L4 | after L4's first pilots: R24's draft-wire row, R06 alone and last |

**How release/next stays green with no reader of two shapes.** Each landing with an **L** move carries one tail
step and lands alone; the lander re-chains the tail and regenerates the served contract. Constraints, not a
total order: evd < r21d < B1 < {B2, C1, E1}; r19d, evj, ev1e < B1; evj < ev1 < B2; r18f < B2; E1 < {E2, E3};
r21d < r16h < r16f; r16h never across B1 or B2; r16f never across B1. After each: gate green; `--against` legs
as the link states; `land-data --dry-run` on the desk home copy; no code this landing added that a later link
deletes (B1's two judge lines, D9.2 and D9.4, are stated as such). **Main takes release/next only at a point
where B2 has landed if B1 has.**

**The holdout lane, serial where defs meet in `scripts/offline_run.py` (v3.1):** r29c′ link 1 (the interrupt
race) · evj · r19d · B1's lander patch (`:181`, `:3398`) · B2's judged-replay leg · C1's multi-part leg · E2's
cascade leg · E3's validation-gate leg · r24g's keyword hunks (`:3394` sits four lines above B1's patch).

**Where the freeze sits.** The check exists from B1 and grows per link. The fingerprint is frozen at F, the
last key-moving landing (D28). L4 cells are voided at B1 and again at E1/E2; no L4 pilot runs between them.

## 6. The sharing chains, and the lanes

| Chain | Root | Disposition | Why (file:line) |
|---|---|---|---|
| **r21d** | R21 (closes it) | **Lands before B1** | `Resolution` at `pipeline_resolve.py:502-605` beside B1's `Resolution.scorer` (`:482`); `mint.py:209-221`; `sample_measurement.py:484`, a file B1 now edits too (v3.1); one **L** step |
| **r16h** | R16 (six rows) | **(v3.1) After r21d lands; never across B1 or B2.** Not free beside B1 | it shares two files with B1 (`domain/scoring.py`, `sample_measurement.py`) and `sample_measurement.py` with r21d and B2. `PipelineData.replay_bound` is a **method**, not a new field, so the edge rests on `sample_measurement.py` alone. Blocked on his Decision 2 |
| **r16f** | R16 (six rows) | **After r16h and after r21d lands (v3.1); never across B1** | `served_dashboard.py::_serve` (`:695-704`, B1 at `:629`); `origin.py:144` beside `lock_criterion`; `bench/line.py:526-550`, which r21d's brief also names. Blocked on his Decision 1. R16's stall-branch row is not its: B2's (§ 7) |
| **r18f** | R18 (closes it) | **Own chain; lands before B2**, not before B1 | `measurement_archive.py:204` hashes `PIPELINE_ROW` whole; B1 moves no `PipelineData` field (`retrieval_shortfall` stays inside `observations`), B2 removes `judge_readings`. It edits `steps.py`'s head (`:21-39`) |
| **r13h** | R13 (closes it) | **Dissolved into B2** | `LLMCallProgressRecord.inner`; one of its three call-beat sites is `judges/call.py:98-105` |
| **r23f** | R23 (cannot close) | two-valued row **folds into B1** (`wiring.py:268`); the saturation-verify and framing rows run as r23f after B2 | shares `wiring.py::bind_resolution` (`:262-292`), `held_out.py`, `origin.py`; moves no key |
| **r24g** | R24 (four rows) | **Whole, links 1-6; never across C1 or C2 (v3.1)**; last in the holdout lane | link 3 re-lays about forty components and `lib/hooks/*`; C1 edits `Criterion.tsx`, `ingest/*`, `useServedCriterion.ts`; C2 the host's check-in surface. Blocked on his yes to Questions 1 and 2 |
| **r29c** | R29, R30 | **Brief dissolved; re-briefed as r29c′** from the ledger's seven R29 rows and R30's two (R30 → DONE) | stale at `38aee02b9`. **(v3.1) Its first link is "a terminal leg's derived files race its interrupt"**: `capo/interrupted` reds `equals-main` on every link (eva's and evd's reports both hit it), so B1's proof should not read a red it must explain |
| **r19d** (new) | R19 (closes it with B1's export fold) | **(v3.1) Before B1 lands** | D14 |
| **evj** (new, v3.1) | this root | **Before ev1 and before B1 lands** | D18; only SIMPLEQA has a judged leg |

**Lanes.** C: r21d → B1 → E1 → {E2, E3} → F, with B2, C1, C2 beside. B: r16h → r16f; r18f. D (holdout): § 5's
serial list. A: r03b only (`store/io.py::ring`, `jobs/interlock.py`, `jobs/registry.py`). D2: r24i after r21d,
then r24g. **Not lanes:** R07, R08, R01's refusal row (D24).

## 7. Weave-ins by link

- **B1:** R23 "a resume binds today's two-valued reading" (`wiring.py:268`) · R19 "a cycle's export names its
  campaign's mint treatment" (`bench/export.py:62`) · R24 "dashboard stamp hashes computed words"
  (`served_dashboard.py:613-618`) · R24 "a pair's config diff rides only scoreable pairs"
  (`evidence/comparison.py:181`; **it moves SC**, v3.1) · Nits: `column.unit`; `campaign_store.py`'s two
  listings; `ruler_store.py::fold` outside the lock if B1 opens the file (v3.1) · eva's `names` symptom
  (`compiler.py:175`, `evidence/metric_catalogue.py:151`) · R28's heading and "scorer presets" (#102) · roadmap
  "scorer's row weight" · C2 composite fitness P2/P3. Each fold is one edit in a file B1 owns.
- **B2:** R16 "a judge's send parks its cell in `running`" (`sample_measurement.py:515`) · **R16
  "`_ScoringPhase.wait`'s stall branch is entered by no leg" (`turns.py:627`, v3.1; the ledger names r16f,
  whose brief owns no `turns.py`)** · R13's last row · roadmap C2b · unblocks #101 and embedding R6.
- **C1:** § Several target columns · § L4 closure item 10 · R24 "round file's fitness terms carry no served
  word" · R24 "terminal words a served value by hand", the fitness half · R24 the `composite` printers · Nit
  `views/render/evidence.py::_model_lines`.
- **C2:** roadmap "origin-resolution check-in: whole setup proposed" and "host assistant (2)", this half.
- **E1:** R24 "GEPA's minibatch gate is read on a composite no readout explains" · R29 "a crossed leg's
  decisions move on a knob it never reads" (`capo/members.py:86`) · Nit `is NodeKind.LLM` if r21d left it.
- **E2:** #94 · Window B's gate knobs, `field_p_best`, the ruler's statistics · § L4 closure item 5 as a part
  and a knob value, not turned on · Nit `EscalationKnobs.couplings`.
- **E3 (v3.1):** roadmap "Window B: unseen-rows election tier", its validation half.
- **Not folds:** R22's panel row (built on B1's selection record; lands before F, D28) · R24's draft-wire row.

## 8. Risks, stop-ifs, and his questions

**Stop-ifs** (each ends the run with its report):
- any link, once r19d has landed (v3.1): **a key moved and no decision or request did**; a key outside the
  link's § 4 list moves; a decision or request moves where the link says unmoved.
- B1 (v3.1, reworded to D9's new list): a judge-path edit beyond D9.1 to D9.4 · a second owner of a name
  survives · the step's output is not bit-equal on any leg store or the home copy · a filed lock the step
  cannot read · a `PipelineData` field must change.
- B2: any ev1 check red · the call stage reorders or adds a send on a leg with no new part · a reply missing
  from `judge_reuse` would be read as 0.
- C1: `any_gold != fields_match` on any corpus row.
- E1: CAPO's bound over `rows=initial` is not 816 on the `capo` leg · a GEPA decision moves under one `lift`.
- E2: a potter leg crowns another arm under any statistic. E3: a validation row reaches an optimizer node.
- F: the root probe is not 0, or a key's inputs name anything but closure ids.

**Risks.**
- B1 is the root's weight (about forty-five files, v3.1) and now waits on three small runs (ev1e, r19d, evj).
  If r19d's design stalls, D14's fallback is taken and said, and B1 does not wait.
- D9's cut is chosen on ev1's report; under the fallback C1 and E1 still start from B's pushed first stage.
- B2 rests on ev1; a red (a) re-plans B2 alone.
- r16h, r16f and r24g are each blocked on his answer and now have narrower windows; R16 may stay PARTLY past F.
- Not read for this plan (cites inherited or from reports): `steps.py` beyond grep, `Criterion.tsx:158-205`,
  `capo/members.py`, `faults.py:32-38`, `shared/composite.py`, `bench/line.py` beyond the census's lines,
  LEVI's `MapElites`, `turns.py` beyond its def lines, the archive's filing rule, `grounding.py`, E3's five
  files, `campaign_config.py:603-604`. No brief exists for r29c′, r19d, evj, r03b, r24i.

**For the operator (taste; recommendation first).**
1. **Old judged answers at B2: translate, do not drop.** The step strips the verdict from each banked answer
   and re-files it without the judge in its key; a collision drops one and counts it. The pipeline answer is
   the expensive part and verdicts re-derive free from cached replies.
2. **r16h Decision 2, r16f Decision 1, r24g Questions 1 and 2** each hold a lane.
3. **B1 and B2 land separately on release/next, and main waits for B2.** Yes: C, E and the bars start a
   landing earlier.
4. **(v3.1) R06 after L4's first pilots, not before the freeze.** It crosses `optimizers/` and would hold L4
   behind a 78-file root; say if you want it before F instead.

## 9. The root's ledger section, ready to file

Table row (after R28's, lane C; the lander takes the next free number and recounts the probes on its tree):

`| C 7 | R32 | a campaign's evaluator is one map of named expressions | OPEN (ev0, eva, evd, 12-18) | three probes, 550 before eva · 10 rows | L, T, P, B | next B1; plan `.scratch/sequence-2026-12-09/evaluator-root-plan.md` |`

```markdown
## R32 · A campaign's evaluator is one map of named expressions over the run's record; a reader keeps only its choice; every key reads its parts' closure ids

Lane C, after R21 · **OPEN** (ev0's proof, `out/ev0-report`: check 2 passed; checks 1 and 3 failed and were
waived by the lead, 12-18: check 1 is the step's rule "no `per_cell` → `objective: fitness`", check 3 a proof
bug, CAPO's norm is the initial population's; eva, 12-18: one function table) · probes:
P-kinds `git grep -cE "\bMATCHERS\b|\bMatcher\b|matcher_of|\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|two_valued_terms|JUDGE_INSTRUMENT_KEY|\bCellTerm\b|CELL_TERMS|cell_terms\b|class (Round|Sample)?Evaluator\(|class Evaluator:|NameOwner|ROUND_EVALUATORS|_SAMPLE_EVALUATORS" -- 'promptpotter/**/*.py'` ·
P-scorer `"\bScorer\b|compile_scorer|ScoringSpec|split_scoring_block|parse_dials|spell_dials|realize_dials|origin_anchors|anchored_criterion|MISS_COST_SHARE|ScoringLockedRecord|scoring_lock|DraftCriterion|scorer_id|scoring_revisions|contract_revisions|field_hits|FieldHits|column_ground_truth\b"` ·
P-readers `"cell_objectives|class (BeatsBarTest|PairedTTest)|ROW_GRADES\[|graded_response|CapoObjective|minibatch_improves|clears_threshold|class CrowningBar|BENCH_COLUMNS|DisplayMetric|scoreboard_rank_key"` ·
keys: L (one step per link B1, B2, C1, E1, E2), T (every id at B1; bars at E1, E2), P, B · files:
`domain/scoring.py`, `scoring/formula/`, `scoring/judges/`, `optimizers/race.py`, `domain/crowning_bar.py` ·
next: B1.

- **A scorer is two formulas, a matcher and a lock** (B1): `domain/scoring.py::Scorer`,
  `compiler.py::compile_scorer`, `split_scoring_block`, `origin.py::lock_criterion`. Root: one map of parts; the
  lock is an aggregate over a closed selection. **Re-test:** P-scorer less the three field names is 0.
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
- **A graded field's verdicts ride a private channel** (C1): `Grade.field_hits`, `Function.fields`,
  `_fields_match`. Root: one part per column. **Re-test:** `field_hits|FieldHits` 0.
- **A display column is a fixed name** (C1): `BENCH_COLUMNS`, `DisplayMetric`, `scoreboard_rank_key`. Root: each
  names a part. **Re-test:** those three 0.
- **The check-in drafts a matcher, not an evaluator** (C2): `matchers.py::drafted_matcher`'s picker. Root:
  proposable `evaluator.<name>` fields. **Re-test:** a check-in leg proposes and applies a part.
- **A peer's gate holds its own statistic** (E1): `race.py::minibatch_improves`, `clears_threshold`,
  `CapoObjective.of`, `descriptors.py::cell_objectives`. Root: function rows over a declared selection.
  **Re-test:** those names 0.
- **The crown and the ruler read a hardcoded column** (E2): `crowning_bar.py::CrowningBar.clears`,
  `rasch.py::graded_response`. Root: a knob naming a part. **Re-test:** P-readers 0.
- **A split's validation side is held out and read by nothing** (E3): `domain/bench.py::DatasetSplit.validation`
  ships at 0 with no reader, price or served count. Root: a stage a node names reads it. **Re-test:** the
  validation-gate leg.
```

The freeze (F) is the root's zero probe plus the gate check, not a row. Under R19, chain r19d: "**An un-run
statement keys the spelling of a name it imports or uses** (`scripts/offline_run.py::_unvouched`, `_bound`): a
rename re-keys an optimizer whose decisions did not move. **Re-test:** renaming a symbol a member file imports
and uses in un-run code leaves `behaviour_keys.json` as it was; changing an un-run statement still moves it."
