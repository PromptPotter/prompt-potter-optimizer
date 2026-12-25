# rv7: what a formula, a filed cell and a served type mean

Read at tip `74877d51f`, base `11e2129c3`. Every proof is a scratch script outside the tree on the offline world (`tests/world.py`), through the real mint, `run_campaign` and command doors, on a temporary home, with 40 synthetic rows. No paid call. The gate was not run: it refuses a worktree that owns no venv.
Six findings: three serious, three minor. v0.9.2 has no named evaluator parts and no `field`/`same`/`keys`, so findings 1 to 3 cannot be written there (by reading; not driven).

## 1. Where the answers are objects and "a fixed set", the solver is told to reply with the whole object, and a reply that obeys scores 0
**Serious** (wrong number: every arm is measured under a false instruction). **New in this wave:** the base refused this formula at Start, for a wrong reason, so nobody could run it.
**Who:** an upload whose answers are `{"answer": "yes"}`, scored by `label_match(predicted, field(ground_truth, 'answer'))`. The check-in itself proposes the fixed set, and a terminal check-in lays each proposal unasked (`cli/commands/launch.py::_checkin`).

    ingest-upload, edit-draft-campaign (fitness as above), then the check-in's own proposal laid:
    PROPOSAL {'fixed_answers': True} | Every answer is one of a fixed set: “{"answer": "no"} | {"answer": "yes"}”
    FORM  It is exactly one of these labels, as spelled: {"answer": "no"} | {"answer": "yes"}
    graded, answers {"answer":"TRUE"|"FALSE"}:  reply **TRUE** -> 1.0    reply **{"answer":"TRUE"}** -> 0.0

In a whole run the same sentence stands in the filed requests to `l1_critique` and `l1_generate` ("held, not yours to replace").
**Right:** no label list, or the labels of the field the formula reads (`no | yes`).
**Refuted?** `em_match`, the other matcher that reads a closed set, shares the path. With an open bank no list is sent. The grade itself is right; only what the solver is told is wrong.
**Root:** `application/pipeline_resolve.py::Resolution.labels`. A closed set is of the bank's golds whole, so it holds only where the matcher is handed the whole label. `compiler.py::_span_filer` already says exactly that for the filed span; the form and the check-in's proposal (`draft_build.py::proposed_labels`) read `labels` and do not.

## 2. `same` against a field no answer holds scores every row 0, and the run ends as a success at 0%
**Serious** (wrong number: an unknown shown as a value). The base does the same. `rv5` 4 was closed for matchers alone (`76516aad4`).
**Who:** anyone who misspells an answer field, or names one some rows lack, inside `same(...)`, the function the shipped per-field part is built from.

    fitness = clamp(same(predicted, field(ground_truth,'anwser')))      answers {"answer": ["TRUE"|"FALSE"]}
      SUCCESS · Nothing kept ...   Bench  origin's bench fitness 0%    (level 0% [0%, 23%], n=14)
    same run, field spelled 'answer':  Bench  origin's bench fitness 40%    (level 50% [23%, 77%], n=14)

Where only some rows lack the field, those rows alone are filed as misses.
**Right:** Start refuses, naming the rows, as it does for `label_match`; at the cell the row is unscored, never 0. The CHANGELOG says a formula that "reads a field some answers lack, is refused, naming the rows".
**Refuted?** A field the *reply* lacks is a true miss and must stay 0. `keys(ground_truth)` never names an absent field, so the drafted share is safe.
**Root:** `scoring/formula/matchers.py::_same`, which returns 0.0 for `accepted is ABSENT`. A gold the row does not hold should raise `BindingAbsentError`, as `_reading_text` does, and `same` should state what gold it is handed, so `refuse_gold_outside_contract` sees it.

## 3. Start passes a formula that breaks on one row's answer, and the run crashes there, on every resume too
**Serious** (stuck run, after paying for the rows before it).
**Who:** anyone whose formula reads a number off an answer's text field, as a table upload stores it, where one row says `n/a` or is blank; or who divides by a gold that is 0 on some row.

    fitness = clamp(label_match(predicted,field(ground_truth,'label'))*float(field(ground_truth,'weight')))
    39 answers {"label":"TRUE","weight":"1"}, 1 answer {"label":"FALSE","weight":"n/a"}:   START; the odd row raises
    a run with 15 such rows:  FAILED · Crashed: ... ValueError: could not convert string to float: 'n/a'.   cli: `resume`
    .../float(field(ground_truth,'n')), n = 0 on some rows:   FAILED · Crashed: ... ZeroDivisionError
    weight misspelled 'wieght' on all rows:   HALTED · Panel left holed; the advice is `optimization.panel_gate: off`

**Right:** refused at Start with the row's id. The same words where the whole answer is the number (`float(ground_truth)`, one row `n/a`) are refused, naming row 39.
**Base:** it refuses these three formulas, for a wrong reason (it held `label_match` to the whole object); on `float(ground_truth)` it had this fault, and the wave closed that.
**Refuted?** `gold_shape` says it reads no value, only its type, so `"1"` and `"n/a"` inside an object are one shape, though outside one they are two. The resume was not driven; the graded row and the formula are the same there.
**Root:** `application/pipeline_resolve.py::Resolution._refuse_reply_raises`, by `matchers.py::gold_shape`. What only the gold decides can be read once per distinct gold, with no reply, as `compiler.py::_golds` already does for a matcher's argument. The same read would name the misspelled weight.

