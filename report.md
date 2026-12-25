# sc7: commits 1 to 8 of the planned series, second laying

Read at `040ed82a7`. **The checker finds no fault in any of the eight** (ruff, import, mypy, page types, hook, subject): `faults.json` is empty. Laid again with their generated files on `arc/sc7` (`2bab138ad`). **The test suite finds one: a test is red from commit 4 to commit 8.** No fault of the end state was found.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 4 (red in 4 to 8) | `tests/rules/test_scoring_formula.py::test_a_revision_moves_its_graders_id_and_nothing_else`: `gsm8k_match` reads `auto_8e1bb3a5`, the test says `auto_2b67a27b` | Commit 4 lays the currency sign fix and with it `revision=3` (was 2); the test still holds revision 2's literals, and goes only in commit 9 | Move the fix from 4 to 9: `GSM8K_ANSWER_RE` and its two readers in `shared/answer_text.py`, `revision=3` in `matchers.py`, the CHANGELOG line. It is a fix inside a `refactor` commit anyway |

Or keep the fix in 4 and change two literals of the test there: `auto_8e1bb3a5`, and `"gsm8k_match": 3` in the assertion on `both`. Both cures were tried on commit 8 in a scratch tree, on that one test file: green. The red was seen at commits 4 and 8; at 5 and 6 the id was read, and it is the wrong one there too; 7 holds the same two texts.

## Tests at commit 8

- `pytest`: 164 passed, 1 failed (the one above: code that stands too early for its test).
- `vitest`: green.

## Passing states

Lines longer than 25 characters, added here and nowhere in commit 47: 54, 17, 69, 114, 30, 42, 369, 49 for commits 1 to 8. A hunk is git's default, three lines of context. Commits 1, 2, 5 and 6 have none with ten or more such lines.

**Laid only to be replaced:**

| Laid in | Hunks (lines gone / added) | Replaced in | How the plan avoids it |
|---|---|---|---|
| 4 | `formula/functions.py` (33/66), `formula/matchers.py` -537 (21/27) | 7: the flat `Function` with `gold`, `grades`, `answer`…, `_matcher` and `_GOLD_CONTRACT` become `AnswerContract` | Lay `AnswerContract` in 4 at once: its class, the rows' `contract=`, `contract_rows`, `contracts`, from 7 to 4. 73 of commit 4's 114 lines go in 7 |
| 7 | `bench/node_context.py` (19/20), `pipeline_resolve.py` (11/17), `formula/compiler.py` three hunks (50/62, 12/21, 10/10), `formula/matchers.py` two hunks (19/76, 20/49), `domain/cell_bindings.py` (37/74) | 9: `_lock_criterion`, `pending_dials`, `scoring_contract_rows`, `unit_of`, `derived_range` and `two_valued_names` are gone; 298 of commit 7's 369 lines | Leave v0.9.2's dial lock and unit rule standing until 9, so 7 holds the table of names alone; or fold 7 into 9 |
| 7 | `judges/registry.py` two hunks (13/14, 11/11): `judge_bindings`, `JudgeSend`, `judge_sends` | 12, which takes the judge registry out; 52 lines | Leave the judges in `scoring/evaluators.py` until 12 |

**Grew later as a feature grows, fine:** 3 `inner/spawn.py` (10/22; 25 and 32 widen the arm's door), 4 `formula/compiler.py` (12/48; the grammar, widened in 7 and 9), 8 `jobs/reaper.py` (13/24) and `store/io.py` (18/120; both widened in 19).

**Smaller, the same kind:** commit 1 rewords the `reset` command (its help, a new refusal `landed_on_another_key`, rows of `test_landing.py`), and commit 2 deletes that command. Move the deletion of `reset` from 2 to 1. 42 of commit 1's 54 lines go in 2; the rest of them is wording of the same doc paragraphs.

## What belongs to another commit

- **5 → 12:** the judge legs of the offline run (`SHIPPED_JUDGES`, `--every-judge`, `--varied-grades`, `--varied-answers`, `--varied-traces`, `--graded-fitness`; `offline_run.py`, `offline_world.py`, `served_leg.py`, `metering.py`, two rows of `offline-run.md`). They have nothing to do with a split and are over half of what commit 5 adds; 12 rewrites 20 of their lines.
- **6 → 9:** `EXPORT_ARTIFACT_VERSION = 11` and its two CHANGELOG lines. The export's model is the same in 5, 6 and 8, and first changes in 9.
- **3 → 8:** the `roadmap.md` line on R03 (8 closes R03 in the ledger). The R27 line beside it is no matter of commit 3 either: the code it tells of is in the base.
- **12 → 4:** the CHANGELOG line that matcher plugins register under `promptpotter.functions`. The group is renamed in 4, and nothing says so until later.
- **2, not wrong but unsaid:** the event stream drops its `landing` cursor and resumes on `since` alone. It follows from commit 1; its CHANGELOG line comes only after this range. Move it here.

## Messages to mend

- **2, body, second line is false:** a refusal before the stop prints no way back, and one after it starts the old services again (`update.sh::refuse`). Say: "`update.sh` copies the data root before a landing that changes it; a refused upgrade leaves the old release running, and a failed one prints the way back."
- **6:** the subject tells of three files of 79 (`data_root.py`, `dataset_access.py`, `measurement_archive.py`). Most of the rest hands the data root to the price lists and model cards. Add to the body: "Prices and model cards are read from the data root handed in, never from one set for the process."
- **7, subject:** it reads as a new ability, and is none (below). Say: `refactor(scoring): every name a formula reads is a row of one table`.
- **8, body, add:** "A slow provider no longer lowers how many runs the machine admits." `resolve_run_capacity` goes here, and neither the message nor the CHANGELOG says so.
- 1, 3, 4 and 5: true as they stand (4's body still holds if the fix moves).

## The list's last column

| # | Now | Mend |
|---:|---|---|
| 1, 3 | true | none |
| 2 | the copy is made on a server alone; `reset` is gone | `land-data --reset` replaces `reset` and says first what goes; on a server, an update copies the data folder before changing it |
| 4 | arithmetic and matching were there in v0.9.2 | a formula can also average, take lists and read a JSON answer's fields; matcher plugins register under a new name |
| 5 | v0.9.2's bench rows were unseen too; nothing reads the new ones | a dataset can set validation rows aside, which nothing reads yet; with a demo pool, its held-out and demo rows change once |
| 6 | true only where your own catalogue states a range; the shipped one states none | a sampling setting outside the range your own model catalogue states is refused before the call, by name |
| 7 | not new: v0.9.2's formulas read cost, latency, tokens and the answer | inside only, but for plugins and API users: `cell_terms` is now `cell_bindings` |
| 8 | true, not whole | a run waiting on another starts the moment that one ends, and a slow provider no longer lowers how many runs are admitted |
