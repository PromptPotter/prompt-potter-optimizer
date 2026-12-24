# ev3: one read of a graded level (R32, reading half)

Base `df632a6bb`, tip `arc/ev3` `f9df726`. Four rows worked: three closed whole, one cut to its open half.

| Link | Commit | `promptpotter/` | `tests/` |
|---|---|---|---|
| 1 one level reader | `ba910a6` | +167/-283 | +9/-11 |
| 2 a column is named by its part | `7c343e3` | +62/-81 | 0 |
| 3 one fit per look | `3de2f3f` | +21/-21 | 0 |
| 4 judge hunk (red alone, by design) | `2079678` | 0 | 0 |
| 4 controlled contrasts are the one family | `f9df726` | +12/-13 | 0 |

Package, tests and webapp: +282/-419. `test_lines` 16,941 → 16,933, `test_facts` 230 → 230. No test added.

**Proof.** Full gate `--py --web --against df632a6bb` at the tip: 31 of 32 green. `equals-main` is red by these moves only:
- Requests: none moved. Decisions: only cut records, by the new field `paired_on`. Link 2's decisions equal the base's, and without that field the tip's traces equal link 2's on all 110 legs (437 cuts). No cut moved.
- `evaluator_id` in `export.json` (`backend_rank/2`); `criterion_reads` and readout wording ("tokens=967.000" → "tokens 967 tok (n=20)").

**Digests.** Estimator and levi unmoved. capo, capo-pobb, gepa, potter re-keyed: their behaviour keys also hash code the straight run never executes, and the filed cuts. The landing key moved, so run data needs a reset; nothing was wiped here.

**Row 1 symptoms, base → tip**
1. A level and its n from two readers (0.45 n=2 beside 0.3): one, `domain/fitness_fold.py:212`.
2. A source that ran and found nothing: no rank → `(None, 0)`; a lone LLM answer still has none, `formula/matchers.py:66`.
3. Keyed levels print under their own name, `fitness_fold.py:245`, `render/primitives.py:68`. Seen as `node_recall[llm_only]`; no leg has a ranking, so `recall_at[...]` is unseen.
4. `"composite"` literal in `views/readout.py`: 0 left.
5. `average(<bool part>)`: none → 0.5 n=2, `fitness_fold.py:196`.
6. Stored answer graded without nodes: already closed at base, `pipeline_resolve.py:481`.
7. L4 seat keeping `graded_parts`: already closed at base, `inner/tasks.py:107`.

**Row 3.** Shipped text: 16 fits → 8 over 8 looks. A custom `cuts_on` still makes two; `paired_on` names the second (`race.py:766`).
**Row 4.** Judge red on unfixed code (an uncontrolled contrast in family `bench`, n_tests 5), green on the fix.

**Rows closed:** One level reader, and every printer reads it · One fit per look · An uncontrolled contrast is corrected as a family of its own · the `pooled_band` nit.
**Rows left:** *A display column is a fixed name*, open half: webapp labels (wr1's) and potter's prompt text (`panels.py:885`), which may not move this wave; a paid A/B of that wording would prove it. *The language cannot state L4 item 5 whole*, as briefed.
**Rows to file:** none.
**Siblings' files touched** (level reads only): wr2 `views/`, `arm_reading.py`, `shared/composite.py`; wr1 `domain/narration.py`; mo1 `bench/line.py`. Remake the generated files at landing.
