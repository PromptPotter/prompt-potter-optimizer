# w-passes: W chain (b), one pass record family; a catch-up is a cell of its prior's pass (cloud · Opus)

**Binding and spec.** `briefs/common.md`, `briefs/bb-shared.md` and `briefs/w-shared.md` bind you. Your BASE is
**`10ff9e607`** (`arc/w-rounds2`), the rounds chain's landed tip: one `Round`, closed at its election, ADAPT
opening round N+1. Read `out/w-rounds-report` (the name map) and `out/w-rounds2-report` (what link 2 deleted:
`ElectionRecord`, `restate`, `settle_owed_outputs`, `_adapt_beside_overlap`) first. Round 0 keeps its own walk.
`common.md`'s ancestor check is against `10ff9e607`, not `origin/release/next`; report it. Equals-main is against
`10ff9e607`; potter's requests already moved there by their round stamp, so a move is yours only against `10ff9e607`.
The spec:
- `briefs/backbone.md` § 4 row **W** part (b), and the riders below;
- § 2 row 15 (Pass: `domain/records/passes.py` + `domain/pass_kinds.py`);
- § 3's `records/passes.py` line;
- § 5 V18;
- TD M5, which `backbone.md` cites for this part.

**The root.** A pass is stated in three record families:
- `records/sample_passes.py` holds `SampleStartedRecord`, `SampleScoredRecord`, `RaceStandingRecord` and
  `RaceCatchUpRecord`; `records/held_out.py` holds `PassGradedRecord` and `BenchScoredRecord`. A race pass, a
  held-out pass and a bench pass each file their own kinds.
- A catch-up buys a prior arm's cell so that the stop rule compares identical cells, on the prior's own pass
  (`CatchUps.passes`). It "records no pass of its own" (`scoring/turns.py::_ScoringPhase.caught_up`), so it files `RaceCatchUpRecord`. That record is then folded apart by
  `live_dashboard.py::CatchUpLogEntry` / `_handle_race_catch_up` and `readout.py::_handle_race_catch_up`
  (re-anchor after B8).
- An arm's state is filed at every turn: `ArmRecord(` at `measure.py:472,613,654,663`, `node_context.py:220,231`
  (re-anchor after B8) and `round.py:333`.

**The move.**
- Make ONE pass record family in `domain/records/passes.py`, its kind from `domain/pass_kinds.py`: opened, cell
  scored, graded.
- A caught-up cell is filed as a scored cell of its prior's pass. `RaceCatchUpRecord`, `CatchUpLogEntry`, both
  catch-up handlers and `caught_up`'s own filing go.
- The identical-cell scheduling (`CatchUps`, `Race.catch_up`) stays, unless bb-walk's turns already take a
  prior's owed cell as a turn. In that case it goes too. Decide it in-run and name the decision.
- An arm's state is filed at the decision that moves it.

**Build the collapse first, in this order:**
1. The two record files (83 + 45 lines) become `passes.py` (≈150).
2. Catch-up's record and folds go. Measured at `dc59cdead`: `RaceCatchUpRecord` 18, `caught_up` 27, the
   dashboard's three pieces 23, the readout's handler 6. `git grep -c CatchUp` counts 25 lines in 7 files.
3. `ArmRecord`'s per-turn filing.

**Carry these.** Re-run each re-test at your base; the counts are at `dc59cdead`.
- The `sp_hash` rider (§ 2 row 26).
  - Verified at `dc59cdead`:
    - `stable_hash` takes a prefix of one sha256 hexdigest (`shared/hashing.py:75-77`).
    - `config_key` hashes the chain it is handed, at `ADDRESS_HEX`, and adds no keying. Its caller
      `datasets/loaders.py::archive_entry` hands it the chain keyed by cell identity.
    - `sp_hash` hashes `schema.node_configs(params)` at `ID_HEX`.
  - So one derivation keeps every byte: `sp_hash` is `config_key(schema.node_configs(params))[:ID_HEX]`, and the
    archive's stored `prompt_fields_id` still joins.
  - The empty chain's `""` (`pipeline_schema.py::sp_hash`) refuses at the schema's read.
  - Re-test: one hashing body behind `sp_hash` and `config_key`; `measurement_archive.py`'s pin assert is
    unedited; and an archive row filed at your base reads as the same individual at the tip (`arms.py`'s
    rebuild check passes on it). If `sp_hash` must change length, stop: that moves every archived id.
