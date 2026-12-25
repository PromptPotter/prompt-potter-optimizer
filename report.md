# sc22: commits 10 to 14 of the fifth laying

**One fault in the range, a misplaced hunk of the offline world: `at_head` stands in 15 and belongs in 13. It reddens one journey at 13 and at 14. 10, 11 and 12 show no fault, and nothing in the shipped code (`promptpotter/`, `webapp/`) has to move.**
Read off `regroup/2026-12-25-check5` (`acf01950b`). `check_range.py` ran as given; its newest part (the legs and journeys) worked and needed no mending.

## Faults

| Commit | Laid again | ruff, import, mypy, page types, ledger, hook, subject | Legs and journeys |
|---|---|---|---|
| 10 `ea60b3e31` | `bd63a3cd1` | ok | not run (brings no leg) |
| 11 `5cfb5b128` | `95918df61` | ok | not run (brings no leg) |
| 12 `1d66b6912` | `ba1e2aa94` | ok | not run (brings no leg) |
| 13 `8d90bd8df` | `55d6a96e7` | ok | legs ok; journeys 55 green, **1 red** |
| 14 `defbc8e3f` | `c43295eaf` | ok | legs ok; journeys 55 green, **1 red**, the same one: follows from 13 |

**What.** `test_served_leg.py::test_a_waiting_send_names_holds_that_were_open`, on potter's leg `capped-graded`: "held vacuously: no node's send waited on a cell's hold".

**Cause.** From 13 on a row's graders are asked only once every earlier row's cell is back (`walk.py`), no longer inside the cell's own task. The leg still lowers its cap at whichever cell answers first, so no grader's send meets a sibling's hold. The hunk that times the cap to the walk's next row came with 15 (`6d1be12b0`), whose own docstring gives this reason. The code stands right; the leg's script stands too late.

**Change of the plan.** From 15 to 13, only the `at_head` lines:
- `scripts/offline_world.py`, `FakeBackend`: `self.at_head = False` with its comment, and `self.at_head = self.out[0] is cell` with the `between = …` line after it.
- `scripts/offline_run.py`: `capping(…, at_head: bool)`, its docstring's "where *at_head* …" and its condition; the call's `at_head=self.graded`.
- The rest of 15's hunks in both files (`WEB_SEARCH_NODE`, `searches`, `campaign_derived`) stays in 15.

**Tried, in throwaway trees, nothing pushed.** `capped-graded` run alone. 13 as laid files no `send_waiting` line. 13 and 14 with those code lines (without the comment, the docstring and the `False` start value) each file one, `graded` waiting on `backend_cell`, which is what the journey asks. The whole journeys were not run again on the mended trees.

## Tests at commit 14

- `pytest`: green. `vitest`: green. `offline-run`: green. `journeys`: the one red above (code of the leg stands too late).
- No fault of the end state found. `faults.json` holds both reds whole.

## New hunks (check3 against check5)

Five hand-written changes, all in place and true at their commit:
- 10, `code-debt-cleanup.md`: `RoundFileView.tsx` prints `criterion_reads`. The name comes with 10. (The row's `:65` is the `fmtSigned` line; the name is on 63.) The row goes in 21, with its closing.
- 10, `formula/matchers.py` and `judges/CLAUDE.md`: only the lines taken out read otherwise, now as 9 has them (`matchers.py::fitness_scale_of` stands at 9).
- 11: the subject, see below.
- 14, `CHANGELOG.md`, Self-optimization: the levers it names are in potter's manifest at 14 (`next_parent`; `epsilon`, `stops_on`), and "their layout" could be varied in v0.9.2 already.

The other differences `range-diff` shows are neighbouring lines. The formula-language line, though not new, was tried too: every function it names is there at 10, 12 and 13, and `median`, `lift`, `model` and `render` not one commit sooner.

## Passing states

None among the new hunks. 14's Self-optimization line is lengthened by later commits (by 30 and by 49), never taken back.

## Messages

Nothing to mend. 11's new subject is true there: `ReadParams.enveloped` alone decides "unchanged", and `FAILURE_KINDS` gives each code its kind. The other four messages did not change.
