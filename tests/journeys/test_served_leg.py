"""Every leg is held to its records (`served_leg.py::INVARIANTS`): what each data root a leg ran in
serves at the tree, the dashboard and the head-to-head, against its ledger lines and archive rows.
One fact per invariant, over every leg the store filed (`conftest.py::otherwise_than_filed`), or the
straight entries a check hands it (`--entry NAME=HOME`, `gatehouse/optimizer_plugin.py`)."""

from collections.abc import Callable, Iterator

from journeys.served_leg import (
    ServedLeg,
    a_bill_is_what_its_world_answered,
    a_campaign_runs_the_config_it_froze,
    a_cost_no_bill_can_be_is_kept_unread,
    a_cut_reply_is_asked_again,
    a_cut_seat_is_counted_and_billed,
    a_draw_is_numbered_once_per_minted_root,
    a_drifted_fork_resume_is_refused,
    a_fork_leaves_its_parent_and_replays_its_cells,
    a_fork_origin_reads_or_rescores,
    a_fork_press_is_the_asks_moves,
    a_halted_seat_reports_the_rounds_it_closed,
    a_lever_arm_runs_its_overlay,
    a_limit_moved_mid_run_binds,
    a_manual_bench_waits_for_its_ask,
    a_refused_root_reads_by_its_label,
    a_renamed_row_runs_its_member,
    a_replay_of_a_dropped_cell_reads_unread,
    a_replay_of_a_dropped_send_reads_unread,
    a_replayed_outer_cell_is_metered,
    a_resume_is_the_lines_past_its_cursor,
    a_round_part_folds_its_arms_cells,
    a_seat_refusal_the_operator_owes_stops_the_outer,
    a_seat_with_no_backend_is_a_hole,
    a_send_never_bills_past_its_hold,
    a_sends_parts_are_each_its_bill,
    a_start_press_is_priced_on_the_keys_it_mints,
    a_waiting_send_names_holds_that_were_open,
    an_arm_its_backend_failed_is_not_broken,
    an_edit_reaches_the_seat_it_names,
    an_outer_reads_a_renamed_rows_lever,
    an_unread_band_is_filed_unread,
    an_unread_replay_meters_at_its_bound,
    arm_bills_as_filed,
    authored_arm_applied,
    authored_arm_measured_inner,
    banked_answer_applied,
    bench_counts_as_filed,
    candidates_its_own,
    cells_as_filed,
    closed_as_lined,
    dataset_log_grades_under_its_buyers,
    fork_stands_on_its_parents_partition,
    nested_reads_as_top,
    no_bank_row_outside_the_fence,
    no_closed_round_reentered,
    read_within_draw,
    round_bills_as_filed,
    round_files_are_the_closes,
    row_spend_is_its_own_filed_bill,
    served_cap_is_its_books_count,
    stop_as_declared,
    walked_once,
)


def _held(found: dict[str, list[str]], rule: Callable[[ServedLeg], Iterator[str]]) -> None:
    wrong = found[rule.__name__]
    assert not wrong, "\n".join([f"served otherwise than filed, by {rule.__name__}:", *wrong])


def test_an_inner_campaigns_outline_reads_as_its_own_read_at_every_moment_and_lens(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, nested_reads_as_top)


def test_a_campaign_serves_as_candidates_only_what_its_own_cycles_hold(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, candidates_its_own)


def test_every_cell_a_close_holds_is_a_scored_line_of_its_arm(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, closed_as_lined)


def test_a_walk_files_a_cell_again_only_where_no_verdict_was_charged(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, walked_once)


def test_a_rounds_arms_and_parent_read_no_row_past_its_draw(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, read_within_draw)


def test_a_rounds_bill_is_what_its_own_sends_filed_as_billed(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, round_bills_as_filed)


def test_a_cycle_rows_spend_is_what_its_own_ledgers_sends_filed(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, row_spend_is_its_own_filed_bill)


def test_an_arms_bill_is_its_own_sends_and_with_the_remainder_sums_to_its_rounds(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, arm_bills_as_filed)


def test_an_arms_served_counts_are_the_rows_its_round_filed(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, cells_as_filed)
    _held(otherwise_than_filed, a_round_part_folds_its_arms_cells)


def test_a_cycle_is_served_stopped_as_its_ledger_last_declared(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, stop_as_declared)


def test_a_limit_moved_mid_run_binds_the_running_book_and_the_loop(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_limit_moved_mid_run_binds)


def test_a_resume_enters_no_round_its_ledger_closed(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, no_closed_round_reentered)


