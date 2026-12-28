# rt-used: what an answer used and what its cell cost are two facts

Base: `4f4716856c` on `origin/base/roots17`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 (honest traces) and § 0.5, `docs/specs/backbone-v2.md`. **This one goes before the others: it repairs what two commits of this wave broke.**

**The fault.** Since `refactor(scoring): … a cell costs what its sends booked` and `… an ask has one allowance …`, a row's `step_tokens` is the sum over all its sends, and a sum with one unread send is unknown. True of the bill. But the formula's `tokens` and `cost` read the same field. So one ordinary 503 that the second ask answers leaves a good answer without `tokens`; a formula that reads it (the shipped JustLogic's `length` does, and every L4 seat on it) finds a hole that no resume can fill, since the row is answered and archived. Seen on the offline world, scripted backend, one 503 each:
- on one candidate's question: the run halts at `panel_hole`; a new campaign on the same questions halts too, with nothing asked;
- on the origin's rows: the origin stands without its own reference;
- on a held-out pass: it never reads, and its button stays on offer;
- in one inner run of L4: the outer run halts twice before a resume gets through.
Before those two commits all four ran through.

**The root.** Two facts share one name. *What the answer used* is a property of the candidate, reported by the send that answered, and it is known. *What the cell cost* is the sum over its sends, and it may not be. The first is what a formula, a measurand and a prompt panel read; the second is what the bill, the export's spend, a candidate's and a run's cost read. A host's bad minute is no property of a prompt.
- Keep the answer's own usage where it stands, and beside it **only what the other sends came to** (nothing on a cell that was asked once), so no number is written twice and the sum is made where it is read. Name both for what they are.
- The rule is recursive: an inner run is its outer cell's answer. What its rows' answers used is that step's usage; what its lost sends came to stands beside it. `domain/l4/proxies.py::inner_step_tokens` states today a partial count as the whole wherever a replayed row had an unread send.
- Not a second tolerance in the gate, no flag, no default for a missing term. A reply that reports no usage at all stays unknown, as it was.

**In the same place, three more:**
1. `CellBill.__call__` counts a node the reply times but names no usage of as a send nobody read. A node its backend **skipped** is timed and sent nothing (TermNorm's ranking with no candidates), so it is held at its whole bound: a run of 36 cells stopped on its budget after 8. A node missing from a usage **mapping** sent nothing; only a stated null, or a stated count of unreported attempts, is unread. `docs/operations/backend-integration.md` line 37 says it the wrong way round now: correct it.
2. `connectors/dspy_module.py::_ProgramCalls.step_tokens` sums what its sends reported and is silent on one that broke; harbor's model reads the sends' `Booked` record, which counts them. One way for both.
3. `domain/campaign.py::most_share` gives a tie to the oldest root: rewinding the oldest of two roots under another formula flips the campaign's formula, and a third root under its first one is refused. A tie goes to the formula the campaign was declared under.
And the comment on `SEND_ATTEMPTS` (`send_pacing.py`) names two causes that spend an attempt; a lost reply spends one too.

**Smaller:** the rule of the wave holds, lines and forms at or below the base over the whole arc. The second fact costs a field; readers that worked around the mixed one should go (`git grep -n "unreported_attempts\|closed_unread\|counted is None" -- promptpotter` is where to look). If it cannot be had at even, say what it costs and why, and push it all the same: this is a repair, not a wish.

**Files:** `domain/{spend,fitness_fold,cell_bindings,campaign,scoring}.py`, `domain/l4/proxies.py`, `application/scoring/{sample_measurement,replies}.py`, `application/inner/spawn.py` (its step usage alone: another chain edits the words beside it), `connectors/dspy_module.py`, `domain/dashboard_fold.py`, their readers. Not yours: `application/scoring/{paired,row_diagnostics}.py`, `domain/results_health.py`, `application/{commands,datasets,initialization}/`, `application/pipeline_resolve.py`.

**Proof.** The four cases above, as throwaway scripts through the offline world with a scripted backend: no halt, the rows graded, a second campaign on them runs, the bill still says what it does not know, and `cost` and `tokens` of a row read alike on the campaign that bought it and on one that replays it. The skipped node: a run under its budget finishes. One fact may stay in the suite: a retried answer is graded, since its loss is silent and archived for good. No leg's decision or request moves; if a digest does, say which field. The landing key moves.

One link, two at most. In the report: every number a user sees that changed, with its place.
