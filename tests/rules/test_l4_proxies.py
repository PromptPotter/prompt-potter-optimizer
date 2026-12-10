"""Rules of the L4 outer proxy (`domain/l4/proxies.py`): what one finished inner cycle says, and what
an inner cell files about the nodes it ran."""

from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml
from factories import cycle_result, measurement, pipeline_schema, priced, replayed_call, round_result, scorer_of

from promptpotter.application.bench.line import LineSpan, own_level
from promptpotter.application.scoring.paired import grade_measurands
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.fitness_fold import compute_composite_fitness
from promptpotter.domain.l4.proxies import (
    OuterSampleProxies,
    compute_outer_proxies,
    inner_cell_facts,
    inner_cell_report,
    panel_precision,
)
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.phases import StopReason
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import ThetaCaveat
from promptpotter.domain.scoring import GradedCell
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.domain.stop import CycleResult
from promptpotter.shared.errors import CellUnscoreableError

# 1. The L4 outer proxy — what one finished inner cycle says


def cyc(
    levels: list[float | None], *, origin: float | None = 0.30, rounds: list[Round] | None = None, **kw: Any
) -> tuple[CycleResult, list[Round]]:
    """A finished cycle and the rounds its ledger closed, as `spawn.py` reads them."""
    ran = [round_result(i + 1) for i in range(len(levels))] if rounds is None else rounds
    return cycle_result(levels, origin, ran, **kw), ran


def delta(levels: list[float | None], **kw: Any) -> float | None:
    return inner_cell_facts(cyc(levels, **kw)[0]).mean_round_delta


def test_an_inner_cells_theta_lift_is_its_parent_levels_mean_over_the_round_budget() -> None:
    # The parent levels held forward to the round budget, averaged, less the origin's 0.30.
    walked: tuple[tuple[list[float | None], int | None, float, str], ...] = (
        ([0.40, 0.55], None, 0.175, "the mean read the endpoint (0.25)"),
        ([0.30], None, 0.0, "a flat cycle read a lift"),
        ([0.90, 0.35], None, 0.325, "WHEN the lift lands is part of the score"),
        ([0.05, 0.35], None, -0.10, "WHEN the lift lands is part of the score"),
        ([0.30, 0.60, 0.60], 4, 0.225, "quitting early was paid over the rounds that ran"),
        ([0.30, 0.60, 0.60, 0.60], 4, 0.225, "the denominator is not the round budget"),
        ([0.30, 0.60, 0.60], None, 0.20, "an undeclared budget is the series length"),
    )
    for levels, budget, mean, why in walked:
        kw = {} if budget is None else {"round_budget": budget}
        assert delta(levels, **kw) == pytest.approx(mean), why


def test_an_inner_cell_scores_its_held_out_curve_and_excludes_what_it_cannot_read() -> None:
    # The scored term is the held-out curve's area (`bench/line.py::read_curve`): churn on the
    # search split's θ scores ZERO.
    churned = cyc([0.55, 0.55], bench_origin=0.40, bench_levels=[0.40, 0.40])
    churn = (inner_cell_facts(churned[0]).mean_round_delta, compute_outer_proxies(*churned))
    assert (churn[0], churn[1].held_out_lift) == pytest.approx((0.25, 0.0))
    lifted = cyc([0.55, 0.55], bench_origin=0.40, bench_levels=[0.50, 0.50])
    assert compute_outer_proxies(*lifted).held_out_lift == pytest.approx(0.10)

    # EXCLUDED, never floored: the -1 floor would punish the optimizer prompt for a slow provider.
    tooling = [round_result(1, parse_failure=PARSE_FAILURE_TOOLING)]
    for unscoreable in (
        cyc([0.40, 0.55], stop_reason=StopReason.TOKEN_BUDGET),
        cyc([0.40], rounds=tooling, stop_reason=StopReason.TOKEN_BUDGET),
        cyc([0.55, 0.55], bench_origin=0.40, bench_levels=[0.50, None]),
        cyc([0.55], bench_origin=None),
        (replace(r := cyc([0.55])[0], final=r.final.model_copy(update={"curve": None})), []),
    ):
        with pytest.raises(CellUnscoreableError):
            compute_outer_proxies(*unscoreable)
    # A series that differences nothing is a SERVED fact beside the scored term, never an exclusion.
    for unread in (cyc([0.40, 0.55], caveat=ThetaCaveat.COLD_RULER), cyc([0.40, None]), cyc([0.40, 0.55], origin=None)):
        facts = inner_cell_facts(unread[0])
        assert compute_outer_proxies(*unread).held_out_lift == pytest.approx(0.0), (
            "a cold or holed search series excluded a cell its held-out lift scores"
        )
        assert facts.mean_round_delta is None and facts.series_reason, (
            "a θ lift read off a series that differences nothing, or withheld without its reason"
        )


