# x12-ledger: a closed arm says which of its cells its race caught it up on, and every cell it holds is one line

BASE `origin/release/next` once x12-chart2 AND x12-reply have landed on it (T(b) landed as 63f1c5976). SPEC is
this brief, not a ledger section; `common.md` binds the rest. Ships in v0.9.1 as its one reshape of the round-close
record: no backward compatibility, no migration, no reader of two shapes. Runs beside x12-origin, R6 and a private
chain. The rows below were traced at a3e2a239b by a planner; chart2 and x12-reply moved files since: re-trace.

## The root (traced at a3e2a239b; re-trace it at BASE)
- A race's priors are caught up on cells a later arm takes (`scoring/turns.py::commit_catch_ups` → `PhaseEnd.caught`).
  `runner/measure.py` folds them into the arm's one sheet (`_walk_population`: `rows[key].filled_from(taken)`; the
  parent's in `measure_population`), so `RoundRows.cells`, the close's `cells` and `folds` hold own walk and catch-up
  alike. A catch-up's `sample_scored` line is a one-cell walk of the prior's own pass (`_catch_up`): same role, same
  individual. The only filed count is the eliminator's (`optimizers/race.py`, `queries_scored` in
  `Elimination.context`), opaque to the bench by contract: never read it, check fact 1 agrees with it.
- Readers taking the whole sheet for the arm's own walk: `potter/dispatch/injections/layer_state.py::_how_won` (an
  arm locked in at 20 and caught up to 38 tells L2 "locked in at 38 cells"); `views/readout.py::on_arm_concluded`
  (`fold.walked // self._block_size`, wrong on a re-read off closes); `domain/arm_reading.py::ArmSamples` (`scored`
  counts catch-ups, `short_of` compares it to the arm's own ask), worded "n of m" at five sites.
- The census this chain was cut from was read at 0291300fc; what it got wrong:
  1. The unfiled fact is the catch-up set, not `bench/cycle.py::ArmWalk.asked`: a proposed arm is asked its whole
     panel and that count IS filed (`arms.py::_Walked.expected_samples`), so asked against held tells nothing.
  2. `round_proposed` needs no reshape: `bank_proposals` runs before the panel walk, its `WalkRead`s are reference
     reads. A prefix count cannot hold the fact (`CellSheet.filled_from` replaces an errored cell in place), nor a
     fourth slot on `WalkedCell` (held-out, verification and line passes share the tuple).
  3. Row 3 is `scoring/walk.py::Walk.take` alone: the abort `return` and the second `raise StopLoop` leave before
     `ctx.sample_scored`. `turns.py` needs no edit. The budget refusal is never a row and stays unfiled.
  4. `panel_precision`'s one reader, `dashboard_rows.py::served_rounds`, is called by the domain fold on closes
     that hold addresses, no rows; `l4/proxies.py` defines it. `RoundClosedRecord.of`'s `origin` has two callers,
     one in `bench/node_context.py` (x12-reply's file).
  5. `interventions`: 12 hits in 3 files, 8 in `cycle_state.py`. `CycleIndex`'s docstring "no code reads it" is
     false (`scripts/offline_run.py::_fork_labels` reads `parent`, `cut_round`).

## Root shape
The close files, per arm, the cells whose standing row a catch-up supplied, beside `panel_cells`:
`RoundClosedRecord.caught_cells` (sample keys by `ArmKey`, REQUIRED, no default: an old close must not load), read
back into `RoundRows.caught` (in memory, empty by default). `cells` stays the arm's whole sheet: the race and the
election read one sheet. `ArmSamples.of` takes the set and serves the own-walk count and `caught_up` beside
`cached` (null on a live arm no close states: unknown, never 0); every reader reads those, none subtracts. A
parent's read re-asks cells its race caught it up on, so only the cells its read lacked are caught: say so on the def.

## Links, in order (one commit each; sizes [est], package lines, generated files apart)
1. **The catch-up set is filed and read** (+95/−20). `ArmWalk` holds it (one `RoundContext` method takes a
   catch-up; `measure.py`'s two sites call it; `origin.py` and `node_context.py` are not edited) → `runner/round.py`
   → `RoundClosedRecord.of` / `closed_rounds.py::_with_rows` / `bench/resume.py` (the regrade) /
   `round.py::round_document_digest`. Every `ArmSamples.of` / `ArmReading.of` caller passes it (`domain/round.py`,
   `dashboard_fold.py`, `infrastructure/store/lineage_queries.py`, `views/render/candidate.py`, `layer_state.py`), so
   the tree and the dashboard serve one value. `_how_won`, the readout's block and the bar's served sentence
   (x12-chart2's, in `dashboard_rows.py`) read the own walk. Check, not assumed: a round paused mid-race and
   resumed files the same set as straight. If the resumed walk re-takes them as its own, the line must carry the
   fact: stop and report.
2. **A walk-stopping cell files its `sample_scored`** (+6/−4): once the row is appended, before either exit. Name
   what moves: `cycle_state.py::StandingRounds.reads` (an `arrival` resume replays the cell), the live fold's counts.
3. **`interventions` goes** (+2/−22): `cycle_index.py::Intervention` and the field, `CycleFacts.interventions` and
   its two writers, `records/lineage.py::BABYSAT`. `CycleMintedRecord.babysat`, `ArmActRecord`, `intervened_at`
   stay. Fix `CycleIndex`'s docstring. `index.json` is derived: no wipe.
4. **`panel_precision` leaves the close** (+30/−28): `.of` loses `origin` (its second caller is
   `bench/node_context.py`). Computed where a round is served: one seam every door serving a
   `ServedRound` passes (the SSE event included; `application/served_dashboard.py`, beside `verified(graded)`), from
   the leading arm's and the origin's rows read back (`archive_queries.py::walked_answers`; it reads `.facts` only).
   Measure one serve before and after, non-L4 and L4; an archive read on every poll is a stop: report the number,
   add no cache.
5. **`ArmSamples.short_of` means the arm's own walk**, with its wordings (`hierarchy_listing.py`,
   `views/render/{export,primitives}.py`); `scripts/offline_run.py::short_of_its_own_walk` and `uneven_rounds` pin
   today's count: move them with it. `filed_arms`' "filed by its round's close alone" branch goes with link 2.
   The count sentence becomes `ArmSamples`' served `Said` (today `dashboard_rows.py::short_panel`, chart2's, and a
   page-composed "on N of M" in `webapp/components/searchpoint/SearchpointDrillIn.tsx::onPanel`): every read carrying
   a reading serves it, `LineArm.short_panel` reads it, the drill-in renders it.
6. **`WalkRead.cells` stops stitching held + asked** (`bench/node_context.py::bank_proposals`).
7. **The dashboard says its stop once**: `dashboard_fold.py::DashboardFacts.stop_reason` goes beside the served
   `stop`; `scripts/offline_run.py::stop_as_declared` and `tests/test_identity.py`'s `dashboard["stop_reason"]` read
   the served stop. Delete § 02 "The dashboard says its stop twice".

## Facts, red first (`tests/test_world_edges.py`, a new section; `tests/test_ruler.py` for link 4's rule)
1. An arm locked in short of its panel and caught up: the close names the caught cells, own walk + caught = held,
   L2's ELECTIONS line reads "locked in at <own walk>". Through `world.campaign` where a cheap shape does it (the
   offline legs `capo/gated`, `potter/crossed` do), else a rule table on the pure defs. Red today. It is the re-test
   of `docs/specs/code-debt-cleanup.md` § 05 "A closed arm files nothing…": delete the row.
2. A walk aborted on its errors: every cell the close holds for the arm is a `sample_scored` line of that arm and
   round. Red today. Delete § 02 "A cell that stops a walk files no…".
3. A close as v0.9.0 wrote it (with `panel_precision`, without `caught_cells`) does not load, by name.
4. (link 4) an L4 outer round serves what `panel_precision(leading rows, origin rows)` returns; a round with no
   outer proxies serves null. Delete § 01 "`panel_precision` is stored on the close".
5. (link 5) fact 1's arm reads short of its own walk only where its own walk is short; the listing, export and
   primitives word it so. (link 7) the served dashboard holds one stop field.

## Done when (count at a3e2a239b)
- `git grep -c "caught_cells" -- promptpotter/domain/records/rounds.py` 0 → ≥ 1, no default on it
- `git grep -c "fold.walked // self._block_size" -- promptpotter` 1 → 0
- `git grep -nE "\binterventions\b|\bIntervention\b|\bBABYSAT\b" -- promptpotter` 12 lines in 3 files → 0
- (link 4) `git grep -c "panel_precision" -- promptpotter/domain/records/rounds.py` 4 → 0
- Report `complexity_ledger.py` `package_lines` (113734; [est] +59 net: one filed fact, its served field, link 4's
  read-back) and `type_cycles` (7). Raise no row.

## Owns
`domain/{round,arm_reading,cycle_index,cycle_state}.py`, `domain/records/{rounds,lineage}.py`, `application/bench/
{cycle,resume}.py`, `application/runner/{measure,round}.py`, `application/scoring/{walk,closed_rounds}.py`,
`application/views/{readout.py,render/candidate.py}`, `infrastructure/store/lineage_queries.py`, `optimizers/potter/
dispatch/injections/layer_state.py`; free once x12-chart2 landed: `domain/{dashboard_rows,dashboard_fold}.py`,
`application/served_dashboard.py`, the generated contracts (by script), `tests/test_world_edges.py` (a new section),
`tests/test_ruler.py`; links 5-7's files: `bench/node_context.py` (`bank_proposals` and `.of`'s call only),
`hierarchy_listing.py`, `views/render/{export,primitives}.py`, `scripts/offline_run.py` (the three checks named),
`webapp/components/searchpoint/SearchpointDrillIn.tsx`,
`tests/test_identity.py` (the `stop_reason` read only); the debt rows.

