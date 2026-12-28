# rt-cell: a cell costs what its sends booked (R16)

Base: `e5edcdc047` on `origin/base/roots10`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/specs/backbone-v2.md`, and R16 in `docs/specs/code-debt-cleanup.md` with its rows.

**The root.** A model's call and a judge's already add up every send they took (`infrastructure/llm/spend_book.py::Booked`). A backend's cell alone keeps its LAST answer's bill, and a count of unread sends beside it. So a cell that was sent again files less than it cost, one that read no usage files a guess, and one that never went out counts as free. In the end one type says what a cell cost: the sum over its sends, each priced, or known to be unread. Nothing beside it.

**Rows it dissolves, all six:**
1. a cell sent again after a billed 5xx files its last answer's tokens alone;
2. a dbllmbench cell sent again after a stall files its last send's bill alone;
3. an outer cell whose inner run's sends went unread, ending on a typed failure, files 0 unread sends;
4. after a 422 a node that never ran is filed at an estimate;
5. the closing pass sets a held-out row that never went out aside at zero;
6. an ask nobody answered is sent again by three rules (`scoring/replies.py::answered`, `inner/spawn.py::inner_end`, `infrastructure/backend.py`), which multiply in an L4 run: one allowance on the send's budget.
If one of them needs a mechanism of its own, leave it out and say so; five from one shape beat six from two.

**The guess goes.** Honest traces, architecture § 0: every number is measured or billed, the unobserved is unknown and never a default. So the estimated token count (`_estimated_usage`, `_observed_texts`, `_compute_step_tokens`, the `estimated` mark, its readers, the "~N" on a page and at the terminal) goes, and such a node reads "unknown" in the words the code already has. **What holds the caps must not get weaker by it:** first find out what a cap, a reserve and a hold read of the estimate today, and state it as a table in your report; where one reads it, that send counts at what was held for it, never at nothing.

**Files:** `infrastructure/backend.py`, `application/scoring/{sample_measurement,replies}.py`, `application/bench/line.py`, `application/inner/spawn.py`, `domain/{spend,scoring}.py`, `connectors/{harbor,dbllmbench}.py`, and what reads the mark. `StepUsage` is the archive's shape: the run data is reset once with this wave, so read ONE shape.
**Another chain owns:** every type that states a change of a configuration (`campaign_config.py`, `draft_edit.py`, `fork.py`, `command_payloads.py`, `commands/launching.py`, `mint.py`), and what an open page asks (`application/evidence/`, `read_params.py`, `cycle_reads.py`). There a renamed import and nothing else.

At most three links, each smaller than it began; a reader reckoned 56 lines gone and 30 come, before the readers of the mark.

**Proof.** A run in which no cell is sent again moves no decision, request, served value or bill. A cell sent again costs the sum of its sends in its row, its candidate's bill, the run's spend and the export alike: one property over any order of failures and answers, not a case each. A formula that reads cost moves on such cells: say so. Speed of a scored cell: base and tip in turn, five times each.

**In the report:** the table of what the caps read; every word a user sees that changed, before and after; which keys moved and why.
