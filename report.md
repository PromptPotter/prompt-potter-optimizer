# sc16: commits 16 to 21 of the third laying

Checked on `origin/regroup/2026-12-25-check3` (`9259b9007`) with `check_range.py 16 21 arc/sc16`; `arc/sc16` is `6bb21c3ca`.
**One fault, laid in commit 9 and seen in 16 to 19. Commits 20 and 21 pass every check. Both suites are green at 21.**

## Faults

| commit | what | cause | change of the plan |
|---|---|---|---|
| 16 `d550b6241` | ruff takes out `from itertools import count` in `promptpotter/application/jobs/registry.py` (F401, unused) | The hunks that make `JobRegistry`'s capacity a plain number moved from 20 to 9 (`eeaf151de`) in this laying. With them went the import's last use, `next(i for i in count() …)`; the hunk that drops the import stayed in 20 (`794bc368f`). | Move that one line's removal, `-from itertools import count`, from 20 to 9. |
| 17 `c6cf38d9c`, 18 `90bb8f807`, 19 `1f33733ed` | the same line | follows from the above | none of its own |

The line stands unused from 9 on, so the ranges holding 9 to 15 should show the same fault. `Callable` in that file keeps two other uses: only this import moves.

## Passing

- 16 to 19: import, generated files, page types, mypy, hook and subject; ruff alone is red, by the line above.
- 20, 21: everything, 21's served values off its own offline run included (asked again afterwards: green). The script's new part needed no mending.
- Tests at 21: `pytest` green, `vitest` green. No red test, so none to sort.

## What is new in the range, read whole

| commit | new hunk | judged |
|---|---|---|
| 16 | `cycle_paths.py`: an address states its pattern in the schema; `CHANGELOG.md`: `hop` is `address`; the lens spelled `evaluator:<part>=` already since 10 | belongs, true. `_address(pattern, said)` has one caller here and its second, `RootAddress`, in 21: a helper, nothing replaced |
| 17 | `stable-api.md`: `vs_reference` is over the adopted | true; the old "parent" was wrong in v0.9.2 too |
| 17 | `CHANGELOG.md`: "`crowned_on` is `crowned_at`" | **not a rename**, see below |
| 18 | `CHANGELOG.md`: no refusal for a quote not found | true; merged into a longer line in 30 |
| 19 | `CHANGELOG.md`: step 6 on `money_book.jsonl`; a campaign keeps its defaults | true: `BankedSpend.unpriced_parts` becomes required here, and `"on":"group"` is still read, so "one kind of line" is right. 21 makes it two, when `group` goes |
| 20 | `CHANGELOG.md`: `archive-inventory` | true. Of the capacity hunks only the import's removal is left here (the fault) |
| 21 | `grading_id`, `act_declares`, `bare_name`, `spelled`, node settings by root, the sentences on unread subjects | belong; every name exists at 21 |

Laid to be replaced later: the `CHANGELOG.md` lines above grow with what each commit adds (16, 17, 21, 41 for **Fields**; 19, 21, 36 for the defaults), each true where it stands.
In 21, `comparison_grader`'s `graders = …` and `read.py`'s `why = …` are rewritten in 42, which adds campaigns that cannot be read: new behaviour, not a repair of 21.

## To mend, with wording

- **`CHANGELOG.md`, Fields, in 17 and every later commit that restates the line (21, 41, 42).** v0.9.2's `crowned_on` is a word (`paired_point`, `sign_test`, `e_process`); `crowned_at` is a number or null. For "An election's `crowned_on` is `crowned_at`, and an active session's …" write:
  "An election's `crowned_on`, a statistic's name, is gone; `crowned_at` is the confidence its crown reads at, or null. An active session's …"
- **Message of 21, last line** (small): only node settings are sorted by root or refused; any other setting goes to every root. "A node setting typed for a whole start stands on each root whose optimizer declares it, or is refused by name."
- **End state, small, not of this laying:** `EditCampaignPayload.label` says `""` "restores the dataset-name fallback"; a root standing in a campaign gets its dataset with its id's suffix (`bare_name`) from 21 on.

Every other line of the messages of 16 to 21 is true at its commit.

## `series-list.md`, last column

16, 18, 19, 20 and 21 changed (17's words did not). Read against the diff and v0.9.2, **all five are true; nothing to mend.** Checked by fact:
16: all eight `/campaigns/{campaign_id}/cycles/{cycle_id}/…` routes are gone, eight `/cycles/{address}/…` stand. 18: v0.9.2 rejects on the quote and has no such setting. 19: v0.9.2 lays a declaration over today's defaults, and gave the optimizer the sent dollars, not the cap's count. 20: v0.9.2's feed ticks every 2.0 s; `read` refuses only streams. 21: `new` takes `--root`, `--into`, `--preview`; the price route is gone.

`faults.json` is the script's own. Nothing was changed by hand in `arc/sc16`; nothing paid.
