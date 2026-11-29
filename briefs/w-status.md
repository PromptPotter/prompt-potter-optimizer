# w-status: W chain (d), status is three axes and a cycle's end restates nothing, plus potter's and the config's riders (cloud · Opus)

**Binding and spec.** `briefs/common.md`, `briefs/bb-shared.md` and `briefs/w-shared.md` bind you. Your BASE is
**`9735d683b`** (`arc/w-passes`), the stack rounds → rounds2 → passes. Read `out/w-rounds-report` (the name
map), `out/w-rounds2-report` (close at the election; `ElectionRecord` and the restatements gone) and
`out/w-passes-report` (one pass family; `RaceCatchUpRecord` gone) first. Round 0 keeps its own walk.
`w-select` (the selection derived from the config: `PreparedRun.optimizer` and `close_cycle(selected=)`) runs
beside you on `arc/w-rounds2`; leave those two alone. `common.md`'s ancestor check is against `9735d683b`, not
`origin/release/next`; equals-main is against `9735d683b`; report it. The spec:
- `briefs/backbone.md` § 4 row **W** part (d), and the riders below;
- § 2 row 22;
- § 5 V19 and V20;
- BU § 1.16 and D8, which § 2 cites.

**The root.**
- `cycle_final` (`records/lineage.py::CycleFinalRecord.final`, written at `runner/entry.py:233`) and
  `cycle_index.py::CycleIndex` (re-anchor after B8; `stop_reason`, `finished_at`, `error`, `interrupted_round`, `final`) restate the
  stop, the error and the end that their own records state.
- Status is spelled twelve ways:
  - `DashboardState` (`phases.py:453`, with its pause words);
  - `StatusMark` with `STATUS_MARK_INFO` (`cycle_index.py:90`, re-anchor after B8; served on `RunStatus.mark`, read by
    `webapp/components/shell/{JobsDock,sidebar/CampaignRowLabel}.tsx`);
  - `JobStage` (`job.py:27`);
  - all of them beside `CampaignPhase`, `StopReason` and `RunPhase`.
- `ERROR_CATEGORY_INFO.stops` holds a refused send's stop and a banked hole's stop in one field. Its readers are
  `run_stop.py:53,116,131-142`, `inner/spawn.py:90,385` and `scoring/walk.py:391` (lines at the batch-7 tip).

**The move.** Three axes and no more:
- `CampaignPhase`: where the loop is;
- `StopReason`: why it stopped, with its `STOP_REASON_INFO` row carrying the outcome, category and cause;
- `RunPhase`: what the producer is doing, derived.

`cycle_final` and `CycleIndex` keep only what no other record states. `stops` splits so that one table owns each
meaning; a record that carries the shared stop splits its field too, which is why this rides W.

**Build the collapse first** (spans measured at `dc59cdead`):
1. Delete `DashboardState` and its words (31 lines), `StatusMark`, `StatusMarkInfo` and `STATUS_MARK_INFO` (35),
   and `JobStage` with `_JOB_STAGES` (5).
2. Remove the restated fields.
3. Split `stops`.

