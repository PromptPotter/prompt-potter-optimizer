# Recon: what the backbone plan named for removal, and what still stands at `land/w`

Refs: plan tip `ff429d376` (its `promptpotter/` tree is identical to `origin/main` 2ac02a80e), tip `land/w` (a94f68ad0).
Method: `git grep -wc` of every named symbol at both refs, top-level def spans from `git show`, per-commit
`git diff --numstat c^ c -- promptpotter`, and the bodies of the move commits. Paths are under `promptpotter/`.
A def's line count is its span at `land/w`. Commit attribution is by the move's commit, not `git log -S` per item.
Nothing in `origin/main..land/w` is on main yet.

## 1. Top section

**Whole package:** 407 `.py` files / 114,428 lines at the plan tip; 408 files / 114,512 lines at `land/w` (+84).
All 39 commits: +12,306 / −12,171, net **+135** = refactor commits **−287** + non-plan commits **+422**.

### Planned against measured, per move

"Standing, named" is the current size of survivors the plan listed for deletion and I found by name. A class
that is to merge into a keeper is counted whole, so this column is generous per item and still a floor overall.
"Standing, at most" is the plan's figure less what was deleted, the ceiling if every unnamed count in the plan
("x3", "8 to 2") is real. The gap between the two is undetermined, not standing.

| Move | Planned deleted | Commits | Measured (+added / −deleted, net) | Deleted for real | Standing, named | Standing, at most | Plan wrong, at least |
|---|---|---|---|---|---|---|---|
| N0 | +120 (scripts) | 5beb9c85f | +21 / −1, +20 | n/a | n/a | n/a | n/a |
| N1 | 150 | 5e29373b5 | +5 / −39, **−34** | 34 | 38 | 38 | 78 |
| N2 | S | 9173b793f (shared with N14) | +366 / −362, +4 | 0 | 0 | 0 | 0 |
| N3 | 150 | 628a14864 | +1,036 / −774, **+262** | 0 | 42 | 42 | 108 |
| N4 | 400 | 3ff70c995 | +537 / −603, **−66** | 66 | 65 | 150 | 184 |
| N5 | 100 | 21ce90885 | +168 / −257, **−89** | 89 | 9 | 11 | 0 |
| N6 | 100 | 84cfccb03 | +295 / −266, **+29** | 0 | 0 | 15 | 85 |
| N7 | 670 | ffe348d9d, 2031dc39d | +898 / −906, **−8** | 8 | 378 | 630 | 32 |
| N8 | 600 | 7a0e1b301, 2df7326f1 | +942 / −926, **+16** | 0 | 184 | 600 | 0 |
| N9 | 450 | c814a0b4d | +841 / −851, **−10** | 10 | 160 | 440 | 0 |
| N10 | 650 | dc59cdead, 3b638e59c | +2,449 / −2,577, **−128** | 128 | 429 | 522 | 0 |
| N11 | 200 | f256f5dc0 | +209 / −217, **−8** | 8 | 0 | 0 | 192 |
| N12 | 180 | 551dc98a0 | +153 / −210, **−57** | 57 | 12 | 123 | 0 |
| N14 | ≈ 0 | 71a218d43 | +210 / −195, +15 | n/a | n/a | n/a | n/a |
| W | 1,400 (re-counted 620) | 11 commits, listed in §2 | +2,233 / −2,520, **−287** | 287 | 193 | 333 | 780 |
| unplanned refactor | 0 | 9b1600061 (infrastructure names no connector) | +321 / −267, +54 | | | | |
| **Total** | **5,050** | | **−287** | **687** | **1,510** | **2,904** | **1,459** |

Reconciliation: 5,050 planned = 687 deleted + 1,510 standing by name + 1,459 plan wrong + 1,394 undetermined.
The 687 deleted is offset by 400 lines the same refactor commits added (N3's Protocol face +262, N2 +4, N6 +29,
N8 +16, N0 +20, N14 +15, the connector edge +54), which gives the measured −287.

Non-plan commits (+422): 80b7104ea model catalogue +36, 7446853a2 ReadParams +37, eb98e8e57 notices +90,
ae6d53e02 lock-file perf +188, 8b221dafe n8n secret +7, 7ebedc8df landing fix +52, 74fe361f9 +4, 48ef5ca67 +8,
2aee92266 and 9bdeaf34c 0.

- **STANDING and RE-HOMED total: 1,510 lines by name, at most 2,904.**
- **PLAN-WRONG total: at least 1,459 lines, at most 2,853.** W is 780 of it. N11, N6 and N3 had a line
  figure with no named inventory behind it, and every root of N11 is in.
- **Undetermined: 1,394 lines**, all in the plan's counted-but-unnamed items (N8 416, N9 280, N7 252, W 140,
  N12 111, N10 93, N4 85, N6 15, N5 2). Their hit counts are mostly unchanged, so some of it stands.
- **CANCELLED:** the group budget pot. It removes no deletion lines: it was N13's addition plus one clause of W(c).
- **Which side was wrong:** both, about evenly on what can be named. The chains landed N7 to N10 as file moves
  with the same bodies and left at least 1,510 lines standing; the plan claimed at least 1,459 lines that were
  never there to delete, and never enumerated another 1,394.

