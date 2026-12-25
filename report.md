# sc27: commits 44 to 49 of `check5`, each as it will stand

**No commit of the range has a fault in the checker, and every test at commit 49 is green.** One wrong number in a ledger line
of 49 is to mend. Laid as `arc/sc27` (`12bbcdd1c`) over `af6a10b` (43); its freshly written generated files are there.

## Faults

| commit | what | cause | change of the plan |
|---|---|---|---|
| 49 `4a5cdf262` | `docs/specs/code-debt-cleanup.md`, R32, says P-grade **42**, in the table and under the heading ("in `promptpotter/**/*.py`"). That path has 41 matching lines, at every commit from 42 to 49. **A slip of the end state too**, in words only. | The 42nd line is `promptpotter/connectors/CLAUDE.md:19`: the count was taken over all of `promptpotter/`. | In 49, keep `41` in both lines (as `check3` had it), or say the probe reads all of `promptpotter/`. |

`faults.json` is empty (`{}`): the checker found nothing, and this one was found by reading.

## Passing states

| place | commit | laid as | checker |
|---|---|---|---|
| 44 | `71d926aa4` | `cc1d3c4ad` | ok, 114 s |
| 45 | `494f59026` | `8340cb889` | ok, 582 s |
| 46 | `d9bb05879` | `118e0007e` | ok, 78 s |
| 47 | `a4dc3572a` | `981ae25ac` | ok, 59 s |
| 48 | `10a55e425` | `f6e7f18f9` | ok, 67 s |
| 49 | `4a5cdf262` | `12bbcdd1c` | ok, 448 s, with the offline legs and the journeys |

- 44 to 48 as laid differ from the series in generated files and the ledger's ceilings alone. 49 as laid has the planned tree, byte for byte (`716a02b09`).
- The script ran as pushed, its new part (legs and journeys) included: nothing to mend in it.

## Tests at commit 49

- `pytest` green (40 s) and `vitest` green (14 tests in 7 files): run in a second worktree at `4a5cdf262` while the checker ran.
- `offline-run` and `journeys` green: run by the checker at 49, not again.

## What is new against `check3`

- Compared by each commit's own added and removed lines, generated files left out: 44, 46, 47 and 48 have none new. What `range-diff` shows in 44 and 46 is context that earlier commits moved.
- 45: R15 goes from 3 rows to 1 (it was left at 3). True: one row stands under the heading at 45. 49 takes that last row out, which is its own change, not a mend.
- 49: R32 goes from 9 rows to 8, true (8 stand), and P-scorer 0, P-kinds 3, P-readers 0 are true; P-grade is the fault above. The two R37 rows and the R18 wording now come from earlier commits.
- 49 no longer moves the `package_lines` ceiling; the ledger's `--check` passes there.

## Messages to mend

None. No message of 44 to 49 changed since `check3`, so none was read again line by line against the code.

## Beside the range

- Ledger, R18: from commit 7 (`ef1de1d`) to 48 the text says "1 row stands" and no row does, since 7 takes the last one out. 49 sets it right. To mend: "0 rows" in 7. Words only.
- Not checked: that 49's tree equals `71734a1e9`, which no branch on the remote gave me.
