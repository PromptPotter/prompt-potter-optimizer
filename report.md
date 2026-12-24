# ln25: the repair chains and the leftover sweeps on checkpoint 14

Base `76013c8b8`, tip `arc/ln25` at `1a753ca79`, 114 commits, cherry-picked. Joined, in order: jw1, je1, wk1, wk2, ar2, jh1, jd1, jk1, jf1, ar1 with `f90dc3ec6`.
Left for the next lander: `jl1` (its arc is pushed, the brief names no sha yet), `jm1`, `jp1`, `ls1`. Brief last read before the final push.

## Needs a decision
- **je1's `4845b19ee` is taken out again (`00e0c82d8`).** It refuses CAPO's shipped `rows=initial` text under `arm_gate: author`, which the holdout leg `capo/worse-arm` runs. The leg needs its own brief first. Until then such a campaign starts and its race never cuts.

## Gate
`--py --web --against 76013c8b8` ran whole: `offline-run` red only on the stale `behaviour_keys.json` it rewrote, `equals-main` red by the moves below, all else green, journeys included. With the keys committed, `--changed` is green (30 checks); `equals-main` was not run again, only that file moved since.
- **Decisions.** Both trees' traces compared field by field: every leg that cuts moves only in `ledger.decisions[].inputs.cells` (L4's inner runs too), je1's cut record. `potter/crossed` and `crossed-resumed` also move their errored cells, `C0`'s end, `backend_cells` and the bench stop: point 11. No request moved.
- **Derived files.** `export.json`: version 11 (point 18). `dashboard.json`, `index.json`: `standing.lift` gone (wk2, the climb line). `readout.log`, `served.json`: the row-order words (point 13). `potter/l4-forked-in-walk`: an errored cell's `cost_s` null to 1.0 (jk1).
- `--digests`: all five treatments move, the estimator does not. With the base's `behaviour_keys.json` they equal the base's.
- The landing key and `SERVED_CONTRACT` move.

## The brief's points: 1 to 20 done, except
- **10**: pages corrected; the refusal is a row under R23. The default host pin lays `route_order` on nodes the backend routes too, so it is no small commit. No definition states one of its own, so no digest moved for it.
- **13**: `render/candidate.py` keeps "parent": its reference can only be the parent.
- **11**: the first version of my journey hunk raised on a refused cell with no tokens; fixed in its own commit. The docstring of `Knobs.charged` (`scripts/offline_run.py`) still says "the pipeline's error"; holdout, left.
- **17**: typechecked and read, not seen in a browser.
- **19**, shown on stored legs under a reversed fitness: CAPO "C4.2 → C2.5" (C2.5 was cut) now "→ C0", GEPA "→ C4.1" and potter "→ C4.3" likewise; every rank mark kept.

## Look across
1. jw1's row A is closed by jh1 for starts into a campaign; a start that mints its own still shows it (R35). 2. No conflict of the joins held a sentence one chain corrected and another deleted; not searched further. 3, 4. One wording, one category list. 5. A scan of names used once found nothing dead; the word `p_better` went.

## Hunks to look at
- `tests/journeys/served_leg.py` (+13 -9), the only holdout file touched: jh1's ordered clause and row; point 11's fold.
- wk1's `94eb8fc10` is skipped: `4df807152` on the base closes the same fault.
- `package_lines` 112112 to 112529, reasons in the `chore(generated)` body. `test_lines` 16841 to 16784, `test_facts` 230 to 229.
- Five subjects run past 72 characters, as their chains wrote them or as git words a revert. Five of my commits carry a second trailer line. Neither is rewritten: that needs a force-push.

## Net lines (added / removed, generated files left out)
| | `76013c8b8` | `origin/main` |
|---|---|---|
| `promptpotter` | 1208 / 791 | 20100 / 18592 |
| tests | 58 / 115 | 1749 / 2982 |
| `webapp` | 401 / 414 | 2870 / 2761 |
| `docs` | 169 / 91 | 1777 / 1275 |
| `scripts` | 10 / 10 | 2247 / 867 |

## Rows filed, each under its root
R01 (1), R14 (4), R15 (1), R16 (3), R23 (1), R24 (1), R32 (2), R35 (2). Not run on Windows.
