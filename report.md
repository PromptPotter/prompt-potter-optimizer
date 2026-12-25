# sc18: commits 29 to 35 of the third laying (`check3`, `9259b9007`)

**No fault. All seven commits stand on their own.** `arc/sc18` = `3444bf50b`, laid by the checker with the generated files
written anew; it differs from the pushed series in those eight written files alone. `faults.json` is empty. The script ran as fetched.

| # | commit | laid as | ruff, import, mypy, page types, served values, hook, subject |
|---:|---|---|---|
| 29 | `ca98df44e` | `5d4c68d3e` | ok |
| 30 | `350f211a7` | `d7345d4fa` | ok |
| 31 | `fd2a7e109` | `3d562b3bc` | ok |
| 32 | `f6edd5a56` | `6ad5ea4bc` | ok |
| 33 | `82bf01e97` | `5c24cdc42` | ok |
| 34 | `9128f4ad1` | `815efab13` | ok |
| 35 | `980a64a0b` | `3444bf50b` | ok |

Faults of the plan: none, so no text has to move between commits.

## Tests at commit 35
- `--only pytest`: green. `--only vitest`: green.
- `--only journeys` (not asked; `--only pytest` leaves `tests/journeys/` out, and 35 changes them): still running when this was pushed.

## New hunks since the second laying (range-diff)
Read for 29 to 35, all in place and true at their commit:
- 30: the mark of an empty open prompt field (`EMPTY_PROMPT_FIELD_MARK`) moved here from 29, whole: 29 holds no use of it.
- 34: the DSPy page's sentence on a compile that ends early is no longer here (it was ahead of its code).
- 35: `lost_launch` watches its stdin from its start; the function is the same at commit 48.
- 29: the round 22 row closed, and the CHANGELOG lines on the race, on a stopped candidate and on a rewind.

Laid and later rewritten, each true where it stands (CHANGELOG only, one line that grows with its feature):
Potter's line of 18 in 30, then in 31; the rewind line of 29 in 32. No change needed.

## Messages to mend (two)
- **29, last line.** True, but GEPA does more: one Pareto sample of the current prompt left ungraded is enough
  (`gepa/members.py::Pareto.rank`). Better: "CAPO crowns nobody where no sample reads the current prompt, GEPA where one of its
  Pareto samples does not."
- **35, second line.** "a rename moves no behaviour key" is too wide: renaming a class, method or field does re-key
  (`refactor-arcs.md`, in the same commit). Better: "What an optimizer never ran is keyed by what its code means, so renaming a
  function, a local or a module moves no behaviour key."

The other lines of 29 to 35 are true at their commits.

## List lines to mend (two; the rest of 29 to 35 is true, and all seven counts of files and lines are right)
- **30.** "no candidate is refused for its wording" is too wide: a candidate is still refused for an edit whose anchor text is not
  found once, for its length, for markup or as a copy. Better: "potter and GEPA see the answer format your model is asked for, and potter
  refuses no candidate for sharing words with one that lost".
- **31.** v0.9.2 already showed up to 1,200 characters of a question beside a transcript; the 100 was the list of failing samples
  alone. Better: "potter's list of failing samples shows up to 1,200 characters of each question, where it showed 100".
  The same in the CHANGELOG line of 31: "up to 1,200 characters of a failing sample's question in its list, instead of 100".

## Not checked
`offline-run` over the whole default plan and `equals-main`: not in this brief. How each diff was read: 31 and 32 whole; of 29, 30, 33, 34
and 35 the changed hunks, the docs and the code behind each message and list line, not every line.
