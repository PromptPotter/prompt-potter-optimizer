# r30l: the journeys hold one leg at a time

Base `dfdf6192f` · one commit, `d385f6fad` on `arc/r30l` · `git log -1 --format=%cd origin/main`: Fri Dec 18 12:00:05 2026 +0100.

**This is a leak in the product.** No fact and no fixture holds the memory: `read_model.py::LedgerIndex._registry` does, in
the API server too. It kept 256 ledger indexes of any size, for the life of the process.

**What holds it.** `tracemalloc` over 49 of the 97 data roots, each cache cleared in turn: the ledger registry frees 117 to 137 MB of
186 to 213, `_DERIVED` 54 to 60, the archives 6 to 7.

**The fix.** `read_model.py::_registered` (the one product def): unpinned tails past 32 MB of file read leave, oldest first, the
16 last used spared. `conftest.py::otherwise_than_filed` drops each leg before it reads the next.

| three runs each, Linux, 4 cores | base | tip |
|---|---|---|
| peak RSS, MB | 1225, 1221, 1217 | 838, 837, 835 |
| session wall, s | 155.5, 149.1, 160.0 | 146.7, 149.2, 151.8 |

Lines: `promptpotter/` +10/-2, tests +1/-0. `package_lines` 115051 -> 115059, `test_lines` 17530 -> 17531 (baselines edited),
`test_facts` 239 -> 239. No fact added, deleted or weakened: 62 `assert` lines, equal at base and tip.