# The L4 round reads its mean held-out lift over MEASURED cells, the floored share beside it:
# a floor is a typed fact on the row, never a -1 inside the mean.
def test_an_l4_round_means_its_measured_cells_and_reads_its_floored_share_beside() -> None:
    owned = cyc([0.40], stop_reason=StopReason.OPTIMIZER_ABORT)
    rows = [
        measurement(sid, None, pipeline_data={"cell_report": report}).facts
        for sid, report in enumerate(
            [
                inner_cell_report(
                    inner_cell_facts(cyc([0.40])[0]),
                    OuterSampleProxies(floored=0, held_out_lift=held, held_out_lift_se=0.02),
                )
                for held in (0.0, 0.0, 0.0, 0.05, 0.0, 0.0375)
            ]
            + [inner_cell_report(inner_cell_facts(owned[0]), compute_outer_proxies(*owned))]
        )
    ]
    family = yaml.safe_load((Path(__file__).parents[2] / "research/datasets/promptpotter-self/family.yaml").read_text())
    l4 = scorer_of(family["campaign"]["scoring"]["per_sample"])
    graded = l4.sheet(rows)
    round_fold = compute_composite_fitness(graded, l4, pipeline_schema([]))
    assert round_fold.term_means == pytest.approx({"floored": 1 / 7, "held_out_lift": 0.0875 / 6})
    # The L4 formula is no matcher's call, so every printer's source reads a score; a matcher's a rate.
    l4_sources = (
        round_fold.fitness_unit,
        own_level(graded).fitness.unit,  # type: ignore[union-attr]
        grade_measurands(l4)[0].unit,
    )
    assert l4_sources == ("score",) * 3, "a non-rate formula's fitness printed as a percent"
    assert grade_measurands(scorer_of())[0].unit == "rate"


# Ending on its own terms, a cycle none of whose L1 proposals reached a cell is FLOORED,
# whatever its replies' failure: potter banks an empty panel, a paper optimizer Invalid arms.
def test_an_inner_cycle_no_proposal_of_which_reached_a_cell_floors() -> None:
    owned = cyc([0.40], stop_reason=StopReason.OPTIMIZER_ABORT)
    floor = OuterSampleProxies(floored=1, held_out_lift=None, held_out_lift_se=None)

    def failed(reason: ValidationReason, rnd: int) -> Round:
        return round_result(rnd, parse_failure=reason)

    for spoiled in (
        [failed(PARSE_FAILURE_TOOLING, 1)],
        [failed(PARSE_FAILURE_MALFORMED, 1), failed(PARSE_FAILURE_MALFORMED, 2)],
        [round_result(1, candidates_scored=0, no_op=1, dup=1)],
        [round_result(1, candidates_scored=0, no_op=2), failed(PARSE_FAILURE_MALFORMED, 2)],
    ):
        assert compute_outer_proxies(*cyc([0.40, 0.40], rounds=spoiled)) == floor, (
            f"no proposal of {[r.round for r in spoiled]} reached a cell, yet the cell scored"
        )
    assert compute_outer_proxies(*owned) == floor, "its optimizer's own abort was excluded or scored as a held lift"
    reached = [failed(PARSE_FAILURE_MALFORMED, 1), round_result(2, no_op=1)]
    assert compute_outer_proxies(*cyc([0.40, 0.55], rounds=reached)).floored == 0, (
        "a cycle one proposal of which reached a cell floored"
    )
    assert delta([0.40, 0.55], rounds=reached) == pytest.approx(0.175), (
        "a malformed reply is the prompt's verdict and scores"
    )


def test_panel_precision_separates_outer_cells_on_the_held_out_estimate_never_theta() -> None:
    # Every cell carries ONE θ series, so a θ reading would see no spread at all.
    facts = inner_cell_facts(cycle_result([0.40, 0.55], 0.30, [round_result(1), round_result(2)]))
    l4 = scorer_of("0.0 if floored else max(0.0, min(1.0, held_out_lift + 0.5))")

    def arm(lifts: list[float | None]) -> tuple[GradedCell, ...]:
        held = [
            OuterSampleProxies(floored=0, held_out_lift=lift, held_out_lift_se=0.03)
            if lift is not None
            else OuterSampleProxies(floored=1, held_out_lift=None, held_out_lift_se=None)
            for lift in lifts
        ]
        rows = [
            measurement(sid, None, query=f"cell {sid}", pipeline_data={"cell_report": inner_cell_report(facts, px)})
            for sid, px in enumerate(held)
        ]
        return l4.sheet([row.facts for row in rows]).cells

    read = panel_precision(arm([0.10, 0.20, 0.0, None]), arm([0.0, 0.0, 0.0, 0.0]))
    assert read is not None and read.n_cells == 3, "a floored cell entered the precision read"
    assert (read.observed_sd, read.estimation_sd) == pytest.approx((0.10, 0.03 * 2**0.5)), (
        "the panel's spread was read off θ, not the held-out lift and its SE"
    )


