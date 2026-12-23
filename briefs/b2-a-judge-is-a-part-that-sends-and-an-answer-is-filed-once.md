# b2: a judge is a part that sends, and an answer is filed once, whoever grades it

**ROOT: the evaluator root, its judge half.** "A campaign's evaluator is one map of named expressions over the run's
record." Today a judge stands outside that map. It is a plugin with its own config field, it sends inside the cell's
own task, its verdict is written into the answer's archive row, and its fingerprint is in the archive's key. So one
answer graded by two judges is bought twice.

After b2 a judge is two parts of the map: a text, and an expression that sends that text to a model. A walk buys an
answer and files it, then buys what the parts ask about it, in one stage with one order. A reply is kept in one store
under its request, and every grade is read from the answer and that store. The archive's key says what answered,
never who graded.

**Three links, one chain.** Link 1 may land alone. Links 2 and 3 land together or not at all: between them two
mechanisms stand on the branch.
- **Link 1 [L]:** three rows of this root's files that close without the judge.
- **Link 2 [L, T, P, SC]:** a part can send: the language, the call stage, the reply store, the roster of paid calls.
- **Link 3 [L, T, SC]:** the judge machinery goes; every filed judge becomes parts, or its campaign is
  wiped; the archive re-files; the docs.

**Rows it dissolves,** beside the roadmap line of this root's second landing (the report carries the ledger hunk):
- R13, **A call beat files an `inner` no writer sets** (link 1; chain r13h dissolves here).
- R13, **Two folds pick a cell's standing answer by different orders** (link 1).
- R16, **`_ScoringPhase.wait`'s stall branch is entered by no leg** (link 1, if its count is 0; § Link 1).
- R16, **A judge's send parks its cell in `running`** (link 2).

**What it leaves** (never yours): `DisplayMetric`, `elects_on`, `direction` and the race statistics (E1); R16, **A wait
closes on a sibling's answer**, and the `SendWaiting` record whole (r16f); R15, **A spend halt closes no election**
(`turns.py::run_walks`); the check-in proposing a part, and any new `CHECKLIST_FIELDS` row (C2); `COLD_ROW` and
`decode_cold`; the freeze's completion (F); the behaviour key reading behaviour (r19d).
- **The click that confirms a paid part the check-in proposes is C2's.** Here a `model(…)` line in the campaign's own
  map is the operator's word: no door asks again, J18 refuses what no list holds or no rate prices, and the ceiling
  bounds the rest.

## House rules
**Model: Opus. Three links, in order. Each pushes green on `wip/b2` alone.**

**BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. It must contain B1 (`df33c3038`,
b1b2 and b1b3 landed as one commit) and r19e: B1 reaches `release/next` apart from this chain (the lead's ruling), and
the WAITS-ON guards below check both. Until r19e has landed, b2 builds nothing; at `df33c3038` r19e's WAITS-ON row
still prints 2. b1b2 is the evaluator's first landing:
b1b resumed at its link 4. b1b3 repairs and finishes it. "B3a" and the like name decisions of b1b2's brief; "L1.4"
and the like, items of b1b3's.
**This brief was written before its links 4 to 6 were whole.** Line cites were read on `cd194af15`, and b1b2's names
(`Evaluator`, `EvaluatorFacts`, `EvaluatorSetup`, `Grade.parts/unscored/readings`, `BindingAbsentError`, `graded_parts`,
`evaluator_id`) on an unfinished link 4. b1b3 then reshaped `compiler.py`, `functions.py`, `cell_bindings.py`,
`evaluator.py` and the b1b step; the names below are b1b3's, as landed: one `CompiledExpression` (L2.1 merges
`_MapPart`, `_parsed_part` and `_evaluated`), `_cell_reader` answering `(Grade, record)`, no `Evaluator.terms`,
`Evaluator.pending` a map, the bind `Resolution.over_origin` (L2.6). **Cite defs; recount every line and count at your
base.** Where b1b2 or b1b3 landed a name differently, take the landed name and print the pair in your census.

`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test function.** A link proves itself by its probes, its printed throwaway (never committed),
   `gate.py --changed`, `gate.py --only equals-main --against <BASE>` read by rule 7, and at the tip `--digests` too.
   Deletions are named in § Tests.
2. **No designed red, no lander file.** Any red at base stops you, named. `CHANGELOG.md` and `roadmap.md` lines ride
   your report. In `code-debt-cleanup.md` you only re-point a stale citation and delete a row you close whole; in
   `roadmap.md` you re-point J20's one citation.
3. **The holdout is not yours.** You write a plain re-point of a renamed call or import, named in the commit body.
   **The knob hunks are the lead's `briefs/b2-holdout.patch`** (§ Holdout hunks). Apply it at link 2 and never stage
   it: before each commit `git apply -R` it, stage, commit, then re-apply it. If it is absent at link 2, stop on the
   green prefix. From link 2 on, the pushed tree is green only with the patch applied, by design.
4. **Data migrates.** One tail `Step`, grown per link (§ The step). It drops only what § The step names, counted. You
   walk leg stores and step homes; the walk over a real home's copy is the lander's.
5. **`--against <BASE>` builds the base's legs itself.** Base reads for the throwaways run in
   `git worktree add <scratch> <BASE>`; remove that worktree at the end. A move one link accepts stays accepted later.
6. The co-author line names the model you run as.
7. **A moved choice is a stop; a print or a name a decision here commands is not.** This rule, b1b2's own, reads every
   stop-if below. § Expected moves lists the accepted paths. Every link's derived files may move.
   - **A choice:** which arm is elected, adopted, crowned, cut, kept or locked; an order; a round's ending or a stop
     reason; a score, level, lift, band, p or θ value; a scored, walked or degraded count; which call or cell is sent.
   - **A print or a name:** a key's name, an id, a unit word, a formula's text, a label.
   - `equals-main` is red on both and cuts its lines short, so never judge by its colour. Read both sides' `trace.json`
     and `requests/` out of the leg store, take out the accepted paths whatever their value, and compare the rest: equal,
     or you stop. A move no decision here commands is a stop. Report each accepted path with its J-number.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop):
- `git cat-file -e origin/release/next:promptpotter/application/scoring/judges/registry.py` succeeds;
- `git grep -c "evaluator_reuse" origin/release/next -- promptpotter` prints nothing.

**WAITS-ON b1b2 and b1b3, landed as one commit, and r19e** (at `<BASE>`; any false: stop, build nothing, say which; in
every table run `\|` as `|`):

| Guard | Check | Must print |
|---|---|---|
| b1b2 link 4, the facts | `git grep -c "class EvaluatorFacts" <BASE> -- promptpotter`; its per-part facts hold `reads_right` | one file, 1 |
| b1b2 link 6, the ids are read | `git grep -c "scoring_revisions" <BASE> -- promptpotter ':!promptpotter/application/maintenance/steps.py'` | nothing |
| b1b3 has landed | `git grep -nE "_MapPart\|_parsed_part\|_evaluated\(\|_unit_of\|_RUN_VALUED\|_LABEL_TERM\|_MEASURED_ON_ERROR\|graded_response\|UnrangedResponseError" <BASE> -- promptpotter docs ':!*.generated.*'`; `git ls-remote origin "refs/heads/out/b1b3-report"` | nothing; a sha |
| an unjudged id holds no judge | `domain/evaluator.py::closure_id`, and its copy in the b1b step at `<BASE>`, leave the `judges` key out of what they hash where the closure reads no judge (b1b3 L1.2; before b1b3 both always said `"judges"`) | true: an empty `judges: {}` in every id would move them all when the clause goes, and with them every banked L4 cell's key |
| b1b2's absence | `git grep -cE "class BindingAbsentError" <BASE> -- promptpotter` | one file, 1 |
| the freeze table | `git grep -c '"maps"' <BASE> -- docs/specs/function-verdicts.generated.json`; `git grep -c "def map_freeze" <BASE> -- scripts/build_specs.py` | 1 each; the table is `function-verdicts.generated.json` |
| the b1b step stands | `steps.py::STEPS` holds a `Step` whose `why` starts `b1b:`, and the tail's to-key equals `landing_key.json`'s `key` | true |
| r19e has landed: a resume compares no digest of the round before it, so a step that re-spells a round forks no paused campaign | `git grep -c "round_document_digest" <BASE> -- promptpotter/application/bench/node_context.py` | nothing (2 before r19e: build nothing until it lands) |
| the holdout applies | `git apply --check briefs/b2-holdout.patch` at `<BASE>` | clean: it was cut over b1b-holdout's hunks, which the landing carries; else name the hunk |
| r18f's step rule | `git grep -cE "^(from\|import) promptpotter\." <BASE> -- promptpotter/application/maintenance/steps.py` | 4 |
| r16h is not under way | `git ls-remote origin "refs/heads/wip/r16h"` | nothing, or a sha already in `<BASE>` |
| the proof harness | `git cat-file -e origin/out/ev1-report:ev1/proof.py && echo ok` | ok |

**E1 may land before or after you.** Whoever is second rebases. § Shared with E1 lists both chains' defs in the files you
share. If E1 landed an edit in a def of your column, stop and name it.

**Print, never assume,** at base: `landing_key.json`'s `key`, `SERVED_CONTRACT`, `behaviour_keys.json`,
`python scripts/offline_run.py --digests` and `BASELINE`.
**BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/b2 <BASE>`; if `origin/wip/b2` exists, continue from it.
Push only `wip/b2`, `arc/b2` and `out/b2-report`. Commit when the first edit compiles, push after every commit, with a
`wip:` commit at least every ~20 minutes. No xdist, no WSL gate, no paid call.