**Bite.** `hierarchy_subtree.py`'s `candidates=len(found)` broken by +1: `test_a_campaign_serves_as_candidates_only_what_its_own_cycles_hold`
red; restored, 44 green (over gepa's entry, by `--entry`).

**Gate.** `gate.py --py --against dfdf6192f`: 27 checks green; equals-main: 107 legs UNMOVED (five interrupted or gated compare derived files
alone). `--digests` equal. No key moved, no step, no wipe.

**For the lander**
- **It still climbs, more slowly**: `_DERIVED` keeps about 210 MB of the 838. The brief allows one product def, so it is a row below.
- **Neither cap moved.** Decided 4 sets the readings to what I measured, but 838 on Linux would RAISE its cap, 859 to 1048, and
  the brief says no cap is raised. So 687 stands and 838 is in the comment; Linux meters no peak. The Windows reading is owed to its next CI run.
- **The cost on a server**: an evicted ledger re-folds from its checkpoint, about 0.1 s per MB (l4-pin's tree: 0.08 s warm,
  0.6 to 1.1 s evicted). A view reading over 32 MB across more than 16 ledgers pays it at each poll. No real run's ledger was measured.
- **Why 16 are spared**: a cold ledger past 32 MB could otherwise leave between `LedgerIndex.of` and its projection's join, and that
  run's dashboard would stop being fed in silence. Found by reading; no fact written.

## Rows closed

None. No R30 row stands for this.

## Rows to file (R30)

- **A process keeps 4096 derived answers of any size** (r30l, 12-23): `infrastructure/store/read_model.py::_DERIVED` is bounded by
  count (`DERIVED_MAX`), and the journeys end at 3359 entries, so nothing ever leaves; most are `walked_rows` and `dataset_sheet`.
  Capped at 512 in a probe, the journeys' peak fell from 816 to 605 MB, wall unmoved (152 s, 153 s). A server holds the same. Root: a
  derived answer leaves with what it was read from, or is bounded by weight. **Re-test:** the journeys' peak RSS on Linux is within
  150 MB of its first leg's.

## Symptoms

- `promptpotter/infrastructure/store/measurement_archive.py:263`: `MeasurementArchive._open` never drops an archive, so a server
  holds one per home it opened, each up to 32 MB of cell files. Small here (6 to 7 MB). Suspected root: as above.
- `docs/specs/code-debt-cleanup.md:686` (an offline-run worker keeps what its legs held) likely shares this root: re-read its cap. Not measured.

## Resident set after each fact (first run of each)

| fact, in run order | base RSS / peak MB | tip RSS / peak MB |
|---|---|---|
| `test_a_landing_plans_every_file_each_leg_wrote_and_drops_none` | 153 / 153 | 132 / 132 |
| `test_a_press_moves_the_bill_never_the_record_or_a_request` | 162 / 165 | 150 / 150 |
| `test_a_walk_paused_and_resumed_decides_what_its_twin_did` | 167 / 170 | 158 / 158 |
| `test_a_pause_inside_a_bench_pass_banks_what_it_walked_and_the_resume_replays_it` | 168 / 170 | 158 / 158 |
| `test_arrival_order_resumes_reading_first_every_row_the_run_filed` | 168 / 170 | 158 / 158 |
| `test_an_inner_campaigns_outline_reads_as_its_own_read_at_every_moment_and_lens` | 1208 / 1225 | 831 / 838 |
| `test_a_campaign_serves_as_candidates_only_what_its_own_cycles_hold` | 1208 / 1225 | 831 / 838 |
| `test_every_cell_a_close_holds_is_a_scored_line_of_its_arm` | 1208 / 1225 | 831 / 838 |
| `test_a_walk_files_a_cell_again_only_where_no_verdict_was_charged` | 1208 / 1225 | 831 / 838 |
| `test_a_rounds_arms_and_parent_read_no_row_past_its_draw` | 1208 / 1225 | 831 / 838 |
| `test_a_rounds_bill_is_what_its_own_sends_filed_as_billed` | 1208 / 1225 | 831 / 838 |
| `test_a_cycle_rows_spend_is_what_its_own_ledgers_sends_filed` | 1208 / 1225 | 831 / 838 |
| `test_an_arms_bill_is_its_own_sends_and_with_the_remainder_sums_to_its_rounds` | 1208 / 1225 | 831 / 838 |
| `test_an_arms_served_counts_are_the_rows_its_round_filed` | 1208 / 1225 | 831 / 838 |
| `test_a_cycle_is_served_stopped_as_its_ledger_last_declared` | 1208 / 1225 | 831 / 838 |
| `test_a_resume_enters_no_round_its_ledger_closed` | 1208 / 1225 | 831 / 838 |
| `test_a_fork_stands_on_its_parents_partition` | 1208 / 1225 | 831 / 838 |
| `test_a_served_spend_cap_is_its_books_count` | 1208 / 1225 | 831 / 838 |
| `test_a_dataset_log_grades_under_the_criterion_of_the_campaign_that_bought_it` | 1208 / 1225 | 831 / 838 |
| `test_a_round_closed_on_a_banked_answer_reads_its_press_applied` | 1208 / 1225 | 831 / 838 |
| `test_an_arm_the_operator_wrote_is_measured_as_written` | 1208 / 1225 | 831 / 838 |
| `test_an_l4_outers_authored_arm_is_measured_in_its_inner_runs` | 1208 / 1225 | 831 / 838 |
| `test_a_head_to_head_counts_the_bench_rows_its_archive_files_a_verdict_of` | 1208 / 1225 | 831 / 838 |
| `test_a_reply_stopped_short_is_asked_again_never_repaired` | 1208 / 1225 | 831 / 838 |
| `test_a_noise_floor_files_its_unread_band_unread` | 1208 / 1225 | 831 / 838 |
| `test_a_sends_parts_are_each_its_own_bill` | 1208 / 1225 | 831 / 838 |
| `test_a_resumed_campaign_runs_the_config_it_froze` | 1208 / 1225 | 831 / 838 |
| `test_a_fork_origin_reads_or_rescores_by_whether_its_start_edited_it` | 1208 / 1225 | 831 / 838 |
| `test_a_refused_arm_is_read_by_its_key_at_every_reader` | 1208 / 1225 | 831 / 838 |
| `test_a_cost_that_is_no_measurement_keeps_its_bound` | 1208 / 1225 | 831 / 838 |
| `test_no_send_bills_past_its_hold` | 1208 / 1225 | 831 / 838 |
| `test_a_steered_forks_resume_refuses_its_roots_drift` | 1208 / 1225 | 831 / 838 |
| `test_a_bill_is_what_its_world_answered` | 1208 / 1225 | 831 / 838 |
| `test_a_renamed_row_runs_its_member_on_its_own_levers` | 1208 / 1225 | 831 / 838 |
| `test_a_waiting_send_names_holds_that_were_open` | 1208 / 1225 | 831 / 838 |
| `test_an_l4_fork_leaves_its_parents_inner_tree_and_replays_what_it_scored` | 1208 / 1225 | 831 / 838 |
| `test_a_replayed_outer_cell_is_metered_at_its_inner_bill` | 1208 / 1225 | 831 / 838 |
| `test_an_l4_outer_is_offered_and_judged_on_a_renamed_inner_rows_lever` | 1208 / 1225 | 831 / 838 |
| `test_an_input_the_operator_owes_an_l4_seat_stops_the_outer` | 1208 / 1225 | 831 / 838 |
| `test_an_unread_replay_meters_at_its_bound` | 1208 / 1225 | 831 / 838 |
| `test_a_replay_of_a_dropped_send_reads_unread` | 1208 / 1225 | 831 / 838 |
| `test_a_replay_of_a_dropped_cell_reads_unread` | 1208 / 1225 | 831 / 838 |
| `test_a_manual_launch_sends_no_bench_cell_before_its_operator_asks` | 1208 / 1225 | 831 / 838 |
| `test_a_fork_press_is_the_asks_moves_and_nothing_else` | 1208 / 1225 | 831 / 838 |
| `test_a_start_press_is_priced_on_the_keys_it_mints` | 1208 / 1225 | 831 / 838 |
| `test_a_resume_is_the_lines_past_its_cursor` | 1208 / 1225 | 831 / 838 |
| `test_a_cursor_of_another_landing_is_answered_a_snapshot` | 1208 / 1225 | 831 / 838 |
| `test_no_request_quotes_a_bank_row_outside_the_dataset_fence` | 1208 / 1225 | 831 / 838 |
| `test_a_cycles_round_files_stand_at_its_ledgers_closes` | 1208 / 1225 | 831 / 838 |
| `test_a_cap_lowered_under_calls_out_stops_past_it_by_at_most_its_last_admission` | 1209 / 1225 | 831 / 838 |
| `test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run` | 1209 / 1225 | 830 / 838 |
| `test_a_metered_accounts_sends_are_priced_off_their_hosts_listed_row_never_billed` | 1212 / 1225 | 830 / 838 |
| `test_a_replicated_origin_files_one_noise_band_over_its_recorded_rows` | 1212 / 1225 | 830 / 838 |
| `test_a_refused_origin_halts_at_the_gate_and_its_resume_sends_each_cell_once` | 1212 / 1225 | 830 / 838 |
| `test_a_line_forking_at_every_l2_spends_one_budget_and_steers_l1` | 1212 / 1225 | 830 / 838 |
| `test_an_arm_remembers_only_what_it_walked_reads_its_freeze_and_leaves_once_acted_on` | 1212 / 1225 | 830 / 838 |
| `test_new_under_sigint_pauses_released_and_resume_runs_it_to_its_end` | 1212 / 1225 | 830 / 838 |
