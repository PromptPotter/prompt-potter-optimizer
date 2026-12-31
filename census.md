# nx-compare: census

Base `f8988914` (`origin/base/roots84`). Read off the code, and off `subject_evidence` over the base's own offline `controlled` leg: three roots `potter`, `capo`, `gepa` of campaign `h2h`, one foreign potter campaign on another origin, one capo campaign outside. Its numbers are synthetic and cost nothing. The matrix's figures are the leg's `head_to_head.json`; the pairs' were read after the leg's last steps, a rewind and a skip among them. Line counts are by symbol, each with the blank lines after it.

"Pairs" is `evidence/comparison.py` with `evidence/read.py`; "matrix" is `evidence/head_to_head.py`.

## 1. Reasons why not

| reason | copy | what it does | the other copy on the same fact |
|---|---|---|---|
| `instrument_id` | matrix | no verdict | the pair itself reads `instrument_differs`; `comparability` never looks at the instrument |
| `bench_rows` | matrix | no verdict | none: a pair reads the cells both answered |
| `evaluator_id` | matrix | no verdict | none: another evaluator's subject is unread before either copy (`comparison_grader`) |
| `models` | matrix | no verdict | no reason: a lift, the model listed as a setting (difference 4) |
| `origin_reading` | matrix | no verdict | none |
| `dataset_hash` | matrix | verdict, `not controlled` | `datasets_differ`, silent between two versions of one dataset (difference 5) |
| `origin_and_optimizer`, `bench_rows_seen`, `unfenced`, `ruler_version`, `budget`, `bench_trigger`, `goal`, `defaults`, `optimizer_models`, `human_intervened`, `draws_unpaired` | matrix | verdict, `not controlled` | none: facts of a search, which a candidate does not have |
| `datasets_differ` | pairs | level NO | `dataset_hash`, above |
| `rulers_differ` | pairs | level NO, pairs still read | none: `ruler_version` is the version a root was fenced at, not the scale its level was read on |
| `ruler_unstamped` | pairs | level UNKNOWN | none |
| `one_ruler` | pairs | level YES | none |

The 17 and the 4 share ONE reason, the rows drawn. The lists answer two questions. The matrix asks whether two headlines are one quantity, and what else the searches differed in. The pairs ask whether two LEVELS may be read down one column without pairing them.

## 2. Figures

| figure | pairs | matrix |
|---|---|---|
| lift, interval, p, p floor, side | `PairedReading.headline` | `ArmContrast.lift` |
| estimator | `scoring/paired.py::_lift` | the same `_lift`, through `mean_lift` |
| cells | the search cells both answered | the held-out rows every replicate answered |
| several runs of one side | never pooled, one row each | row means, the row the cluster |
| Holm family | every pair read | the `controlled` contrasts alone |
| BH q, design effect, per-row differences | no | yes |
| hit lift, gained, lost, settings changed | yes | no |
| why it was not read | `UnreadPair.state` | "under two rows" alone |
| replicates | `ArmReplicate`: the spread of the origins' levels | `ContrastArm.replicates`: the campaigns pooled |

The arithmetic of a lift is already one function. What is written twice is the shape around it.

## 3. Doors

- **Terminal** (`evidence`) prints every served field by its name (`primitives.py::served_lines`), both copies. **REST** and a host over **MCP** serve the same answer from the one `ReadKind.EVIDENCE` row. A merged shape therefore renames fields at all three.
- **Page, matrix:** `HeadToHeadVerdict.tsx` (verdict line, notes, arm table, contrast table), `GuardBadge.tsx` (the state, its sentence on hover, each reason by its key).
- **Page, pairs:** `PairwisePanel.tsx` (the table), `SubjectFlips.tsx` (gained and lost against the origin), `EvidenceDetail.tsx` (`comparability.note`, the replicate and pair sentences), `LeaderRoster.tsx` (`comparable_note`, `roster_note`), `EvidenceCharts.tsx` (mutes a level that does not compare).
- **Export:** neither. **Skills:** `potter-self` reads the variance and power only; `docs/concepts/l4.md` names the rest.
- **The judge** reads the matrix by name: `scripts/offline_run.py` (`run_controlled`, `one_family`, `head_to_head_read`) and `tests/journeys/served_leg.py`.

