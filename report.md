# sc24: commits 22 to 28 of the fifth laying

**No fault in the range.** Series `origin/regroup/2026-12-25-check5` (`acf01950b`) over `60157bdea`; laid again with fresh generated
files on `arc/sc24` (`7f2574ec7`). `origin/main` is `60157bdea`, 2026-12-18. The checker ran as pushed, unmended; its newest part
(legs and journeys at a range's last commit) ran to its end.

## Faults

None; `faults.json` is empty. No change of the plan is asked for.

| place | commit | laid as | checker |
|---|---|---|---|
| 22 | `56392942f` a chat host draws a run's live views | `05fbfc1d9` | ok |
| 23 | `d28eb5751` what a process keeps of its files is capped by size | `11461fb1a` | ok |
| 24 | `4763f1622` a run reaches Langfuse and MLflow | `038b2d6b4` | ok |
| 25 | `84f8cb5d1` eight harder datasets for the 8B solver | `470bfd933` | ok |
| 26 | `f9c6245ea` an inner run is graded as its own dataset is | `9760c957c` | ok |
| 27 | `593901f9d` a dataset may state that its answers are fixed labels | `b46979a69` | ok |
| 28 | `df12f267a` two reply forms ask for the answer in a sentence | `7f2574ec7` | ok |

"ok" is: ruff, the import of the app, the generated files, served values, page types, mypy, the commit hook, the subject.

## Tests at commit 28

- `offline-run` and `journeys`: green, by the checker. It allows one red first pass and does not say which pass was green.
- `pytest`: green (64 s). `vitest`: green (3 s). Both in a worktree of `7f2574ec7`.
- No commit of the range brings an offline leg, so the legs ran at 28 alone. The suites did not run at 22 to 27.

## New since the third laying, read by hand

- **22**: the comment in `useIngestFlow.ts` names `read-cache.ts::reached`. It exists there, and no `commands.ts::acked` is left.
- **23**: the R37 heading and its two rows. `MoneyFold`, `_Bills`, `derived` and `read_fold` all exist, `read_fold` first here, and
  1/16 is `CHECKPOINT_EVERY_SHARE = 16`. The timings in the row (17 µs a bill, 0.68 s) were not measured again.
- **24**: the message's new clause is true: `release-tree.sh` asks `offer-extras`, which adds the viewers' extra where
  `TRACE_VIEWERS` is set.
- **25**: the changelog sentence on the datasets stands on the reworded line. **26**: R37 gains `sp3`, and no longer names `mo1`.
- **27, 28**: only neighbouring changelog lines differ; the change itself is the third laying's.

## Passing states

None that asks for a change. The R37 status line is written at 23 and extended at 26 (`sp3`) and 38 (`mo1`). The changelog's
self-optimization line grows at 25 and again later; the sentence 25 adds is still there at 49.

## Messages to mend

None. Only 24's changed, and it holds.
