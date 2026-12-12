"""Every leg is held to its records (`served_leg.py::INVARIANTS`): what each data root a leg ran in
serves at the tree, the dashboard and the head-to-head, against its ledger lines and archive rows.
One fact per invariant, over every leg the store filed (`conftest.py::otherwise_than_filed`)."""

from collections.abc import Callable, Iterator

from journeys.served_leg import (
    ServedLeg,
    arm_bills_as_filed,
    bench_counts_as_filed,
    bought_within_ceiling,
    candidates_its_own,
    cells_as_filed,
    closed_as_lined,
    counted_as_drawn,
    live_arm_bills_as_filed,
    nested_reads_as_top,
    ranked_crown,
    read_within_draw,
    round_bills_as_filed,
    rows_ran_as_opened,
    sends_name_their_arm,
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


def test_an_arm_is_served_its_own_and_caught_up_cells_as_its_lines_drew_them(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, counted_as_drawn)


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


def test_every_send_inside_a_pass_names_the_arm_it_measured(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, sends_name_their_arm)


def test_an_arms_bill_is_its_own_sends_and_with_the_remainder_sums_to_its_rounds(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, arm_bills_as_filed)


def test_a_live_arms_bill_at_a_pause_is_its_own_sends_so_far_and_sums_to_its_rounds(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, live_arm_bills_as_filed)


def test_an_arms_served_counts_are_the_rows_its_round_filed(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, cells_as_filed)


def test_a_cycle_is_served_stopped_as_its_ledger_last_declared(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, stop_as_declared)


def test_a_rounds_rows_ran_is_what_its_last_measure_opened_on(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, rows_ran_as_opened)


def test_a_head_to_head_counts_the_bench_rows_its_archive_files_a_verdict_of(
    otherwise_than_filed: dict[str, list[str]],
) -> None:
    _held(otherwise_than_filed, bench_counts_as_filed)


def test_a_round_buys_no_more_cells_than_its_wirings_ceiling(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, bought_within_ceiling)


def test_a_ranking_selectors_crown_files_the_rule_it_ranked_by(otherwise_than_filed: dict[str, list[str]]) -> None:
    _held(otherwise_than_filed, ranked_crown)