## 4. Where the two answer the SAME pair differently today

1. **Which rows (measured; the sign turns).** The end of root `capo` against the end of root `gepa`: the pairs read -0.238 over 21 search cells (p 0.18). On the 10 held-out rows `gepa` stands at 0.7 and `capo` at 0.5, so +0.200; the matrix's contrast, which pools `capo` with the capo campaign outside, reads +0.050. The outside capo against `gepa` turns too: +0.200 over 20 search cells, 0.8 against 0.7 held out. Every interval here spans zero, so this shows that the two read different things, not that either found a winner. *Right: the matrix.* Each end was chosen on its search cells, so a lift there carries the choice (`verdict-resolution.md` § Reading a round gives the question to the held-out grade). The page shows both and does not say so.
2. **What a campaign is (measured).** Named as a campaign, the pairs read its ORIGIN and the matrix its END. All ten pairs of the leg read 0.000, beside contrasts of 0.000 to +0.200 on the same names. *Both are right about their own point;* the pair's row does not say it is the origin.
3. **What a replicate is (measured).** The foreign potter campaign (root content `fd32fb`) and the root `potter` (`c54368`): the pairs say "Arm 5856b222 ran 2 times … A replicate: that spread is noise", the matrix holds two arms and a contrast between them. `replicates` keys on treatment, rows and models, never on the origin. *Right: the matrix's key.* Two campaigns of one optimizer on two different prompts would have the prompts' difference called noise. On this leg both origins read the same level, so the spread was 0. By the code, one draw filed twice also counts as two runs, which `_measured` prevents in the matrix.
4. **A model apart (by the code).** Two ends that run different target models: no verdict in the matrix; in the pairs a lift, its Holm p, and the model under "settings changed". *Each is right for its question.* Between two candidates of one search the model is the thing tried; between two campaigns it breaks the comparison.
5. **Two versions of one dataset (by the code).** `datasets_differ` stays silent (`sets_had`); the matrix names `dataset_hash`. *Right: the matrix.* A pair still matches question by question, but the level column then holds levels of two sets of rows and names no difference.
6. **No and yes on one screen (measured).** On the five ends: "Comparability NO, these levels were read on different difficulty scales", beside a served head-to-head verdict. *Both are right,* one about levels, one about held-out lifts. Nothing says that they are two questions.
7. **Two corrections (measured).** The lift between two campaigns is Holm-corrected among 10 pairs in one table, and among the 1 controlled contrast in the other. *Right: the matrix* (`decisions.md` § 0009).
8. **One name, two meanings.** `differs_on` is a list of settings in a pair and a list of reasons in a guard.

## 5. What stands against 250 lines

| block | lines |
|---|---|
| A. `comparison.py`, may the levels be compared: `ComparabilityReason`, `Comparability`, `_RowVerdict`, `_row_verdicts`, `stamp_comparable`, `_SELECTION_VERDICT`, `comparability` | 95 |
| B. `comparison.py`, the pair: `SubjectMember`, `pair_subjects`, `PairwiseComparison`, `_pairwise`, `ArmReplicate`, `replicates` | 89 |
| C. `head_to_head.py`, the pair: `ContrastArm`, `ArmContrast`, `_measured`, `_contrasts`, `_contrast` | 90 |
| D. `scoring/paired.py`, the pair of pooled sides: `ArmsReading`, `read_arms` | 34 |
| E. `head_to_head.py`, the guard: `GuardState` to `pair_guard` | 294 |

- **The ceiling of a merge is 218 or 219** (A + D + one of B and C): one pair shape survives, and all the rest of A to D goes with nothing coming back.
- **Something must come back**, since every feature stays. Estimated, nothing was built: the three level reasons with their words and the facts behind them, about 40 lines; the hit lift, gained, lost and settings changed, about 12; who picks the sides, and the replicates' spread, about 15; several runs on a side in the common pair, about 15. That leaves a saving of **about 120 to 140 lines**, and perhaps 40 more in the browser from one table for both.
- **E is no second copy.** 16 of its 17 reasons have no counterpart (section 1). It shortens only by serving fewer reasons or sentences, and the brief keeps them all.
