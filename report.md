# sc1: commits 9 to 14 of the planned series

Checked `origin/regroup/2026-12-25-check` (`f0790afc8`), 9 `c554ed5a4` to 14 `0ab97f18f`. Laid again with fresh generated files: `arc/sc1` (`a8b889f82`).

**The checker finds no fault in any of the six commits. pytest and vitest are green at commit 14. No fault of the end state from the tests.**
By reading: four texts are false at the commit that lays them, one commit holds work of two others, and three pieces are laid only to be replaced. Nothing was mended.

## Checker (ruff, app import, mypy, page types, hook, subject)

| Commit | Laid as | Result |
|---|---|---|
| 9 `c554ed5a4` | `6f3ee618e` | ok |
| 10 `6761026cd` | `d893bb924` | ok |
| 11 `cc09e4f60` | `1e514258a` | ok |
| 12 `ae25fd49d` | `3fc978127` | ok |
| 13 `0a89d41de` | `c74c302a8` | ok |
| 14 `0ab97f18f` | `a8b889f82` | ok |

Beside the generated files and the ledger's ceilings, `arc/sc1` at 14 has the series' own text. `faults.json` is empty.

## Faults found by reading

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 9 | `docs/developer/stable-api.md`, the evaluator example: `clamp(acc)`; no binding `acc` exists | the old `scoring:` example was carried over; 46 corrects it | move 46's two example lines (`fitness:`, `objective:`) to 9 |
| 9 | `domain/scoring.py` names `compiler.py::reads_right`; 9 itself renames it `_reads_right` | the docstring missed the rename; 46 corrects it | move 46's one line to 9 |
| 13 | `code-debt-cleanup.md` § R33 lists as levers `paired_election.crown` and `l1_generate.{transcript_rounds, transcript_chars}`; at 13 the manifest declares neither | text of the end state: the transcript levers come with 17, `crown` with 26 | 13 lists `next_parent`, `epsilon`, `stops_on`; 17 adds the transcript pair; 26 adds `crown` |
| 13 | same section: "ln12: a narrowing names a declared node" | it tells of 26's refusal | move the clause to 26 |

Smaller, in 9 and still there at 47: `code-debt-cleanup.md` points to `.scratch/sequence-2026-12-09/sequence-v5.md`, which is not in the repository. Drop the pointer.

## Belongs to another commit's subject

- **10 carries test-harness work** its message does not name: the CI `timeout-minutes` (`ci.yml`), and in `scripts/offline_run.py` the terminal legs' bound (`TERMINAL_WAIT_S`) and the call labels (`_call_labels`, `DerivedCanon.whole`). Move the timeouts and the bound to 47, which rewrites the bound anyway, and the labels to 35, which edits them. 14 and 27 edit one `derived_files(...)` call whose arguments the labels change: those lines follow. Not tried.

## Passing states

Added lines over 25 characters that stand nowhere at 47: 9: 654, 10: 44, 11: 163, 12: 94, 13: 126, 14: 174. Thirteen hunks hold ten or more. Smaller hunks were read for the same question, though not each judged.

Laid only to be replaced:
1. **11 to 12, `unbound_grading` and `defaults_grading`** (compiler, `landing.py`, `offline_run.py`, `tests/factories.py`): 11 adds both, 12 removes both, since 12 hands `knob_text_reads` the config. Plan: 11 gives it the config from the start and builds the grading inside.
2. **14 to 18, the money types**: 18 takes out 101 lines 14 laid, 30 in `spend_book.py` and 20 in `spend.py`. `_uncounted` and `_unknown` come with 14 and go with 18; `Budget.less` changes its answer for an unknown count. Plan: move 18's `spend.py` types and `spend_book.py`'s unknown-count path to 14, and leave 18 the bill's label and the served figure. This is the largest cure here and needs a trial.
3. **12 to 22, `derived_awaiting`** (`read_model.py`): 12 adds it as a second function beside `derived`; 22 folds it in as `awaits=` and `replies=`. Plan: 12 adds the two arguments to `derived`.

The thirteen large hunks:
- 9, five in `compiler.py`, one in `evaluator.py`, one in `fitness_fold.py`: grew later (judges out in 12, pair rows in 11, folds in 16, printing in 41).
- 10 `read_params.py` (`enveloped`, 19), 11 `node_context.py` (references, 29), 12 `replies.py` (38 holds, 44 re-asks): grew later.
- 13, three `promptpotter-self` tables (`multistep-gen`, `multistep-wide`, `trec`): 13 drops `kind: seat` from their rows and 40 deletes the tables. 13 needs the edit, as its parser refuses the key. Keep it.

Later `fix:` commits on lines of this range: 42 takes out 114 lines (mostly `measurement_log.py`, `mask/load.py` and `bench/resume.py`), 44 takes out 50, 45 three, 43 none. Two deserve a look:
- `draft_patch.py`: 9 marks a laid part confirmed, and a part later dropped stays confirmed until 42. Move 42's three lines to 9, if `None` can already drop a part there (not tried).
- `replies.py`: 12 writes the grader's send, 44 rewrites its failure handling. 44's text uses 14's and 38's send counts, so it cannot stand at 12. Keep.

## Messages

All six subjects say what their diffs do, and I found no false line in a body. Two leave out something a reader would look for:
- 10, if the harness work stays: add "The offline check names each call by what it is, and a hung terminal leg ends by name."
- 13: add "A resume whose panel no longer holds a drawn row is refused, naming the row."

The changelog's upgrade steps are numbered as at the end, so the list has gaps: step 3 comes with 11, step 4 with 12, step 6 with 23. Plan: number each commit's list as it stands, or accept the gaps.

## Tests at commit 14 (`a8b889f82`)

`gate.py --only pytest`: green, 49.8 s. `gate.py --only vitest`: green, 3.2 s (6 test files). No red test to explain. The offline run was not asked for and was not run.
