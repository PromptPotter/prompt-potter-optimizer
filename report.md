# sc31: commits 25 to 30 of the sixth laying

Series `cd6c697f3` over `60157bdea`. Laid again as `arc/sc31` = `6f2970359` (generated files freshly written).
The checker ran as published (it reads `check6`); no mend to the script.

## Faults

None. `faults.json` is empty.

| # | commit | laid as | result |
|---|---|---|---|
| 25 | `262014923` | `86d2d75f4` | ok |
| 26 | `586479d9d` | `5acb0c5c9` | ok |
| 27 | `a697f68dd` | `36f583a9e` | ok |
| 28 | `b782dee1b` | `aa8c6a7a7` | ok |
| 29 | `8219d3cdd` | `01d59f5a1` | ok |
| 30 | `219a1124e` | `6f2970359` | ok |

Each: ruff, import of the app, generated files, served values, page types, mypy, commit hook, subject.

## Tests at commit 30

| check | result |
|---|---|
| offline-run, journeys | green, run by the checker, not run again |
| pytest | green, 41 s |
| vitest | green, 7 files, 14 tests |

No test stands too early, no code too late, no fault of the end state seen.

## What is new against check5

- 25, 27, 28, 30: the patch is unchanged.
- 26: only a context line differs (the ledger's R18 row, changed by an earlier commit). Nothing of 26's own is new.
- 29: one new hunk, the opening sentence of `docs/methods/candidate-elimination.md`: "after each one" became "at each checkpoint they share".
  It belongs to the subject, is true at 29 (`race.py::PBestTest` cuts at each checkpoint the arms share), and no later commit changes it.
- No commit message in the range changed since check5, so none was read again for truth.
- The other differences between the two layings at 30 come from commits before 25. They were not read here line by line; the checks above cover them at 25 to 30.

## Change of the plan

None needed. Messages to mend: none.

Optional, wording only, in 29: "at each checkpoint they share a posterior asks" can be misread as sharing a posterior.
Two commas mend it: "and, at each checkpoint they share, a posterior asks".
