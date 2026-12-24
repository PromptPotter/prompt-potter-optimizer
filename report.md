# jp1: one run, one evaluator

Base `76013c8b84384d296d099cf976ac823c452c900c`; `arc/jp1` at `49638a77`, eight commits. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.
All seven points were red on the base and are closed, plus one fault found while looking at point 1 in the served app.

| Point, commit | Red on the base | Green at the tip |
|---|---|---|
| 1 `b9109aba` | `FileUnreadableError`: cells under `evaluator_36e90bd0` cannot join a sheet under `evaluator_20f6d4d0`, out of the campaign list | the list opens; a ledger that does not fold is named under `unreadable` |
| 1, sibling `49638a77` | a campaign's tree read refused over another campaign's ledger, and over one inner run's | both read; the inner run is named in `unreadable_inner`. Same stamped set on a healthy L4 tree (26 roots, 37 facts) |
| 2 `b132208b` | judge refused (401) or without credit: rounds `healthy`, 4 of 4 cells unscored, rounds bought to the end | refused at the origin: `origin_gate`; refused mid-run: `panel_hole`; no credit: `provider_credit_exhausted`; each in the provider's words, and a healed run resumes to `rounds_budget` |
| 3 `be05aac4` | L4 inner run: 81 of 81 cells (cycle, campaign) and 420 of 420 (dataset) open Unscored | 0 of 81, 0 of 81, 0 of 420 |
| 4 `bc3d5c00` | lens said cut 3, its press halted on a divergence at round 1 | says cut 1 and launches at 1; six other lenses' cuts launch; an edited optimizer keeps none, in words |
| 5 `fa397d4b` | 42 of 42 of a fork's cells off its own evaluator; dataset scope pooled 80 measurements over two evaluators unsaid | 0 of 78; dataset scope refuses `log_criteria_differ`; page and readout say where the series parts |
| 6 `6ee5d4ca` | fitness of range 1 to 5 and of -1 to 1 compile | both refused, with the fix worded |
| 7 `63209d4c` | "always" over a miss on 11 samples; never/partly/always 1/0/11 | none; 0/11/1 |

**Served app** (offline homes): the campaign list and the forked campaign's page open beside the broken one (1); an inner run's opened cell reads "Hit 100%" as its row does (3); the fork's Candidates pane says "Two evaluators in one series" (5).

**Gate at the tip** (`--py --web --against` the base): 31 of 32 checks green, 436.7 s. The one red is `equals-main`, which fails on any move. A sweep of every moved entry over 138 legs found one kind: `dashboard.json` gains `rounds[N].regraded: null` (1101 entries, point 5); nothing is only in the base. No leg that files a trace moved a decision or a request (7 file none), so point 2's decision move is shown by its script alone. `--digests` equal the base's. No built-in was re-keyed.

**Size**: `promptpotter/` +496 -388, `webapp/` +58 -25, `tests/` +2 -2. `package_lines` 112112 -> 112220, above the aim of 0: mostly point 2 (+60: a failed ask's category, the hole's one reading, the words carried off the ledger) and point 3 (+30: the grading cycle carried to the opened cell). `test_lines` 16841 and `test_facts` 230 unmoved; no fact added. No wipe, no migration code, no paid call.

**Decided in-run**
- A judge that refuses one single cell every time also halts the run at the panel gate.
- `49638a77` is its own commit: `wip/jp1` was pushed and takes no force-push.
- The subject of `63209d4c` is 76 characters, 4 over the limit; shorten it at the landing.
- Once `arc/jk1` joins, its `KEY_REJECTED` applies to a refused judge; a judge's unreachable route ends under `BACKEND_UNREACHABLE`'s label.

