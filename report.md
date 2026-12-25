# sc29: commits 13 to 18 of the sixth laying (`check6`, `cd6c697f3`)

**No commit has a fault, no message needs mending, and nothing in the plan has to move.** Laid as `arc/sc29` (`0797b58ef`) over commit 12 (`4c5e44b23`), with the generated files written anew.

## Faults

None. Ruff, app import, mypy, page types, hook and subject pass at each of the six commits. `faults.json` is `{}`. The script ran unmended.

| commit | laid as | result |
|---|---|---|
| 13 `e14a74469` | `8f05440da` | ok, its offline legs and journeys too |
| 14 `ec8db966b` | `d2863cc9e` | ok |
| 15 `f77131893` | `4c1d9e67b` | ok |
| 16 `57ad779c7` | `7044febe6` | ok |
| 17 `4c12b012f` | `58fc5f635` | ok |
| 18 `4bb4e1181` | `0797b58ef` | ok, its offline legs and journeys too |

At 18 the tree laid differs from the series only in seven generated files and the ceilings of `scripts/complexity_ledger.py`.

## What was read

`range-diff` of `check5` against `check6`: only 13 and 15 changed in this range; 14, 16, 17 and 18 are the same patches as before and were not read again. Checked by looking names and lines up at the commit; what runs them is the tests below.

- **13**: `next_turn` calls `ask_ready()` once the turn passes, and `capping` takes `at_head` for the leg `CAPPED_GRADED`. `ask_ready` itself comes with 13, so the call can stand no earlier. `at_head`, moved here from 15, is touched by no commit after 13, and the new comment stands unchanged at the end.
- **15**: `max_tokens` leaves the limits `retrieval_shortfall` counts, and `has_limit_node` goes with its last user: no mention of it is left at 15. The new wording of the term stands unchanged at the end.
- **15, message and changelog**: "A reply's own length limit is no number of things to find …" is true there. The changelog line is right as a change since the release: the base still counts `max_tokens`.

## Passing states

None found in the new hunks.

## Messages to mend

None. Only 15's message is new (one line, above).

## Tests at commit 18

| check | result |
|---|---|
| `offline-run`, `journeys` (run by the checker) | green |
| `pytest` | green, 40 s |
| `vitest` | green, 3 s |

`pytest` and `vitest` ran side by side in one gate call, not one after the other; both were green, so neither was run again.

No real fault of the end state was found in this range. No paid call, no pull request.