def test_an_inner_cell_floors_on_the_rounds_its_line_spent() -> None:
    def spoiled(rnd: int) -> Round:
        return round_result(rnd, parse_failure=PARSE_FAILURE_MALFORMED)

    def proxies(spans: list[LineSpan]) -> OuterSampleProxies:
        rounds = [rr for span in spans for rr in span.own]
        return compute_outer_proxies(cycle_result([0.40, 0.40], 0.30, rounds), rounds)

    # Its first cycle reached a cell in round 1; a rebase cut at 1 and the fork spoiled every round.
    reached_then_forked = [LineSpan([round_result(1), spoiled(2)], None), LineSpan([spoiled(1), spoiled(2)], 1)]
    assert proxies(reached_then_forked).floored == 0, (
        "the round a rebase discarded never judged whether a proposal reached a cell"
    )
    # Every round of both cycles spoiled: the floor names the four the line spent, not the fork's two.
    all_spoiled = [LineSpan([spoiled(1), spoiled(2)], None), LineSpan([spoiled(1), spoiled(2)], 1)]
    assert proxies(all_spoiled).floored == 1, "a line that spent every round on spoils scored"


def test_an_abort_floors_only_where_the_optimizer_prompt_owns_it() -> None:
    def ran(*cells: Any) -> list[Round]:
        sheet = scorer_of().sheet([cell.facts for cell in cells])
        return [round_result(1), round_result(2, cells={"x": sheet})]

    def aborted(rounds: list[Round]) -> OuterSampleProxies:
        result = cycle_result(
            [0.40, 0.55],
            0.30,
            rounds,
            stop_reason=StopReason.OPTIMIZER_ABORT,
            bench_origin=0.40,
            bench_levels=[0.45, 0.50],
        )
        return compute_outer_proxies(result, rounds)

    # The owner is what the line FILED before the abort: a 504 is the backend's, never the prompt's.
    backend = ran(measurement(0, None, error="504: no reply", error_category="SERVER"))
    assert aborted(backend).floored == 0, "an abort on a backend fault floored its prompt"
    prompt = ran(measurement(0, 0.0), measurement(1, None, error="bad", error_category="PIPELINE"))
    assert aborted(prompt) == OuterSampleProxies(floored=1, held_out_lift=None, held_out_lift_se=None), (
        "an abort the optimizer prompt owns was scored as a measured lift"
    )


# 2. What an inner cell files about the nodes it ran


def test_an_inner_cell_names_each_node_its_ledger_banked_a_call_of() -> None:
    walked: tuple[tuple[tuple[str, ...], list[str]], ...] = (
        (("l1_generate",), ["l1_generate"]),
        (("l2_context", "l1_generate", "l1_generate"), ["l1_generate", "l2_context"]),
        ((), []),
    )
    for nodes, called in walked:
        spend = SpendRollup()
        for node in nodes:
            sent = replayed_call(node=node, input_tokens=10, output_tokens=5)
            spend.bank(sent, "optimizer", priced(), billed=True)
        facts = inner_cell_facts(replace(cycle_result([0.4], 0.3, []), spend=spend))
        assert facts.nodes_called == called, f"banked {nodes}, filed {facts.nodes_called}"


def test_an_inner_cells_lifts_read_its_paired_lift_ladder_and_none_past_an_unread_rung() -> None:
    walked: tuple[tuple[dict[int, float | None] | None, tuple[float, float] | None, str], ...] = (
        ({0: 0.0, 1: 0.10, 2: 0.04}, (0.04, 0.10), "the end or the peak was read off another rung"),
        ({0: 0.0, 1: -0.05}, (-0.05, -0.05), "a line below its origin read a floor"),
        ({0: 0.0, 1: 0.10, 2: None}, None, "a rung never read was taken as a level"),
        ({0: 0.0}, None, "an origin alone read a lift"),
        (None, None, "a cycle that never started read a lift"),
    )
    for picks, lifts, why in walked:
        facts = inner_cell_facts(cycle_result([0.4], 0.3, [], picks=picks))
        read = None if facts.final_lift is None else (facts.final_lift, facts.peak_lift)
        assert read == (None if lifts is None else pytest.approx(lifts)), why


def test_an_inner_cell_files_the_scale_its_series_was_read_on_and_none_where_it_has_none() -> None:
    walked = (
        (cyc([0.4, 0.5])[0], "1PL", "a fitted series filed no scale"),
        (cyc([0.4, 0.5], cold=True)[0], None, "a cold ruler filed a model"),
        (replace(cyc([0.4])[0], level_series=None), None, "an absent series filed a model"),
    )
    for result, model, why in walked:
        assert inner_cell_facts(result).calibration_model == model, why
