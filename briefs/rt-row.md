# rt-row: a row of the critique says what decides it

Base: `d065da93e5` on `origin/base/roots29`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, `docs/concepts/dispatch-hub.md` and `promptpotter/application/optimizers/potter/CLAUDE.md`.

**The root.** Potter's critique reads one panel, `parent_rows`, and is asked to find the rule behind the misses in it: group the rows by true answer, write `condition -> answer`, test it on every row. Its row line (`dispatch/injections/panels.py::_row_line`, `_row_lines`) was written for short questions with one-word answers, and beside it stand the older panels' own ways to say the same things. Measured offline on `4a8e683f9f`:
- **Object answers:** the truth is cut at 40 characters, the answer at 60, a missed field is only named. Neither the right value nor the one given can be read, so no rule can be found.
- **Questions with a shared long opening** (2,869 characters, own part 1,050): the opening is repeated in every row and the row's own part loses its start. The word each row turns on showed for 0 rows, where the older panels showed it for 8.
- **Questions over 1,200 characters, 40 misses, 40 right:** the misses fill the 40,000 characters, 0 right rows are shown, though a claim must be tested on them.
- **Judged answers:** the judge's label and reason are gone.
- **Rows a verifier grades** (L4's outer run, the gym) fall back to transcripts, but the prompt still asks to group by a true answer none of them shows, in a field the reply must fill.

**Wanted: one row line, used by every panel that shows a row,** that says what decides the row. The question goes through `_query_excerpt`, the shared opening said once; each missed field says the right value and the one given; a judge's verdict comes through `_judge_verdict`; a reply cut at its token limit says so. The panel's room is shared between missed and right rows, and a question is cut to what the number of rows leaves it. The prompt's grouping sentence and the field it fills stand only where true answers do. What another panel does a second way goes.
**Must not move:** on short questions with a one-word answer the panel stays letter for letter what it is now: that form was measured, and paid for. Prove it on the offline run's plain legs.
**Proof:** the five kinds above built offline as throwaway scripts, before and after, each with the panel's text for one missed and one right row in your report, made-up rows only. The offline run's decisions may move for potter alone; say which and why. Potter's key moves.
**It should end smaller than it began.** If it cannot, say what the added lines are for.
`rt-flow` works in the same package on which panels a call is shown: keep to the row line, `parent_rows` and the prompt's sentence.
