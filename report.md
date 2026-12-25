# sc23: commits 15 to 21 of the fifth laying (`check5`, `acf01950b` over `60157bdea`)

**The checker finds no fault in any of the seven. Reading finds one: a docstring in 21 names a method that commit 41 adds.**
`arc/sc23` (`51117bf5b`) holds the seven commits as checked, on commit 14 as pushed in `check5`.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 21 `aacc7aee8` | `application/initialization/mint.py::roots_lay`'s docstring cites `ConfigLayers.addressed`, which does not exist until 41 (`c1437d3dd`, `application/datasets/authored.py`). | The docstring came with the last repairs into 21; the method it names is laid in 41. Text only: nothing calls it, so no check sees it. | In 21 the docstring drops the words "(`ConfigLayers.addressed`)"; 41 adds them back. The rule itself (the optimizer the act's own layers run) is true at 21. |

## Passing states

| Commit | As laid | Checker |
|---|---|---|
| 15 `6d1be12b0` | `42c2c1d0d` | ok |
| 16 `6d2ee154c` | `a043ffabf` | ok |
| 17 `d32dd4a73` | `f11731f2e` | ok |
| 18 `244cee288` | `083ad8150` | ok |
| 19 `85c5bc113` | `c3a592839` | ok |
| 20 `0b884a7ee` | `cdd603b26` | ok |
| 21 `aacc7aee8` | `51117bf5b` | ok, with the offline legs and journeys |

"ok" is ruff, the app's import, the builders, page types, mypy, the commit hook and the subject's check. `faults.json` is empty.
The checker needed no mend. Its offline part ran at 21 only: no other commit of the range brings a leg.

## Messages

None to mend. Only 21's changed since `check3`; its new line on a typed node setting matches `roots_lay` at 21.

## New or changed hunks read (`range-diff` check3..check5)

- 16 is unchanged. In 15, 18 and 19 only neighbouring changelog and ledger lines moved.
- 17: `crowned_on` is gone from the code and `crowned_at` is a confidence or null, as the new "Fields" line says.
- 20: `land_at_entry`'s new lines stand on code already there.
- 21: `roots_lay` and `_edit` replace the older per-root laying; no later commit rewrites their logic.
- Laid here and replaced later: only the changelog's "Fields" line, reworded in 21 because 21 drops `fitness_terms`. Each wording is true at its commit.

I also searched the lines the seven commits add for names in backticks that are missing at that commit: only the one above.
That search covers names with a dot or an underscore, and is no full reading of the unchanged hunks.

## Tests at 21 (`51117bf5b`)

- `pytest`: green, 43 s. `vitest`: green, 3 s.
- `offline-run` and `journeys`: green, run by the checker, so not again. It allows a second pass for moved keys and does not log which pass was green.