## 4. The refusal blames the reply for a fault of the answer, and its remedy is refused when typed
**Minor.** New for these rows: before the wave such a formula started.

    fitness = clamp(float(ground_truth)), one answer `n/a`:
      ... could not convert string to float: 'n/a'. That is a reply of words beside row 39's gold, which a target may give,
      and it would end the run: grade a number by `gsm8k_match(predicted, ground_truth)` ...
    that remedy typed:  `gsm8k_match` grades ... the number N alone ..., and 1 of this bank's rows hold a gold it cannot tell ... ([39])
    {"weight": null} on one row: the same sentence; that remedy typed: 40 of this bank's rows hold a gold it cannot tell ...

**Right:** "row 39's answer `n/a` is no number: correct that row". **Refuted?** The row it names is the right one, and for `float(predicted)` both the sentence and the remedy are right.
**Root:** `Resolution._refuse_reply_raises` has one sentence for two causes. A raise that every probe reply meets beside one gold is the gold's. Closing finding 3 at its root closes this.

## 5. `null` means two things: at a start it clears the dataset's value, in a check-in opened on that dataset it is accepted and changes nothing
**Minor.** The base does the same. `ba2275320` says "a draft's edit" folds as `--set` does; for a dataset's own value it does not.

    justlogic/d234                  dataset   `--set` null at a start   the same null, edit-draft-campaign on its open check-in
    evaluator.objective             clamp(…)  cleared                   clamp(length * (0.2 + 0.8 * fitness))
    dataset_split.bench             30        0 (the default)           30
    …l1_generate.config.n_variants  3         cleared                   3

All seven keys tried differ this way; none is refused and nothing is said. `new --draft ID --set …=null` sends the same edit.
**Refuted?** `EditDraftPatch.config`'s description does say null "drops the draft's own so the layer below shows through"; `--set`'s help states one flag for both forms and no difference. An upload's check-in has no dataset beneath it and agrees.
**Root:** `application/datasets/draft_patch.py`, the fold of the draft's config with the edit: without `as_patch=True` the null is dropped before `ConfigLayers.folded` can read it, where `mint.py` and `ConfigLayers.over` keep it.

## 6. A campaign under two formulas, read alone, shows its fork's held-out rows under the original's formula and does not say so
**Minor.** The base serves the same number. New is the sentence that sends the reader here: "two evaluators grade it …, so it is read alone".

    a run, then a rewind fork at round 1 laying evaluator.fitness = clamp(0.5*em_match(predicted, ground_truth)):
    the fork's readout.log:   Bench  bench fitness 0.15 → 0.50
    evidence <campaign>:      bench level 100% [69%, 100%], evaluator_20f6d4d0; the live line runs under evaluator_9bdc1e5a
    evidence <fork's cycle>:  bench level 0.50 [0.21, 0.79]

Its served sentences are the cell coverage and `human_intervened`; none names a second formula.
**Right:** the same number with a line that the live line runs under another evaluator, or the live line's own.
**Refuted?** `graded_by`'s help says a campaign's evaluator is its origin's, and the row carries that id, so the number is true under the formula it names. What is missing is the word.
**Root:** `application/evidence/head_to_head.py::comparison_grader`. It computes `split` only where a second campaign stands beside; alone, it should still say it.

## Claims tested and true
- Every shipped definition passes the start's proof: 51 on their own rows, 14 on made golds (their source host is unreachable here), 0 refused.
- Every matcher text the pick list offers starts, over 13 kinds of bank (labels, integers, decimals, spans, LaTeX, objects, lists of lines, closing full stops, negatives and others). Every slider factor at weights 0.05 and 1 starts (7 names).
- A misspelled, missing, null, blank or list-valued field handed to `label_match` is refused with its row ids (`76516aad4`).
- A gain, an error reduction and a ratio over `rows=origin` start; a gain over a part named elsewhere binds and runs a round (`e86b507c3`).
- At `--set`, a null over a shipped default gives that default at all three keys tried (`ba2275320`; the base leaves it absent).
- A split campaign beside another is left out with its reason, the rest is read, and a fork's cycle is graded by its own formula: 0.45, where the base said 0.90 for the same cells (`ff6100dbd`).

## Seen, not proven
- `log(0.3 - average(errored, rows=origin))` is refused at Start though an origin with no error satisfies it: both made-up readings (0.37 and 1000.37) break it. Reproduced; `ln30` names the limit, so it is no finding.
- A misspelled field behind a condition starts and leaves every cell unscored. Reproduced; the commit names it as left to the cell.
- `defaults.yaml`'s comment names `draft_patch.py::_drafted_evaluator` for the first row that fits; that choice is `draft_build.py::drafted_part`'s.

## Not read or not driven
- Not driven: the browser, the REST door, `--root` and `--config` nulls, a plugin matcher, a connector with its own cell terms (`a3ff2ac8c` was read, its live and filed records not compared).
- Not run: `equals-main`, the digests, `definitions-open`'s remake of the small tasks, `potter/web-priced`. The `scripts/` hunks were read only as commit summaries.
- By name only: `campaign_config.py` and `measurement_log.py`.
