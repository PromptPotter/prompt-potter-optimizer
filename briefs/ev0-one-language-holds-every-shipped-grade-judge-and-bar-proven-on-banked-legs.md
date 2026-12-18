# ev0: one expression language holds every shipped grade, the judge and the three bars, proven on banked legs before anything is built

**ROOT:** the evaluator root (`briefs/evaluator-root-plan.md` § 6; its ledger number is the lander's, no ledger section
exists yet): "A campaign's evaluator is one map of expressions over the run's record: no kind, no reader with a formula
of its own, and every key reads the closures its reader reads." This is its link 0, the proof. It builds nothing that
lands: it answers whether the plan's § 2 language, as written, holds what the tree does today. `briefs/eva-*.md` (link
A) starts only on this report reading PASS three times.

**FILE SET:** none in the tree. You write three files, on the report branch alone:
- `report.md`
- `ev0/proof.py` (the throwaway; one file)
- `ev0/printed.txt` (everything the script printed, whole)

**ROWS IT DISSOLVES:** none. A proof closes no row.

## House rules
**Model: Opus.** One link: three checks, in order, each with a verdict line.

**BASE: `<BASE>`** = `origin/release/next` at claim; record its sha after a fresh fetch. Every `file:line` below was
read at `906c28cbb` (v0.9.2 = main = release/next). **Cite defs; recount every line at your base.**
`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **Read-only on the tree.** No file under `promptpotter/`, `scripts/`, `tests/`, `docs/` or `webapp/` takes a hunk.
   Before the last push, `git status --porcelain -- promptpotter scripts tests docs webapp` prints nothing; print it.
2. **No `arc/ev0`, no `wip/ev0`.** You push one branch, `out/ev0-report`, and nothing else. `common.md`'s § Git arc
   push, § THE CODE AND THE SUITE SHRINK, § Proof at the tip (`/tmp/base`, `--against`, equals-main) and § CENSUS FIRST
   do not apply: there is no diff to measure. `common.md`'s SPEC line does not apply either: your spec is
   `briefs/evaluator-root-plan.md` § 2 and § 6.
3. **Durability without a wip branch:** build `out/ev0-report` off `<BASE>` at once (`git checkout -B out/ev0-report
   <BASE>`), commit `ev0/proof.py` as soon as it runs, and push `HEAD:refs/heads/out/ev0-report` after every commit
   and at least every ~20 minutes. A successor continues from `origin/out/ev0-report` if it exists.
4. **Verdict lines are written last and exactly.** `report.md` opens with three lines, each alone on its line, in
   exactly one of these forms, written only once its check has fully run:

   ```
   CHECK 1: PASS
   CHECK 2: PASS
   CHECK 3: PASS
   ```

   or `CHECK n: FAIL <one sentence>`. Until a check has run, its line is absent. Link A's guard is
   `git show origin/out/ev0-report:report.md | grep -cE "^CHECK [123]: PASS$"` printing `3`; write nothing else that
   matches it.
5. **No new test, no fact, no gate run.** The proof is the script's printed output.
6. **No paid call, ever.** Check 2 reads replies a leg already filed. A reply it cannot find is `CHECK 2: FAIL`, never
   a send. The session holds no provider key; do not add one.
7. ENV as `common.md`, whole (a served leg may need the web install; do not skip it to save time).
8. The co-author line names the model you run as.

**NOT LANDED:** `git ls-remote origin refs/heads/out/ev0-report` prints nothing at `906c28cbb`'s publish. If it prints
a ref: read `report.md` there; three verdict lines present means this chain is done, say so and stop.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `906c28cbb` |
|---|---|---|---|
| the compiler stands | `git grep -c "def compile_scorer" <BASE> -- promptpotter/application/scoring/formula/compiler.py` | 1 | 1 |
| the matcher table stands | `git grep -c "MATCHERS = Registry" <BASE> -- promptpotter/application/scoring/formula/matchers.py` | 1 | 1 |
| the judge path stands | `git grep -c "def ask" <BASE> -- promptpotter/application/scoring/judges/call.py` | 1 | 1 |
| the rubric has no escaped brace | `git grep -c "{{" <BASE> -- promptpotter/application/scoring/judges/simpleqa.py` | nothing | nothing |
| the judged leg stands | `git grep -c 'CAPPED_GRADED = "capped-graded"' <BASE> -- scripts/offline_run.py` | 1 | 1 |
| the bars stand | `git grep -cE "def (minibatch_improves\|clears_threshold\|flips_over)\b\|class (PairedTTest\|BeatsBarTest\|CapoObjective)\b" <BASE> -- promptpotter/application/optimizers/race.py` | 6 | 6 |

(The `\|` in a table cell is a plain `|` in the command.)

**RUNS BESIDE: anything.** It edits no file. r21c (in flight, base `906c28cbb`) touches no scorer; if your base holds
r21c's links, nothing here changes.

## What the proof is
One script, `ev0/proof.py`, holding a **throwaway staged compile**: the plan's § 2 language and nothing more.
- **The function table.** Today's matcher rows as they are (`matchers.py::MATCHERS`, read, never copied), today's
  arithmetic builtins (`compiler.py::SAFE_BUILTINS`), and the generic functions the three checks need.
- **The grammar.** `compiler.py::validate_ast`'s allowlist (`_ALLOWED_AST_NODES`, `:75`) extended by exactly the plan's
  § 2 list: calls and string arguments read the function table; constant-only lists and dicts; one bounded generator
  (a single `for` over a function's finite result); no lambda, attribute or subscript. `render` substitutes `{name}`
  and nothing else, never `str.format`.
- **The four evaluation times** (plan § 2): *call* (`model(...)`), *cell* (pure arithmetic over one cell's fields),
  *rows / pair / field* (an aggregate over a named row set, against a named reference, or among the round's rivals),
  *bind* (`at(moment, expr)`, evaluated once and held). Each name is evaluated once per cell.

**The rule that makes the checks mean something: generic functions only.** A function in your table is generic when
its arguments are columns, row sets, references and numbers, and it holds no optimizer's name, state type or default
knob value. `lift`, `mean`, `wins`, `sign_test`, `clamp` are generic. `capo_cut()`, or a `sign_test` whose alpha
defaults to potter's knob, is not: that is the kind this root deletes, moved into the table. The plan's § 2 function
list is not closed: a statistic it does not name (CAPO's paired t is one) may be added when it is generic. Name every
function you added beyond the plan's list, with its signature, in the report.

**"One line"** means one expression the grammar above admits. It may name other parts of the same map, as `accept`
names `objective` in the plan's § 2 example; each part it names is itself one expression. Print each expression's
text. (The plan's § 6 states the stop rule in six words, "If any is not one line, stop"; "generic only" and this
reading of "one line" are this brief's, so that the rule cannot pass by renaming.)

## The legs you read (built once, at `<BASE>`, by the tree's own script)
`docs/developer/offline-run.md` is the guide: `python scripts/offline_run.py --optimizer potter --optimizer gepa
--optimizer capo` builds each optimizer's entry into the clone's leg store and prints `leg <workspace> <entry>` per
workspace. You run it as it stands and read what it filed; you never edit it. Every leg runs on
`justlogic/d234` (`scripts/offline_run.py:277`, `DATASET`), so every leg files under `justlogic/family.yaml`'s block.
The entries the checks read:

| Entry | What it holds | Check |
|---|---|---|
| `potter/warm/` | a campaign filed under the family block, a ruler standing | 1, 3 (the crown) |
| `potter/capped-graded/` | `potter/capped/` under one `simpleqa` judge, term `graded` | 2 |
| `gepa/warm/` | GEPA's minibatch bar decisions | 3 |
| `capo/warm/` | CAPO's race cut decisions | 3 |
| `potter/criteria/` | two origin-only campaigns under dials | the unjudged extra |

Each leg's campaign tree is under `data/projects/default/campaigns/<id>/cycles/<cycle>/`, and its `trace.json` beside
it holds every decision the run made. **Print the path of every file each check read.** `tests/edges/step_homes/` are
old-key landing fixtures, not banked sheets: do not use them.

## Check 1: both shipped blocks grade a banked sheet bit-equal
The only two `scoring:` blocks that ship (recount: `git grep -n "scoring:" <BASE> -- promptpotter/assets/datasets`):
- `assets/datasets/defaults.yaml:11`: `scoring: label_match(predicted, ground_truth)`.
- `assets/datasets/justlogic/family.yaml:68-88`: `per_sample: label_match(predicted, ground_truth)` and `per_cell:
  fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))`.

Write each as parts, by the plan's § 6 "Landing steps" rule and no other: `per_sample` S becomes `fitness: clamp(S)`;
`per_cell` C becomes `objective: clamp(C) + 0.2 * (clamp(C1) - clamp(C))`, C1 being C with `fitness := 1` by AST
substitution, the same operations in the same order as `compiler.py::_objective` (`MISS_COST_SHARE`, `:284`) and
`_unit`. A block that states no `per_cell` (the default one) takes the per-cell line `compile_scorer` gives it
today: read it there and apply the same rule. Then, over every cell of `potter/warm/`'s origin sheet and of one
round past it:
- (a) the parts' `fitness` and `objective` equal the grade the leg filed, as floats, `==` and not `isclose`;
- (b) they equal what today's `compile_scorer` returns for the same block on the same cells, `==`.

The family block (block 2) is the one the leg filed under, so it reads (a) and (b). The default block (block 1) is
filed by no leg; (b) alone carries it, on the same cells, and the report says so. If your base's legs file under
another block, swap the two and say so. Print, per block: the cells compared, the count equal, the first unequal
cell if any.

PASS: every cell equal under (b) for both blocks, and under (a) for the block the leg filed.

## Check 2: the simpleqa judge, written as an expression, re-derives the judged leg's verdicts from filed replies
The leg lays one judge (`scripts/offline_run.py:906-910`): term `graded`, `simpleqa`, one stage, provider `groq`,
model `openai/gpt-oss-120b`, temperature `0.0`, max_tokens `16`. Today the prompt is `rubric.format(question=,
target=, predicted_answer=)` (`judges/simpleqa.py:127`), sent by `judges/call.py::ask`, whose REPLY is cached in the
bound account's `judge_reuse`; the letter maps to a score through `_LETTER_TO_LABEL` and `_LABEL_TO_SCORE`.

Write it as one part, in the plan's § 2 shape:
`judged: score_of(model("openai/gpt-oss-120b", render(<the rubric text>, question=question, target=ground_truth,
predicted_answer=predicted), provider="groq", temperature=0.0, max_tokens=16), {<letter>: <score>, ...})`, the
letter map read off the two tables. Your `model` builds the key `call.py::ask` builds and reads the leg's filed
reply. If the leg's home holds no reply cache on disk, read the judge exchange the world captured for that leg
instead (`offline_world.py::ByCallIdentity.grading`) and say which source you read. Neither found: `CHECK 2: FAIL`,
naming what is missing.

Print, per cell of the leg: the prompt's hash under `render` and under `str.format` (they must be equal), the reply
read, the score from the expression, the score the leg filed for `graded`.

**The letter map, apart from the leg.** The world answers every grade CORRECT, so the leg tests one reply shape.
Today's parse is `simpleqa.py::_parse`: the first standalone `A`, `B` or `C` in the reply, stripped and
upper-cased, else `None` (no verdict). `score_of(text, {key: number})` must be one generic rule that holds it: the
number of the first key standing as a word of its own in the upper-cased reply, absent where none does. Print a
table of `score_of` beside `_LABEL_TO_SCORE[_parse(reply)]` (or absent) for at least: `"A"`, `"a"`, `" B\n"`,
`"A."`, `"The answer is A"`, `"C, because B"`, `""`, `"D"`, `"AB"`, `"CORRECT"`, `"(B)"`. Any row unequal is
`CHECK 2: FAIL`, naming what the parser does that a map lookup cannot: link B needs to know.

PASS: every judged cell's score equal to the filed one, every prompt hash equal, every row of the letter-map table
equal, zero sends.

## Check 3: GEPA's bar, CAPO's cut and the sign-test crown, each one line, reproduce a banked round
For each, write one expression and show it yields, for every arm of one round past the origin, the decision the leg
filed.

| Decision | Today's code, read at `906c28cbb` | Leg | The plan's shape for it |
|---|---|---|---|
| GEPA's minibatch bar | `race.py::BeatsBarTest` (`:509`), `minibatch_improves` (`:391`, strict `>`, over the cells both graded), `clears_threshold` (`:411`), `bar_test` (`:470`), the bar `MinibatchBars` banks (`:385`) | `gepa/warm/` | `lift(objective, over=parent, rows=minibatch) > 0`, `parent` bound to the banked bar |
| CAPO's cut | `race.py::PairedTTest` (`:278`) over `CapoObjective.of` (`:209`), whose length term is normed by the start's longest prompt | `capo/warm/` | a generic paired test over a part that reads `at(start, max(target_prompt_chars))` |
| The crown | `potter/election.py::crowned` (`:22`) over `domain/crowning_bar.py::CrowningBar.clears` (`:78`) and `race.py::flips_over` (`:720`) | `potter/warm/` | `sign_test(fitness, over=adopted, among=rivals)` |

Each decision's filed value is in the leg's `trace.json` and its round files; find it by the def that files it, and
print the file and the key you read. Print, per decision: the expression's text, every function it calls, and per arm
the filed decision beside the expression's.

PASS: all three are one line each over generic functions, and every arm of the chosen round agrees.

**The stop rule, exactly as the plan states it: if any is not one line, stop.** That is `CHECK 3: FAIL`, and the
sentence after it names which decision did not fit and what it needed that no column, row set, reference or bound
value gives (a state it carries across rounds, an order of buying, a field no cell banks). Do not widen the grammar
past the plan's § 2 list to make it fit: a wider grammar is a finding, reported, never a fix. Check 3 failing does
not undo checks 1 and 2: write all three verdicts.

## The unjudged extra (print it, no verdict line)
`potter/criteria/` runs two origin-only campaigns under dials (`scripts/offline_run.py::CRITERION_DIALS`, `:517`).
The plan's § 6 says an unlocked dial becomes `keep(field, weight, at(origin, median(field)))`, reproducing
`round(1 - w, 9)`, `w * a / max(a, x)` and `round(median, 6)` in that order. Print whether one `keep` line equals the
filed locked criterion's grades on that leg's cells. It gates nothing; link B reads it.

## Stop-ifs
- A WAITS-ON guard false.
- The offline run at `<BASE>` is red before you read anything: stop, name the leg. Nothing here can make it red.
- Any urge to edit a tree file to make a check read: stop. The report says what was unreadable.
- A check fails its proof twice (`common.md`'s stop rule): write its FAIL line and go on to the next check.

## Keys
None. Nothing lands, so no landing key, served contract, behaviour key or digest can move. Print
`python scripts/offline_run.py --digests` once at `<BASE>`: link A compares against it.

## Report (`report.md` on `out/ev0-report`; at most 400 words after the verdict lines, then appendices)
1. The three verdict lines, first, in the exact form above.
2. The base sha, and each WAITS-ON as read.
3. Per check: the legs and files read, the counts, the first disagreement if any.
4. Every function in your table beyond the plan's § 2 list, with its signature and the check that needed it.
5. The grammar you ended with, as a list of AST node types added to `_ALLOWED_AST_NODES`: link A builds exactly
   this list.
6. `git status --porcelain -- promptpotter scripts tests docs webapp`, empty.

**Appendices** (no limit): "What did not fit" (each construct you wanted and did not allow yourself, with the
expression that wanted it); "Symptoms" (`file:line`, symptom, suspected root) for anything in the scoring stack that
read wrong while you were in it; "For link B" (the extra's result; where a filed grade and today's compiler disagree,
if anywhere).
