# x13-stop: a stop is a typed record. Every door words it from the line, and its raise is a served number or nothing

BASE: `origin/release/next` (8d5ad6a51). SPEC: this brief, whose § The plan below is the planner's traced design
(its reads were taken at `ae81b6bb0`), plus `common.md`.

## What changed since the plan was traced (read `git show 8d5ad6a51`)
- `run_stop.py::_cap_cleared` is gone, and a ceiling stop names its count and no raise.
- `money_text.py::count_text` now names each axis the share bounds, so a token stop no longer ends "counted ".
- Two rows filed there are yours, under "A ceiling stop cannot name the raise that lets a resume send":
  1. That row itself.
  2. **"A stop's words read an earlier count than its record"**: `spend_book.py::counted_words`, read where the
     ceiling trips, says 48,534 tokens billed, while `RunPhaseRecord.spend` and the next admission both count
     60,524. Root: the words come from the filed `StopSpend`, never from a second read.

## Why this chain is shaped this way
Three chains fixed stop wording one sentence at a time:
- x12-stop: the raise, the input author, the round;
- x12-stop2: the token axis, the round's scope;
- S1: the raise said less.
Each read prose off a context global (`bound_book()`) instead of the stop carrying what it read. This chain files
the stop's facts on its line, and every door words them from there.
The owner and every holder are in your Owns. If your census at BASE finds a holder not listed, it is yours: widen
Owns and say so. Never file a holder as "the open half" of a row.
**The words are never stronger than the fact.** If the raise fact cannot go green, `opens_with` is dropped and
the words stay at S1's. Report the two [U] probes (under- and over-admission) with their counts whichever way they
fall.
NO backward compatibility, NO migration, NO reader of two shapes. The landing key moves; name what stops loading.

## Lands beside
`x13-walk` and `x13-reply` are building. You share these files:
- `domain/dashboard_rows.py` (walk owns `LineArm`/`short_panel`; you own `run_said`);
- `domain/dashboard_fold.py` (walk owns the `SampleScoredRecord` handling; you own `stop_reason`);
- `scripts/offline_run.py` (you own `stop_as_declared`);
- `tests/test_world_edges.py` (you own § 3).
Touch only your defs there. Behaviour keys and generated files are regenerated at the integrator's rebase.
A later chain (health) reshapes `round_closed.health`; do not touch `round_health.py` or `results_health.py`.

## Done when
- The fact tests below, plus "a token stop's served count equals its record's", were red at BASE (show each) and
  are green at your tip; or a raise fact is dropped with its measured reason.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause.
- Equals-main moves are named per leg.
- package_lines are measured against BASE.
"All checks green" alone is not done. Public repo: no box ids. Not yours: `CHANGELOG.md`, `complexity_ledger.py`
BASELINE.

## The plan (planner, traced; [U] = not verified, check it before building on it)
**Trace (c).**
- `domain/stop.py::RunEnd` carries `reason`, `detail: str`, `error`, `fork`, `cause` (m). The ledger line is
  `records/run_phase.py::RunPhaseRecord` with `state: Paused | Ended` (`stop_reason`, `detail`) and
  `spend: StopSpend` (`spent`, `meter`, `cycle: SpendCount`, `campaign: SpendCount`, `cap`, `share`) (m).
  So count, share and cap are **already typed on the line**; `_cap_cleared` re-reads them off `bound_book()`.
- Missing from the line: which axis and which level (share or the host reserve) refused; the bound of the send
  that was refused (`spend_book.py::SpendBook._refusal` has it as `each` and words it away, m l.537-568); the
  round; the author of a refused input.
- The book cannot name the hold a resumed round opens with from closed holds, and need not: a stop that came from
  a refused send has that send's ask in hand; a stop read on settled spend (`budget_stop` / `exhausted`) has no
  next send, and the dearest hold its nodes can ask is computable (`scoring/sample_measurement.py::attempt_bounds`,
  `cell_bound`).
- **[U], the chain's first probe, two separate findings**:
  (i) *under-admission* (stop2): which `_room` row refused the +1 and +100 resumes. `_admits` gives the share one
  send while anything is left (m, l.185-189), so the refusal is likely the reserve row or `_past_cells`, not the
  share.
  (ii) *over-admission* (reply2's row "a resume admits sends past a token cap its re-held set-aside fills"): 524
  tokens were spent past a 60,000 cap raised by 8,000 with 11,550 set aside. That is the same `max(n, 1)` rule
  admitting one send on any room, read against the set-aside. It may be the rule working as written ("a run stops
  AT its cap") or a cap overrun; the chain says which, with the count.
  Until both are measured no raise is nameable. That is why S1 lands first.
- **Record**: `StopSpend` gains `refused: RefusedSend | None` (`axis`, `level`, `asked: Budget`) and
  `opens_with: Budget | None` (the dearest hold the run's nodes ask; null where no bound is served: unknown).
  `Paused` / `Ended` gain `round: int | None`. An `INPUT_REFUSED` stop gains `author`, stamped by the boundary that
  knows (the member-step boundary that takes an optimizer's output [U: one site assumed]), not at the ~140
  `PayloadInvalidError(` raise sites in 43 files.
- **Owner**: `run_stop.py::run_end` builds it; `runner/entry.py::close_cycle` files it.
- **View**: the raise is a served number (`counted − share + set_aside + opens_with`, per axis) worded by
  `domain/phases.py` from the record; `NextAct` carries the number. `DashboardFacts.stop_reason` goes beside the
  served `stop`.
- **Holders = Owns**: `run_stop.py`, `domain/stop.py`, `domain/phases.py`, `records/run_phase.py`,
  `spend_rollup.py::StopSpend`, `infrastructure/llm/spend_book.py` (`_refusal`, `counted_words`, `refuse_unless_room`),
  `domain/money_text.py::count_text` (USD-only: a token stop's detail ends "counted "), `runner/{entry,loop}.py`,
  `command_reading.py::_ended`, `dashboard_rows.py::run_said`, `dashboard_fold.py` (5 `stop_reason`),
  `served_dashboard.py`, `views/render/{phase,ansi}.py`, `infrastructure/run_state.py`, `domain/narration.py`,
  `webapp/lib/derivations/run-phase.ts`, `scripts/offline_run.py::stop_as_declared`, `tests/test_identity.py`,
  `tests/test_world_edges.py`.
- **Deletes**: the prose concatenations, `counted_words`' second wording, `DashboardFacts.stop_reason`, the
  "cannot tell who" sentence. `+60 / −50` [est].
- **Wipes**: `run_phase` lines reshape: every cycle that ever stopped. Landing key moves.
- **Fact tests, red at base**: a resume raised by exactly the served amount runs a cell, on dollars and on tokens
  (stop2 measured the token half false); an optimizer's refused output reads as the optimizer's; a paused cycle
  serves one stop field.
- **If the raise fact cannot go green**, `opens_with` is dropped and the words stay at S1's. The words are never
  stronger than the fact.
