# rt-grade: an answer is graded once, and what the grade had to do without stands in its row (R32)

Base: `468114bd23` on `origin/base/roots13`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, `docs/specs/backbone-v2.md`, `docs/decisions.md` § 0009, R32 in `docs/specs/code-debt-cleanup.md`, and the design beside this file: `briefs/rt-grade-design.md` (its counts and places are of an older tree; its shape holds).

**The root.** A filed row says which answer was graded, but not which grader's replies its grade had to do without. So each later read makes the grade again from whatever replies stand today, and a held-out score moves unsaid when a late reply lands. And a comparison takes the formula from a campaign's first run, not from the run that holds its line, so after a fork under another formula it shows numbers the run's own page does not.

**The shape.** The asks a row's grade got no reply to are a fact of the row, stamped by the walk before the grade as `MeasuredCell.cached` is, and they stand in the row's address (`WalkedCell`, a named row where a bare triple stood), which every close and every pass already files. `Evaluator.grade`, `asks`, `sheet` and `walked_rows` lose their second argument, and `RoundClosedRecord.unanswered`, `CellSheet.said_by` and `CellSheet.unanswered` go. A campaign has one formula in a comparison: its live line's.

An independent reader built the sketch on a copy and ran it. Hold to these:

1. Stamp the row where it is read off the archive (`archive_queries.py::walked_answers`), not in `walked_rows`: a formula that averages over the origin otherwise still reads today's replies through `closed_rounds.py::origin_cells`. (Measured by the reader: +9 −15.)
2. The public API moves: `cells` of the held-out, verify and noise-floor passes is served as `[string, string, boolean][]`. Stop serving it there if no page and no client door reads it; else teach `scripts/build_ts_types.py` the named row. Never `unknown[]`.
3. Three test places unpack the triple: `tests/edges/test_measurement_archive.py` twice, `tests/rules/test_paired_reading.py` once. Re-spell them, no new test.
4. A comparison's formula is the one most of its campaigns share, the oldest's on a tie. With "the oldest's" one rewound campaign would empty the table of all others. The check a new root passes before it joins (`mint.py::_refuse_unalike`) asks the same rule: one function for both.
5. A run left behind by a fork under another formula reads under the campaign's formula in a comparison and under its own on its page. The read says so in one sentence.
6. A rewind that keeps rounds is refused only where a kept row would wait for a reply nobody asked for, asked of the rows (`CellSheet.awaits()`), never of the formula's id: a changed score table asks nothing new and must pass. If this costs more than some five lines, leave it out: the kept rows then read unscored, which is true.
7. The third part of the design ("a read that waits for a reply is not kept in memory") is NOT built: a dataset's page would grade its whole sheet at every read once one reply was lost (3.3 → 345 ms for 500 rows).
8. The page of one answer (`measurement_log.py::open_cell`) grades on today's replies. Close it with the same fact, or name it beside the dataset page as left on purpose.
9. The field is not called `lost` (taken by a flipped question and a lost rank). `unanswered` becomes free with this change.
10. A pass with too many gaps to read stays as it is until a resume or the held-out button sends it again. Say it where the pass's result is worded, once.

**Smaller, or not built.** The two parts were reckoned at about −34 lines before repairs 2, 4 and 6. Count, and stop if it is not below zero.

**Proof.** No offline leg grades with a model, so the gate cannot see this change. Run one offline campaign graded by a model whose asks fail once, on base and tip: the round pages, the held-out score, a resume, a rewind under another formula, a comparison of two campaigns of which the older was rewound. Everything else moves nothing: no leg's decision, request or bill, no formula id. The landing key moves.

**Files:** `domain/evaluator.py`, `domain/scoring.py`, `application/scoring/`, `application/evidence/{head_to_head,read}.py`, `application/initialization/mint.py`, `infrastructure/store/`. **Other chains own** `application/{pipeline_resolve,free_tier}.py`, `application/datasets/`, `application/jobs/`, `commands/launching.py`: there a renamed import and nothing else.

At most two links: the row's fact, then the comparison's formula. In the report: the runs before and after as a table, every word a user sees that changed, and what you left.
