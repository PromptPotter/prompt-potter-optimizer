# sc12: commits 37 to 40 of the second laying

Checked: `7a586200c`, `98e2042dc`, `38f141cf5`, `e481d0de3`. Laid anew on `arc/sc12` (`c636ba10e`). Nothing was mended by hand.

**One fault, in one generated file, in 37, 38 and 39. Commit 40 is clean. No text has to move for any of the four to stand.** Import, ruff, mypy, the other generators and the subjects are green on all four.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 37 | `page types`, and the hook's `tsc` with it: `served-values.generated.ts` lacks `RunStanding.lift` | Commit 40 deletes `RunStanding.lift`, but the series carries the end's served values from 29 on. The checker tries only versions within six commits, and none of those has `lift` | lay `served-values/37-38-39.ts` (beside this report) in 37 |
| 38 | the same | follows from 37 | the same file, unchanged |
| 39 | the same | follows from 37 | the same file, unchanged |

- **Proof.** I ran each commit's own generator (`gate.py --only served-values,offline-run`) on the trees of `arc/sc12`. It wrote one identical file at 37, 38 and 39, and `tsc` is green on each with it. The check itself reads red there only because it had to rewrite the file.
- **Commit 40** passes with the version the checker trimmed, but that is not what the commit serves: its generator writes `served-values/40.ts` (+23 −8 lines), also green under `tsc`. Take that one.
- **Do not take `served-values.generated.ts` from `arc/sc12`** for any of the four. Its other generated files are fresh.
- 29 to 36 carry the end's file too, and `lift` is in their types: other ranges, not run here.

## Tests at commit 40

`pytest` green (53 s), `vitest` green (3 s). No red test. Not run: the full gate and `equals-main`, which the brief does not ask for.

## Passing states

No hunk has ten or more lines that are gone at 47: 37 has 26 such lines in all, 38 has 3, 39 none, 40 has 14. All but these are growth, a changelog or ledger line reworded, or a call whose arguments grew.

- **37, replaced by 43:** `CampaignStore.unreported_usd` is born in 37 and gone in 43, and `CampaignShare.spent` returns a pair in 37 that 43 turns into a named `.admitted`. Avoided by laying 43's shape of the two in 37 (`money_admit.py`, `campaign_store.py`, `spend_book.py::spend_counts`, two lines of `test_money_admit.py`). Small; I would leave it.
- **37, reshaped by 43:** `replies.py::_asked` answers failure words or `""`, then words or `None`. This is 43's own subject (a judge that is gone stops the run): fine.
- **40, replaced by 41:** `mask/divergence.py::_key` and `mask_reading` rank by the `fitness` level, and `mask-projection.md` says so; 41 ranks by the part the election reads and rewrites the doc line. Avoided by leaving both files and the doc line to 41, if 40 can keep `scoreboard_rank_key` until then. It deletes that function, so I would leave this too.
- **40, then 41:** `fitness_fold.py::_part_level` becomes the public `part_level`: growth.
- No test and no comment laid in the range is there only to be corrected, but for the doc line above.

## In another commit's subject

- **37, to 2** (`27e88cba`): the landing's refund of a torn mint goes (`landing.py` −59, its test −26). `billed_under` in `account_spend.py` goes with it. The message of 37 does not name it.
- **37, to 36:** `source_extra` moves to `dataset_hub.py` and `BankLoader.source` goes (`loaders.py`, `startability.py`, `dataset_source.py`). Nothing of it is about spend.
- **38, to 39 (a choice):** the 400-row bench of a seat (`MAX_SEAT_BENCH_ROWS`) is about a run's size, not a preview. The body of 38 does name it, so it may stay.
- **40, to 46:** the `roadmap.md` hunks drop #100 and #102, both shipped in v0.9.2, and reword the box landing.
- **40, to 41:** two comments of the page (`dashboard-pipeline.css`, `useIngestFlow.ts`), stale since before the series.

## Messages

- **37, 38, 40:** subject and body are true at their commit.
- **39, body, second line:** 36 of the 39 tasks are seated; `house-log-triage`, `house-parcel-class` and `house-ticket-priority` are in no member. Instead: "They draw on 39 small tasks whose rules no prompt states, so a better prompt shows for little money."
- **39, `docs/research/benchmarks.md`:** "What the parent already gets right … so it left" tells of a part of potter's prompts a text search finds in no commit of the series nor in v0.9.2. "so potter has none" would be true. It stands at 47 too, so it is the end's text, not the plan's.

## The list's last column

| # | True? | Wording |
|---|---|---|
| 37 | **Misleading.** In v0.9.2 a run's calls already waited for the ones out under its own cap. New are the smaller hold, and the wait under an outer run's cap and the coupon | "a call reserves what its own prompt can cost, so a small cap runs more samples at once; self-optimization no longer stops with budget left" |
| 38 | True. `--preview` itself is new since v0.9.2 (commit 20) | keep |
| 39 | True but for "39", and it leaves out what is noticed first: the nine old names are gone, and it needs a source checkout | "from a source checkout, self-optimization starts as `debug`, `screen` or `confirm`, on small tasks of its own; the nine earlier members are gone" |
| 40 | True. It leaves out the first line a user reads, on the page as well | "the terminal prints the page's words and numbers, and a run's lead line gives the lift measured against the original, not its steps added up" |

## To look at, no fault of the plan

- `CHANGELOG.md` (line laid in 37) says a `dataset.yaml` with an "empty section" is refused. The file's reader (`dataset_access.py::definition_layer`) takes an empty `campaign`, `pipeline`, `source` or `panel`, at 37 and at 47 alike, and refuses only `card: {}`. I did not try a whole start, which may refuse later.
- How I read: 38 and 39 (without the generated task sets) whole; of 37 and 40 the docs, the changelog, every added docstring and comment, and the hunks named above, not every line of code.
