# x12-stop2: a token stop names its raise, and a stop files the round it was raised in

BASE 436112d9f (`origin/release/next`). SPEC is this brief, not a ledger section; `common.md` binds the rest.
Follow-up of x12-stop (a3e2a239b: a stop's words come from the stop's own record). Runs beside x12-reply,
x12-chart2 (cloud) and two local chains: touch only your Owns.

## The root (filed in `docs/specs/code-debt-cleanup.md` § 03 on 12-02; re-trace it)
1. **A token stop names no amount.** `run_stop.py::_spend_cleared` reads `book.allotment.usd` alone, so a spend stop
   on the dollar axis names "raise the cap by at least $X" while `TOKEN_BUDGET`
   (`domain/phases.py::STOP_REASON_INFO`, reached by `ErrorCategory.TOKEN_CEILING` from
   `infrastructure/llm/spend_book.py`) still says "above what is already spent". The raise is the same reading on
   the axis that refused: the count past the share plus the set-aside a resume holds again, in that axis's unit.
   One def answers both axes from the refused category; no second def per axis.
2. **A stop reads round 0 wherever it was raised.** `runner/loop.py` reads the end after `enter_round`'s
   `scoped(round=…)` has exited, so `ErrorRecord.raised(round=current_round())` in `run_stop.py::run_end` files the
   launch's 0 for a raise in round 2, and a stop cannot word where it happened. Root: the round is read where the
   raise is still in its round's scope, or the raise carries it; pick the one that leaves `run_end` callers
   (`runner/entry.py`, `bench/line.py`, `commands/measuring.py`, `jobs/launcher/opening.py`) unchanged, or say why
   not. `jobs/**` is not yours.

## Facts, red first (`tests/test_world_edges.py` § 3, beside x12-stop's facts)
1. A run whose token ceiling binds names "raise ... by at least <n> tokens" (or the unit the book counts), and a
   resume with the cap raised by exactly that runs another cell (mirror
   `test_a_spend_stop_names_the_raise_that_runs_another_cell`). Red today.
2. A raise in round 2 files `ErrorRecord.round == 2` and the served stop says round 2 where it says a round. Red today.
Delete both debt rows (§ 03 "A token stop names no amount", "A stop reads round 0 wherever it was raised").

## Owns
`application/run_stop.py`, `application/runner/loop.py`, `infrastructure/telemetry.py` (`current_round` only),
`infrastructure/llm/spend_book.py` (reading the count per axis; no change to holds or refusals),
`domain/phases.py` (TOKEN_BUDGET's words only), `tests/test_world_edges.py` § 3 only (x12-chart2 appends its own
section at the file's end: do not touch it), the two debt rows, the generated contracts (by script).
Not yours: `domain/{spend,dashboard_rows,dashboard_fold}.py`, `domain/records/**`, `application/jobs/**`,
`application/bench/**`, `application/scoring/**`, `sample_measurement.py`, `openai_compat.py`, `wallet_store.py`,
`tests/{test_spend,test_security,test_scoring,test_archive,test_identity,test_gate}.py`, `scripts/*`, `webapp/**`,
`CHANGELOG.md`, `behaviour_keys.json` by hand, `complexity_ledger.py` BASELINE (report the numbers). A needed edit
there is a stop: build what you can and report. Public repo: no box campaign or job id anywhere.

## Expected to move
Nothing in `behaviour_keys.json` (stop words are not traced); report any digest that moves, with why.
