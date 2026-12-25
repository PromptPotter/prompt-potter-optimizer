# sc35: commits 46 to 50 of check6, each as it will stand

Series `origin/regroup/2026-12-25-check6` (`cd6c697f`) over `60157bdea`; checker `check_range.py 46 50 arc/sc35`, not changed by hand. It printed the following (the full log and `faults.json` are beside this report):

```
46 7157a5891 -> 47fbdd668 ok [116 s]
47 b880cd91d -> af07c5ab9 ok [70 s]
48 55ab61c3d -> 7f116226c ok [87 s]
49 cb02e441d -> 59c2a035b FAULT complexity_ledger [508 s]
50 b2d94f462 -> 2145f9c64 FAULT complexity_ledger [404 s]
```
`arc/sc35` = `2145f9c6`. The laid tree of 49 equals the pushed tree of 49. The tree of 50 equals `84f688218` (`release/next`), as claimed.

## Faults

| commit | what | cause | change of the plan |
|---|---|---|---|
| 47 `b880cd91` | **`surface-ledger` is red at the end state**: `package_lines` counts 113647 against the `BASELINE` ceiling of 113634 that 43 set, measured against `origin/main` (merge-base `60157bdea`). | 46 brings 113551 → 113602 (+51, the ranking fold that is new in this laying). 47 then brings it to 113648 (+46), past the ceiling, and no commit raises it. The checker runs `--rebaseline` before 49, so commits 47 and 48 read green there. The ledger run on its own at the pushed 47 is red on `package_lines` (its `p_served` and `p_unread_fields` follow from the stale generated files there, which is no fault). CI is green at `release/next` only because `branch_base` gives that line as its own base. A pull request into `main` reads red. | 47 raises `"package_lines": 113634` → `113648` in `scripts/complexity_ledger.py`. Its body gains one line: "`package_lines` rises to 113648: a compile's early end is named with its reason." Then 48 (−1) and 49 to 51 stand under the new ceiling. |
| 49, 50 | the same red | it follows from the 47 fault | none of their own |

## Passing states
At 46, 47 and 48, everything else is green: ruff, the import, the generators, the page's types, mypy (win32), the hook and the subject. At 49 and 50 everything is green except the ledger, and the generated files of 49 are its own. At 50: `offline-run` and `journeys` are green (the checker ran them as the range's last commit, and `gate.py` reads them unchanged since green). `pytest` is green (39 s), `vitest` is green, and `surface-ledger` is red with the fault above.

## What is new in the range (range-diff check5 → check6)
- **46** is true at 46. `lift_levels`, `ladder.foot`, `origin.masked` and `run_standing.py::lift_levels` all exist there. The CHANGELOG line about the origin panel now lives in 40, so 46 no longer touches it. The new message line fits the subject. The ledger rows it drops are closed at 46: `is NodeKind.LLM` counts 3 → 1, and so do `results_health` and `_walk`.
- **49** changes only the ledger counts and the generated files. Every count it states is true at 49: R18 has 2 rows, R35 2, R27 2, R28 4, R32 8, and P-grade counts 41. The new rows (dg1, fx13) are filed rows only.
- **50** is new. Messages to mend:
  - `README.md:120` still says "A version that falls behind is cut as soon as it cannot win", against the commit's own "cut once it looks lost, not once it cannot win". Commit 50 should change it: "…is cut as soon as it looks lost."
  - The body names "the README, the package's line and the manual's first page", but 50 also edits `docs/research/landscape.md`. Wording: "The README, the package's line, the manual's first page and the landscape say what is different before what is automatic."
  - The new landscape line "the same limits for when a run ends (rounds and dollars, …)" leaves out the token cap (`resume --max-tokens`). Wording: "(rounds, dollars and tokens, …)".
- 47 and 48 are unchanged since check5, which passed them; they were not read again.

## Nothing else
Nothing else was found in 46 to 50. No paid call, and no change to the series.

