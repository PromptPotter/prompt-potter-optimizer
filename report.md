CHECK A: FAIL the send order: on every-judge the ledger's 48th judge send (priced_key `call:eef12a18…`, the same by `token_usage.sent_at`) is not the 48th first-occurrence part key in sample_scored order (`b833b3fc…`), likewise at position 15 on graded-fitness-resumed and 4 on capped-graded, while every request, key, capture, multiplicity and added part is equal.
CHECK B: PASS
CHECK C: PASS
CHECK D: PASS
NOT PROVEN: B question rule, pipeline.question branch: no leg's rows set question (every-judge, graded-fitness-resumed, capped-graded, capped; `pipeline.question` set on 0 rows; the rule passed on constructed cells only)
NOT PROVEN: B answer rule, NO_RESULT branch on a banked cell: no leg builds one (the same four homes; banked answers are as-is/padded/blank/empty; the branch passed on constructed cells only)
NOT PROVEN: B an unparseable reply banked absent: no leg's grader answers one (the same four homes; banked replies are A/B/C/"not A, so C"; "", "D", "AB", "CORRECT" passed on constructed replies only)

## 2. Base
Base `ef9b0bda2` (ancestor of `origin/release/next`). `git log -1 --format=%cd origin/main`: Fri Dec 18 12:00:05 2026 +0100. WAITS-ON, each as read: eva `class Function` 1; evj judged legs 4; `async def ask` 1; `_BUILTIN` four judges 1; `judge_readings=terms.judged` 1; `ctx.scorer.grade(cached.replayed())` 1; `JUDGE_INSTRUMENT_KEY` 1; `resume_with_divergence_check` 1; `trace_moved` 1. NOT LANDED: `ls-remote out/ev1-report` printed nothing. Legs (`scripts/offline_run.py --optimizer potter --optimizer gepa --optimizer capo`, exit 0, 219 s): potter `323a9c80e072f8053cb4b438`, gepa `f417d3dba80b6aba32e18494`, capo `4520f11bd0c9541f04119d21`. Digests printed once (`ev1/printed.txt`).

## 3. Census
| home | rows | judged by | term carried | judge_reuse | sends (captures=token_usage=priced_key) | replays | reads a judge term | cold |
|---|---|---|---|---|---|---|---|---|
| every-judge | 326 | 4 judges | sqa 256, seal 256, ER 280, AG 218 | 783 | 783 | 0 | no | 0 |
| graded-fitness-resumed | 362 | simpleqa→`graded` | 362 | 208 | 208 | 1 (round 2) | yes; arms differ rounds 1-4 | 0 |
| capped-graded | 123 | simpleqa→`graded` | 121 (2 cap-refused) | 84 | 84 | 0 | no | 0 |
| capped (twin) | 123 | none | 0 | 0 | 0 | 0 | no | 0 |

## 4. Per check
**A** (three judged homes; archive cells, ledger, `judge_reuse`, `requests/`): today's key == part key ∈ `judge_reuse`, captures byte-equal, on every fresh (1010 / 362 / 118) and the replayed call; multiplicity 783/208/84 equal; added parts read misses only, 0 sends. First disagreement: send order (line 1); 55/783, 8/208, 59/84 keys displaced. Constructed: none.
**B** (same homes): 0 differing cells, 0 misses; letter, answer and question tables equal (constructed rows, above).
**C** (copies under `/tmp/ev1/homes/`: C1 capped-graded, C2 ×2, C3 union with capped, C4 every-judge compacted): fingerprints recompute every key; 0 `judge_instrument` left; 0 dangling; parts 0 misses; drift probe `[[]]`; walk 2 `{}`; C3 123 colliding groups (rules disagree 121); C4 198 cold lines, 167 rejoined.
**D** (`/tmp/ev1/runs/{base,r1,r2}`): `trace_moved(base, banked) == []`; R1 `trace_moved(R1, base) == []`, re-derived 437 first launch + 985 resume in-walk + 94 closed-round re-grades + 2 replayed-cell grades, misses 0, judge sends 208 = 208, divergence check passed; R2 refused `ResumeDivergenceError` round 1 `round_winner`, misses 94 = absent terms 94.

## 5. For B's cut
- (i) holds (C): every judged row's per-term fingerprints recompute its key on all five copies.
- (ii) holds over today's shapes (C): one walk, cold rows and `judge_reuse`→`evaluator_reuse` included; its scorer-id target is today's `split_scoring_block(..., judge_instrument=None)`.
- (iii) requests and decisions kept (A, D); send order not kept (A): re-plans B2's call stage order.
- (iv) `compiler.py::auto_scorer_id` (`"judge"`), `compiler.py::split_scoring_block`, `registry.py::judge_instrument`, `wiring.py::identity_layer`, `pipeline_resolve.py::graded_scorer`, `mask/load.py::_dial_anchors`.

The facts point to one landing in two pushed stages: (iv) lists the scorer id's judge hash.

## 6. Desk copy
`.venv/bin/python ev1/proof.py c <a copy of a data root under /tmp/ev1/>`. `git status --porcelain -- promptpotter scripts tests docs webapp`: empty.

---

