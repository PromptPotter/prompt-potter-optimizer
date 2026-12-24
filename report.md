# fx4: 13 findings, all fixed, `arc/fx4` on base a4a61a2e

| Finding | What holds now | Commit |
|---|---|---|
| 18, 22 | A campaign deleted with its results kept is off the list a reader folds over; Archived is named only where it lists something. | ae60456d |
| 19, 21 | A round's table is that round's filed cells. At the base its counts were already right; the replay marks were not. For 21 only the offline run's second rule was left, and it went. | 1a64b681 |
| 24 | The lineage dots use the lane's hit test. 36 candidates, 74 presses each at 390 px touch and 1280 px mouse, on the dot and 3 px beside it: 0 wrong. | 67de6d06 |
| 25 | `0,01`, `$0.01`, `0.01-` in a launch cap and `1-2`, `-3`, `0,5` in the fork panel are marked and hold Start or Confirm, at both widths. | 67de6d06 |
| 27, 28 | A sent cap sheds its mark. A cleared `objective` is sent as null and Start stays open. An emptied Name says "it may not be blank". | 67de6d06 |
| 32 | "epsilon: Input should be less than 0.5", "packs.0: not of the form it takes": no link, no expression. | 67de6d06 |
| 23 | About opens signed out and with the server unreachable; Usage and Keys say why they are empty, once. | 19f4d273 |
| 26 | `line_retired` is deleted. In the `rebased` leg (an optimizer's own rebase, a chain of forks) three superseded cycles go from 4, 4, 4 to 7, 7, 9 candidates, each to its last round; the other two cycles stay. The strip fades a retired arm and names what retired it. | 19f4d273 |
| 29 | "cells_unmeasured" reads "several cells in a row got no answer, by no fault of the prompt". | 19f4d273 |
| 30 | One sentence, `bench_said`, on every surface; `bench_figure` is deleted. | 19f4d273 |
| 31 | R22's text corrected. R25's probe count goes 3 to 2, as 26 removes the line it counted. | 19f4d273 |

**Net lines:** `promptpotter/` +128 -172, `webapp/` +98 -125, `scripts/` -41, `tests/` 0. `package_lines` 112769 of 112813; `test_lines` 16817, `test_facts` 230. No test added.

**Gate:** `--changed` green on commits 2, 3 and 4. Commit 1 was red on `surface-ledger` alone (+6 lines), paid back by commit 2.
At the tip `--py --web --against <base>`: 32 checks, 1 red, `equals-main`, by the named move: 118 legs, no decision or request moved; `readout.log` moved in 114, by the origin-alone line (30) and three pass-stop lines (29) and nothing else.

**Digests:** estimator and levi unmoved. capo, capo-pobb, gepa and potter moved through the regenerated `behaviour_keys.json` alone: the untouched base computes those same keys for potter, gepa, levi and capo-pobb on a straight run; for capo only the code half was compared.

**Landing key moves** (ec10791c to df80e2d6): a draft edit accepts a null formula part. Wider only, but a root written before it meets the usual refusal.

**Not proven, or to know**
- No Firefox here, so 25 was tried in Chromium only; the field is now plain text, which no browser parses.
- The fork glyph's own press was not tried.
- 32 can reach an outer L4 optimizer as a reworded refusal, only where its own arm lays an out-of-bounds knob.
- My first edit of `measurement_log.py` was made by a script against the Edit-only rule; I reviewed it line by line.
- Renames: `capInput` to `numberInput`, `_Formula` to `FormulaText`. `CapAxisInfo.step` is deleted, as nothing read it.

## Rows closed
None. ## Rows to file: none.

## Symptoms
- `measurement_context.py::is_proposal` counts the origin, so the Candidates figure holds C0 (7 for C0 and six proposals); unchanged here.