**Each link ends with** its probes; `gate.py --changed` green; one commit whose body names `b2`, the link, every
holdout re-point and every `BASELINE` edit with its reason; a push. **Where the landed tree contradicts a decision
below, stop the link on the green prefix and name the def; never redesign it.**

## Settled by the lead
1. **Two answers of one cell, once filed under two judges, both stay.** A cell file already holds several answers and
   J2 says which stands, so the step drops none and has no branch for it. It counts the pairs.
2. **A verdict whose grader reply is gone** (an older landing cleared the reply stores) leaves the archive row and stays
   on the ledger line, each campaign named: grading that cell again pays again. The dry run says how many, first.
3. **The plugin group `promptpotter.judges` ends.** A plugin ships a function row, or a rubric as text. No shipped or
   tracked dataset states a judge.
4. **An account's dataset file that names a judge of its own refuses the landing** until edited, as b1b2 does for a
   criterion it cannot translate.
5. **A campaign whose judge cannot become text is wiped,** as b1b3 L1.4 wipes, counted and named with its cost
   (§ The step, Wiped). The operator's ruling: a step drops what it cannot translate.
6. **ev1's check A read FAIL on the order of grader sends alone, and the lead took it as the call stage's, not B1's.**
   The plan's rule for a red ev1 was one landing of B1 and B2, so that no judge mechanism B1 only carries
   (`JudgeSend`, `Grading`) stands alone. B1 was committed apart. What the rule still asks of this chain:
   - links 2 and 3 are one landing, and the order moves in it, at link 2 (J17);
   - main takes nothing between B1's landing and this chain's;
   - the moved order is named and bounded (J17, § Expected moves).
7. **B1 reaches `release/next` apart from this chain,** and main waits for both.
8. **An ask takes its money hold as it is entered, in the turns' read order** (J16). Under a ceiling the call that is
   refused is the one the read order reaches last. It is a commanded move, named in § Expected moves; without a
   ceiling nothing moves by it.
9. **`capped-graded` keeps its stop and its print** where the cap's row falls before base's first `ERROR` row.

## What b2 decides (final)

### Link 1
- **J1. `LLMCallProgressRecord.inner` goes** (`domain/records/llm_calls.py`), with its writer's argument
  (`infrastructure/heartbeat.py`, the `CallBeat` case) and its two readers, each a `record.inner` read
  (`domain/dashboard_fold.py::_take`, line 459 at `5bfb4ac3f`; `domain/narration.py::_progress`, line 534).
  `CellBeatRecord.inner` and `inner_fn` stay: `measure_sample`'s cell beat passes it.
- **J2. One def ranks a cell's filed answers.** `measurement_archive.py` gains one sort key: a live answer first, then
  the higher provenance grade, then the oldest. `standing` picks by it, and so does `ReplayFeed.advance`, which keeps
  its own filter (holes, `REUSABLE_MIN_GRADE`). "Live" is `standing`'s word: neither errored nor deprecated. So a
  population moves where a cell has two live answers (`standing` takes the last today), and a replay only where a
  charged error stands beside a live answer. **Why:** the oldest answer of the best grade does not change when a later
  one lands, so a closed round reads the same twice. Filed `SampleFoldRow`s keep their `sig`, so the step drops them.
- **J3. The stall branch of `_ScoringPhase.wait` goes, with `waited`, if nothing enters it.** The `RuntimeError` of its
  `if not calls and not full:` block stays, alone. Count its entries first (§ Link 1).

### The language (link 2)
- **J4. A function row declares that it sends.** `Function` gains `sends: bool = False`, and only `model`'s row sets it.
  `Evaluator` serves the names of the parts whose own text calls such a row. Every asker below asks that property; no
  reader compares a function's name with `"model"`.
- **J5. A text is a part.** An expression that is one string literal is a text part.
  - It is read by name inside other parts, and its text enters their closures and their ids. It is never in
    `Grade.parts`, `Grade.unscored`, a level or a column. It is refused as a role part of `graded_parts`, and anywhere
    but as an argument of a row that takes text.
  - The cap on one part's text rises from 2048 characters (`campaign_config.py::_Formula`) to 16384, the bound
    `draft_edit.py::_bounded_schema` already sets on an authored schema. A lens keeps its 4096.
- **J6. Five rows,** in `formula/functions.py`, one new block beside b1b2's three:

  | Row | Reads | Answers |
  |---|---|---|
  | `render(template, **slots)` | a text part, and one keyword per `{name}` in it | text. One pass: a `{name}` inside a slot's value is not filled |
  | `tail(text, n)` | text | its last `n` characters |
  | `model(name, prompt, *, provider, temperature, max_tokens)` | a prompt | text; `sends` |
  | `score_of(reply, table, *, pick="first", labels={})` | a reply | the table's number for the letter found |
  | `ast.Dict` of constants | | allowed as an argument only |

  - `score_of` finds `\b([<the table's letters>])\b` on `reply.strip().upper()` and takes the first or the last match,
    as `pick` says. SimpleQA's rubric answers with a letter first and the grounding rubrics with a letter last, so
    `pick` is stated per part; it is no defect.
  - **What a judge part's `EvaluatorFacts` hold,** all derived by b1b2's one walk (B3, B3a), off each row's `answers`
    (b1b3 L2.2: `Range` and `Range.of` in `formula/functions.py`; the unit is `Range.unit`, default `score`).
    `compiler.py::_range` gains an `ast.Dict` branch beside `ast.List`'s: `either` of its values' ranges. `score_of`'s
    row states `answers=lambda reply, table, *_: table`: its value set is the table's values, `lo` / `hi` their least
    and greatest. `Range.of` makes the unit `rate` within `{0, 1}`; any other table reads `score` by the level's
    default. `model` and `render` state no `answers`, so they are unbounded. No branch on a row's name.
    **`reads_right` is false:** `score_of` and `model` have `contract: None`, so no contract row on
    `(predicted, ground_truth)` decides the part, also where its rubric reads the truth. So a
    judge-graded fitness has no constant-answer floor, no out-of-form reading and no `Answering "X" to EVERY …`
    sentence, and a judge-graded origin that misses everything does not halt. b1b2's link 4 took that move on
    `graded-fitness-resumed`; none is left here. A text part has an id and no facts: no reader can name it.
  - A `{name}` in a template that no keyword fills, and a keyword no `{name}` reads, are refused at compile. A brace
    pair that holds no identifier stays as written.
- **J7. One `model` call and one `score_of` per part text,** since the readings and the ledger label are per part.
  `name`, `provider`, `temperature` and `max_tokens` are constants, all stated. `max_tokens=None` states "no cap": the
  step writes it for a filed stage that had none, which keeps that stage's reply key. A second call, a missing keyword
  and a computed constant are refused, each by name.
- **J8. The bindings a grader reads,** rows of `CELL_BINDINGS`, each the value the four judges read today
  (`judges/{simpleqa, grounding}.py`). Each row states b1b3 L2.3's fields (`kind`, `tells`, `on_error`, as landed):
  - `question`: the standing row, now the pipeline's question, else the sample's query;
  - `answer` (new): `predicted`, stripped; absent where it is blank or the no-result sentinel. `kind="text"`,
    `tells=None`, so `_reads_right` (which reads the rows that tell of the answer and the label) and `_OF_LABEL` stay as
    at `<BASE>`;
  - `trace` (new): `turns` rendered as `grounding.py::_render_turns` does, else `reasoning_trace`, stripped; absent if
    empty. `kind="text"`. Both new rows keep `on_error=False`;
  - `ground_truth`: refused on a verifier-graded bank where gold rows are refused today, by `_OF_LABEL` (`tells` label
    or rank; `_LABEL_TERM` and `_PREDICTED` are gone). This replaces `needs_gold`;
  - an absent binding makes the part absent and sends nothing;
  - `cell_bindings.py::one_table` refuses a name declared twice, so a pipeline that maps an observation of its own to
    `answer` or `trace` now refuses at launch. No shipped one does; the step counts the filed ones, by campaign.