- (area 04) "`SampleIndex`'s fold row carries a `degraded` nobody reads". The element leaves
  `SampleFoldRow.cells` (`store/archive_queries.py`; `intelligence/indexes/sample.py:83`). This is a CACHE row:
  first check that it refolds from the archive's cells, else stop.
  - Re-test: `git grep -n "_degraded" -- promptpotter/application/intelligence` is empty (1).
  - The row's own re-test also matches `datasets/origin_resolve.py::_degraded_cause`, so narrow it in the row.
- (area 03) "`declare_line_bench` re-derives its scorer". `Session` carries the locked config, and
  `bench/line.py::declare_line_bench`, `scorer_setup` and `views/measurement_log.py` read the session's scorer.
  If the locked config needs a field, it goes on `records/run_wiring.py::ScoringLockedRecord`.
  - Re-test: `git grep -n "Resolution(config" -- promptpotter/application` is empty (2).
- Build these two rows bb-walk filed onto W (w-shared § Rows batch 7 handed W):
  - "A call's span starts at its landing less the duration its backend reported": `TokenUsageRecord.sent_at`,
    stamped at `spend_book.py::Admission.__init__` (that block only of `records/money.py`, which is `w-money`'s
    file), read by `cycle_state.py::_call_spans`; `offline_run.py::_MISSED_CALLS` goes. Use its re-test;
  - "A block race files an `ArmRecord` every turn". Use its re-test.
  Flights stay records (bb-walk decided it); `FlightRecord` is not deleted.

**What you reshape:**
- RUN, wiped: `sample_started`, `sample_scored`, `race_standing`, `pass_graded` and `bench_scored` become one
  family; `race_catch_up` is deleted; `arm` is filed less often; `token_usage` gains `sent_at`.
- CACHE: `SampleFoldRow` drops by row and refolds.
- No SURVIVOR and no data-root row.

**Identity.** Decisions and requests stay unmoved on every leg, because the same cells are bought; only the
ledger and the derived files move. A moved decision or request stops the chain with its leg. A key moves only
where a member binds a name you change: `scoring/race_protocol.py` is rank G, and members import it.

**Owns:**
- `domain/records/{passes,sample_passes,held_out,provider}.py` and `domain/{pass_kinds,arms,bench}.py`;
- `runner/measure.py`, `scoring/{walk,turns,search_point_scorer,race_protocol}.py` (re-anchor after B8),
  `bench/{held_out,line}.py` and `run_phase_control.py`;
- `intelligence/indexes/sample.py` and `store/archive_queries.py::SampleFoldRow`;
- the hash in `domain/{pipeline_schema,search_point}.py` and `store/measurement_archive.py`;
- the scorer reads in `views/measurement_log.py` and `initialization/wiring.py`.

It shares these, by w-shared:
- the `ArmRecord` filers in `bench/node_context.py` and `runner/round.py:333`;
- the catch-up arms of `cycle_state.py`, `live_dashboard.py` and `readout.py`, and `_call_spans`;
- `evidence/read.py`, `session.py` and `run_phase_control.py`, which you own.

`w-status` starts from your tip. `w-money` runs beside you.

**Done when:**
- one module declares every pass record kind;
- `git grep -cE "RaceCatchUpRecord|CatchUpLogEntry" -- promptpotter` is 0, and `CatchUps` stays only if decided
  in-run;
- the carried re-tests pass;
- decisions and requests are unmoved on every leg, and the derived files are named;
- package lines are given against ≈ −120. That is measured: the merge's −0 to −20, catch-up's 74 lines less
  the filing as a pass cell, and the arm filers. Give `type_cycles` and `ladder_edges` with it;
- the full gate is green.