**Defs touched outside the brief's**
- 1: `cycle_state.py::_step` (SampleScored); `list_hierarchy`; `_Build._inners`; the words of `UnreadableCampaign`, `UnreadableEntry`, `CycleDeep.unreadable_inner`, `HierarchyResponse.unreadable`; `HierarchySubtreeParams.folds`; `lineage_queries.py` (`_Reads.cycles`, `_child_cycles`, new `family_campaigns`)
- 2: `replies.py` (`FailedAsk`, `answered`, `_asked`, `ask`, `Owed`); `walk.py` (`Asking`, `_words`, `Walk.failed_on`, `_fitness`, `ask`, `take`, `_abort_reason`); `GradedCell.ask_failed`, `GradedCell.hole`, `CellSheet.said_by`; `panel_gate_tripped`; `panel_gate_on`; `_walked_arms`; `l4/proxies.py::abort_owner`; `results_health.py` (`_grade`, `_origin_unmeasured_finding`, `health_finding`, `compute_round_health`)
- 3: `measurement_log.py` (`open_cell`, `_Makers.graded_at`, `_LeaderboardPage.graded_at`, `measurement_log`); `CellsResponse.graded_at`; `Cell.ungraded`; `AnswerParams.graded_at`; `reads.ts::cellRead`; `OpenedCell`, `CellBody`; `MeasurementsPane` detail
- 4: `mask/divergence.py` (`ReplayMismatch`, `replay_all_mismatches`, `_identity`, `replay_verdict`, `reranked` for `make_scoring_verdict`); `mask/record.py` (`MaskReading.elected`, `MaskRound`, `ReplayedUnder`, `MaskCycle.replay`); `mask/load.py` (`mask_reading`, `replayed_under`, `load_mask_record`); `mask/tree_lens.py` (`_mask_records`, `_Overlay`, `lensed`); `resume.py` (`line_divergence`, `_divergence`); `ab_replay_cycle`; `cmd_ab` words; `fitness_fold.py::part_level`; `LensFork.at`, `LENS_FORK_WORDS`; one import in `tests/rules/test_row_policy.py`
- 5: `CycleState` (`_regraded`, `_regrade`, `_step` mint, `dashboard`); `dashboard_fold.py` (`served_rounds`, `_regraded_said`, `composed`); `ServedRound.regraded`; `cycle_reads.py::_closed`; `measurement_log.py` (`_Makers`, `_campaign_made`, `_dataset_makers`, `_leaderboard_page`); `render_round_block`; `CandidatesPane.tsx` (`RegradedRounds`, `Health`)
- 7: `_LeaderboardPage`, `_cycle_cells`, `_item`; the words of `DatasetItem.hit_spread`, `CellsResponse.measured_samples`

## Rows closed

None in the ledger: the seven points stood in the brief alone.

## Rows to file

- **A comparison reads a fork through its root's evaluator** (R32). `evidence/head_to_head.py` and `evidence/read.py::_graded_cycle` resolve `campaign.root_cycle`, so a campaign whose live line is a fork under another evaluator is compared on its root's. Closes when it is decided which cycle speaks for a campaign (today the origin is read on the root and the bench on the live line), each reading takes that cycle's evaluator, and two lines that differ refuse as `log_criteria_differ` does.
- **The offline leg's spread fact describes the reading point 7 removed.** The docstring and `missed` datum of `scripts/offline_run.py::spread_reads_the_selection`, and the `rebased/` row of `docs/developer/offline-run.md`, still say the spread reads the elected arm. Holdout, so not edited here.
- **A fork that restates its root's exact evaluator is told as a break.** Cut at or below its parent's own cut, it returns to the root's text and `regraded` still speaks, since the state holds no root text. Closes when the state holds the evaluator each span was graded under.
- **An unreadable campaign's fault overflows the sidebar.** The whole refusal prints there as one long unbroken token. Closes when the row says a short line and keeps the full words behind it.

## Symptoms

- `promptpotter/application/evidence/head_to_head.py:483`, `:486`, `:925`, `:934`, `:974`: evaluator off the root; R32.
- `promptpotter/application/evidence/read.py:322`: the same.
- `promptpotter/infrastructure/store/lineage_queries.py`, `_child_cycles`: the steps read still refuses whole where an inner run's ledger does not fold; the tree read now names it.
