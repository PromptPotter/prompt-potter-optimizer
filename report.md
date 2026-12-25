# sc34: commits 41 to 45 of `regroup/2026-12-25-check6` (`cd6c697f3`)

**No fault. Nothing has to move, no message has to change.** The range is laid anew, with its generated files, on
`arc/sc34` (`648778db9`). `check_range.py` ran as pushed, unmended.

## Faults

None (`faults.json` is empty).

| commit | subject | laid as | checker |
|---|---|---|---|
| 41 `51d5c6042` | self-optimization comes in three sizes | `77a26522f` | ok, 123 s |
| 42 `4cf4451df` | a run's lines print what was served | `96d8fbe4c` | ok, 111 s |
| 43 `f96f26cf6` | a field, a scope and a pin | `053c088db` | ok, 122 s |
| 44 `3c57dde11` | a coupon keeps its new amount | `c7b87646a` | ok, 96 s |
| 45 `6eb5b7ad1` | a stop, a skip and a limit | `648778db9` | ok, 626 s with the legs and journeys |

## Tests at commit 45

- pytest: green (48 s). vitest: green (7 files, 14 tests), run in a second worktree of `648778db9`.
- offline-run and journeys: green, run by the checker at 45. It allows two passes before commit 49 and keeps only the
  last one's output, so whether the first pass read red on moved keys is not recorded here.

## What is new against check5, read hunk by hunk (generated files left out)

- **41**: the only change is that `debug`, `screen`, `confirm` and the comment in `family.yaml` no longer lay
  `origin_panel_cells: 0`. Right: commit 40, now before it, ships 0 in `defaults.yaml`. The message's "36 of 39" counts
  true (3 + 21 + 12 tasks).
- **42**: `asked_from` / `ASKED_CUT` (the closing box names the round it counts from), and two docstrings. The names they
  cite exist there (`ConfigLayers.addressed`, `PersonCut.round`). The new half-sentence of the message is true.
- **43**: the lens lede with its four reasons for no fork, `RulerLack`, `hit_spreads`, `n_asked`, and the two help texts of
  the fitness stop. `scale_thresholds`, `never_hit`, `partly_hit` leave code, page, tests and docs in this one
  commit. Both changed lines of the message are true.
- **44, 45**: the hand-written lines each adds and removes equal check5's; only context and generated values differ.

No new line of 41 to 45 is missing from its file at the series' end, so none is laid here only to be replaced later.

## Passing states

None found beyond the one the brief accepts (an unranked winner in the evidence list from 40 to 45).

## Not checked

What check5 already passed was not read again. The served values were checked by the checker, not read by hand.
