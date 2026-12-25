# sc21: commits 1 to 9 of the fifth laying (`check5`, `acf01950b`)

**No commit has a fault. One line of commit 2's message is false and wants mending.** Laid as `arc/sc21` (`8bdef38e6`) over `60157bdea`, with the generated files written anew.

## Faults

The checker found none: ruff, app import, mypy, page types, hook and subject pass at each of the nine commits. `faults.json` is `{}`. The script ran unmended.

| commit | laid as | result |
|---|---|---|
| 1 `dad709d77` | `639163e0a` | ok |
| 2 `0a4495552` | `fe4223a8f` | ok |
| 3 `7b7c8de53` | `a8a04f554` | ok |
| 4 `7167b44d4` | `a54f03e6c` | ok |
| 5 `68155e2b2` | `a39d92af5` | ok |
| 6 `d88192398` | `e47ac76cb` | ok |
| 7 `ef1de1d7e` | `d7cae1887` | ok |
| 8 `8c62883c9` | `36634ea2b` | ok |
| 9 `b51df3983` | `8bdef38e6` | ok |

## Messages to mend

- **Commit 2**, second line: "`update.sh` … asks first what the new release asks at its own start". Not true there, nor at 49. Only `deploy-linux/install-service.sh:93` calls `deploy-starts`, the verb the new hunk in `reads.py` changes. `update.sh` runs `land-data --dry-run`, which never calls `check_every_treatment`, so an optimizer that does not load shows only after the stop. Wording:
  > `update.sh` copies the data root before a landing that changes it; a refused upgrade leaves the old release running, and a failed one prints the way back.
  > `install-service.sh` asks first what the new release asks at its own start.

  If a repair still being written for 2 gives `update.sh` that question, the line stands as it is.

## Passing states (words only, nothing breaks)

- **1**: `infrastructure/data_root.py:304` still says "the hold `reset` takes on it", though 1 removes the `reset` command. Commit 2 rewrites it ("a reset"). Plan: that one comment line goes from 2 to 1.
- **4**: the changelog line "A formula whose matchers read a reply in different ways is refused" is true at 4, and commit 36 (`913e46f39`) folds it into "More is refused before anything is bought". A changelog growing, not a fix of a fix; leave it.
- **3**: `overlay_refusals` "takes the overlay's author as its fourth argument" is true from 3 on; by 49 the line names `arm_refusals` instead. Same kind; leave it.
- **8**: the pointer to `matchers.py::fitness_scale_of` is right at 8 (that name exists, the third laying's `derived_range` did not). Commit 13 rewrites the line with its own subject.

## What was read

`range-diff` of `check3` against `check5` for 1 to 9; every new or changed hunk belongs to its commit's subject. Checked by looking the names up at the commit, not by running them, except the refusal in 4, which was run (`label_match` with `gsm8k_match`: `ScoringFormulaError`). The rest of each commit, unchanged since the third laying, was not read again.
`piece_edges` measured anew is 377 at 9 where the series' text says 376: a stale generated count. It rises once in the range, at 6 (385 to 386), and is 385 again at 7.

## Tests at commit 9

| check | result |
|---|---|
| `offline-run`, `journeys` (run by the checker) | green |
| `pytest` | green, 38 s |
| `vitest` | green, 3 s |

No real fault of the end state was found in this range. No paid call, no pull request.