## Appendix: For B2
- **A's classes** (every-judge / graded-fitness-resumed / capped-graded): fresh 1010 / 362 / 118; replayed 0 / 1 / 0; absent-by-rule 294 (ER 46, AG 108, simpleqa 70, sealqa 70) / 0 / 0; ER sent on a blank or empty answer 62; errored (archive row, no ledger line) 0 / 0 / 2. Order: every-judge first difference at position 47 (0-based), 27 adjacent inversions, largest displacement 10; graded-fitness 14, 3, 3; capped-graded 3, 24, 12. `priced_key` and `token_usage.sent_at` agree. Today's sends price in cell-completion order (cells concurrent, judges inside each cell); a stage after acquisition sends in `sample_scored` order.
- **Added functions** (generic; no judge name, rubric, parse or model default): `render(template, **values) -> str`; `score_of(reply, table: {str: number}, pick="first"|"last") -> number | ABSENT` (takes ABSENT); `strip(text) -> str`; `absent_if(value, among: [str]) -> value | ABSENT`; `first_of(*values)` (takes ABSENT); `otherwise(value, default)` (takes ABSENT); `tail(text, n) -> str`; `turns_text(turns) -> str` (today's `grounding._render_turns`); `model(name, prompt, *, provider, temperature, max_tokens) -> str | ABSENT` (call time). Record fields: `predicted`, `query`, `ground_truth`, `question` (pipeline), `turns`, `reasoning_trace`. AST nodes added: `ast.List`, `ast.Dict`. Any non-ABSENT-taking argument that is ABSENT makes the term absent with no request.
- **C's holders**: `judge_instrument` literal in `measurements/index.jsonl`, `measurements/configs/*.json` (12/12/5) and one ledger line (`bank_partition` `cell_identity`). Scorer id moves only where the formula reads a judge term (graded-fitness-resumed `auto_a7d96ee7` → `auto_54b4329c`), held in the ledger, dashboard, `export.json`, `index.json`, `rounds/`, `sample_folds/`, `ruler.jsonl`. `instrument_id` unchanged (`15199a5358ea3c8913ad0593fbddbe29`). Text-only edits (no JSON style re-dumps byte-equal): `export.json`, `rates.json`, `route_ceilings/*.json`. Distinct fingerprints: simpleqa/graded `40c0169fa605ca12`, sealqa `e385cd7712ef331c`, ER `aeb07871c446c35a`, AG `640550a7058459c5`.
- **C3 collisions**: 123 groups; `ReplayFeed.advance` (lowest deprecated/provenance/created_at) serves the older twin row, `standing()` the later judged row on 121; predicted differs on 2; 2 rows shadowed.
- **C4**: 11 cold files, 198 lines moved by `archive_maintenance.py::_compacted`; each re-pointed by address and renamed with its cell file; 0 dangling; parts over the rejoined rows 1304 equal, 0 misses. `judge_reuse` holders the rename touched: the directory alone; tree holders listed in `printed.txt` (`config/paths.py`, `store/stores.py`, `data_root.py`, `landing_key.json`), none edited.
- **D**: R1 grade calls re-derived by class as §4; R2: `Resume divergence at round 1, decision 'round_winner'`, recorded `['crowned', 'be1f268a83ea71fc']`, current `[held, None]`, scorer `auto_a7d96ee7`; 76 replies moved aside; first miss `634a00da92e3724f graded`.
- **Cap-refused rows** (capped-graded, 2): error `simpleqa:grade on openai/gpt-oss-120b was not sent: the $0.269 cycle's share of…`, predicted `ERROR`, filed `graded` absent, no ledger line, part keys not in `judge_reuse`; the errored row keeps the row rule.
- **Unparseable reply** (evj Symptom 3): today raises `grader returned no verdict in [...]: '<reply>'` and files the term absent; the part returns `ABSENT`. Equal on all four tables.
- **evj Symptom 4**, carried as read: the grounding rubrics are unfenced (`judges/grounding.py:36-86`): the answer and trace are interpolated without delimiters. Not tested.

## Appendix: What did not fit
- A judge's parse as data: `score_of` takes a letter table and a first/last pick; a parse needing a regex beyond "a standalone letter" would want a pattern row. No judge needed it.
- A per-judge default model: written into each part from `grading.judges` stages; the language has no defaults table.
- An ordered call stage: the parts carry no send order; A's order finding needs one if B2 must keep today's.

## Appendix: Symptoms
- `promptpotter/infrastructure/store/measurement_archive.py` (`ReplayFeed.advance` vs `standing()`): two rules for "the standing answer"; on C3 they serve different rows for 121 groups. Root: no one rule for which row of a config stands.
- `promptpotter/application/scoring/formula/compiler.py:377-390`: the scorer id hashes `judge_instrument`, so re-filing the judge key moves every scorer-id holder of a judged formula. Root: the scorer id carries the instrument beside the cell identity.
- every-judge's "not A, so C" replies: banked as CORRECT on 69 simpleqa cells (42 prompts), 59 sealqa (40), MISSING on 63 ER (62), UNGROUNDED on 54 AG (51); evj's report gives 18/16/9/6. The difference is the unit (cells and distinct prompts here) or the build; named, not resolved.
