# sc28: commit 1 of 51, sixth laying (`cd6c697f3`): no fault

Checked: `8dd60e98` "refactor(landing): no release migrates run data any more", over `60157bdea`.
Laid anew as `9fc3fbfe9` on `arc/sc28`. The checker ran unmended (it reads `check6`), 397 s.

## Faults

| commit | what | cause | change of the plan |
|---|---|---|---|
| none | | | |

`faults.json` is `{}`: ruff, the import of the app, mypy, the page's types, the commit hook, the subject's check, the offline legs and the journeys are all clean.

Generated files written anew on `arc/sc28` (stale in the pushed series, no fault): `docs/specs/data-root.generated.json`, `promptpotter/infrastructure/landing_key.json`, `scripts/complexity_ledger.py`.

## Tests at commit 1

| check | result |
|---|---|
| pytest | green, 35.8 s |
| vitest | green, 6 files, 13 tests |
| offline-run, journeys | green inside the checker, not run again |

Nothing stands too early or too late, and no fault of the end state showed.

## What is new since check5

One hunk: the comment over the `draft claim` row in `infrastructure/data_root.py` now says "the hold a reset takes on it", where it said "the hold `reset` takes on it".

- It belongs here: this commit deletes the `reset` command the old words named.
- It is true here: `maintenance/reset.py::resetting` takes that hold for `land-data --reset`.
- No later commit replaces it (`git log -S` finds this commit alone).

A grep of the commit for the names it deletes (`STEPS`, `steps.py`, `step_homes`, `maintenance/migration`, `matcher_verdicts`, the deleted step tests) finds no live mention.

## Passing states

None in the new hunk. The hunks check5 passed were not reviewed again.

## Messages to mend

None. The message is unchanged since check5, and its lines hold against the diff.
