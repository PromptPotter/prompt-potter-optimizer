# rs2: an old account costs a server and a start no more than a young one

Base `b4a9d5fb0e6723bb61cf197fef994ac19de9d2f8`, `arc/rs2` at `7f88a306b`; origin/main is of `Fri Dec 18 12:00:05 2026 +0100`.

1. **Fixed** `2de57b8`: a finished ledger's checkpoints are filed as its tail leaves memory, so the walk after a code move leaves each with its own.
2. **Fixed** `2de57b8`: an answer is kept by its own weight while its ledger's signature stands, the ledger held or not.
3. **Fixed at the atom, root filed as a row** `9fa301d`: `Fraction` is an atom; a file is filed again once 1/16 of it is new, never under 500 lines.
4. **Fixed** `aaf0fd6`: `admit_alone` reads the book and files its checkpoint before the gate; the decision stands on money read under it.
5. **Fixed** `9d117ed`, moved to a placed file by `d1656ae` (`9d117ed` alone fails `layering`): `EarnedRounds` states each closed round's lifts and texts in its ledger's checkpoint. No setting, no lookback limit. `fork_chain` walks mints alone.

**What an answer weighs:** 0.3 to 11 KB (index 5, facts 11, wiring 4), about 35 KB a ledger. **What bounds them:** the one 64 MB `_KEPT` weight, folds and answers together; one file weighs at most 16 MB of it.

| Probe (offline, CPU) | base (red) | tip (green) |
|---|---|---|
| 1, 2: listing after the warm, 60 campaigns, 76 MB | 10-13 s, 315,882 lines, 273 checkpoints read back | 1.2-1.6 s, 0 lines, 0 back |
| 2: live L4 page after one more line, 35 inner ledgers, 88 MB | 109,271 lines, 12 cold, 0.41-0.58 s | 1 line, 0.07-0.09 s |
| 3: 4,500 sends on a 40,000-bill book | 18 freezes over 0.3 s, 23.7 s in all | 2, 12.4 s |
| 4: gate held on that book, cold / checkpointed | 9.69 s / 1.58 s | 0.00 s / 0.00 s |
| 5: a start's survey, 102 campaigns, 34 forks, 25 rewound | 57.7 s, +341 MB, digest `80ba99381d9b` | cold 3.0 s; warmed 0.53 s, +22 MB, same digest |

- Listing and page digests equal base's. Finding 5 also agrees on 26 campaigns (8 forks, 6 rewound, 6 blocks off 75 readings): `5bfd67c89175` at both. The labs are copies of the `crossed` legs, with forks and re-entries written by hand.
- 5's base column does not time the partition reads; the tip's warmed figure does.
- **One difference in 5:** a ledger broken only in a line of a kind mining does not read no longer drops its campaign's blocks.
- After an upgrade with no server on the home, each start folds the old ledgers cold (3.0 s for 187 MB) until something files them.
- **Gate:** `--py --web --against b4a9d5fb0`: 32 checks green, every leg UNMOVED. `offline_run.py --digests`: the same six at base and tip; no digest moved.
- **Size:** `promptpotter tests webapp` +405 -200 (by commit: +213 -113, +29 -17, +11 -4, +168 -77, +105 -110). `test_lines` 16825 and `test_facts` 230, unmoved; no test added. `package_lines` 111188 to 111393, reasons in the commit bodies.
- **Shared defs touched:** `cycle_state.py`: `_index_of`, `CYCLE_INDEX`, new `STANDING_BUDGET`; `hierarchy_subtree.py::line_retired`. `CHANGELOG.md`: one line.
- **Same shape found:** `request_jobs`, `FileUnreadableError` (both rows below).

## Rows to file

- **The book's checkpoint is still its whole state.** `money_fold.py::MoneyFold` (`_host_billed`, `_parts`, `_replays`) and `account_spend.py::_Bills` grow with the book, so each filing freezes the loop about 17 us a bill: 0.68 s at 40,000, about 2.3 s at 136,000 (extrapolated), once per 1/16 of new lines. Root: bills filed in parts, the head naming them.
- **`admission.py:176::request_jobs` reads the book under the gate in a cold process.** Finding 4 named only `admit_alone`; `ChargeBook.ready()` before its gate is the same edit.
- **A refused fold's checkpoint never loads back.** `shared/errors.py:649::FileUnreadableError` does not unpickle (`TypeError`: missing `path` and `reason`), so a broken ledger is refolded at every cold read, and a fork cut past its fault raises `TypeError` out of `read_model.py::_cut` in place of the refusal. Same at base. Fix: a `__reduce__` on the error.
- **`derived` callers passing their own `sig`** sign by hand what `read_fold` signs by the file; each could drop it.
