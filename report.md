# sc17: commits 22 to 28 of the third laying

**All seven commits stand on their own: the checker found no fault. Reading found one fault of the plan, in a specs page: commit 23 lays ledger text that is true only from 38 and 48 on.**

Series `origin/regroup/2026-12-25-check3` (`9259b9007`). Laid again as `arc/sc17` (`c746d4c34`), with fresh generated files.

## Checker

| # | Series | Laid | Result |
|---:|---|---|---|
| 22 | `aae079a8f` | `05a0e5185` | ok |
| 23 | `8541e3550` | `006f25828` | ok |
| 24 | `1d0bed8cc` | `2262bfe2b` | ok |
| 25 | `50441c4a2` | `9ee984a89` | ok |
| 26 | `93196c11f` | `80d9dc037` | ok |
| 27 | `f30c50edc` | `715ed723d` | ok |
| 28 | `a7411bd3f` | `c746d4c34` | ok |

Each passed ruff, import, mypy, page types, served values off its own offline run, hook and subject. The script ran unmended.
Laid and series trees differ only in generated files and the rebaselined counts of `scripts/complexity_ledger.py`.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 23 | § R37 of `docs/specs/code-debt-cleanup.md` credits "mo1: the book files an inner run's spend on its spawner's ledger as each bill lands, so an outer round's close folds no inner ledger" and "a book reads its own hold tree with no job's liveness asked, and its room once per line landed" | the code comes in 38: `money_fold.py::Filed.nested`, `wallet_store.py::folded`, `spend_book.py`'s `fitted` are absent at 23 and at 37 | move both clauses, and `mo1` in the R37 table row, from 23 to 38 |
| 23 | the same section and its table row say "2 rows", and no row stands under the heading until 48 | the two rs2 rows ("The money book's checkpoint is its whole state", "A `derived` caller signs by hand…") are laid in 48 | move both rows from 48 to 23: what they name (`MoneyFold`, `_Bills`, `CHECKPOINT_EVERY_SHARE`, the callers' own `sig=`) stands there |

Commit 26 edits the same row and paragraph (adds `sp3`), so its context follows the first change. No code or test is touched.
Not placed: the paragraph's "one decision fits its field once". I found no commit of the range that brings it.

## New hunks since the second laying

Read whole for 22 to 28. Besides the R37 text:

- 22: the "tools and prompts" docstring now comes before it; right.
- 23: the message's new line is true: `domain_any_maps` is 50 at 22 and 51 at 23, in the laid commits too.
- 24, 28: changed context only.
- 25, 26: the README sentence that a panel seat is graded by its own dataset's evaluator moved to 26, which makes it true; right.
- 26: R37 gains `sp3`, true there. Message line 2 is true (`crown` joins the levers with a menu of three texts; `refuse_off_lever`), and so is line 3.
- 27: `object_share` exists from before the range, and 27 only moves its caller; right.

## Messages

- 24, a wish, no fault: "a release installs their clients" can be read as the PyPI release, where the extra is needed. Proposed:
  "`TRACE_VIEWERS` names the viewers, and nothing is sent until it does; a server's release build then installs their clients."
- The others hold: 22, 23, 25 (eight datasets counted), 26, 27 (cap of 40 is `bank.py::_MAX_PROPOSED_ANSWERS`), 28.

## List lines (`series-list.md`)

Texts changed for 23, 24 and 28, read against the diff and v0.9.2: all three are true, nothing to mend.

- 23: v0.9.2 surveys every campaign's rounds in each new process, and already has the deferred model build that 23 puts under a lock.
- 24: v0.9.2 sends no trace anywhere.
- 28: v0.9.2 shows `**TRUE**` and `#### 42` as examples.

## Tests at commit 28 (`c746d4c34`)

`gate.py --only pytest`: green. `gate.py --only vitest`: green, 14 tests in 7 files. No red test. The gate's pytest leaves `tests/journeys` out by design; the journeys were not run.
