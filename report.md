# sc30: commits 19 to 24 of `regroup/2026-12-25-check6` (`cd6c697f3`)

**No fault in the range. No change of the plan is needed for 19 to 24.** One remark on the end state, below.
The checked commits with their freshly written generated files: `arc/sc30` (`39f38f5d1`). The checker ran as it stands, unmended.

## Checker

| # | commit | laid as | result | time |
|---|---|---|---|---|
| 19 | `9132a8dcc` | `9d2573a1f` | ok | 69 s |
| 20 | `182f18cd1` | `72b8c40bb` | ok | 52 s |
| 21 | `01bd10cd6` | `b2ef53fb9` | ok, served values off its own offline run | 554 s |
| 22 | `ef114513f` | `ac397a56e` | ok | 103 s |
| 23 | `2ffaec065` | `5eb9a41e1` | ok | 98 s |
| 24 | `5ff54c365` | `39f38f5d1` | ok, with offline legs and journeys | 559 s |

Table of faults: empty (`faults.json` is `{}`).

## Tests at 24

- `pytest`: green (54 s). `vitest`: green (7 files, 14 tests).
- `offline-run`, `journeys`: green inside the checker at 24, not run again.

## New since check5

Only 21 and 23 changed in this range; 19, 20, 22 and 24 are the same patches. 13 and 15, which the range stands on, were read too.

- 21 (`typed_shares`, `asked_alone`, `as_patch`): belongs to the subject, every name exists there, no `roots_lay` is left. No code line of it is replaced later.
- 23 (the digest in `FileMark`, the storage page's working copies): belongs there, no reader of the old `last` is left. None of its new lines is replaced later.

**Passing states: none to mend.** 42 extends two docstrings of 21 (`mint.py::typed_shares`, `layer_fold.py::fold_layers`) with what 42 itself brings (`ConfigLayers.addressed`, the refusal under `as_patch`); each is true at its own commit. `package_lines` moves at each commit, as it must.
Outside the range: 35 rewrites three lines of `offline_run.py::capping` that 13 brings. Seen by text only, not judged here.

## Messages to mend

None. The changed lines of 21 (whose a typed node is, a refused root asked again) and of 23 (line end, digest, storage page) are true at their commits, and so is 23's changelog line.

## A remark on the end state (no fault of the series)

**A node setting typed for a whole start can be dropped without a word.** Where the start names an optimizer and every root's own patch names another, `typed_shares` gives the node to no root and refuses nothing.
Probed by calling the function at 24 and at 50, same answer: the act names `potter` and sets `l1_generate`, the roots run `gepa` and `capo`; both roots come back without the node. With no optimizer named by the act, the same node is refused by name.
21's message still holds to the letter ("goes to the roots that run the optimizer it names"). Not probed through the CLI, the API or the page, so a door may refuse it earlier.
If it is to be refused: a refusal in `typed_shares` where the named optimizer is run by no root, laid in 21. That is new code, so it is the orchestrator's call.
