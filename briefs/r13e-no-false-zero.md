# r13e-no-false-zero: an arm that may have paid serves null, never the empty bill; R13 closes (R13)

## House rules
**Model: Opus.** `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** no wipe, no step,
no key move; **no xdist, no WSL gate**; the co-author line names the model you run as.
**BASE:** `origin/arc/r13d-facts-review-fixes` (tip `5257bd90b`, three commits: spend, scoring, ledger)
**rebased onto `origin/release/next`** (`9ef4b9e49`, r26f landed): `git checkout -B work
origin/arc/r13d-facts-review-fixes && git rebase origin/release/next`. Never merge a generated hunk: on a conflict
in `types.generated.ts`, `served_contract.py`, `docs/specs/*.generated.json` or `complexity_ledger.py::BASELINE`,
take release/next's side and regenerate after the rebase (`PYTHONPATH=. python scripts/build_specs.py`,
`scripts/build_ts_types.py`, `scripts/complexity_ledger.py --rebaseline`). On a conflict in
`docs/specs/code-debt-cleanup.md` or `CHANGELOG.md`, keep both sides (release/next's R30 row and removals, r13d's
R29 row and insertions; the two table rows abut at lines 50/51). Any other hand-file conflict: stop and report.
Push to `arc/r13e-no-false-zero`: the same three commits, your work folded into link 1 (spend), link 2 (scoring)
and link 3 (ledger); rebuild with `git reset --soft`, no interactive rebase. No fix-of-fix commit reaches the arc.
**WAITS-ON (content checks; each false one stops you):**
- `git grep -q "AHEAD_LABELS" origin/release/next -- promptpotter/domain/dashboard_rows.py` (r26f has landed:
  `served_dashboard.py` and `dashboard_fold.py` are free, and yours).
- `git grep -q "def sent_nothing" -- promptpotter/domain/arm_reading.py` on your rebased tree.
**ROOT (R13):** a fact is filed once; state is its fold. **Honest traces binds:** an arm's empty bill is a
MEASURED $0. Where the arm may have paid and no line says how much, it serves null.
**ROW (one stands on your base, filed by r13d; you DELETE it by closing it, and R13 reads 0 rows, DONE):**
**An arm that may have paid with no line saying how much serves the empty bill.** Its Re-test: a stop with calls
out, then a resume, serves the arm null or its filed bill, never the empty bill; an arm whose verify pass is open
serves null. (The row's own claim that the fact is already on the fold is false: see link B.)
**Owns:** r13d's file set (`git diff --name-only origin/release/next...` on your rebased tree), plus
`promptpotter/application/scoring/walk.py` (link A), `promptpotter/domain/dashboard_fold.py` (the fold part,
`build_candidate_rows`, `CurrentRound.served`), `promptpotter/domain/dashboard_rows.py` (`served_rounds`,
`ServedRound.served`; already in r13d's set), `promptpotter/application/served_dashboard.py` (the closed-series
stamp only, if check 4 says it must move), their facts, and the generated contract files. `ArmReading.served` has
exactly two callers: `dashboard_rows.py::ServedRound.served` (closed) and `dashboard_fold.py::CurrentRound.served`
(live); `served_dashboard.py` only enters them. Nothing else.

## Link A: every call out has its launch line (folded into link 2, scoring)

A walk sending ahead of its turn holds its launch events (`walk.py::Walk.held`, appended in `launch`); they are
filed only at `turns.py::_ScoringPhase.seat` and `_catch_up` (`release()`). `bank()` runs over every racing walk,
seated or not, and a fresh cell under a claim is filed to the archive inside `walk.py::_acquire`. So a walk
stopped before its turn leaves archive rows and NO `sample_started`: the resume reads them `cached` with one
launch line, and no fold can tell.

`Walk.end` files the launch events it still holds (`release()` first), so a walk stopped ahead of its turn names
its sends in the launch that made them. An existing record kind, no new one, no new field. **Stop:** if this moves
a behaviour key, `landing_key.json`, or a leg's verdict other than `derived MOVED`, stop on the green prefix and
report.

**Fact:** a walk stopped ahead of its turn with calls out names each send on a launch line in that launch
(beside r13d's stop facts, `tests/rules/test_turns.py` or `tests/edges/test_closed_rounds.py`); mutation: dropping
the release in `Walk.end` turns it red.

## Link B: `sent_nothing` reads the launch lines (folded into link 1, spend)

`arm_reading.py::sent_nothing` today reads: the walk is whole, every scored cell is `cached`, no verify or bench
READING. Two facts it does not have make it a false zero:

1. **A cell this line launched that no line read back replayed.** Every cell files `sample_started` before it is
   known fresh or replayed (`walk.py::Walk.launch`), so a launch line alone tells nothing, and the fold holds none
   today (`dashboard_fold.py::_open_samples` is one launch's open cells: popped at the score, reset by `_launch`;
   `narration.py::_lookahead` reads only the window). You ADD one fold part on `DashboardFold`, fed by the two
   record kinds it already takes: per `(round, individual_id)`, its launch lines (own and catch-up draws) and, of
   those, the ones ANSWERED REPLAYED: the next `sample_scored` of the same `(round, individual_id, position)`,
   before another `sample_started` of that cell or the next `RunWiringRecord`, whose row reads `cached`. It is NOT
   reset by `_launch()` and NOT displaced by `enter()` (a displaced walk paid: `cycle_state.py::spans_spend` is
   not clamped by a rewind either). `sent_nothing` is false where any launch line of the arm is not answered
   replayed. This covers a cell sent ahead and banked (`turns.py::_ScoringPhase.bank`), a cell taken fresh in an
   earlier launch and re-read by the resume (`turns.py::filed_reads`), a discarded look-ahead or catch-up cell, a
   call cancelled at the stop, and a rewound round. A second campaign over banked cells and a replayed L4 outer
   cell have one launch line each, answered replayed, and keep the empty bill. No new record kind, no new field
   on a record.
2. **A pass sent on the arm.** `LiveDashboard.verification` is ONE list for verify and bench, with no bench twin;
   a mark carries no round, and a refused pass leaves a mark though it sent nothing
   (`dashboard_fold.py::_pass_graded`), so the clause does not read marks. A pass's cells are launch lines of role
   verify or bench naming the individual (`passes.py::_Cell`). The same fold part counts them, keyed by individual
   across rounds, as the `verify` and `bench` reading clauses already are. A pass in flight or orphaned has a
   launch line not answered replayed; a pass that launched nothing sent nothing. The two reading clauses stay.

Shape: one nullable field on `ArmReading`, the arm's launch lines not answered replayed (name it for that). The
fold fills it where it builds the reading: `build_candidate_rows` (live) and `served_rounds` (closed, handed the
part as `_rows_ran` is), from the one part, so the two paths cannot disagree. `ArmReading.of` sets it null (the
readings built off the dashboard: `hierarchy.py`, `lineage_queries.py`, `cycle_reads.py`); null means unread, and
`sent_nothing` is false on null, never on a default 0. `.served()` signatures do not move. `sent_nothing` stays
the ONE predicate (`arm_bill`, `tests/journeys/served_leg.py::arm_bills_as_filed`, which recomputes it off the
served reading, and r29c after you, all read it). Do not approximate: where a case below cannot be read off the
lines on disk after link A, stop on the green prefix and report exactly which.

**Checks, each with its stop (answer every one in the report):**
1. **Fork span parity.** A fork's `DashboardFold` is fed the same parent lines `spend.by_round` sums
   (`cycle_state.py` `enclosing(CHAIN)`). One fact on a fork's cut round: an arm its parent walked fresh, re-read
   by the fork, serves null or its filed bill. If the two spans differ, stop and report both.
2. **`dashboard.json` is never read back typed.** It holds `ArmReading` (`layout.py` `dashboard`). If any code
   parses an old file into the model, stop: no step is allowed here.
3. **Every verify and bench walk has `ctx.recorded`** (`walk.py::_started` files nothing without it). If one does
   not, stop and report which.
4. **The closed-series stamp moves with the new field** (`served_dashboard.py`, the `stamp` over `series_moves`,
   marks, bills). If a closed arm's field can move while the stamp stands, add the part to the stamp; if that
   needs more than the stamp's list, stop and report.
5. **The round-level $0.** Where r13c made a round read `$0.00`, say what the round reads when one of its arms
   goes null (`ServedRound.spend_lines`, the round's remainder): it must not sum a null as zero. If it does and
   the fix is outside Owns, stop and report.

**Facts:**
- `tests/rules/test_arms.py`: rows driven through `ArmReading.served` (a launch line not answered replayed; a
  pass's launch line unanswered; the field null); mutation: dropping the new clause turns each row red.
- Edges (`tests/edges/test_closed_rounds.py` or where r13d's stop facts live), all on a connector whose replies
  report no cost: (a) an arm that took its whole walk fresh, then a stop and resume, serves null on the closed
  round AND on the live round's read; (b) the same after `--from N`; (c) a stop with calls sent ahead, then a
  resume, serves null; (d) a second campaign over banked cells and a replayed L4 outer cell still serve the empty
  bill; (e) an arm wholly replayed with a verify pass in flight serves null, and once the pass files its calls
  serves that bill; (f) a refused verify pass leaves the empty bill.
- `tests/journeys/served_leg.py::arm_bills_as_filed` reads the same predicate over every leg: say how many arms
  on how many legs flip from empty to null, and name one.

**Ledger (link 3):** the row above is deleted; § R13's heading and table row read DONE, 0 rows, probe kept. R13 is
then satisfied wherever it is a need: drop it from R15 (its table row and its heading's `needs:`) and from R24
(its table row); lane-order words ("after R13") stay. No new row: a smell in an owned file is fixed here.

**CHANGELOG:** r13d's line about "$0.00 where it read no call filed" gains its limit in plain words: only where
this campaign's line sent nothing for that candidate, in any launch.

## Proof
`python scripts/gate.py` whole at your tip; `python scripts/gate.py --against origin/release/next`: say every
leg's verdict; `derived MOVED` on a leg where an arm flips from $0 to null, or where link A files a launch line,
is expected and named per leg; any other verdict is link A's stop. `SERVED_CONTRACT` old → new if the served
model's description moved. `landing_key.json` byte-equal to release/next's; behaviour keys unmoved.

## Report (`out/r13e-no-false-zero-report`)
First line: done or where you stopped. Then: the field's name and the fold part; link A's diff in `Walk.end`;
the five checks, each answered with its evidence; each fact, red before / green after; the leg census (arms
flipped, legs whose ledger gained launch lines); +added / −deleted per link; the ledger hunks; Symptoms.
