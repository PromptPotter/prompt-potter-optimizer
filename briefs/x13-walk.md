# x13-walk: a walk is a filed subject. Its opener names it on the lines it writes, and every reader reads it from there

BASE: `origin/release/next` (8d5ad6a51). SPEC: this brief, whose § The plan below is the planner's traced design
(its file:line reads were taken at `ae81b6bb0`, one commit below your BASE), plus `common.md`.
References:
- `origin/out/x12-reply2-report:report.md` and `origin/arc/x12-reply2`: a skip keyed by walk ordinal that the fold
  counts. Mine its leg fixes. Do not take its fold counter; the opener files the ordinal.
- `briefs/x12-ledger.md` on this branch: an earlier, unsent plan of the same fact. Its traces are evidence; its shape
  (`caught_cells` beside `cells`, seven links, three unrelated) is superseded by this one.

## Why this chain is shaped this way
A day of fixes kept re-deriving one fact at each reader: which walk a cell belongs to (its ordinal; own draw or
catch-up). Those fixes were the count sentence "n of m", the skip's key and depth, `WalkRead.cells`' stitch, the
readout's decided-in block and the chart's overlap caption. The fact lives in memory (`bench/cycle.py::ArmWalk`)
and in merged sheets.
This chain files it ONCE, at the opener, on the records the walk already writes, and every holder reads it. The
owner and every holder are in your Owns. If your census at BASE finds a holder not listed, it is yours: widen Owns
and say so in the report. Never file a holder as "the open half" of a row.
v0.9.1 is a data-shape break. Old run data is wiped, there is NO backward compatibility, NO migration and NO
reader of two shapes. The landing key moves; name what stops loading.

## Lands beside
`x13-world` builds at the same time and shares one file: `scripts/offline_run.py` (it owns `banked`,
`round_bills_as_filed` and a new no-cost leg; you own `SKIP_AT`, `short_of_its_own_walk`, `filed_arms` and
`uneven_rounds`). It lands first. Your report regenerates `behaviour_keys.json` on the final base when the integrator
rebases you; do not wait for it.

## Done when
- The four fact tests below were red at BASE (show each) and are green at your tip.
- Each link's deletion greps are at target.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause.
- Equals-main moves are named per leg.
- package_lines does not rise; this reshape should net-delete.
"All checks green" alone is not done. Public repo: no box ids. Not yours: `CHANGELOG.md`, `complexity_ledger.py`
BASELINE.

## The plan (planner, traced; [U] = not verified, check it before building on it)
**Trace (a), with evidence.**
- Every walk of every kind opens through `scoring/walk.py::open_walk` (`WalkOpening`; 8 call sites (m):
  `runner/measure.py` 2, `bench/node_context.py` 1, `bench/held_out.py` 2, `bench/line.py` 1,
  `scoring/search_point_scorer.py` 1, `scoring/turns.py::_catch_up` 1). Its `MeasuredPass` is built at one site and
  written on `SampleStartedRecord` and `SampleScoredRecord` at one site each (`walk.py::_started`,
  `WalkState.sample_scored`).
- A catch-up is `turns.py::_catch_up`: `open_walk(WalkOpening(sp, [sample], prior), kind=role)`, so its line reads
  `individual_id=prior, role=<prior's>, sample_idx=0, sample_total=1` (m). Nothing on the line or on any `ArmRecord`
  says it was a catch-up; `runner/measure.py::_walk_population` l.585-589 then merges it into the arm's sheet
  (`filled_from`) and into `ArmWalk` (m).
- The x12-ledger planner's objection stands for what it tested: `domain/scoring.py::WalkedCell` is
  `tuple[str, str, bool]`, shared by the close's `cells`, `panel_cells`, held-out and line passes (m). A slot there
  is wrong. **It does not apply to the cell's ledger line**, which already names round, individual and role.
- An arm's states are per walk already: `_Walked.expected_samples` is that walk's ask, and a parent re-read in the
  same round appends a second `Proposed → …` series under the same key (`measure.py` l.516-520) (m).