Then decide the rest along the root, and name each one's end in the report:
- `StopOutcome` (17 files), `PauseCause` and `StopCategory` become fields of the reason's row;
- `ProducerState` becomes `RunPhase`'s input, or goes;
- `LaunchState` (`LAUNCH_MOVES`) and `LifecycleStatus` (a campaign's archive state) are not run statuses and stay.

**A survivor.** `Job.stage` holds `RunPhase` values on the job file. Its bytes stay: the alias goes and the
values stay (V20). If the field itself changes, ship a one-shot migration (`maintenance/migrations/`, one
`MIGRATIONS` line) and name it.

**The riders.** You own the rider lines of `optimizers/potter/**`; `w-rounds` owns the round-class names.
Counts are at `dc59cdead`; re-run each re-test at your base.
- (03) "A refused send's stop and a banked hole's stop share one field". Re-test:
  `git grep -n "BACKEND_HOLE" -- promptpotter/application` names `panel_gate_tripped` alone (3), and `stops`
  for SERVER agrees.
- (09) "A whole-candidate verdict books a placeholder axis": `failures.py::ValidationFailure.axis` becomes
  optional, and `potter/validators.py::_collapse` names none. L2's failure JSON moves, so potter's requests move.
  Re-test: `git grep -c 'axis="variant"' -- promptpotter` is 0 (1).
- (09) "'wound' survives": rename it in `dispatch/injections/wounds.py`, `layout.py` and `validators.py`. This
  re-keys potter. Re-test: `git grep -c wound -- promptpotter/application/optimizers` is 0 (8).
- (07) "The L2 steer" (only that half of the row): the steer becomes a named layer of `l1_generate`'s config,
  through `layer_fold.py::fold_layers`, riding `NodeContext.knobs`. `potter/records.py::L2Memory.steered`,
  `steered_layout` and `steered_onto` go, and their readers move: `l1.py`, `members.py`, `layer_state.py` and
  `prompts.py`. Re-test: `git grep -nE "steered_layout|\.steered\(" -- promptpotter` is empty (7).
- (01) "What a child moved over its parent is computed twice": `CandidateDelta` is built from
  `opt_search_point.py::loci()`. Change only call lines in `export.py` and `hierarchy_subtree.py`. Re-test: one of
  `candidate_delta` (10 lines) and `loci_moved_from` (5) is left.
- (07) "A knob's provenance is diffed": `authored.py::_campaign_block` lays `defaults.yaml` apart, and the mint
  records a bench key's stamp (`records/run_wiring.py::PipelineRead`, beside `knob_layers`). Re-test:
  `pipeline_responses.py::_knob_rows` reads no `campaign_defaults()` (1).
- (13) "`operator_notified` has no writer". Re-test: `git grep -c operator_notified -- promptpotter/domain` is
  0 (1). A workspace `events.jsonl` that holds it drops as one file.

**What you reshape.**
- RUN, wiped:
  - `cycle_final`, `index.json` and `dashboard.json`;
  - the record field that carries `stops`;
  - potter's `optimizer_state` on `round_closed`, for the steer and `axis`;
  - `resolved_run`, for the stamp;
  - the workspace ledger.
- SURVIVOR: `job`, whose bytes are kept.

Regenerate `types.generated.ts` for your gate.

**Identity.** potter re-keys through the wound injection's name, and its requests move through `axis`, the steer
and `CandidateDelta`. Name each move per leg. Every other built-in stays unmoved.

**Owns:**
- `domain/{phases,cycle_index,cycle_result,job,failures,candidate_diff,opt_search_point,layer_fold}.py` and
  `store/campaign_store.py` (`CycleIndexProjection`; money keeps its own lines there);
- `domain/records/{lineage,run_phase,workspace,run_wiring,error}.py`;
- `run_stop.py`, `pipeline_resolve.py`, `pipeline_responses.py` and `datasets/authored.py`;
- the potter rider lines;
- the two webapp files.

Your status lines in these files are shared, by w-shared:
- `cycle_state.py`, `live_dashboard.py`, `readout.py`, `served_dashboard.py` and `hierarchy*.py`;
- `entry.py`, `inner/spawn.py`, and the `stops` read in `scoring/walk.py`.

Every one of those files that batch 7 moved re-anchors after B8. `w-money` runs beside you.

**Done when:**
- `git grep -cE "DashboardState|DASHBOARD_STATE|StatusMark|STATUS_MARK|JobStage|_JOB_STAGES" -- promptpotter webapp ':!*.generated.*'`
  is 0 (76 lines in 9 files at `dc59cdead`), and the report places every vocabulary on an axis;
- the re-tests pass;
- every move is attributed per leg, and the derived files are named;
- package lines are given against ≈ −200 (71 measured lines of tables, plus the restated fields and the riders,
  less the stamp), with `type_cycles` and `ladder_edges`;
- the full gate is green.