The 620 re-count of W comes from the brief; I did not find it in the endstate documents.

Two structural facts behind the table:
- Planned new files never created: `application/optimizer_knobs.py`, `application/optimizer_identity.py`,
  `application/scoring/pass_run.py` (its driver exists, in `search_point_scorer.py`), `infrastructure/store/root.py`,
  `infrastructure/projections/projection.py`, `domain/line_fold.py`. `domain/spend_rollup.py` (407) was to fold
  into `money_fold.py` and still stands.
- What the moves did buy: `type_cycles` 51 → 18 and a `ladder_edges` count (14) in `scripts/complexity_ledger.py`.

---

## 2. Per move

Status words: GONE, STANDING, RE-HOMED, PLAN WRONG, UNSURE, CANCELLED, KEPT (a commit body says it stays on purpose). "old" = at `ff429d376`.

### N1. Delete what has no reader (planned −100 to −250; measured −34; 5e29373b5)

| Item | Status |
|---|---|
| `CampaignConfig.identity()` (0 callers), `_TREATMENT_OWNED` | GONE |
| `query_loop.py::WalkRecorder` (8 lines) | GONE |
| `pipeline_resolve.py::draft_budget`, `_source_pipeline` (12) | GONE |
| `jobs/mint.py::mint_framed_cycle` (19), `mint_framed_arms` (29) | GONE (0 hits at `land/w`; dc59cdead, N10) |
| `search_point_scorer.py::score_search_point` forward | STANDING, `application/scoring/search_point_scorer.py::score_search_point`, 19 lines, 8 hits in 4 files |
| `pipeline_resolve.py::draft_served` | STANDING, 2 lines. PLAN WRONG that it has no reader: 15 hits in 6 files |
| `pipeline_resolve.py::mint_facts` | STANDING, 4 lines, 6 hits in 3 files |
| `pipeline_resolve.py::campaign_connector` | STANDING, 3 lines. PLAN WRONG on readers: 14 hits in 7 files |
| `pipeline_resolve.py::draft_config` | STANDING as a name (3 hits in 2 files); UNSURE what it is now |
| `domain/bench.py::CampaignRefusal` (repeated inside `PassRefusal`) | STANDING, `domain/bench.py::CampaignRefusal`, 10 lines, 14 hits in 4 files |
| `domain/campaign.py` `ArmName` duplicate | STANDING: `domain/campaign.py:109` (an annotated `str`, 1 line) and `domain/paired_reading.py:245` (a class). Two different things under one name: a rename, not a deletion |
| pass-throughs in `jobs/quota.py` and `launcher/admission.py` | UNSURE: not enumerated. Both files shrank by moving code to `jobs/holds.py` (N10) |

### N2. Imports keyed by bound names (S; 9173b793f)

DONE. `scripts/offline_run.py::_unvouched` exists at both refs (it was to change, not go). No deletion planned.

### N3. Fenced member imports (planned ≈ −150; measured +262; 628a14864)

| Item | Status |
|---|---|
| Member imports of `bench.node_context` (13), `resume_and_fork.replayers` (5), `bench.llm_call` (3), `llm.telemetry` (2), `optimizer_manifest` (6) | GONE: 0 at `land/w` |
| The contract's four upward `TYPE_CHECKING` imports | GONE: the block names `domain` only |
| Read declarations move to the contract as Protocols | DONE, and it is the growth: `optimizer_contract.py` 856 → 1,133 (plan ≈ 780). `node_context.py` keeps the implementations as `Bench*` (838 → 786, plan ≈ 650) |
| Knob half → `optimizer_knobs.py` (≈ 260) | NOT DONE (a split, 0 lines): file absent; `optimizer_contract.py::MemberCoupling` stands, 16 lines |
| Identity → `optimizer_identity.py` (≈ 220); `BehaviourKeys` leaves the contract | NOT DONE: `optimizer_contract.py::BehaviourKeys` STANDING (16 lines), `optimizer_manifest.py::behaviour_key` STANDING (33); manifest 1,148 → 1,152 (plan ≈ 760) |
| Coupling shapes 3 → 1 (`MemberCoupling`, `Coupling`, `ConfigCoupling`) | STANDING, all three: 12, 11 and 3 hits. `config_map.py::Coupling` 10 lines |
| Potter vocabulary out of `domain` (`ValidationReason.L1_*`, `layer_parse_failure`, `NurseOwner`) | STANDING: 10, 1 and 4 hits, unchanged. A move, 0 lines |
| The −150 itself | PLAN WRONG: nothing named sums to it; the move adds a declared face by design |

### N4. One run context (planned ≈ −400; measured −66; 3ff70c995, then 04f9f4f0b −1)

