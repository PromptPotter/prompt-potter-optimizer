# x12-stop: a stop's words are built from the stop's own record

BASE 0291300fc (`origin/release/next`). SPEC is this brief, not a ledger section; `common.md` binds the rest.
Run alongside: x12-steer, x12-chart (cloud) and two local chains. Touch only your Owns.

## The root (traced at 8089a8b29 by a reviewer; re-trace it)
`application/run_stop.py` picks the stop from the exception's class. `domain/phases.py` gives `INPUT_REFUSED` a fixed
sentence, "declined its input at run init, so nothing was searched", and the next act "set budget.usd": written for
one case (a cap under one round), it is served for any `PayloadInvalidError`, also one raised after three closed
rounds. `SPEND_BUDGET` says to raise the cap "above what it already counts" with no amount. `domain/dashboard_rows.py`
pins a stop as a `Said` row but skips every `PAUSED` outcome, so a pause with a cause (`ADAPTER_OWED`) may be pinned
nowhere (not rendered by the reviewer: check).
Since 8c9229ec7 the budget stop reads settled spend with nothing out (`run_stop.py::budget_stop`,
`infrastructure/llm/spend_book.py::SpendBook.exhausted`): an amount must come from what that stop read.

## Single change
A stop's words come from the stop's own record: where it happened (round, phase), who authored the refused value
(operator input or optimizer output), and for a spend stop the amount that would clear it. A fixed sentence keeps
only what is true of every instance. A stop the record cannot word says so in words, never a guess.

## Facts, red first
1. A world campaign of 3 rounds with a `PayloadInvalidError` raised in round 2: the served stop text says neither
   "run init" nor "nothing was searched", and its next act is not `budget.usd`.
2. After a `spend_budget` halt the served next step names an amount; raising the cap by that amount runs at least
   one more cell.
3. A pause with a cause is served with its words.

## Owns
`application/run_stop.py`, `domain/phases.py`, `domain/dashboard_rows.py`, a view that prints a stop
(`views/render/*`) if one composes words, `tests/test_world_edges.py`. Read only: `spend_book.py`, `scripts/*`.
Not yours: `optimizers/**`, `optimizer_manifest.py` (x12-steer), `domain/dashboard_fold.py`,
`application/served_dashboard.py`, `webapp/**` (x12-chart), `tests/{test_spend,test_gate,test_identity,
test_scoring}.py`, `CHANGELOG.md`, `behaviour_keys.json` by hand, `complexity_ledger.py` BASELINE (report numbers).
Regenerate a generated contract with its script; the integrator merges regenerations. The repo is public: no box
campaign or job id anywhere.
