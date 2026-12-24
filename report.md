# er1: the evaluator (R32)

`arc/er1`, 3 commits on 81e7d346c. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

**The cut.** A formula says its value or its absence, and a part over a round is an expression, not one row over one
name. Files: `scoring/formula/{compiler,functions}.py`, `domain/{scoring,fitness_fold}.py`, `views/readout.py`.

| link | package | what |
|---|---|---|
| 1 `4d10be46f` | +115/-77 | multi-fold round parts; a non-finite value is absent with its reason; the readout asks `composite` |
| 2 `6b870922a` | +33/-21 | `fit_rasch` scales a graded arm's θ SE by its residuals' dispersion |
| 3 `6d19230da` | generated | `behaviour_keys.json` |

**LEAN: not met.** `package_lines` 110,908 → 110,958; ceiling raised by 1 to 110,966. Growth: the two fold models, their
evaluation, the dispersion step. `test_lines` 16,912 and `test_facts` 231 unmoved. No fact added; one assertion in
`test_race.py` now pins the graded cut.

| re-test | before | after |
|---|---|---|
| `1 - average(errored)`, `average(tokens) / average(latency)` | refused | compile and fold; no leg reads them |
| NaN on one cell | raises | unscored, "clamp of nan" |
| `reference_level("objective")` | 1 | 0 |
| `fit_rasch` calls `_dispersion` | no | yes |
| graded arm 0.20 behind, 12 cells: `p_best` | 0.169 (read as coins) | 0.010 |

**Simulated at ε 0.05** (3 or 5 arms, 12 cells, 40 fields a setting): an arm 0.20 behind is cut in 82-100% of fields, was
0-53%. Level graded arms are cut less often than level coin-flip arms (at worst 0.16 against 0.25 an arm).

**Gate.** `--py --web`: 31 green. With `--against 81e7d346c`, `equals-main` is red by design. Link 1 alone: all 115 legs
unmoved, so every move is link 2's: potter's and capo-pobb's races cut at other cells, and what follows from that. The
`arm-capo` and `arm-gepa` legs that move sit in comparisons beside a potter arm. capo's, gepa's and levi's own legs stand.

**Digests.** potter, capo-pobb: decisions. capo, gepa: `race.py`'s code alone, no decision. levi and the estimator stand.
`p_best` is revision 2. **Wipe:** the landing key moves (`rows_fold`), so run data needs a reset.

**Decided in-run**
- δ and its SE stay unscaled: a ruler keeps no θ SE.
- The dispersion counts only the freedom each cell's δ leaves.

**Other chains' files:** none. `optimizers/race.py` is outside `application/scoring/`; it passes the declaration in.

## Rows closed
- **A non-finite measurand on one cell raises the paired read**
- **The composite block's reference is always absent**
- **The race reads a graded score on no scale of its own**
- **A round part over several folds is refused**: cut to **No leg reads a round part over several folds** (holdout).

## Rows to file
- none. **`error_rate` and `recall_at`** is left open: both are defaults parts now, so its root allows the layering its
  re-test wants refused. It needs your word on which holds.

## Symptoms
- Right-or-wrong scores times a cost term count as graded. At a very wide difficulty spread, level arms are cut more
  often than as coins (5 arms, 6 cells: 0.13 against 0.05); at an ordinary spread the two agree within 0.03.