- Three holders of a walk's identity exist beside the sheet: the skip fold (`cycle_state.py` l.649-653, keyed
  `(round, arm)`), reply2's counter (`held.walks`, counted by the fold), and the operator's command
  (`command_payloads.py::SkipSearchpointPayload` names no walk; `run_phase_control.py::spend_skip` acks
  `skips[0]` for whichever walk steps next (m), which is how gepa at `SKIP_AT=3` cut the parent's read to 0 rows).

**Decision.** The walk's identity is filed by the opener, on the records the walk already writes:
- **Record**: `records/passes.py::_Cell` gains `walk: int | None` and `draw: Literal["own", "catch_up"] | None`;
  `domain/arms.py::_Walked` gains `walk: int`; `Skipped` gains `depth: int` (the cells that walk had taken).
  All required, no default: an old line must not load. "Re-read" is not a third `draw`: it is `role == PARENT`,
  already on the line.
  - `_Cell` is the base of every pass's line, bench passes included (its `.arm` is `None` there). Both fields are
    `None` exactly where `PASSES[role].arm` is false, checked by a validator: a pass no arm walks names no walk.
  - A catch-up line takes the ordinal of the prior's walk whose sheet it joins. It never advances the ordinal.
  - The skip: the command's handler stamps the arm and walk stepping when it is acted, from the fold, onto the
    acked command; the five doors send what they send today [U: `commands/loop_commands.py`, `command_log.py`
    not read to the ack].
- **Owner**: `scoring/walk.py::WalkOpening` / `open_walk` (the ordinal is read once from `StandingRounds` at the
  opening, where `skipped` is already read (m, `measure.py` l.538-542), and stamped; the fold reads it, never counts).
- **Fold clause**: `domain/cycle_state.py::CycleState` (the `ArmRecord` and `SampleScoredRecord` arms): `skipped`
  keyed `(round, arm, walk)`; per `(round, arm)` the caught keys.
- **Close**: `records/rounds.py::RoundClosedRecord` states `caught: dict[ArmKey, list[str]]` off the fold. It must,
  because a closed round is read off its close alone and a fork's restatement is "the round WHOLE" (m, l.629-640);
  `cells` stays the whole sheet (the race and election read one sheet).
- **View field**: `domain/arm_reading.py::ArmSamples` serves `own`, `caught` and the count sentence as one `Said`
  (null on a live arm no line states: unknown, never 0). It is the sentence's one owner; it lands once.

**Holders = Owns** (re-run at BASE; counts at `ae81b6bb0`):
- `git grep -nE "WalkOpening\(|open_walk\(|MeasuredPass\("`: the 8 opener sites above + `walk.py` 3.
- `git grep -nE "SampleScoredRecord\(|SampleStartedRecord\("`: `walk.py` 2, `cycle_state.py` 3,
  `dashboard_fold.py` 2, `narration.py` 1, `records/passes.py` 2, `tests/factories.py` 1.
- `git grep -nE "\.skipped\b|skip_at|SkipSearchpoint|spend_skip"`: `commands/loop_commands.py` 2,
  `run_phase_control.py` 1, `runner/measure.py` 3, `scoring/turns.py` 2, `scoring/walk.py` 5,
  `domain/command_payloads.py` 1, `cycle_state.py` 4, `infrastructure/store/command_log.py` 3,
  `scripts/offline_run.py` 10, `tests/test_scoring.py` 5, `tests/test_security.py` 2, `tests/test_spend.py` 1
  (`library.py`, `archive_maintenance.py`, `config/prompt_blocks.py` hit on another `skipped`: read, not owned).
- `git grep -nE "PhaseEnd\b|\.caught\b"`: `turns.py` 5, `measure.py` 2, `search_point_scorer.py` 3;
  `bench/cycle.py::ArmWalk`, `RoundContext.asked/walked/cut_on`.
- `git grep -nE "ArmSamples\b|short_of\b|short_panel"`: `arm_reading.py`, `dashboard_rows.py` 8 (`short_panel`,
  `LineArm`), `served_dashboard.py` 2, `hierarchy_listing.py::candidate_figures`,
  `potter/dispatch/injections/layer_state.py::_how_won`, `views/render/{candidate,export,primitives}.py`,
  `results_health.py` 3, `scripts/offline_run.py` 3 (`short_of_its_own_walk`, `filed_arms`, `uneven_rounds`),
  `webapp/components/searchpoint/{SearchpointDrillIn,SubjectHeadline}.tsx`,
  `webapp/components/candidates/FitnessChart.tsx`, `webapp/lib/derivations/candidate-views.ts`,
  `webapp/lib/types/candidate.ts`, 5 test files.
- `git grep -nE "fold\.walked|\.walked //"`: `views/readout.py::on_arm_concluded`, `views/render/candidate.py` 2,
  `views/render/phase.py` 2, `arm_reading.py`, `cycle_state.py`.
- The close: `records/rounds.py`, `domain/round.py::RoundRows`, `runner/round.py`, `scoring/closed_rounds.py`,
  `bench/resume.py`, `infrastructure/store/lineage_queries.py`.

**Links** (one commit each):
1. The line names its walk and draw; the fold keys the skip by it; `SKIP_AT` returns to 3; the skip command names
   its walk (`+70 / −35`).
2. A walk-stopping cell files its line: `walk.py::Walk.take` appends `sample_scored` before the abort `return`
   and the second `raise StopLoop` (m, l.447-455) (`+6 / −4`).
3. The close states `caught`; `ArmSamples` serves own, caught and the sentence; the five wordings, `_how_won`,
   the readout block, `LineArm.short_panel`, the drill-in's composed "on N of M" and `SubjectHeadline`'s `find`
   join read it (`+60 / −75`).
4. `WalkRead.cells` stops stitching held + asked (`bench/node_context.py::bank_proposals`) (`+5 / −15`) [U].
5. `panel_precision` leaves the close (4 hits in `records/rounds.py`, 8 in `dashboard_rows.py`, `l4/proxies.py`,
   `OuterSignalPanel.tsx`); measure one serve before and after; an archive read per poll is a stop
   (`+30 / −28`).
6. `interventions` / `Intervention` / `BABYSAT` go (12 hits: `cycle_state.py` 8, `cycle_index.py` 2,
   `records/lineage.py` 2); fix `CycleIndex`'s false "no code reads it" (`+2 / −22`).

- **Total** `+173 / −179` [est]. The first reshape that should not grow the package; x12-ledger expected +59.
- **Wipes**: `sample_started`, `sample_scored`, `arm` and `round_closed` lines stop loading, so the landing drops
  every campaign that scored a cell and refunds its bills. Landing key moves. Count first:
  `ls .promptpotter/projects/*/campaigns`.
- **Fact tests, red at base** [U]:
  (1) an arm locked in at 20 and caught up to 38: 18 lines read `draw: catch_up`, the close's `caught` names them,
  `ArmSamples.own == 20`, L2's line reads "locked in at 20";
  (2) gepa, skip pressed on the parent's second walk at `SKIP_AT = 3`: that walk is cut at its depth, no other walk
  is, and a replay of an earlier `Measured` of the same arm does not erase it;
  (3) every cell a close holds is one `sample_scored` line of that arm, round and walk;
  (4) a close as v0.9.0 wrote it does not load, by name.
- **[U] to check in link 1, not assumed**: a round paused mid-race and resumed. The earlier launch's `catch_up`
  line stands on the ledger, so the fold keeps the fact; whether the resumed walk re-takes the cell and files a
  second `own` line for it I did not trace (`bench/resume.py`, `turns.py::filed_reads`). Rule to hold: the first
  line for `(round, arm, cell)` states its draw. If the resumed walk cannot know, stop and report.
- **Chain**: one cloud chain. It shares `records/rounds.py`, `domain/round.py` and `dashboard_rows.py` with H, so H
  runs after it, never beside it.