def test_a_fork_stands_on_its_parents_partition(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, fork_stands_on_its_parents_partition)


def test_a_served_spend_cap_is_its_books_count(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, served_cap_is_its_books_count)


def test_a_dataset_log_grades_under_the_criterion_of_the_campaign_that_bought_it(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, dataset_log_grades_under_its_buyers)


def test_a_round_closed_on_a_banked_answer_reads_its_press_applied(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, banked_answer_applied)


def test_an_arm_the_operator_wrote_is_measured_as_written(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, authored_arm_applied)


def test_an_l4_outers_authored_arm_is_measured_in_its_inner_runs(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, authored_arm_measured_inner)
    _held(otherwise_than_filed, a_lever_arm_runs_its_overlay)


def test_an_l4_outers_seats_are_measured_as_edited_reported_as_closed_and_billed_as_cut(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, an_edit_reaches_the_seat_it_names)
    _held(otherwise_than_filed, a_halted_seat_reports_the_rounds_it_closed)
    _held(otherwise_than_filed, a_cut_seat_is_counted_and_billed)


def test_a_head_to_head_counts_the_bench_rows_its_archive_files_a_verdict_of(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, bench_counts_as_filed)


def test_a_reply_stopped_short_is_asked_again_never_repaired(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_cut_reply_is_asked_again)


def test_a_noise_floor_files_its_unread_band_unread(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, an_unread_band_is_filed_unread)


def test_a_sends_parts_are_each_its_own_bill(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_sends_parts_are_each_its_bill)


def test_a_resumed_campaign_runs_the_config_it_froze(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_campaign_runs_the_config_it_froze)


def test_a_fork_origin_reads_or_rescores_by_whether_its_start_edited_it(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, a_fork_origin_reads_or_rescores)


def test_a_refused_root_is_read_by_its_label_at_every_reader(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_refused_root_reads_by_its_label)


def test_a_draw_is_numbered_once_per_minted_root(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_draw_is_numbered_once_per_minted_root)


def test_a_cost_that_is_no_measurement_keeps_its_bound(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_cost_no_bill_can_be_is_kept_unread)


def test_no_send_bills_past_its_hold(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_send_never_bills_past_its_hold)


def test_a_steered_forks_resume_refuses_its_roots_drift(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_drifted_fork_resume_is_refused)


def test_a_bill_is_what_its_world_answered(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_bill_is_what_its_world_answered)


def test_a_renamed_row_runs_its_member_on_its_own_levers(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_renamed_row_runs_its_member)


def test_a_waiting_send_names_holds_that_were_open(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_waiting_send_names_holds_that_were_open)


def test_an_l4_fork_leaves_its_parents_inner_tree_and_replays_what_it_scored(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, a_fork_leaves_its_parent_and_replays_its_cells)


def test_a_replayed_outer_cell_is_metered_at_its_inner_bill(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_replayed_outer_cell_is_metered)


def test_an_l4_outer_is_offered_and_judged_on_a_renamed_inner_rows_lever(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, an_outer_reads_a_renamed_rows_lever)


def test_an_input_the_operator_owes_an_l4_seat_stops_the_outer(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_seat_refusal_the_operator_owes_stops_the_outer)


def test_a_seat_with_no_backend_is_a_hole(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_seat_with_no_backend_is_a_hole)


def test_an_arm_its_backend_failed_is_not_broken(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, an_arm_its_backend_failed_is_not_broken)


def test_an_unread_replay_meters_at_its_bound(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, an_unread_replay_meters_at_its_bound)


def test_a_replay_of_a_dropped_send_reads_unread(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_replay_of_a_dropped_send_reads_unread)


def test_a_replay_of_a_dropped_cell_reads_unread(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_replay_of_a_dropped_cell_reads_unread)


def test_a_manual_launch_sends_no_bench_cell_before_its_operator_asks(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, a_manual_bench_waits_for_its_ask)


def test_a_fork_press_is_the_asks_moves_and_nothing_else(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_fork_press_is_the_asks_moves)


def test_a_start_press_is_priced_on_the_keys_it_mints(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_start_press_is_priced_on_the_keys_it_mints)


def test_a_resume_is_the_lines_past_its_cursor(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, a_resume_is_the_lines_past_its_cursor)


def test_no_request_quotes_a_bank_row_outside_the_dataset_fence(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, no_bank_row_outside_the_fence)


def test_a_cycles_round_files_stand_at_its_ledgers_closes(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, round_files_are_the_closes)
