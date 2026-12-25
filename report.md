# sc26: commits 36 to 43 of the fifth laying

**No commit of the range has a fault.** `check_range.py 36 43 arc/sc26` answers `ok` for all eight; `faults.json` is empty (`{}`).
The checker ran as pushed, unmended. The branch `arc/sc26` ends at `3b95f6225`; against the series only generated files and the ceilings of `scripts/complexity_ledger.py` differ.

| Place | Series | Laid as | Import, ruff, mypy, page types, hook, subject |
|---|---|---|---|
| 36 | `913e46f4e` | `eb83da677` | ok |
| 37 | `df52dde4e` | `b8f79e21e` | ok |
| 38 | `220f767d4` | `08ec01900` | ok |
| 39 | `12e98d699` | `8ec8df50d` | ok |
| 40 | `f036ce28a` | `8b28475e0` | ok |
| 41 | `c1437d34a` | `99321af5a` | ok |
| 42 | `9eeaac16f` | `e7b4691dc` | ok |
| 43 | `af6a10b88` | `3b95f6225` | ok, with offline legs and journeys |

## Tests at commit 43
- `offline-run` and `journeys`: green, run by the checker (it allows a second pass; it does not print which pass was green).
- `vitest`: green, 14 tests in 7 files. `pytest`: green, 49 s.

## Passing states: nothing red, two for you to decide
Found by matching each line a commit of 36 to 43 adds against what 37 to 50 take out, and by reading the range-diff.

1. **40 lays what 43 takes out.** 40 writes `origin_panel_cells: 0` into `confirm`, `debug` and `screen/dataset.yaml`, and two comment lines in `family.yaml` ("Each paid member lays …"). 43 makes 0 the default and removes all of it. At 40 the lines are needed and true.
   Change of the plan: lay 43 directly before 40, and leave those lines out of 40. A trial merge of 43 onto 39 conflicts only in `CHANGELOG.md`, in `campaign_config.py` (the `halt_at_fitness` text, see 2) and in the three files 40 creates. The re-laid order itself was not run.
2. **42 rewrites a sentence that is false, and 43 corrects it.** The description of `halt_at_fitness` (`promptpotter/domain/campaign_config.py`) says the stop reads the pick's level over the origin on the origin's panel. The code reads the adopted prompt's own re-measured level (`run_stop.py::ceiling_floor`), and did so at `60157bdea` already, so the error is older than the series.
   Change of the plan: 42 takes the sentence as 43 has it. If 43 moves before 40, 43 corrects it and 42 changes only its `unbounded` part.

The other matches are ordinary later work on the same code. None of them is a line new since the third laying.

## What is new since the third laying
Each new or changed hunk of 36 to 42 and all of 43 was read. They belong to their commits. Checked at the commit itself:
- 36 to 38: the row counts of R18, R23 and R37 in `code-debt-cleanup.md` match the rows that stand. The row 37 drops (`SourceKind.extra`) is closed by 37's own `dataset_hub.py::source_extra`.
- 40: 39 tasks exist, 36 are drawn on (3, 21 and 12), nine members go, and no text outside `docs/research` and `docs/specs` names a removed one.
- 41: the box counts rounds and spend from one cut (`PERSON_CUT`, `ASKED_SPEND`), as its message says.
- 42: the refused fork (`launching.py::fork_lay`) and the lens that offers none (`tree_lens.py`) read one test, `Resolution.asks_as`.
- 43: "no election, crown or stop ever read that comparison" agrees with the stop's code at `60157bdea`. "About a tenth of a run's cost" was not measured here.

## Messages to mend
None.

## One line about the end state, no fault
`webapp/lib/terms.ts::masthead_best` says "—" stands "until it has been read against it". With the panel off by default (from 43 on) that reading never comes; the text could name `origin_panel_cells`.
