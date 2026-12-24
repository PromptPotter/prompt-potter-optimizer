# rg1: a grader's question is asked, paid and graded like every other send

Base `f8de4a29a`; `origin/main` is of Fri Dec 18 12:00:05 2026 +0100. `arc/rg1` holds one commit per defect, then one `chore(generated)` you can drop. All 8 findings fixed.

1 and 2. Fixed, `beea1712e`: each grader sends as soon as its own hold is taken, so no hold waits behind an unsent one. Probe, 3 graders, room as a multiple of one bound. Base: `10x sent 3; 1.5x, 1.0x, 0.6x, 0.1x sent 0, HUNG`. Tip: `10x, 1.5x, 1.0x sent 3; 0.6x sent 2, then SendRefusedError; 0.1x sent 1, then SendRefusedError`.
3. Fixed, `beea1712e`: a grader holds what its wait read and waits again when held out. Base: `HeldOut, sent 0`. Tip: `sent 1`.
4. Fixed, `a6c4b517e` (`turns.py`): the catch-up's grader is asked after its row is taken. Base: 6 of 8 races `crashed … scoring phase stalled: nothing out or to take at query 13/20`. Tip: 8 of 8 finished (6 of them re-run on the final tree).
5. Fixed, `e2a627dd3`: the grade itself collects its asks, and a row is asked again until nothing is owed. Base: `mean 0.000 over 3 of 10`, sent [10, 0]; closed label set `0.000 over 1 of 2`, sent 0. Tip: `0.700 over 10 of 10`, sent [10, 7]; `0.500 over 2 of 2`, sent 1.
6. Fixed, `16b520d47`: a close files, per arm, the grader requests it held no reply to, and re-reads and replays grade without them. Base, 9 replies landing late: an arm goes `0.000 over 11` to `0.450 over 20`, `round_winner: moved`, `resume: diverged`. Tip: nothing moves, `resume: nothing_kept`. It adds the field `RoundClosedRecord.unanswered`, so the landing key moves.
7. Fixed, `3cae93965`: a part with no label is worded by its value, and a row settled without the model names no grader. Base: `KeyError: 'label'`; GEPA `crashed`, potter `adapter_output_owed`. Tip: both finished.
8. Fixed, `238ddf08a`: a labelled cell that ran binds an empty `answer`. Base, simpleqa and sealqa: `mean 0.714 over 7 of 10`. Tip: `0.500 over 10 of 10`.
   - `simpleqa`, `sealqa`: absent becomes C, NOT_ATTEMPTED, 0.0. `answer_grounding`: absent becomes what its rubric decides on an empty answer (its refusal rule may credit one); with no trace it stays absent. `evidence_retrieval`: unchanged, it never reads the answer.
   - The empty reply is sent to the grader, not read as a non-attempt without a call. Sending is the smaller truth (the rubric keeps deciding, no second rule), at one paid grader call per empty reply. A CHANGELOG line says so.

**Same shape, also fixed.** A closed label set decided the asks and the grade by two rules (#5); the rows a round files were read under later replies than its election (#6).
**Shared-file defs.** `domain/fitness_fold.py::cell_record`; `domain/scoring.py::{ReplyAbsentError, Grade.awaits, CellSheet.unanswered}`; `domain/evaluator.py::Evaluator.{asks, asks_cell, sheet}`; `domain/records/rounds.py::RoundClosedRecord`; `bench/resume.py::_regraded`; `runner/measure.py::{measure_population, _walked_arms}`; the CHANGELOG.
**One hunk in the gate, please look.** `e2a627dd3` deletes the `_asker` row of `scripts/gatehouse/faults.py`: that function and its raise are gone, so the row matched nothing and `faults` was red.
**Gate.** `--changed` on each of the 6 fixes: red only on `surface-ledger` and on `offline-run`, which rewrote `behaviour_keys.json`. Full gate at the tip (`--py --web --against f8de4a29a`): 32 checks, 2 red.
- `surface-ledger`: `package_lines` 111208, ceiling 111049. The base is red too, at 111188.
- `equals-main`: only `potter/every-judge` moved, by #8: empty replies are now graded and billed (101 of 767 requests; `harness.llm_calls`, `ledger.passes_graded`). Every other leg compared is unmoved, the ungraded ones and `capped-graded` included.
**Digests.** `offline_run.py --digests`: capo, capo-pobb, gepa and potter moved; levi and the estimator did not. The first four legs' decisions and requests are unmoved in `equals-main`.
**Lines.** `promptpotter tests webapp`, generated commit apart: 13 files, +164 −144. The net growth is #6's filed field and its readers. `test_lines` 16926 and `test_facts` 230, both unchanged; no test added.

## Rows to file
- **A pass outside a round is still graded on today's replies.** `bench/held_out.py:127` and `:317`, `runner/measure.py:157`, `scoring/closed_rounds.py:59`: a reply landing later moves their re-read. Suspected root: only a round's close files what it lacked.
- **A reply landing within a round can move a live race decision.** Replies are read as they land, before the close files any. By reading, not reproduced.
- **A gated grader's second ask enters the book in reply order**, so near a ceiling which one is refused depends on timing (`scoring/replies.py:144`). By reading.
- **Under overshoot the mean can rise between a grader's outer hold and the call's own admission**, by reading (`scoring/replies.py:90`).
- **A cell with no label and an empty reply stays ungraded** (`domain/fitness_fold.py:136`): there a missing answer is also the shape of a verifier-graded cell, and nothing tells the two apart.
- **Offline scenarios wanted:** two graders near a cap; a race with a lagging grader; a failed ask whose reply lands after the close; a yes/no grader under GEPA and under potter.