| Item | Status |
|---|---|
| `RunObservers` (41 lines; file `run_observers.py` 240) | GONE as a class and a file. Its content is RE-HOMED as planned ("to their owners"): `declare_run_stop` → `application/runner/entry.py` (28), the wiring declaration → `initialization/wiring.py::declare_run_wiring` (28), the roster → `application/session.py::project_every_cycle` / `cycle_projections`, `end_run_on` → `run_stop.py::run_end` (31). About 100 lines the plan counted as deleted: PLAN WRONG |
| `Session` (old 128 lines) | RE-HOMED as planned: `application/session.py::Launch` (70) + `Session(Launch)` (45). `session.py` is 328 (plan ≈ 300) |
| `LaunchState` (old 24) | RE-HOMED as planned: `session.py::LaunchSpan` (32) + `SessionState` (11) |
| `ScorerSetup` | STANDING, `application/session.py::ScorerSetup`, 12 lines |
| `LaunchClock` | STANDING, `application/session.py::LaunchClock`, 9 lines |
| `PreparedRun` | STANDING, re-homed `runner/run_init.py` → `application/initialization/open_cycle.py::PreparedRun`, 9 lines, 13 hits |
| `OpenedCycle` | STANDING, `application/initialization/mint.py::OpenedCycle`, 17 lines, 15 hits in 2 files (old 22 in 5) |
| 7 `RunScope` fields that restate the context | 1 GONE (`spawn`, f256f5dc0). 6 STANDING in `infrastructure/run_scope.py::RunScope`: `account`, `ledger`, `memory`, `judge_cache`, `determinism`, `abort_check`, about 18 lines. The class has 15 fields; file 143 → 125 (plan ≈ 90) |
| `Cycle`'s context half (`bench/cycle.py` 509 → ≈ 450) | UNSURE: 501; the half is not delimited in the plan |
| `session: Session` sites | 116 → 91 (given) |
| `Session.bound_campaign` | GONE. `bound_resolution` STANDING: 38 hits in 17 files (old 34 in 15) |

### N5. The end of a run is one value (planned ≈ −100; measured −89; 21ce90885)

| Item | Status |
|---|---|
| `LoopEnd` (10 lines) | GONE, replaced by `domain/stop.py::RunEnd` |
| `end_run_on` (16) | GONE, replaced by `run_stop.py::run_end` |
| `query_loop.py::_budget_stop` (7) | GONE; `budget_stop` has one def, `application/run_stop.py:111` |
| `_CycleOutcome` | STANDING, `application/runner/entry.py::_CycleOutcome`, 9 lines |
| Two of the three stop-declaring doors in `entry.py` | STANDING: `declare_run_stop` is still called at `entry.py:233`, `:258`, `:466` |
| `domain/stop.py` ≈ 300, `phases.py` 878 → ≈ 450 | NOT DONE (a split): `stop.py` is 46, `phases.py` 880 |

### N6. One store root and one append door (planned ≈ −100; measured +29; 84cfccb03)

| Item | Status |
|---|---|
| `append_record` → `infrastructure/ledger.py` | DONE (`ledger.py:67`) |
| `Stores.declare_stop` / `declare_ended` and siblings → the campaign store | RE-HOMED as planned: `infrastructure/store/campaign_store.py:196-240`. `Stores` class 135 → 64 lines |
| Second append door `CampaignStore.append` | STANDING, `infrastructure/store/campaign_store.py:288` (old `store.py:212`). BU wanted one door; BACKBONE is silent on this one. UNSURE if still planned; size not measured |
| `store/root.py` leaf (≈ 120) | NOT DONE: file absent |
| `data_root.py`, reuse cache, `heartbeat.py` re-homed | DONE (moves) |
| The −100 itself | PLAN WRONG: the move has no named deletion |

### N7. One fold of a cycle (planned ≈ −670; measured −8; ffe348d9d step a, 2031dc39d step b; W's d1e7ce3b4 −26 and a94f68ad0 −5 worked the same root)

`campaign_store/ledger_scan.py` (1,158) is gone as a file and **RE-HOMED whole** as `domain/cycle_state.py`
(1,209, plan ≈ 520). Evidence, old → new spans: `StandingRounds` 86 → 88, `CycleFactsFold` 60 → `_CycleFactsFold` 60,
`_Timeline` 61 → 39, `_Answers` 36 → 34, `ResolvedRun` 30 → 30, `_ResolvedRun` 13 → 13, `BenchOpenFold` 16 → 16,
`ClosedBenchFold` 15 → 15, `_Verification`, `_PricedKeys`, `_LaunchClocks`, `_ArmActs`, `StandingBudgetFold` 14 → 14,
`wall_clock_of`, `_index_then`, `_bench_then`: all present, same sizes. The plan sent the non-round folds to
their record families; none moved.

