# sc14: commits 1 to 9 of the third laying

Series `origin/regroup/2026-12-25-check3` (`9259b9007`). Checker ran unmended, 30 to 57 s a commit; laid again on `arc/sc14` (`5a700932e`).
**Eight of nine commits are clean** on ruff, import, build scripts, page types, mypy, hook and subject. One has a fault, by the checker; one more was found by reading.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 9 `eeaf151de` | `ruff moved`: `application/jobs/registry.py` imports `itertools.count` and never uses it | 9 takes out its one use (`free_heads`' `next(i for i in count() …)`); the import line goes only in 20 (`794bc368f`) | the deletion of `from itertools import count` goes from 20 to 9 |
| 8 `eaeed6fc0` | `scoring/judges/CLAUDE.md` cites `compiler.py::derived_range`, which is not there yet (no check caught it) | the name arrives in 10 (`d73e427ce`); at 8 the function is still `matchers.py::fitness_scale_of` | in 8 the sentence keeps "by `matchers.py::fitness_scale_of`"; the change to `derived_range` goes from 8 to 10 |

## Tests at commit 9 (on the freshly laid `5a700932e`)

`pytest` green, `vitest` green (6 files, 13 tests). No red test, so none stands early or late.

## Passing states (none breaks a check)

- **Words of a state before, 1 to 6:** the ledger row "A step reads today's path constants and a live process" speaks of `maintenance/steps.py`, which 1 deletes; the row goes in 7. Move its deletion from 7 to 1.
- **The same, 1 to 14:** the ledger rows "A hold's id spells its ledger's place" and "A campaign's delete leaves its hold on the book" cite `steps.py::_place_spellings` and `::_wipe_campaigns`; they go in 15 (`58a982089`). Take the two citations out in 1.
- **The same, 1 to 9:** the docstring in `formula/matchers.py` (`_parsed`, from 4 on `parsed_formula`) ends "so a landing step names the file it read"; no step is left after 1. It goes in 10. Cut the clause in 1.
- **Told late:** `cell_hop` and `overlay_refusals` change for connector plugins in 3, `cell_terms` and `reported_keys` in 8; the changelog's "Connector plugins" line stands only from 33 (`82bf01e97`). Move each clause to its commit. At 8 the changelog says only that the field `cell_terms` is gone, not that it is now `cell_bindings`.
- Commit 6 is new and was read whole: it fits its subject, every name it uses exists there, and "Run bounds", `held-out` and the page's button are all in place.
- The other new hunks in 1 to 9 belong where they lie. The `gsm8k_match` currency fix left 4 and arrives with 10, and 4's changelog no longer names it.

## One thing the end state does not say

**A formula that mixes two matchers which want different reply forms ran in v0.9.2 and is refused from 4 on**, at the end state too (`matchers.py::one_reading`, `::reply_form`).
Run against both trees: `(label_match(…) + gsm8k_match(…)) / 2` compiled in v0.9.2; at 4 it is refused with "2 different answer spans of one reply". `label_match` with `em_match` still compiles at 4 but is refused at its reply form.
It is deliberate in the code. No message, changelog line or list line tells it. Not tested at the end state, only read there.

## Messages to mend

- **2:** it also ends the refund an account got when a landing deleted a run cut off at its start; the message is silent. Add: "A landing that deletes a run cut off at its start no longer refunds what it billed."
- **4:** add: "A formula whose matchers want different reply forms is refused."
- **7:** "outside the model's own range" reads as if ranges ship; no shipped row states one. Say: "A model call outside a range your model catalogue states is refused before it is sent, and a setting …" (the rest stays).
- 1, 3, 5, 6, 8 and 9: every line is true at its commit.

## List lines to mend (`series-list.md`)

- **1:** `reset` goes here, not in 2. With it goes clearing one account's runs alone: `reset` cleared one account unless told `--all-tenants`; `land-data --reset` clears all. Say: "an update rewrites no old run: all load, or it stops and names the file; `reset` is gone, `land-data --reset` clears every account's runs"
- **2:** then drop "replaces `reset`". Say: "`land-data --reset` says first what goes and sets unknown files aside; on a server, an update copies the data folder before changing it"
- **4:** say: "a formula can average, take lists and read JSON fields, but not mix two matchers that want different reply forms; matcher plugins register anew"
- 3, 5, 6, 7, 8 and 9: true against the diff and v0.9.2.
