CHECK 1: FAIL the landing rule applied to the default block's per-cell line `fitness` charges a miss 0.2 where compile_scorer grades objective = fitness (51 of 104 cells), so a block with no `per_cell` needs `objective: fitness`, not the rule.
CHECK 2: PASS
CHECK 3: FAIL CAPO's cut needs its initial proposals' rendered prompt length (816, set at proposal time in `capo/members.py`), a field no cell banks: `at(start, max(target_prompt_chars))` reads 1087, though every arm's cut still agrees.

# ev0: the proof

**Base** `906c28cbb09af9a2dafdd52112efaa02bf6130d6` (= `origin/release/next` at claim; v0.9.2); `origin/main` last commit Fri Dec 18 09:53:23 2026 +0100. NOT LANDED: `out/ev0-report` absent at claim. WAITS-ON, each as read at base: compile_scorer 1, `MATCHERS = Registry` 1, `def ask` 1, `{{` in simpleqa.py nothing, `CAPPED_GRADED` 1, the bars 6. Legs: `offline_run.py --optimizer potter --optimizer gepa --optimizer capo`, green, 154s. Digests at base: estimator `98d8284da9375dce`, capo `4942b610f37e8ccd`, capo-pobb `3c9102a4a649c325`, gepa `d875000c26ff05d7`, levi `a0b1bc65aeacaadd`, potter `c3b6299a50c03643`.

**Check 1** (`potter/warm`, ledger `sample_scored` rounds 0+1, archive cells, `sample_folds`): family block 104/104 equal under (a) (ledger fitness+objective, and fold objective) and (b). Default block, by the rule: 53/104 under (b); first unequal `634a00da92e3724f` r0, parts (0.0, 0.2) vs (0.0, 0.0). The same block as `objective: fitness`: 104/104. No leg files the default block, so (b) alone carries it.

**Check 2** (`potter/capped-graded`, its `judge_reuse` on disk, 84 replies): 121 judged cells, prompt hash under `render` == under `str.format` 121/121, score == filed `graded` 121/121, replies read 121, missing 0, sends 0. Two errored rows (the cap refused the judge's send) file no `graded`; the row rule grades them, no expression runs. Letter-map table 11/11.

**Check 3**: GEPA `accept: lift(objective, over=parent, rows=minibatch) > 0`, all 4 rounds agree, σ′ bit-equal. CAPO `cut: outscored(capo_objective, by=rivals, alpha=0.2) >= 4`, all 24 arms of rounds 1-4 agree under the line's own bind (1087) and under the filed 816; the bind itself differs. Crown (filed bar `paired_point`): `lift(fitness, over=adopted) > 0 and wins(...) > losses(...)`, rounds 1-4 agree (round 1 crowns `be1f268a`); pairings equal the round files' flips and n. **No leg files a sign-test crown**: the plan's `sign_test(fitness, over=adopted, among=rivals, alpha=1 - 0.85)` was held to today's `CrowningBar(sign_test).clears` on the same banked subjects, equal every round.

**Functions beyond § 2's list**: `losses(column, over)` (crown); `outscored(column, by, alpha)` (CAPO); `keep(x, w, a)` (extra; § 2 uses it, its list omits it). `at(moment, expr)` is a form; inside it a one-column `max`/`min`/`mean`/`median` is the aggregate.

**Grammar added to `_ALLOWED_AST_NODES`**: `ast.List`, `ast.Dict`, `ast.GeneratorExp`, `ast.comprehension`, `ast.Store`. Only `Dict` was exercised (check 2's letter map).

`git status --porcelain -- promptpotter scripts tests docs webapp`: empty.

## What did not fit
- `objective` for a block with no `per_cell`: the rule gives `clamp(fitness) + 0.2 * (clamp(1.0) - clamp(fitness))`; today is `objective = fitness`.
- CAPO's `capo_objective: fitness - 0.05 * target_prompt_chars / at(start, max(target_prompt_chars))` wants 816; the cells give 1087 (round 1) or 1256 (origin).
- The crown's pick among several clearing arms (`ranked_first`: max `lead`, more cells on a tie) stays a reader's argmax; written as one part only with a generator over `rivals`, not tried.

## Symptoms
- `capo/members.py:241` vs `race.py::_cell_objectives`: the norm is `render_target` length at proposal, the numerator the measured `target_prompt_chars`, so `chars / norm` reads 1087/816 > 1: two lengths under one term; `CapoObjective.length_norm`'s comment says "scored length".
- `crowning_bar.py:81`: α is `1.0 - admission` = 0.15000000000000002; an expression stating `0.15` is not the same bar.

## For link B
- Extra (`potter/criteria`, `c93ec6`): `keep(tokens, 0.5, at(origin, median(tokens)))` with anchor `round(945.0, 6)` == compile_scorer of the filed lock 24/24; == the ledger's filed grades 20/24: the 4 origin cells graded before the lock were graded objective = fitness, as above.
- `lift` as mean(own) − mean(ref) is GEPA's σ′−σ form; the crown's filed lift is a mean of differences (0.6 vs 0.6000000000000001). Signs agree; a tie in `lead` could order differently.
- The judge sends `predicted.strip()` and skips an empty answer (`call.py::judge_answer`); `predicted_answer=predicted` does neither. No cell of the leg held whitespace or an empty answer. `question` is `pipeline.question or query`.