## Not yours (a needed edit there is a stop: build what you can, report the rest)
x12-origin: `domain/results_health.py`, `scoring/paired.py`, `tests/test_scoring.py`. R6: `sample_measurement.py`,
`domain/spend.py`, `domain/records/money.py`, `domain/wire_record.py`, `tests/test_spend.py`. Also
`application/jobs/**`, `tests/{test_security,factories,test_gate}.py`, `scripts/offline_world.py`, `CHANGELOG.md`,
`behaviour_keys.json` by hand, `complexity_ledger.py` BASELINE. Public repo: no box campaign or job id.

## Expected to move (name each per leg, with why; anything else is a stop)
- The landing key, `docs/specs/*.generated.json`, the generated TS: `round_closed` gains a required field (link 1)
  and loses one (link 4); the served arm gains two fields.
- The wipe: a `round_closed` line written before link 1 stops loading, so the landing drops every campaign holding
  one and refunds its bills. Report what `land-data --dry-run` drops on the offline world, and whether an origin-only
  campaign holds a close.
- `behaviour_keys.json::fingerprints`: UNMOVED expected (the trace picks no new field; `cells` and `folds` keep
  their rows). Link 2 may move a leg that resumes an aborted walk on `arrival`; `offline_run.py::PressBill` counts
  the stop cell as sent-not-scored today (a bound, `most_wasted <= PRESS.cells`). A moved number is reported with
  its why, never edited there. `estimator` UNMOVED. `round_document_digest` moves (run data, wiped).
