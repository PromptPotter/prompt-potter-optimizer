# sc19: commits 36 to 41 of the third laying

Series `9259b9007` over `60157bdea`. Checked tip: `arc/sc19` = `a4fc8a2da`. Nothing was mended by hand.

## Faults of the checker

**None.** `faults.json` is `{}`. ruff, the import of the app, the page's types, mypy, the hook and the subject are green on all six.
The checker script ran unmended, its newest part (served values by each commit's own gate) included.

| # | commit | checker |
|---|---|---|
| 36 | `22848c597` | ok, 153 s |
| 37 | `133ac545a` | ok, 122 s |
| 38 | `0fc6b8261` | ok, 104 s |
| 39 | `3c0ee4c68` | ok, 105 s (the same change as in the second laying) |
| 40 | `78cbfa5cc` | ok, 86 s |
| 41 | `172e2f9e6` | ok, 123 s |

## Tests at commit 41 (the checker's tree)

`gate.py --only pytest` green, 55.8 s. `gate.py --only vitest` green, 14 tests in 7 files. No red test, so no fault of the end state shows here.
Not run: the whole offline run and equals-main, which the brief does not ask for.

## Found by reading: text that is not true at its commit

| # | what | cause | change of the plan |
|---|---|---|---|
| 37 | `docs/specs/code-debt-cleanup.md:696` still lists `SourceKind.extra` is per kind as owed, though 37 does exactly that | `source_extra` moved from 38 to 37 in this laying, and its ledger hunk stayed in 38 | the deletion of that two-line row goes from 38 to 37 |
| 22 to 41 | the comment at `webapp/lib/hooks/useIngestFlow.ts:427` names `commands.ts::acked`, which 22 (`aae079a`) removed | the comment's hunk now lies in 42 (in the second laying it lay in 41) | that one line goes from 42 to 22 |

Both are text only; nothing runs wrong. Named and left alone: `dashboard-pipeline.css:114` says `maxCols` until 42 cures it.
That line was already stale in v0.9.2, so no commit of the series makes it wrong.

## Passing states (laid here, replaced later)

- 36 adds the CHANGELOG line "A run with no task stated is refused before anything is bought"; 38 folds it into "More is refused before
  anything is bought". It is true at 36. No change needed.
- 41 rewrites `application/mask/divergence.py::_key`, and 42 deletes it. 41 needs it, since 41 stops using `scoreboard_rank_key` there.
  No change needed.

## New hunks, read

36, 37, 38, 40 and 41 differ from the second laying and were read; generated files were not. Beyond the rows above each fits its subject, and
the names I looked up exist at their commit. No name of the landing's refund code is left at 37. In 40 the code and
data are the same; only a message sentence and one line of `benchmarks.md` changed.

## Messages to mend

The changed line of 36 is true. The changed line of 40 is not quite: the three sizes seat 36 of the 39 tasks (`debug` 3, `screen` 21,
`confirm` 12). `house-log-triage`, `house-parcel-class` and `house-ticket-priority` are seated by none of them. Instead:

> They draw on 36 of 39 new small tasks whose rules no prompt states, so a better prompt shows for little money.

## The list's last column

36, 38, 40 and 41 (changed text) are true against the diff and v0.9.2; 39's text did not change. One line to mend, 37, "inside only":
v0.9.2 asks for the `benchmarks` extra on every Hugging Face source, and 37 no longer asks it where the source names one raw file. Instead:

> inside only, but a Hugging Face dataset read from one raw file no longer asks for the `benchmarks` extra
