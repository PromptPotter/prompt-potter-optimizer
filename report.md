# sc11: commits 28 to 36 of the second laying

Read and checked: `4a2d30e4d` (28) to `08bf88851` (36) of `regroup/2026-12-25-check2`. The laid commits, with fresh generated files, are `arc/sc11` (tip `c4b08534b`).

**Each of the nine stands on its own. The checker found no fault, and both suites are green at 36.** What is left is text: four things that sit in the wrong commit, six messages and three list lines.

## Faults

None. ruff, the app's import, mypy, the page's types, the commit hook and the subject's check pass on all nine; `faults.json` is empty.

## Things that belong to another commit (changes of the plan)

| in | what | cause | change of the plan |
|---|---|---|---|
| 44 | CHANGELOG clause "A candidate stopped early no longer leads a round on the few samples it ran" | the behaviour (`is_leader_eligible`) lands in 28; the code of 44 does not touch it | move the clause to 28, joined to its line on CAPO and GEPA |
| 31 | CHANGELOG clause "and tests on samples the new line has not read" | it tells of `line_reads`, which lands in 28 | move the clause to 28 |
| 28 | the mark for an empty open prompt field: `EMPTY_PROMPT_FIELD_MARK` in `layer_state.py`, its use in `rendered_prompt`, `behavior_checks.py`, two lines of `dispatch-hub.md` | it is about what the optimizer is shown, not the race; 29 rewrites the same code line and doc line | move it to 29 |
| 43 | CHANGELOG line "A failure that is not the prompt's no longer counts against the prompt: a rejected key …" | the rejected key, and "only a candidate's own error breaks it", land in 33 | 33 carries that half; 43 keeps the grader and the sample nobody could measure |

## Passing states

No hunk of the range has ten or more lines that are gone at 47. Such lines per commit, 28 to 36: 11, 15, 0, 0, 8, 23, 5, 7, 10. I followed each: imports, signatures, changelog and doc lines that later commits extend. The most are in 33 (`walk.py::_abort_reason` and the `PANEL_HOLE` text), which 43 extends for cells without a grade. That is growth; no change of the plan.

## Messages to mend

- **28, body.** "The origin's round sets every later panel" says too much: it is only the panel a later winner is compared with the origin on. → "The origin's round fixes once the samples every later winner is compared with it on."
- **28, body.** "crown nobody where the better current prompt was not read" → "CAPO and GEPA crown nobody where no sample reads the current prompt."
- **29, body.** "so none is cut mid-sentence" is not true: the fields still pass `_truncate_marked`, and the length is only asked for in words. → "asked for in words, so fewer are cut mid-sentence."
- **30, subject.** A row is not whole: its query is cut at 1,200 characters (`TRANSCRIPT_QUERY_CAP`). → "feat(potter): a failing row shows up to 1,200 characters, as many rows as fit". Body: "One budget in characters replaces a row count, and a query is cut at 1,200 characters, not 100."
- **33, subject.** "a start waits out an outage" holds only for the inner run of a self-optimization; an ordinary start still stops at once (`backend.py::first_answer`, `run_scope().spawner`). → "feat(backend): an inner start waits out an outage, and only a candidate's own error breaks it"
- **34, body.** Add what it leaves out: "What an optimizer never ran is keyed by what its code means, so a rename moves no behaviour key."
- **35, body.** Add what it leaves out: "A start with no task stated is refused before anything is bought."
- 31, 32 and 36 are true as they stand.

## Lines of `series-list.md` to mend

- **29** (a critique can still be cut) → "potter and GEPA see the answer format your model is asked for, and no candidate is refused for its wording"
- **30** (not whole) → "potter reads up to 1,200 characters of a failing sample's question, where it read 100"
- **32** (a prompt field shows by its name alone) → "a draft shows each changed setting's old and new value, and one that cannot run is refused at once"
- 28, 31, 33 and 35 are true against v0.9.2, and "inside only" is right for 34 and 36.

## Tests at 36, once more after the gate for the counts

- `gate.py --only pytest`: green, 166 tests, none skipped.
- `gate.py --only vitest`: green, 14 tests in 7 files.
- No red test, so no real fault of the end state seen here.

## For whoever lays the series anew

The ceilings in `scripts/complexity_ledger.py` are stale through the range, as the generated files are; the checker counted them anew. One count reads worse than the plan has it: `p_unread_fields` is 1, not 0, from 28 to 36. The field is `SendWaiting.waits_on`, read from 37 on. Take the ceilings from `arc/sc11`.