| Item (plan) | Status |
|---|---|
| `_StandingFold` (133), `_IndexFold` | GONE into `domain/cycle_state.py::CycleState` (174): the ledger folds its rounds once (2031dc39d) |
| `CycleFactsFold` | RE-HOMED: `domain/cycle_state.py::_CycleFactsFold`, 58. A debt row is filed: "a facts Line still builds the rounds snapshot" |
| `LiveDashboardProjection` as a fold (400 → ≈ 200 view) | STANDING, `infrastructure/projections/live_dashboard.py::LiveDashboardProjection`, 323 lines, 123 over its target. File 925 → 761 (plan ≈ 450) |
| `RoundAudits` as a fold | RE-HOMED: `projections/audit_trail.py` (75) → `domain/round_audit.py::RoundAudits`, 74 |
| `RunLimitsProjection` (29) | GONE as a projection (a94f68ad0): `domain/cycle_state.py::_RunLimitsFold` (20) is a `CycleState` field that `run_limits_at` reads |
| `StandingBudgetFold` (budget folded twice) | STANDING, `domain/cycle_state.py::StandingBudgetFold`, 12. Debt row filed: "the standing budget folded twice" |
| `_RayTail` beside `ActivityFeed` | STANDING, `infrastructure/store/family_ray_queries.py::_RayTail`, 53. Debt row filed: "two narrations beside the fold" |
| `fold_at` / `_start` | STANDING, `live_dashboard.py:730` and `:756`, 6 lines each. `run_limits_at` (6) now reads the fold: KEPT |
| `CycleLedgerTail`'s re-parse | UNSURE: `infrastructure/projections/event_stream.py::CycleLedgerTail` is 80 lines; the re-parse share was not measured |
| `llm/money_fold.py` (434) → `domain/money_fold.py` | RE-HOMED as planned (371; `MoneyFold` 183 and `Money` 97 unchanged) |
| `domain/spend_rollup.py` folds into the money fold | STANDING: file 404 → 407. UNSURE how many lines a merge removes |
| `store/read_model.py` 1,012 → ≈ 700 | STANDING: 1,073. It gained `line_walks`, `_own_record`, `_ran_by`, `_supersede_line`, `charge_book_fold`, `cycle_money` |
| `campaign_store/store.py` 721 → `campaign_store.py` ≈ 560 | RE-HOMED larger: 791 (`CampaignStore` 568 → 646; it took N6's stop doors) |
| D3 `SubtreeCampaign` / `SubtreeCycle` / `SubtreeCampaignFacts` twins | STANDING, `domain/hierarchy.py` 6 + 10 + 17 lines; 21, 18 and 5 hits, unchanged |
| D3 field-copy sites in `served_dashboard.py`, `dashboard_rows.py`, `hierarchy_subtree.py` | UNSURE: 1,102 → 1,030, 536 → 572, 814 → 798 |
| D4 supersede walkers 3 → 1 | STANDING: `infrastructure/store/read_model.py::_supersede_line` (5) and `application/hierarchy_subtree.py::supersede_line` (8) |
| D4 "who ran round r" 3 rules → 1 | RE-HOMED: `audit_trail.py::_ran_by` → `read_model.py::_ran_by` (10). The other two rules UNSURE |
| D4 fork-chain walkers 7 → 1 | UNSURE: `read_model.py::_fork_prefix` (20) and `fork_chain` (3) stand; the seven sites are not enumerated |
| `domain/line_fold.py`, `projections/projection.py` | NOT DONE (splits) |

### N8. One pass driver; the walk (planned ≈ −600; measured +16; 7a0e1b301, 2df7326f1)

| Item (plan) | Status |
|---|---|
| The one driver | DONE: `application/scoring/search_point_scorer.py::drive_pass` (36) and `pass_bracket` (9). Every bracket goes through `pass_bracket` (`held_out.py:90`, `line.py:539`, `node_context.py:181`); `measure.py:658` calls `drive_pass`. There is no second driver left |
| `scoring/query_loop.py` (1,385) | RE-HOMED: `scoring/walk.py` (567) + `scoring/turns.py` (766) = 1,333 (plan ≈ 1,050). `_ScoringPhase` 592 → 547; `Walk` 249 → 244; `QueryLoopState` 64 → `WalkState` 91 |
| `QueryLoopResult` (6), `_Acquired` (8), `_ArchiveRecorder` (33) | GONE (0 hits) |
| `ScoredWalk` | STANDING, `application/scoring/search_point_scorer.py::ScoredWalk`, 20 lines, 15 hits in 5 files |
| `score_search_point` forward | STANDING, 19 lines (also N1) |
| `scoring/passes.py` (665) | RE-HOMED as planned: `bench/held_out.py` (549) with the same bodies (`verify_candidate` 133 → 133, `measure_noise_floor` 98 → 98, `verify_on_saturation` 57, `read_verify` 47) plus `commands/measuring.py` (53 → 165) |
| `_OriginPanelPairs` and `ReferencePairs` (143) as wrappers of `read_pair` | STANDING, `application/runner/measure.py::_OriginPanelPairs` 99 + `ReferencePairs` 46 = 145. `measure.py` 730 → 709 (plan ≈ 520) |
| `bench/line.py` 946 → ≈ 450 (the executing half to `held_out.py`) | STANDING as a move not made: 943. `score_on_bench` 21, `reserve_selection_pass` 31, `bench_origin` 46, `bench_selection` 40, `_bench_member` 22, `pair_on_bench` 22 unchanged. A move deletes nothing |
| `scoring/measurement_log.py` (634) → `views/` | RE-HOMED as planned: `application/views/measurement_log.py`, 630 |
| `UnreadPair` builders 5 → 1 | UNSURE, likely standing: 14 hits in 6 files at both refs |
| `PassGradedRecord` builders 4 → 1 | UNSURE, likely standing: 32 hits in 8 files at both refs |
| fold wrappers 8 → 2, 3 hand means, pair-member builders 5 → 1 | UNSURE: not enumerated; `scoring/paired.py` 465 → 464 |

### N9. One resolved run (planned ≈ −450; measured −10; c814a0b4d)

`pipeline_resolve.py` 1,282 → 728 (plan ≈ 650), but the lines moved: `pipeline_responses.py` 448 → 985 took
`_response`, `_runs_with`, the three `resolve_pipeline_for_*`, `campaign_runs_with`, `pipeline_subject`, `_root_key`,
`_admitted_menu`, `config_map` at the same sizes; `initialization/wiring.py` 268 → 416 took `bind_resolution`,
`laid_session`, `identity_layer`. The commit's own count: package 114,880 → 114,870.

| Item (plan) | Status |
|---|---|
| `LineConfig`, `RootRunsWith` (≈ 40) | GONE, replaced by `Unread[T]` |
| Validation outside `pipeline_parsing` | DONE per the commit body (three `refuse_*` in `domain/pipeline_parsing.py`) |
| `LaidConfig` as a class | STANDING, `application/pipeline_resolve.py::LaidConfig`, 6 lines |
| `FoldedParams` | STANDING, `pipeline_resolve.py::FoldedParams`, 3 |
| `Resolution` | KEPT (the one the plan keeps), 25 |
| `RunResolution` | STANDING, `pipeline_resolve.py::RunResolution`, 66 |
| `DraftPipeline` | STANDING, `pipeline_resolve.py::DraftPipeline`, 18, 24 hits in 7 files |
| `ledger_scan.py::ResolvedRun` and `_ResolvedRun` | RE-HOMED: `domain/cycle_state.py::ResolvedRun` 28, `_ResolvedRun` 11 |
| `resolve_pipeline_for_dataset` | RE-HOMED: `application/pipeline_responses.py:708`, 19 lines |
| One `resolve(subject)` | PARTIAL: `initialization/wiring.py::bind_resolution` (37) is the one function for a run; three served `resolve_pipeline_for_*` stand beside it |
| `schema_as_run` x3 | UNSURE: `pipeline_resolve.py::schema_as_run`, 24 lines, 7 hits in 2 files; the other two spellings not located |
| annotation walkers 4 → 1; 8 merges that bypass `fold_layers`; hand-written `narrow()`; 11 pass-throughs | UNSURE: not enumerated. `PipelineSchema.narrow` stands at `domain/pipeline_schema.py:1215`; the file went 1,347 → 1,356. Three forwards stand (N1), 9 lines |

### N10. A launch is request, admission, opening; INIT is one package (planned ≈ −650; measured −128; dc59cdead, 3b638e59c; 69a2001f3 moved admission's money "byte for byte")

Files gone: `jobs/mint.py` (811), `jobs/shares.py` (298), `launcher/{mint_and_start,checkin,head_to_head,launch}.py` (958),
`runner/run_init.py` (392). **RE-HOMED with the same bodies:** `initialization/mint.py` (1,210), `open_cycle.py` (640),
`group.py` (245), `jobs/holds.py` (1,005). The INIT package is 2,511 with `wiring.py` (plan ≈ 1,900); `holds.py` is 1,005 (plan ≈ 480).
Evidence: `ConfigDriftError` 55 → 55, `CyclePlan` 50 → 52, `arm_plans` 49 → 49, `_planned` 50 → 49, `_land_draft` 52 → 52,
`open_launch` 67 → 63, `enter_cycle` 32 → 36, `_enter_init` 37 → 36, `clamped_change` 47 → 47, `read_account_wallet` 35 → 35,
`admit_launch` 34 → 34, `launch_refusal` 33 → 33, `change_budget` 40 → 43.

| Item (plan) | Status |
|---|---|
| The launcher's duplicate mint paths | GONE: `mint_framed_cycle` (19), `mint_framed_arms` (29); `def mint` 5 → 1 per 3b638e59c |
| `hold_run` beside `spend_book.nested_hold` | GONE: one door `hold_job(..., nested=)` (69a2001f3) |
| The 8 locals of `admit_and_share` | STANDING, `application/jobs/holds.py::admit_and_share`, 71 lines (old 75) |
| `share` / `allotment` | STANDING: `holds.py::share_campaign_ceiling` 37, `_reshare_campaign_ceiling` 19, `_refuse_unshared` 34, `_held_by_siblings` 15; `allotment` 19 hits in 6 files. It is no longer a stored field: the hits are locals and `spend_book.py:355`, a property |
| `SpendMeter` | STANDING, `infrastructure/llm/spend_book.py::SpendMeter`, 91 lines. `spend_book.py` 829 → 834 (plan ≈ 650) |
| 6 stage types past admission → 3 stages | STANDING, all six: `initialization/open_cycle.py::Admitted` (49), `Launched` (9), `HeldRun` (20); `jobs/launcher/held.py::HeldLaunch` (19), `JobSpec` (6); `initialization/group.py::AdmittedHeadToHead` (59) |
| `LaunchRequest` and its arms → `domain/job.py` | NOT DONE (a move): they sit in `initialization/mint.py` (`LaunchRequest` 79, `FreshMint` 54, `ForkLaunch` 40, `InnerSeat` 28, `ExistingCycle` 24). `job.py` 242 → 240 (plan ≈ 360) |
| `jobs/quota.py` 779 → ≈ 380 | DONE by moving: 346 |
| `launcher/admission.py` 715 → ≈ 400 | DONE by moving: 399 |
| `bench/resume_and_fork/` → `bench/{resume,fork}.py` | RE-HOMED as planned: 564 lines + `evidence/ab_replay.py` 113 |
| floor-at-zero x5, reserve rule x3, job-argument blocks x3, `Budget` as amount, 15 pass-throughs, `sent_usd` x3 | UNSURE: not enumerated. `sent_usd`: 17 hits in 10 files at both refs |
| Group hold: "the group is a hold; its admission is held once" | CANCELLED (69a2001f3 left it open; a row "a group budget that is no hold" is filed) |

### N11. L4 is a door (planned ≈ −200; measured −8; f256f5dc0)

| Item | Status |
|---|---|
| `runner/inner/` → `application/inner/` | DONE: 1,053 → 998 (plan ≈ 850) |
| The spawn is a field of the context | DONE: `session.py::inner_spawn_of`, `InnerSpawnContext` (20); `RunScope.spawn` gone |
| `spawn.py` builds a `LaunchRequest(InnerSeat)` | DONE: `application/inner/spawn.py:300` |
| The transcript reads through the store | DONE: `inner/transcript.py` imports `read_model.round_audits` and `Stores` |
| The −200 itself | PLAN WRONG: every root is in, and no item was named for deletion |

### N12. One row per command (planned ≈ −180; measured −57; 551dc98a0)

| Item | Status |
|---|---|
| `PAYLOAD_MODEL_FOR_KIND` (29 hits in 10 files), `_REPLAYS`, `LOOP_KINDS`, `RUN_VERB_KIND` | GONE |
| `keeps_answer` | STANDING as a function, `application/commands/dispatcher.py::keeps_answer`, 4 lines, 7 hits |
| `_rung` | STANDING as a function, `application/commands/dispatcher.py::_rung`, 8 lines |
| 5 payload ClassVars, `_NAMED`, the hand list in `admin_bot.py` | UNSURE: `_NAMED` went from 6 hits in 3 files to 4 in 2, and the two left (`maintenance/landing.py`, `llm/base.py`) are unrelated names; the ClassVars and the hand list were not checked |
| dataset-name validator x3; "dump only what was sent" x3 | UNSURE: not enumerated |
| `command_kinds.py` 1,536 → ≈ 1,400 | STANDING: 1,523 |

### N14. A domain file names one concept (planned ≈ 0; measured +15; 71a218d43, 9173b793f)

Pure splits, half done. `sample.py` → `bank.py` 124 + `archive_row.py` 127: DONE. `cells.py` → `cell_rows.py` 323 + `l4/cells.py`: DONE.
`scoring.py` 948 → 834 + `scoring_spec.py` 119 (plan 600 + 350): PARTIAL. `spend.py` 726 → 621 + `money_text.py` 130 (plan 430 + 300): PARTIAL. No deletion planned.

### W. The one wipe (planned ≈ −1,400, re-counted ≈ −620; measured −287)

Commits: 595df1a17 rounds −122, c98035a16 passes −86, 7e11a5b22 money +101, a219de3dc status −84, 8a2f59991 select −35,
d1e7ce3b4 fold −26, 69a2001f3 holds +30, 28be8be5f delta −95, e15e29c9e config +36, 04f9f4f0b scorer −1, a94f68ad0 read −5.

**(a) rounds**

| Item | Status |
|---|---|
| `RoundOutcome`, `RoundResult`, `RoundStatement` (44, 162 and 26 hits) | GONE → `domain/round.py::Round`. PLAN WRONG on lines: `results.py` 340 + `records/rounds.py` 218 = 558 became `round.py` 360 + `rounds.py` 198 = 558 |
| `ElectionRecord`, `settle_owed_outputs`, `_adapt_beside_overlap` | GONE (595df1a17) |
| `summary()` off the statement | GONE (d1e7ce3b4) |
| `StandingRound`, `RoundSummary` | GONE (d1e7ce3b4), into the fold's close and `ServedRound` |
| `IndexRound` (6), `HierarchyRound` (6), `RoundAudit` (17) | KEPT by d1e7ce3b4 "as views that add a reader's own fields". The plan's "10 shapes to 3" stands at 7; `domain/dashboard_rows.py::ServedRound` is 51 |
| `run_standing` off the statement | STANDING on the close: `domain/records/rounds.py::RoundClosedRecord.run_standing` (line 51). KEPT by d1e7ce3b4 with a debt row filed ("rides with W"). 34 hits in 24 files (old 35 in 24) |
| `panel_precision` off the statement | STANDING, `domain/records/rounds.py::RoundClosedRecord.panel_precision` (line 53); 11 hits in 3 files, unchanged |
| `restated` | PARTIAL: 23 hits in 12 files → 15 in 11 |
| **Round 0 through the round walk** | **STANDING**, 108 lines: `application/runner/loop.py::open_origin_round` (48), `walk_round_zero` (28), `bench_line_origin` (18), `pass_origin_gate` (3), `origin_gate_passed` (3); `application/runner/round.py::emit_origin_round` (8). 595df1a17 kept it ("V3 refuted as decision-neutral"); the operator has now ordered it. `loop.py` 246 → 203 (plan ≈ 170) |

**(b) passes**

| Item | Status |
|---|---|
| `records/sample_passes.py` (83) + `records/held_out.py` (45) → one family | GONE → `domain/records/passes.py`, 100 lines (c98035a16) |
| `RaceCatchUpRecord`, `CatchUpLogEntry`, both catch-up folds | GONE |
| "catch-up deleted" | KEPT as a mechanism by c98035a16 ("CatchUps stays: a catch-up opens its own walk"): `application/scoring/turns.py::CatchUps` (7), `_catch_up` (20). Not standing work unless the plan is re-opened |
| An arm filed at the decision that moves it | DONE (c98035a16) |

**(c) money and group**

| Item | Status |
|---|---|
| `CampaignCeilingRecord`, `CycleShareRecord` | GONE → `Hold` lines (7e11a5b22). `records/money.py` 257 → 289 (plan ≈ 230) |
| `_ENCLOSED`, `enclosed_as` | GONE |
| `HeadToHeadRecord`, `SharedPart` | GONE → `domain/campaign.py::Group`; `layout.py::GROUPS_DIR = "groups"` |
| `StandingBudgetRecord` | KEPT (the plan keeps it) |
| `AdoptionRecord` shape | NEVER LANDED: 0 hits at both refs. It belongs to N13 |
| Group hold draw-down | CANCELLED |

**(d) status**

| Item | Status |
|---|---|
| `DashboardState` (28 hits), `StatusMark`, `JobStage` | GONE (a219de3dc) |
| `CycleIndex.stop_reason` / `finished_at` / `error` / `interrupted_round` / `final` | GONE |
| `cycle_final` restates 6 facts | PARTIAL: the stop reason and the error left the record (`domain/cycle_result.py::CycleFinal`; `CycleResult(CycleFinal)` adds them for the served read). `CycleFinal` still holds `bench`, `level_series`, `started_at`, `spend`, about 8 lines; its builder is `runner/entry.py::build_cycle_result`, 58 |
| 12 vocabularies → 3 axes | UNSURE. a219de3dc says "status is three axes" and removed three. Still defined: `domain/phases.py::PauseCause` (14 lines, 27 hits), `ProducerState` (16, 26 hits), `StopCategory` (7, 34 hits), `StopOutcome` (23, 89 hits; the plan's axis is "`StopReason` with its outcome", so likely kept), `LifecycleStatus` (10 hits), `domain/job.py::LaunchState` (1 line, 8 hits). `phases.py` 878 → 880 |
| `CampaignRefusal` inside `PassRefusal` | STANDING (N1), 10 lines |
| `ForkStart` / `CycleStart` twins | STANDING: `domain/command_kinds.py::ForkStart` (40), `domain/records/lineage.py::CycleStart` (40) |
| `RebaseRequest` / `ForkSpec` twins | STANDING: `domain/fork.py::RebaseRequest` (20), `ForkSpec` (10) |
| `SharedPart` / `RunSpec` twins | GONE (`RunSpec` is the keeper) |
| tombstone twins | STANDING: `domain/records/workspace.py::SpendTombstoneRecord` (18), `TrailTombstoneRecord` (14) |
| refused-send field split | UNSURE: a219de3dc split `ERROR_CATEGORY_INFO.stops` into refuses and holes; not checked further |

**Riders**

| Item | Status |
|---|---|
| `sp_hash` derived from the `config_key` chain | DONE (c98035a16: "config_key's prefix, one hashing body, byte-equal") |
| `CandidateDelta` from `loci()` | DONE (28be8be5f; `candidate_diff.py` 261 → 150) |
| knob-provenance mint field | DONE (e15e29c9e) |
| "wound" renamed | DONE (a219de3dc): `injections/wounds.py` → `l1_failures.py` |
| `ValidationFailure.axis` optional | DONE (`domain/failures.py:78`) |
| `inner_campaign_id` | DONE (7e11a5b22: keyed by the cell's content) |
| `SampleFoldRow.cells` | UNSURE: c98035a16 dropped its unread `degraded`; `cells` not checked |
| L2 steer as a layer; `Election.deciding_pair` | UNSURE: not checked (`deciding_pair` 7 hits in 5 files) |

### N13. Retune

Not landed, as stated. The group budget pot is CANCELLED.

---

## 3. Next wave

Ordered by named lines standing. Each is one root. Shared files are named. A reshape of run data can still
ride W's one wipe if it joins before `land/w` merges; after that it is a second wipe.

**1. Launch stages and the share code (N10): 429 named, at most 522.**
- Delete: `application/jobs/holds.py::admit_and_share` (its 8 locals), `share_campaign_ceiling`, `_reshare_campaign_ceiling`,
  `_refuse_unshared`, `_held_by_siblings`; `infrastructure/llm/spend_book.py::SpendMeter`;
  `application/initialization/open_cycle.py::Admitted`, `Launched`, `HeldRun`; `application/jobs/launcher/held.py::HeldLaunch`, `JobSpec`;
  `application/initialization/group.py::AdmittedHeadToHead`. Six stage types become three; not all 162 of their lines go.
- Onto: `Hold` lines with `parent` and `bound` (`domain/records/money.py::Hold`); request, admission, opening as three stages;
  a count read from the money fold in place of `SpendMeter` (the plan marks that one "verify").
- Data: `job` and `queued launch` are survivor rows: their bytes stay or the move ships a migration. `allotment` is no longer stored, so the share code is no reshape. No re-key.
- Leave out the group hold: CANCELLED.

**2. One fold of a cycle (N7 step b): 378 named, at most 630.**
- Delete: the fold half of `infrastructure/projections/live_dashboard.py::LiveDashboardProjection` (323 against ≈ 200), with `fold_at` and `_start`;
  `domain/round_audit.py::RoundAudits` as a fold; `infrastructure/store/family_ray_queries.py::_RayTail`;
  `domain/cycle_state.py::_CycleFactsFold` and `StandingBudgetFold`; `domain/hierarchy.py::SubtreeCampaign`, `SubtreeCycle`, `SubtreeCampaignFacts`;
  one of `infrastructure/store/read_model.py::_supersede_line` and `application/hierarchy_subtree.py::supersede_line`.
  Candidates I could not size: `domain/spend_rollup.py` into `domain/money_fold.py`; the re-parse in `event_stream.py::CycleLedgerTail`.
- Onto: `domain/cycle_state.py::CycleState`, folded once; every surface a view. Three of these already have debt rows.
- Data: no wipe while every written file stays byte-identical; drops the fold-snapshot cache only. No re-key.

**3. W's remainder: 193 named, at most 333.**
- Round 0 through the round walk (ordered), 108 lines: delete `application/runner/loop.py::open_origin_round`, `walk_round_zero`,
  `bench_line_origin`, `pass_origin_gate`, `origin_gate_passed` and `application/runner/round.py::emit_origin_round`; onto the round walk in `runner/round.py`.
  Data: re-key (the origin's decisions move); no wipe if the records it writes are unchanged, else it joins the wipe.
- `RoundClosedRecord.run_standing` and `.panel_precision` (`domain/records/rounds.py:51,53`) onto `domain/run_standing.py`'s line fold. Data: wipe. Its debt row names the blocker: a fork's ledger holds only its branch.
- `CycleFinal`'s four restated facts and `application/runner/entry.py::build_cycle_result`. Data: wipe.
- Twins: `ForkStart` / `CycleStart` (40 each), `RebaseRequest` / `ForkSpec` (20, 10), the two tombstone records (18, 14), `CampaignRefusal` (10). Data: wipe for the stored ones; a tombstone is account data, so check its `data_root` row first.
- Status vocabularies and catch-up: UNSURE and KEPT; decide before briefing.
- Shares `runner/entry.py` with collapse 6 and `domain/hierarchy.py` with collapse 2.

**4. Pair wrappers and the scoring forward (N8): 184 named, at most 600.**
- Delete: `application/runner/measure.py::_OriginPanelPairs` (99), `ReferencePairs` (46); `application/scoring/search_point_scorer.py::ScoredWalk` (20), `score_search_point` (19).
  Recount before briefing: the `UnreadPair` builders (14 hits in 6 files) and `PassGradedRecord` builders (32 in 8).
- Onto: `read_pair`, and `search_point_scorer.py::drive_pass` / `DrivenPass`.
- Data: none, if the offline run shows requests and decisions unmoved.
- The plan's move of `bench/line.py`'s executing half to `bench/held_out.py` is still open and deletes nothing.

**5. One resolution (N9): 160 named, at most 440.**
- Delete: `application/pipeline_resolve.py::RunResolution` (66), `DraftPipeline` (18), `LaidConfig` (6), `FoldedParams` (3);
  `domain/cycle_state.py::ResolvedRun`, `_ResolvedRun` (39); `application/pipeline_responses.py::resolve_pipeline_for_dataset` (19); the forwards `draft_served`, `mint_facts`, `campaign_connector` (9).
- Onto: `pipeline_resolve.py::Resolution` through `initialization/wiring.py::bind_resolution`.
- Data: none in the plan. No re-key.
- Shares `domain/cycle_state.py` (two classes) with collapse 2.

**6. Run context remainder (N4 + N5): 74 named, at most 161.**
- Delete: `application/session.py::ScorerSetup`, `LaunchClock`; `application/initialization/open_cycle.py::PreparedRun`;
  `application/initialization/mint.py::OpenedCycle`; six fields of `infrastructure/run_scope.py::RunScope`
  (`account`, `ledger`, `memory`, `judge_cache`, `determinism`, `abort_check`); `application/runner/entry.py::_CycleOutcome` and two of its three `declare_run_stop` sites.
- Onto: `session.py::Launch` and `Session`; `domain/stop.py::RunEnd`.
- Data: none.
- Shares `initialization/mint.py` and `open_cycle.py` with collapse 1: chain.

**7. Small: 54 named.**
- N3 (42): `application/optimizer_contract.py::BehaviourKeys`; three coupling shapes onto one. Data: no wipe; check the re-key, since members may bind `MemberCoupling`.
- N12 (12): `application/commands/dispatcher.py::keeps_answer` and `_rung` as columns of the `CommandKind` row. Data: none.

Splits the plan named that delete nothing and are still open: `optimizer_knobs.py`, `optimizer_identity.py`,
`store/root.py`, `projections/projection.py`, `domain/line_fold.py`, `domain/stop.py` (46 of ≈ 300),
`LaunchRequest` into `domain/job.py`, the non-round folds of `cycle_state.py` to their record families, and the
rest of `scoring_spec.py` and `money_text.py`.