- **J9. `UNREAD_PIPELINE_KEYS` is renamed `COLD_PIPELINE_KEYS`** (`domain/scoring.py:353`): a grader reads `turns`, so
  "unread" is untrue. It says what a compaction moves off a row.

### The reply (link 2)
- **J10. A grade reads replies and never sends.** `Evaluator` is compiled with a read of the account's reply store,
  from the `Stores` its caller holds (`Resolution`'s compile, `open_cell`'s), never `wallet.py::account_stores`, which
  is bound in a run only.
  - `model`'s row, inside a grade, builds the request and reads the store under `hash_call(request, provider=…)`.
    `LLMReuseCache` gains one unmetered read for it (`_replay` is the body), kept by `read_model.py::derived`.
  - **No reply filed** raises `ReplyAbsentError(BindingAbsentError)`: the part is absent, `unscored[part]` says so, and
    it is never 0. `Grade.awaits` names each part absent for that cause, its own or one it reads; `wire` never files it.
  - **A reply with no letter** makes the part absent in today's words (`grader returned no verdict in [...]: ...`); it
    is filed, so it is never asked again. **A blank reply is a paid reply.** `answer` files it for kind `judge`,
    `score_of` finds no letter, and the part is absent in the same words. Only a send that raised files nothing.
  - **Which absences are filed.** `compiler.py::_cell_reader` files `unscored[part]` for every absence of a sending
    part (no reply filed, no letter, a provider's failure, an absent `answer` / `trace` / `ground_truth`) and of each
    part that reads one, whether or not a role reads it. Any other non-role part's absent binding stays silent, as at
    `<BASE>`. Step 4 writes `unscored.<term>` under that same rule.
- **J11. One store, `evaluator_reuse`.** `config/paths.py::JUDGE_REUSE_DIR` becomes `EVALUATOR_REUSE_DIR`,
  `Stores.judge_reuse` becomes `evaluator_reuse`, and the step moves the directory. Its fate stays `Fate.CACHE`, as
  the archive's cells: a wipe that keeps one keeps the other. It never merges with `optimizer_reuse`.
- **J12. The send moves to `application/scoring/replies.py`,** from `judges/call.py`: `ask`, `_request`, `_sample` and
  its `SendBudget(None, attempts=SEND_ATTEMPTS)` scope (`SEND_ATTEMPTS` stays in `send_pacing.py`). A call's label is
  `CallLabel(<part>, "judge")`: its `node` is the part's name, and the kind `judge` stays, since filed money states it.
  Labels already filed (`simpleqa:grade`, `f"{judge}:{stage.role}"`) stay as filed. At link 2 `judges/call.py::ask`
  calls the moved def, so the send is written once; link 3 deletes the file.
- **J13. A memo signs the reply store only where its value awaits a reply,** since only such a value can change when a
  reply lands. One helper beside `read_model.py::derived` holds the rule: a value none of whose rows has `Grade.awaits`
  is kept under today's signature, and any other under that and the store's, which `LLMReuseCache` serves as its entry
  count and its directory's `st_mtime_ns`. So no unjudged campaign's memo moves, nor a whole judged one's. **No other
  memo of a grade may stand** (census 4):

  | Reader | On a missing reply it serves | Its memo |
  |---|---|---|
  | `scoring/closed_rounds.py::walked_rows` | the part absent, by name | by the rule |
  | `views/measurement_log.py::_dataset_cells` | the cell ungraded, with the reason | by the rule |
  | `evidence/read.py::subject_evidence`, `evidence_subject` | the subject's rows less that part | by the rule |
  | `indexes/sample.py::SampleIndex._fold_population` | the row left out of the fold | `SampleFoldRow.sig`, by the rule |
  | `views/measurement_log.py::open_cell` | the reason | none |
  | `bench/resume.py::replay_verdict` | `ResumeDivergenceError`, naming the decision | none |

  - `_fold_population` drops a population at its first row that lacks the `hit` part. It now leaves out only a row whose
    `hit` part is in `Grade.awaits`: the archive holds answers this grader was never asked about. Any other absence
    drops it, as today.
- **J14. A reader of `unscored` asks about the part it reads** (b1b2's B12). A judge that no role part reads is a part
  now, so its absence stands in `unscored` where nothing stood. No reader may test whether the map of reasons is empty:
  check `paired.py`, where the `unscored` count of `RoundPairs.read` (`bool(cell.grade.unscored)` today) asks
  `measurand.parts`, the parts the measurand's text reads, `results_health.py`
  (`unscored=sum(... if r.grade.unscored)`) and `row_diagnostics.py::cell_feedback` (it joins every reason, so it
  prints a grader's beside a role's). `dashboard_rows.py::sample_status` (b1b3 L2.5 reshapes it: `>= 1.0` goes) and
  `indexes/sample.py::_fold_population` read `cell.scored(part)`, not the map.
- **J21. A reading is the part's** (b1b2's B13). `score_of` declares `label`, `model` declares `model`, both filed under
  the part whose text calls them. The two printers compose today's bytes from them:
  `JUDGE (<part>): <label> — graded <label> by <model>` (`panels.py::_judge_verdict`) and `Judge (<part>): …`
  (`row_diagnostics.py::cell_feedback`). An absent part prints `NOT GRADED — <unscored[part]>`. They read the readings
  from link 2 on. No printer renders a text part or a sending part's text into an optimizer's prompt.

### The call stage (link 2)
- **J15. A cell is acquired, filed, asked about, then taken.**
  1. `walk.py::_acquire` returns the facts, ungraded. A fresh cell is filed under its claim and its claim released.
     The cell leaves `running`, and its slot is free.
  2. The phase asks what the parts need: `Evaluator.asks(facts)` serves the calls of every sending part of the map for
     that row. It is empty for an errored row and for an absent binding. Fresh and replayed rows are asked alike,
     through `LLMReuseCache.answer`, so a held reply is metered once per campaign as an optimizer's is. An ask runs in
     its row's walk's own context, a catch-up's in its prior's walk's: that names the round and the arm on its bill.
  3. `Walk.head` serves a row once its asks are done. `_returned_row` answers the row's facts once its cell is back,
     asks out or not: `horizon`, `bank` and `untaken_bought` read facts alone, so `StopRule.earliest_stop` takes
     `MeasuredCell | None`. A row is graded once, at its take. Where nothing sends, no task starts and no loop turn is
     added.
- **J16. The order: the order the turns read the rows.**
  - The phase walks its reads in their order: `sent`, or `replaying` then `returned` where the trigger reads by
    `arrival`; after each row, its catch-ups in prior order.
  - A row's asks start once its cell and every earlier read's cell, its owed catch-ups included, are back. Asks run at
    once with each other: none waits for another's reply. `turn_state.settled` and `_catch_up`'s commit wait for the
    catch-up's asks as `head` waits for a row's.
  - **Why:** no order then depends on which cell finished first. **Its cost:** a grader waits for the cells before its own.
- **J17. The order of grader sends moves, by J16, and that move is accepted** (the ruling on ev1's check A).
  - **What the check read.** ev1 (`origin/out/ev1-report`) laid a stage after acquisition over the three judged legs.
    Every request, key, capture and count was the filed one (783, 208 and 84 sends). Only the sequence differed: 55 of
    783, 8 of 208 and 59 of 84 keys stood elsewhere, none further than 12 places.
  - **Why.** At `<BASE>` a judge sends inside its cell's task (`sample_measurement.py::measure_sample`, its tail, under
    `walk.py::_acquire`). Cells run at once, so a grader's send is entered when its cell happens to finish. No def owns
    that order. The check's "in order" clause asked a stage to repeat it.
  - **The root is J16, never a stage that repeats today's order.** A sort by return time, a recorded sequence or an ask
    started at its cell's return each keep the race as the owner; build none. The cause goes at link 3, with the judge
    call in `measure_sample`.
  - **What J16 owns** is the order in which asks are entered (`LLMReuseCache.answer`). Rows whose asks are out
    together get their replies, and file and price their lines, as the provider answers: no def orders that, and no
    decision may read it. ev1's order clause read exactly that (`priced_key`, `token_usage.sent_at`), so throwaway 3 of
    Link 2 replaces it; the harness's other clauses of check A (requests, counts, an added part) stand as written.
  - **An ask takes its money hold as it is entered** (settled 8). At `<BASE>` `LLMReuseCache.answer` takes its claim,
    then calls the send, and the book is asked inside the send (`spend_book.py`, where `sent_at` is stamped): among
    asks out together the loop's scheduling would pick. So `replies.py::ask` asks the book before it awaits anything,
    in the order J16 enters asks, and the send spends under that hold. A replay holds what its meter needs, the same
    way. Under a ceiling the refused call is then the first, in read order, that the book cannot hold. Throwaway 7 of
    Link 2 proves it.
  - **Its defs:** `turns.py::_ScoringPhase` (the walk of its reads, `wait`, `land`, `take_head`) and `_catch_up`;
    `walk.py::_acquire`, `Walk.head` and `Walk.take`; `replies.py::ask`; `domain/evaluator.py`'s `asks`; and at link 3
    the `materialize_sample_values` call in `sample_measurement.py::measure_sample`, which goes.
  - **So two older rules do not bind here:** the plan's stop "the call stage reorders a send on a leg with no new part",
    and ev1's "in order" clause read against the base's ledger. Re-run there, check A still reads FAIL; that is J16 and
    no stop. Every order check of this brief reads the built tree's own run (Link 2, throwaway 3).
  - **What stays a stop:** a request, key, capture or count that differs; an order the built tree's own turns do not
    give; any moved send on an unjudged leg.
  - **It lands with the stage, at link 2.** No link orders sends before it: at `<BASE>` there is no stage to order.
- **Counting.** An ask counts in neither `out()` nor `max_cells_in_flight`: it runs on no backend. `affordable()` does
  not subtract it: its hold is on the book, which `fits` reads. It is in `outstanding()`, so `wait` and `land` await it.
  The press bounds asks: a row waiting for replies still counts among `finished`. `FlightWaiting` also names a head
  row whose asks are out.
- **A replay that needs a grader.** `WalkState.rereads` keeps answering for the cell alone, whose launch costs nothing.
  What its asks cost is asked at their own door: under a spent ceiling a held reply is still read and metered, and one
  to be bought is refused and raised at its take, with the same stop reason. No leg holds both; say so.
- **A stop.** When a walk ends, its asks in flight drain, so each paid reply is filed; its unstarted asks are never
  sent. A pause that cancels, or a cancel, cancels them. A graceful press also cancels an ask that waits for room or for
  the throttle, as it cancels a cell that does. A row with a cancelled ask is cut, never taken: `turn_state`'s `cut`
  reads the asks of the head and of the settling row's catch-ups beside their cells. A row whose cell is back and not
  yet asked is not kept at a pause: its answer is filed, and the resume replays it and asks.
- **A refused ask.** `SendRefusedError` is held with the row and raised at its take, the channel a cell's own refused
  hold takes. The answer stays filed and ungraded. No `ERROR` row is written. `ask` no longer raises
  `CellSendRefusedError`.
- **A provider that fails.** The failure's words are held with the row, and `take` files them in `unscored[part]`.
  Nothing enters the store, so a later take of the same request asks again.
  **Named consequence:** a verdict that failed in round 1 and succeeded in round 3 makes round 1 re-derive with one
  more graded row; if that moves its decision, a resume says so by name (`ResumeDivergenceError`), with its accept and
  fork choices. Two processes can each send one request at once: the claim is in process, as `optimizer_reuse`'s is.
- **Compacted rows.** Where a closure reads `trace` or `reasoning_trace`, the reads that hand answers to a
  grade rejoin what a compaction moved (`archive.whole`): `WalkState.replay`, `archive_queries.py::walked_answers`,
  `load_population` and `_dataset_cells`. A purged trace makes the part absent, named. No unjudged read pays for it.

### The money (link 2)
- **J18. The roster names the graders.** `Evaluator` serves its calls (part, provider, model, `max_tokens`) off the
  texts alone, since `launching.py::_mint_ask` asks before a pipeline is resolved. `ManifestSelection.model_calls`,
  `free_tier.py::outside_free_tier` and `admission.py::sends_on` read them in place of `JudgeStage`.
  - **`Resolution.routes` gains them,** which today omits the judges. So a capped run whose grader no rate prices, and
    any run whose grader is unlisted, now refuse at the mint, by the two refusals that exist, at every door that mints
    (`preflight.py::route_refusal`). No leg should gain a refusal (census 5).
- **J19. A lens whose own text sends is refused** (`mask/load.py`, `read_params.py`): its replies were never bought, and
  a read buys nothing. A lens that names a part the campaign already bought is served off the held replies. A channel
  measurand whose text calls a sending row is refused by name, as a lens is. The refusal is yours and lives once, in the
  compile every text passes (`validate_ast`), wherever no reply store is held: a lens, a channel measurand, an
  optimizer knob's text. The channel measurands' reader is E1's: under E5, `paired.py::_Reader` and `compile_metric`
  move onto `CompiledExpression.cells` / `read`, over the filed parts (`fitness_fold.py::filed_record`). It holds no
  reply store. A part awaiting a reply is in no `Grade.parts`, so it reads as absent with no edit.

### The deletion (link 3)
- **J20. What goes:** `domain/judges.py`; the package `application/scoring/judges/`; the config field `judges` and its
  key in `authored.py::_ENVIRONMENT_KEYS`; the plugin group `promptpotter.judges` and its registry's completion in
  `landing.py::complete_registries`; the `judge` binding source; the `judge_readings` binding row, `JudgeReading` and
  `PipelineData.judge_readings`; `JudgeSend`, `judge_sends` and `materialize_sample_values`; the judge clause of a
  closure id; `class Grading`.
  - `scoring/judges/CLAUDE.md` goes too. Its § The step schema and its rule on invented rubrics move to
    `docs/operations/datasets.md`; "Emit absence, never zero" moves to `application/CLAUDE.md`, one line.
  - Re-point each citation of a deleted file, no more: `docs/operations/datasets.md` (two), `docs/developer/stable-api.md`,
    `docs/research/external-constraints.md`, `docs/specs/{induced-judge, roadmap}.md` and the head of
    `tests/rules/test_scoring_formula.py`. The one in `code-debt-cleanup.md` goes with J1's row.
- **J22. The judge leaves the key and the identity.** `wiring.py::identity_layer` is the connector's one channel, and
  `JUDGE_INSTRUMENT_KEY` goes: an archive key, `PartitionRecord.cell_identity` and `Group.cell_identity` name what
  answered. The closure-id algorithm (B21) loses its judge clause alone, so an id of a map that sends nothing does not
  move. The id of a part that reads a judge does, at link 2, where its map first states the judge as text: its closure
  then holds the rubric, the model and the table in place of `judge_instrument({term: spec})` (b1b3 L1.2 says that
  clause only where it holds something).
- **J23. An answer names no grader.** A filed answer carries its whole map today, for one reader, `open_cell`.
  `FiledAnswer.grading` goes, with `Resolution.grading` and `pipeline_resolve.py::filed_evaluator`. Every def that
  builds or takes a `Grading` takes the map, its roles and its bound values themselves: `compiler.py::evaluator_of`,
  `_unbound` (no longer a copy of `filed_evaluator`), `knob_part_ids`, `part_closures` (it reads `JUDGES`), and
  `build_specs.py::map_freeze` (it builds `Grading(…, judges={})`). `build_specs.py::_LEG_MAPS["leg graded"]`
  (`clamp(graded)`) gains its two grader parts from `graders.yaml`, else the freeze files an id no leg computes (an
  unknown name is sourced `"unbound"`). `open_cell` grades
  under the campaign that bought the answer (`archive_queries.py::buying_cycle`, then its root's evaluator, as
  `measurement_log.py::_campaign_made` reads it), and reads ungraded, with the reason, where no held campaign did.
- **J24. The four shipped judges ship as text,** in one file, `assets/checkin/graders.yaml`, at **link 2**: under each
  grader's name, the two lines a user pastes into `evaluator:`. The holdout patch parses exactly this shape, the rubric
  a quoted Python literal and `max_tokens=` a literal it replaces:

  ```yaml
  simpleqa:
    simpleqa_rubric: |-
      '''<the rubric, its slots as {name}>'''
    simpleqa: >-
      score_of(model("openai/gpt-oss-120b", render(simpleqa_rubric, …), provider="groq", temperature=0.0,
      max_tokens=1024), {…}, pick="first", labels={…})
  ```
  All four state that route, which a user replaces. `build_specs.py::map_freeze` reads the file, as b1b3 L1.8 leaves
  it: it files `closure_id`'s `said` and compiles each shipped map with its connector's bindings. No preset stands in
  code.
- **The docs** say once each: how to write a grader as two parts (`docs/operations/datasets.md`); that a changed grader
  re-reads stored answers and buys only its own calls (`docs/concepts/scoring-and-memory.md`); that a plugin ships a
  function row or a text (`docs/developer/stable-api.md`); plus the evaluator lines of `docs/architecture.md` and one
  line in `docs/decisions.md`.

## Census (print it in your report; link 1 starts with it)
1. **Names.** Each b1b2 and b1b3 name this brief uses, as landed. **Every reader of `unscored`** (J14).
2. **The four texts.** Each rubric's length, whether it holds `'''`, a backslash or a brace pair that is no slot.
3. **Every reader that renders a map's text, the binding table or `FUNCTIONS`** (a prompt panel, the masthead, a drift,
   a readout, `node_context.py`), and what each shows for the parts and rows b2 adds. A prompt lists a new row only
   where the campaign's map reads it.
4. **Every memo of a grade:** `git grep -n "derived(" -- promptpotter`, `functools` caches over a `CellSheet`, and
   each file a fold of grades is written to. A memo J13's table lacks joins it by the same rule.
5. **The legs' grader route.** In the offline home at base, `unlisted_model` and `route_priced` of `groq` and
   `openai/gpt-oss-120b`. If either refuses, the three judged legs refuse at link 2: stop there and name it to the lead.
6. **Standing answers.** On every leg store: each `(configuration, sample_key)` with more than one filed answer, and
   which answer `standing` and `ReplayFeed.advance` each choose at base (J2).
7. **Verdicts and their replies.** On every leg store and step home: how many archive rows hold a verdict, and for how
   many the request rebuilt from the row has no entry in the reply store.
8. **Filed holders of a judge,** by record type and count, empty ones included: `judges` in `campaign.json`,
   `resolved_run`, `cycle_minted`, launch commands, drafts and account yaml; a `judges` leaf in `stamps` and in
   `run_wiring.default_laid`; `grading.judges` in cell files; `judge_instrument` in the index, the configurations,
   `bank_partition` and `groups/*.json`; `judge_readings` in hot and cold rows. No tracked step home holds a judged
   answer.

## Shared with E1
Outside the last column, a def of the other chain is not yours: touch none.

| File | b2's defs | E1's defs | Both edit |
|---|---|---|---|
| `domain/evaluator.py` | `closure_id`; the sending parts, `asks`, the calls; `class Evaluator`'s members | `RowSelection`, `ROW_SELECTIONS`, `PartText`, `PartReading`, `BoundValue` (moved in) | none: E5's reads are `CompiledExpression`'s, so E1 adds no member to `class Evaluator` |
| `domain/campaign_config.py` | `_Formula`'s cap, `CampaignConfig.judges` | `display_metric`'s type | none |
| `domain/scoring.py` | the cold keys' rename, `PipelineData.judge_readings` | `PipelineData.carried_nothing` | none |
| `scoring/formula/functions.py`, `matchers.py` | `Function.sends`, J6's block | `PAIR_ROWS` | `matchers.py::FUNCTIONS`, each joining a block |
| `scoring/formula/compiler.py` | `_range`, `_cell_reader`, `evaluator_of` | the pair scope, `over=`, a knob text's compile, `CompiledExpression.{cells, read}` (E5) | `validate_ast`, `compile_evaluator` |
| `scoring/sample_measurement.py` | the judge call at the tail of `measure_sample` | `_error_result`, `_failed_row`, `_candidate_and_sample_facts` | `measure_sample` |
| `application/pipeline_resolve.py` | `filed_evaluator`, `Resolution.{grading, bindings, routes, evaluator}` | `Resolution.proven_evaluator` | none |
| `application/optimizer_manifest.py` | the judge import, `ManifestSelection.model_calls` | `treatment`, `elects_on`, the walk over the knobs | none |
| `domain/dashboard_fold.py` | the `LLMCallProgressRecord.inner` read | `elects_on` | none |
| `initialization/{wiring, mint}.py`, `maintenance/landing.py` | the judge instrument, `identity_layer`; the judge registry | `declare_run_wiring`; the calls of `treatment` | none |
| `docs/methods/candidate-elimination.md` | its lines on judges | the CAPO, GEPA and LEVI sections | none |
| `maintenance/steps.py` | your `Step` and its helpers | E1's | the tail of `STEPS`: the second to land re-chains |
| `scoring/paired.py` | every def but E1's | `_Reader` (goes), `_values` (new), `read_arms` (E5) | `RoundPairs.read`: you its `unscored` count (J14, asking `measurand.parts`), E1 its values maps |
| `evidence/read.py` | every def but E1's | `_score_cells` (goes), `_reading_row`, `_winner_chain`, `_winner_chain_point`, `_read_subject` (E5) | `subject_evidence`: you its rows, E1 its `available` and `resolve_metric` lines |
| `scripts/offline_run.py` | the judge legs: `SHIPPED_JUDGES`, the `JudgeSpec` and `scoring.judges` imports (your holdout) | `digests` (its `treatment` call, E9) | none |

`BASELINE` and the generated files (§ Keys) are regenerated by each chain at its own tip, never merged: the second to
land regenerates them again.

An optimizer's formula is the text of the knob that reads it. It may name a judge part and sends nothing itself: J19's
one refusal at compile covers a knob's text that calls a row that sends. E1 builds no second one.

**The order of grader sends (J16, J17) is shared with no def of E1's.** Its defs are in `walk.py`, `turns.py` and
`replies.py`, which E1 does not edit, and in the file both edit, `sample_measurement.py`, only the judge call at the
tail of `measure_sample` (link 3). E1 says "no choice and no request moved" against its own base. If you landed first,
that base already holds the moved order. If E1 landed first, your accepted moves are read against a base that holds
E1, and nothing of E1's is among them.

## File set (cite paths under `promptpotter/` unless said)
A file in an earlier link's set is yours at a later link.
- **L1:** `domain/{dashboard_fold, narration}.py`, `domain/records/llm_calls.py`; `infrastructure/heartbeat.py`;
  `application/scoring/turns.py`; `infrastructure/store/{measurement_archive, archive_queries}.py`;
  `infrastructure/llm/CLAUDE.md:6` (it describes the stall wait); `application/maintenance/steps.py`;
  `tests/edges/test_measurement_archive.py`.
- **L2:** `application/scoring/formula/*`; `application/scoring/{replies (new), walk, turns, classification,
  closed_rounds, paired, row_diagnostics}.py`; `application/scoring/judges/{call, registry}.py`;
  `application/optimizers/potter/dispatch/injections/panels.py`; `domain/{evaluator, cell_bindings, campaign_config,
  scoring, validators, dashboard_rows, results_health}.py`; `infrastructure/llm/reuse_cache.py`; `config/paths.py`;
  `infrastructure/{data_root, store/stores, store/read_model, store/archive_queries, store/measurement_archive}.py` and
  `infrastructure/store/CLAUDE.md`; `application/{pipeline_resolve, preflight, free_tier, optimizer_manifest,
  session}.py`; `application/jobs/launcher/admission.py`; `application/commands/launching.py` (J18);
  `application/mask/load.py`, `application/read_params.py`; `application/intelligence/indexes/sample.py`;
  `application/evidence/read.py`; `application/views/measurement_log.py`;
  `application/maintenance/archive_maintenance.py` and `presentation/cli/main.py` (J9's rename);
  `assets/checkin/graders.yaml` (new); `scripts/build_specs.py`; `docs/developer/offline-run.md:41,57,58` (41 names
  a grader's request file, which J12's label moves; 57 says a judge's send is made inside its cell's task, which J15
  ends; 58 cites a name the patch moves); `steps.py`.
- **L3:** `domain/{judges (deleted), archive_row, campaign}.py`, `domain/records/partition.py` (its docstring);
  `application/scoring/judges/*` (deleted), `application/scoring/sample_measurement.py`;
  `application/pipeline_responses.py`; `application/initialization/{wiring, mint, open_cycle}.py`;
  `application/datasets/{authored, draft_campaign}.py`; `application/maintenance/landing.py`;
  `assets/datasets/defaults.yaml`; `application/CLAUDE.md` (its `G` row and J20's line); the files J20's citations and
  "The docs" name; `docs/concepts/dispatch-hub.md`, `docs/methods/candidate-elimination.md`.
- **Generated, by their scripts:** `landing_key.json`, `data-root.generated.json`, `openapi.generated.json`,
  `events-asyncapi.generated.json`, `function-verdicts.generated.json`, `types.generated.ts`,
  `served-values.generated.ts`, `served_contract.py`, `behaviour_keys.json`,
  `estimator_corpus.json` and `BASELINE`.
- **Read, never edited:** `maintenance/migration.py`, `initialization/scoring_scope.py`, `bench/resume.py`.

## Link 1 [L]. Three rows that close without the judge

| Check | After |
|---|---|
| `git grep -nE "\binner\b" -- promptpotter/domain/records/llm_calls.py` | nothing on `LLMCallProgressRecord` |
| `git grep -c "inner=inner" -- promptpotter/infrastructure/heartbeat.py` | 1 (the cell beat's) |
| `git grep -c "self.waited" -- promptpotter/application/scoring/turns.py` | nothing (if J3 holds) |
| the callers of J2's one sort key in `measurement_archive.py` | 2: `standing`, `ReplayFeed.advance` |

**Throwaway:**
- count the entries of the stall branch over the whole offline run at base, L4, fork, crossover and resumed legs
  included, and name every caller of `SpendBook.hold` that can open a hold beside a phase's own calls. **If a leg
  enters it or such a caller stands, keep the branch,** name it, and leave the row to r16f: that is no stop;
- census 6, with the answer each rule picks. For each pair where the two differ, say which reader's choice moves.

**Stop-if:** a choice or a request moves on a leg where census 6 lists no pair on which `standing` and `advance` differ.
On a leg it does list, the move is J2's, accepted: name the leg, the round, the cell, both answers and the rule.
Commit J2 alone, before J1 and J3, so the move is read against one change.

**Keys:** L moves: `cycle ledger` (`inner` leaves `llm_call_progress`). `archive sample_fold` stands: a key part is a
row's shape (`build_specs.py::landing_key_table`), and J2 moves none. The step drops its files anyway, since under J2
they are stale. SC and T unmoved.
**P and B, as read at `df33c3038`:** a behaviour key hashes its optimizer's straight draws, their decisions and
requests, and the statements those draws never ran in that optimizer's own package and the toolkit under
`application/optimizers/` (`scripts/offline_run.py::draws_material`, `unrun`, `optimizers/__init__.py::member_files`).
`walk.py`, `turns.py` and every other file of `application/scoring/` are in no key's file set. So here no key moves
by `turns.py`: a key moves at this link only where J2 moves a straight draw that census 6 lists, named. **Here and at
every link a move is accepted only if** its un-run delta (tip against base, `unrun`) sits on statements of the files
named, and that optimizer's decisions and requests are equal once the accepted paths are out (rule 7).
- **No id of this chain enters a behaviour key:** no leg a key hashes is judged (`straight_draws`, the nested L4 leg's
  inner half). So the estimator and its corpus stay, and a `treatment:<name>` digest moves with its own key alone.

## Link 2 [L, T, P, SC]. A part can send
Apply `briefs/b2-holdout.patch` first: from here the three judged legs state their graders as parts.

| Check | After |
|---|---|
| `sends=True` in `formula/functions.py` | 1 |
| `judge_reuse\|JUDGE_REUSE_DIR`, over `promptpotter scripts tests docs` with `':!promptpotter/application/maintenance/steps.py' ':!tests/**/step_homes/**' ':!docs/specs/roadmap.md'` | 0 |
| `UNREAD_PIPELINE_KEYS`, same paths | 0 |
| `git grep -cE "[\"']model[\"'] (==\|in)\|== [\"']model[\"']" -- promptpotter/application/scoring promptpotter/domain/evaluator.py` | nothing |
| `git grep -c "CellSendRefusedError" -- 'promptpotter/application/scoring/*.py'` | nothing |
| `git grep -c "ERROR_CATEGORY_INFO" -- promptpotter/application/scoring/walk.py` | as at base |

**Throwaway, in this order** (`origin/out/ev1-report:ev1/proof.py` is the harness: it holds the four part texts, the
request comparison and the cell reader; re-point its defs at the built code):
1. **Requests.** For each judged row of the three judged legs at base, the request the part builds against the one the
   judge sent: equal text, equal `hash_call`. The base legs hold 783, 208 and 84 grader sends; recount.
2. **Verdicts.** Each part, graded from the base leg's reply store with no send, gives the filed value and the filed
   label, bit for bit, on every row. Absent rows are absent for the same cause.
3. **Order** (J17). In the built tree, wrap `LLMReuseCache.answer` and record each grader call as it is entered. On
   `every-judge` and `graded-fitness-resumed`, and on `capped-graded` up to the row its cap falls on: each request's
   first call, in that sequence, less the calls of rows no turn read, equals the first standing of each request in the
   `sample_scored` rows' part calls: the rows in ledger order, one row's calls as a set (J16 starts them at once).
   Both sides are the built tree's own run, never the base's ledger. Print the count of rows asked and never read,
   and, per leg, how many requests stand elsewhere than in the base's ledger, beside ev1's 55, 8 and 59.
4. **A second pass.** Re-open one judged leg's campaign with one more grader in its map: it sends that grader's calls,
   no backend cell and no other grader's call.
5. **The routes.** One mint whose grader no list holds, and one dollar-capped mint whose grader no rate prices: each
   refuses before a cell is bought, by the refusal that exists.
6. **The memos.** On one judged leg's finished home, take one reply out of the store and drop `sample_folds/`, since a
   whole value is kept by J13. In a new process read the round, the evidence, the dataset page and the sample index:
   each names the absent part. Put the reply back and read again in that process: each equals the original.
7. **A press on a waiting ask.** `capped-graded`'s knobs with a graceful press while a grader's send waits (hold the
   book full yourself if none does): no row is filed ungraded, no unasked answer is missing from `untaken_bought`, and
   the resume asks the row and takes it once, or ends at the ceiling there. On the same leg, unpressed, record the
   order in which grader calls ask the book for a hold, beside the order they were entered (J17): the two are equal,
   and the refused call is the first in read order that did not fit.
8. **A blank reply.** One grader answering blank: the row reads `grader returned no verdict …`, and a replay of its
   answer sends nothing.

**Stop-ifs:**
- a request, a verdict or a sequence of throwaways 1 to 3 differs, or one of throwaways 4 to 8 reads otherwise. The
  base's own order of grader sends is no side of throwaway 3 (J17);
- a grader call is entered while an earlier read's cell, or an earlier read's owed catch-up, is not back;
- a choice moves that § Expected moves does not name, or a request of an unjudged leg moves. On `every-judge` and
  `graded-fitness-resumed` the order may move none: a grade reads a reply by its request's hash and never by its
  place, so an order reaches a choice only through the book, on a capped leg.

**Keys:** L (the reply store's row, and each kind whose schema holds a part's text, by J5's cap alone; print the list);
SC (that cap, the binding rows).
**P moves: potter's behaviour key, by `panels.py`** (J21: `_judge_verdict`, which no straight draw runs, so its
statements are keyed), by Link 1's rule. **B does not move:** the stage's files are in no key's set, no straight draw
is judged, and where nothing sends J15 adds no task, so every built-in's draws are equal; a built-in's key that moves
is a stop. `WORLD` is the lead's, with the holdout patch.
**J17 moves no key of its own:** an order is a value in none of L, T, P, B or SC. **It needs no step:** a ledger keeps its lines in the order they were filed, a resume re-derives
choices and never a send order, and a price already claimed (`priced_key`) is claimed once whoever asks first.
**T moves for the judged legs alone:** a root cycle id hashes the declaration (`config_map.py::measured_address`),
which now says `evaluator` where it said `judges`, and their archive keys lose `judge_instrument`. A declaration
files only what differs from the defaults, so no unjudged root id, configuration key or `cell_key` moves. Prove it.

## Link 3 [L, T, SC]. The judge machinery goes

| Check | After |
|---|---|
| `\bJUDGES\b\|class Judge\b\|domain\.judges\|scoring\.judges\|JudgeSpec\|JudgeStage\|JudgeVerdict\|JudgeReading\|JudgeSend\|judge_sends\|judge_instrument\|JUDGE_INSTRUMENT_KEY\|judge_bindings\|judge_readings\|materialize_sample_values\|SHIPPED_JUDGES\|promptpotter\.judges\|needs_gold\|GradeFn`, over `promptpotter scripts tests webapp` with Link 2's exclusions and `':!tests/edges/dspy_child.py'` (a DSPy metric's own list, no judge of ours), the patch applied | 0 |
| the same pattern and `scoring/judges`, over `docs .claude/skills` less the generated files and `roadmap.md` | 0 |
| `\bGrading\b\|\.grading\b\|grading=` over `promptpotter tests`, with Link 2's exclusions | 0 |
| `git ls-files promptpotter/domain/judges.py promptpotter/application/scoring/judges \| wc -l` | 0 |
| `git grep -cE "\bjudges:" -- promptpotter/assets promptpotter/domain/campaign_config.py` | nothing |

**Throwaway:**
- the step over every leg store **built at base by a worktree** (their campaigns state `judges:`) and every step home,
  walked twice; the second walk counts nothing;
- on each judged base store after the step: throwaway 2 of Link 2 again, off the translated map, with 0 sends; each
  old archive key's rows sit under the key the tip computes, and no string the home files holds an old one;
- `replay_verdict` over each closed round of `graded-fitness-resumed`'s translated home, each in a new process: no
  divergence with the store present, and a named `ResumeDivergenceError` with it removed;
- pause a judged leg inside a round at base, step it, resume it at the tip: no fork, no proposer call sent again, and
  no replay's price filed a second time (`priced_key`);
- `open_cell` on an answer a held campaign bought, and on one whose campaign is deleted: graded, then ungraded, named.

**Stop-ifs:**
- a verdict of a translated campaign whose reply is in the store does not re-derive to the filed value and label
  (a wiped campaign's verdicts are only counted), or one with no reply is
  stripped uncounted;
- a filed string still holds an old configuration key, or an address resolves to no row;
- a translated campaign's resume cuts a fork;
- an id of an unjudged map moves (the freeze table), or a leg's choice or request moves against link 2's tip.

**Keys:** L (`archive cells`, `archive index`, `archive configs`, `archive cold`, `cycle ledger`, `campaign manifest`,
`dataset definition`, the launch commands, `campaign groups`); T (what the step re-files of judged configurations; on
the legs nothing further); SC (the config's `judges` leaves the schema; a cell's readings, and a cell read ungraded).
P and B do not move: this link edits no file of an optimizer's package or the toolkit, and no straight draw. One that
moves is a stop, by Link 1's rule.

## Expected moves, per leg (against `<BASE>`)
These are rule 7's accepted paths. "Judged legs" are `potter/every-judge`, `potter/graded-fitness-resumed` and
`potter/capped-graded`. **Every number here was read on a build before b1b2: recount it at your base; the rule binds.**

| Leg | Choices accepted | Prints and names accepted |
|---|---|---|
| the three judged legs | which cells and which grader calls go out for a row **no turn read** (J15, J16): a cell frees its slot before its row is graded, and an unread row is not graded. With them, the spend metered for such rows and for a replay's reply. **And the order in which the grader calls of read rows are entered (J16, J17):** the same requests, each as often, entered in the turns' read order; the order their lines are filed and priced in is owned by no def and compared by none. With it, which row's walk is billed a request two rows share (its first asker) | the graders' ledger label; the evaluator id (the map gained parts); one more part per row and one more level per grader; the ruler's own id |
| `every-judge` | no other: no role part reads a judge | the `NOT GRADED` words, so potter's requests on lines starting `JUDGE (`; a variant's `targets_rows` only where that panel clips on a changed length (name the request) |
| `graded-fitness-resumed` | one `sample_scored` line fewer before the pause (363 → 362 on the ledger; no trace holds it): the row whose cell came back under the press is asked on the resume | **the id of each `round_winner`'s `inputs.pairs.measurands[]`:** `fitness` reads `graded`, and `objective` and `hit` read `fitness` (b1b3 L1.3 adds both where the map lays none), so all three closure ids move (J22); and the ruler's scope id (b1b3 L1.5: the composite part's closure id). The other two judged legs' measurands read no judge and keep theirs |
| `capped-graded` | **the row the cap falls on, so its scored count, and any arm after that row.** Base's two `ERROR` rows go. Up to base's first `ERROR` row, every row's position, value and verdict is equal. The stop reason stays the spend ceiling. **Commanded (settled 8): which grader call the ceiling refuses.** It is the first, in the turns' read order, that the book cannot hold, since an ask holds as it is entered; at base it was the call of whichever cell came back to a full book. Bounded: on a leg with no ceiling this moves nothing, and such a move there is a stop. If the cap's row falls before base's first `ERROR` row, stop and print both rows and the book at each (settled 9) | the stop's words; the number of `SendWaiting`s (3 at base), 0 included |
| every other leg | only J2's, on a population census 6 lists | derived files; the `inner` key |

- **A grader's requests** compare file by file. A file on both sides is byte-equal. A file on one side alone belongs to
  a row no turn read on that side, or, on `capped-graded`, to a row past the cap's; any other is a stop.
- **The ruler's id** hashes its difficulties, whose last bit follows the order of the arms' archive keys, which move here:
  at most 4e-16, no two cells change order, and a trace rounds it away. A θ that moves in a `trace.json` is a stop.
- **R16's re-test,** printed at link 2: run `capped-graded`'s own knobs once without `--cap-in-walk` in your scratch;
  the capped leg scores the same rows with the same values up to its cap, and no `ERROR` row.

## The step (one `Step` at `STEPS`' tail; grown per link)
**From** the tail's to-key at your base, **to** your tip's key; `why`: "b2: a judge is a part that sends; an answer is filed
once". **Pure:** it imports nothing beyond r18f's four, a second walk counts nothing, and it holds its own literals: the
four judges as they shipped (`name`, `version`, rubric, slots, letters, labels, scores, which match is picked, the
6000-character tail, the trace's rendering), the request shape `hash_call` hashes, b1b3's closure algorithm (a text as
`ast.unparse` spells it; `judges` and `bound` said only where they hold something; the rank source `"rr/1"` or
`"backend_rank"`), and J2's rank. The b1b step holds no rubric, so the four are this step's own. `_REUSE_CACHES`
and `_reuse_caches_cleared` are an older step's literals and stay.

**1. Link 1.** `inner` leaves every `llm_call_progress` line. Every sample-fold file goes, a cache (J2).
**2. Link 2.** `judge_reuse/` becomes `evaluator_reuse/` under `projects/*` and `.archives/*`. Where both stand, an
entry already there stays; the names are content addresses. An entry keeps the node it was filed with.

**3. Link 3, a declaration.** Each `judges` block with its map, whole or partial, by the b1b step's two holder lists,
where each judge it names is one of the four literals with one stage (any other: **Wiped**, below):
- `judges: {<term>: {name, stages: [stage]}}` becomes two parts: `<term>_rubric`, the text, and `<term>`:
  `score_of(model("<model>", render(<term>_rubric, …), provider=…, temperature=…, max_tokens=…), {…}, pick=…, labels=…)`,
  with the stage's own values. Expressions that read `<term>` stand unchanged: the name now names a part.
- The text is a `'''…'''` literal where that reads back to the same string, else its `repr`.
- Of an empty `judges`, only the key goes. Where a map already holds `<term>_rubric`, the text takes the first free
  `<term>_rubric_<n>`, which `render` then reads, counted: nothing refuses and nothing is lost.
- **Stamps** are what `fold_layers` files for the translated layers, as the b1b step does it. A `judges` leaf goes from
  `stamps` and from `run_wiring.default_laid`.

**4. Link 3, a judged ledger line.** Before any archive row is stripped, each `sample_scored` line takes the verdict
its row holds: the value into `parts.<term>` and the label and model into `readings.<term>`, or the reason into
`unscored.<term>`. The ledger keeps what the walk measured, whatever becomes of the archive row's copy.

**5. Link 3, the archive.** Under `projects/*` and `.archives/*`, hot and cold:
- **The key.** Each configuration's chain without `judge_instrument`, for **every prefix**
  (`measurement_archive.py::chain_keys`), gives old key → new key. Cell files, configurations, index lines, cold files
  and a cold line's `k` move by it, and so does that key wherever it is filed, inside an address (`<key>.<id>`) or
  bare: a ruler row, `RulerStamp.excluded` (level series, abilities, exports; filed sorted, so sorted again), an arm's
  `config_key` (`arm` and `round_closed` lines, round files), an archive row's own `config_key`. After the walk no filed
  string (a value in JSON, JSONL or a cold file, never a rendered log) holds an old key: the step searches for each.
  Where the new key already stands, both files' lines stay; index lines fold to one per fold key, the earliest kept.
  A cycle's id and directory, and a fitted ruler's id, stay as filed.
- **The price claim.** A `priced_key` line that does not start `call:` is `stable_hash([laid chain, sample_key])` at the
  address length (`ReplayFeed.cell_key`). For each configuration and each sample key its cell file holds, old → new;
  re-key the line, and count any that maps to none.
- **The row.** Judged values, `judge_readings` and `grading` leave it, and the first two a cold line's `pd` too.
- **A verdict whose reply the store does not hold,** a filed absence among them. The step rebuilds the request and looks.
  The verdict leaves the row like any other, and it is **counted by campaign, named, beside its billed cost if the row
  states one,** an absence apart from a score. No reply is ever written from a verdict: a made-up reply is no trace.
- **A twin,** two answers of one `(new key, sample_key)`: count the pairs, and those whose `predicted` differs.
- **The identities.** `judge_instrument` leaves `bank_partition.cell_identity` and `groups/*.json::cell_identity`; a
  node entry left empty goes with it.

**6. Link 3, the ids.** Every filed evaluator id and closure id of a judged campaign, by b1b3's algorithm less the judge
clause, in every holder the b1b step names at `<BASE>`, b1b3's included: `ruler.jsonl` scopes (the composite part's id,
L1.5), `flat:<part id>` stamps, and acks placed by their command's `subject` (L1.4); and **a `round_winner`'s
measurands:** a resume replays that record. Each filed `EvaluatorFacts` gains the judge parts' facts (J6). A filed fold
gains no level. The step checks that no unjudged campaign's id moves, and refuses otherwise. A banked L4 seat whose
inner campaign is judge-graded has another `cell_key` from here on: re-key no filed row, and count and name each with
its billed cost, as b1b3 L1.6 counts them.

**Wiped.** A campaign whose `judges` names a judge outside the four literals, or holds more than one stage, cannot
become text. The step wipes it as b1b3 L1.4 does (`_wipe_campaigns`), the wiped set first closed over the parent
edges, both ways. Each wiped campaign is counted and named, beside its billed cost if its ledger states one. The
answers it bought stay in the archive and re-key by item 5; the step holds no rubric to rebuild their requests, so
their verdicts leave the rows as item 5 strips them, counted by campaign. A launch command whose `judges` names such a
judge goes with its acks, and such a draft drops whole, both counted by reason, as b1b3 L1.4 drops what no rule
translates.
**Refused.** An account `dataset.yaml` or `family.yaml` that names a judge outside the four literals, or more than one
stage, raises `StepRefusedError(path, "judges.<term>: <why>")`.
**Printed by the dry run:** each count above, by campaign. At the tip, a moved part of the landing key that the step
neither translates nor names as a cache is a stop, unless only J5's cap moved it: a wider bound translates nothing.

## Holdout hunks (the lead's)
- **`briefs/b2-holdout.patch`,** cut on b1b2's unfinished tip with its own holdout patch laid, moves
  `scripts/{offline_run, offline_world}.py` and `tests/journeys/served_leg.py`. The legs read each grader's two parts
  from `assets/checkin/graders.yaml`, in J24's format and no other, and lay `max_tokens=16`. The world knows a grader
  by its text before `{question}` and keeps the shipped grader's name on its row, so every grader keeps its replies.
- **Written by the lead at your base:** the two `scoring.judges` import lines of `scripts/offline_run.py` go (if they
  still stand once the patch is applied, delete them yourself, as a re-point, named); and
  `a_waiting_send_names_holds_that_were_open` needs a leg that waits: if `capped-graded` files no `SendWaiting` any
  more it goes red, and the lead picks its leg. Print the count.
- **`scripts/gatehouse/layering.py`** is yours, at links 2 and 3: `judges` leaves the domain list and the ladder's `G`
  row, and `replies` joins it.
- **A judged step home,** under the b1b step's to-key, written by whoever lands: one judged campaign with its ledger, archive,
  one cold file and reply store, and one verdict whose reply is missing. Your throwaway builds the same from a leg.

## Tests
- **Deleted, at link 3:**
  - `tests/rules/test_search_point.py::test_the_judge_a_cell_is_graded_by_moves_its_archive_key_and_no_arm_id`: the key
    names no grader. That an arm's id holds no grader is Link 3's T check on the legs.
  - `tests/rules/test_scoring_formula.py::test_a_judge_never_grades_or_bills_a_cell_whose_answer_is_the_no_result_sentinel`:
    J8's `answer` is absent there. No leg holds the sentinel, so one row of a judge's part joins the unscored table of
    `test_a_formula_reaching_past_the_ast_allowlist_is_refused_at_compile`.
  - the judge half of `tests/edges/test_wiring.py::test_a_resume_whose_origin_moved_refuses_naming_what_moved`.
- **One expected answer changes, at link 1:**
  `tests/edges/test_measurement_archive.py::test_the_archive_on_disk_keeps_every_paid_answer` expects `"second"` of two
  live answers and an errored third; under J2 it is `"first"`. An errored answer still never stands over a graded one.
- **Re-pointed at the link that moves the name** (`test_host_coupon.py` at 2 by J18, the rest at 3), **each asserting
  what it did:**
  - `test_scoring_formula.py::test_a_part_is_two_valued_by_the_walk_of_its_expression`: its two judges become two parts
    over `score_of`, one table within `{0, 1}` and one that holds 0.5; the line on `judge_bindings` goes;
  - `test_host_coupon.py`'s judged overlay states a grader part;
  - `test_measurement_archive.py::test_a_cell_banked_under_one_formula_reads_under_another_as_a_fresh_walk_would`
    compiles its revised grader from the campaign, and `tests/factories.py`'s `LABEL_MATCH`, `evaluator_over` and
    `filed` lose `Grading`.

## Surface ledger
`config_leaf_fields` falls by 1 at link 3 (`judges`). `package_lines` rises at link 2, where both mechanisms stand, and
falls at link 3: print the tip's net, with the step's own lines apart. **Any other rise:** where a decision above causes
it, edit the row with that decision as the reason and name it in the report; otherwise take the cause out.

## Symptoms (read at `<BASE>`; each closes in this chain)
- `sample_measurement.py::measure_sample`, its tail: a judge sends inside its cell's task, so the order of grader
  sends is the order cells finish, and no def owns it. Root: the call stage. Closed by J15 to J17 at link 2; the call
  itself goes at link 3.
- `judges/call.py::ask`: a refused grader send becomes `CellSendRefusedError`, so under a ceiling the row that is
  refused is whichever cell came back to a full book, and it is filed as an `ERROR` row though its answer was bought.
  Root: the same. Closed at link 2 (§ The call stage, a refused ask).
- A judge's send keeps its cell in `running` and holds its slot (R16's row). Root: the same. Closed by J15.

## For the lead (recommendation first)
B1's landing, the hold at entry and `capped-graded`'s stop are ruled: § Settled by the lead, 7 to 9. One is left:
1. **No built-in's behaviour key moves by this chain; potter's moves at link 2, by `panels.py` alone.** Recommended:
   take the headings as written (`[L]`, `[L, T, P, SC]`, `[L, T, SC]`). The sequence's "P B (the walk gains a stage)"
   was right on P for another reason and wrong on B: at `df33c3038` a key's file set is the optimizer's own package
   and the toolkit under `application/optimizers/`, so `walk.py` and `turns.py` key nothing, and no straight draw is
   judged. If a built-in's key must move here by a rule this misses, name it: the brief stops on such a move.

## Report (`report.md` on `out/b2-report`)
`common.md`'s report, with this checklist first, each item `TAKEN` or `STOPPED: <the stop-if>`:
- the base sha, each WAITS-ON, the census; each link's probes, throwaway counts and moved landing-key parts;
- the tip: `--against <BASE>` per leg, each accepted path with its J-number; `--digests`; `behaviour_keys.json` from → to,
  each move with its un-run delta; the landing key and `SERVED_CONTRACT` from → to;
- **CHANGELOG lines,** a user's view: a judge is two lines of the `evaluator:` map; a new or changed grader buys only its
  own calls; an unpriced or unlisted grader refuses at the launch; one refused by a ceiling ends the run at its row and
  keeps the answer; one the provider failed is asked again; the plugin group is gone; a dataset naming its own judge
  refuses the landing until edited; a campaign graded by any other judge, or a two-stage one, is wiped at the landing,
  named with its cost;
- **rows closed,** and **symptoms:** what you saw wrong and did not fix, each with its root.
