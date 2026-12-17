"""Rules of the L4 outer proxy (`domain/l4/proxies.py`): what one finished inner cycle scores, floors or
excludes, and what its end makes of the outer cell that asked it (`application/inner/spawn.py::inner_end`)."""

from dataclasses import replace
from typing import Any

import pytest
from factories import cycle_result, measurement, priced, replayed_call, round_result, scorer_of

from promptpotter.application.bench.line import LineSpan
from promptpotter.application.inner.spawn import Again, inner_end
from promptpotter.application.run_stop import panel_gate_tripped
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.fitness_fold import cell_channels_of
from promptpotter.domain.l4.proxies import (
    OuterSampleProxies,
    compute_outer_proxies,
    inner_cell_facts,
    inner_cell_report,
)
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.phases import StopReason
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import ThetaCaveat
from promptpotter.domain.scoring import MeasuredCell, PipelineData
from promptpotter.domain.spend_rollup import SpendRollup
from promptpotter.domain.stop import CycleResult
from promptpotter.shared.errors import CellUnscoreableError


def cyc(
    levels: list[float | None], *, origin: float | None = 0.30, rounds: list[Round] | None = None, **kw: Any
) -> tuple[CycleResult, list[Round]]:
    """A finished cycle and the rounds its ledger closed, as `spawn.py` reads them."""
    ran = [round_result(i + 1) for i in range(len(levels))] if rounds is None else rounds
    return cycle_result(levels, origin, ran, **kw), ran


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

    # FLOORED where no proposal of the rounds its line spent reached a cell (potter banks an empty
    # panel, a paper optimizer Invalid arms), or where its optimizer prompt owns its abort: the owner
    # is what the line FILED before it, and a 504 is the backend's, never the prompt's.
    def spoiled(rnd: int, reason: ValidationReason = PARSE_FAILURE_MALFORMED) -> Round:
        return round_result(rnd, parse_failure=reason)

    def line(*spans: LineSpan) -> tuple[CycleResult, list[Round]]:
        return cyc([0.40, 0.40], rounds=[rr for span in spans for rr in span.own])

    def aborted(*cells: Any) -> tuple[CycleResult, list[Round]]:
        rounds = [round_result(1), round_result(2, cells={"x": scorer_of().sheet([cell.facts for cell in cells])})]
        return cyc(
            [0.40, 0.55],
            rounds=rounds,
            stop_reason=StopReason.OPTIMIZER_ABORT,
            bench_origin=0.40,
            bench_levels=[0.45, 0.50],
        )

    floor = OuterSampleProxies(floored=1, held_out_lift=None, held_out_lift_se=None)
    for ended, floored, why in (
        (cyc([0.40, 0.40], rounds=[spoiled(1, PARSE_FAILURE_TOOLING)]), True, "every proposal tooled out, scored"),
        (cyc([0.40, 0.40], rounds=[spoiled(1), spoiled(2)]), True, "every reply malformed, scored"),
        (
            cyc([0.40, 0.40], rounds=[round_result(1, candidates_scored=0, no_op=1, dup=1)]),
            True,
            "a panel of no-ops and duplicates scored",
        ),
        (
            cyc([0.40, 0.40], rounds=[round_result(1, candidates_scored=0, no_op=2), spoiled(2)]),
            True,
            "no-ops then a malformed reply scored",
        ),
        (cyc([0.40], stop_reason=StopReason.OPTIMIZER_ABORT), True, "its optimizer's own abort read as a held lift"),
        (
            cyc([0.40, 0.55], rounds=[spoiled(1), round_result(2, no_op=1)]),
            False,
            "a cycle one proposal of which reached a cell floored",
        ),
        (
            line(LineSpan([round_result(1), spoiled(2)], None), LineSpan([spoiled(1), spoiled(2)], 1)),
            False,
            "the round a rebase discarded never judged whether a proposal reached a cell",
        ),
        (
            line(LineSpan([spoiled(1), spoiled(2)], None), LineSpan([spoiled(1), spoiled(2)], 1)),
            True,
            "a line that spent every round on spoils scored",
        ),
        (
            aborted(measurement(0, None, error="504: no reply", error_category="SERVER")),
            False,
            "an abort on a backend fault floored its prompt",
        ),
        (
            aborted(measurement(0, 0.0), measurement(1, None, error="bad", error_category="PIPELINE")),
            True,
            "an abort the optimizer prompt owns was scored as a measured lift",
        ),
    ):
        read = compute_outer_proxies(*ended)
        assert read == floor if floored else read.floored == 0, why

    # An inner campaign whose provider reported no bill is no free cell: its row costs the rate-priced send.
    silent = SpendRollup()
    sent = replayed_call(node="n", input_tokens=10, output_tokens=5)
    silent.bank(sent, "optimizer", priced(rate_priced_usd=0.02), billed=True)
    proxies = OuterSampleProxies(floored=0, held_out_lift=0.0, held_out_lift_se=0.02)
    report = inner_cell_report(inner_cell_facts(replace(cycle_result([0.4], 0.3, []), spend=silent)), proxies)
    row = MeasuredCell(
        sample_key="k0", query="q", predicted="", ground_truth="", pipeline=PipelineData(cell_report=report)
    )
    assert (silent.total_used_usd, cell_channels_of(row, None)["cost"]) == pytest.approx((0.0, 0.02)), (
        "an inner campaign whose provider reported no bill read as a free cell"
    )

    # Its end, read off its holed panel (`run_stop.py::panel_gate_tripped`): the backend's hole is
    # asked once more, then the cell's to score, never graded on its first ask as the prompt's.
    holed = [measurement(arm, None, error=f"arm {arm}: no evidence", error_category="UNSCOREABLE") for arm in (0, 1)]
    backend = measurement(2, None, error="504: no reply in 164s", error_category="SERVER")
    hole = panel_gate_tripped([*holed, backend], None, "strict")
    assert hole is not None and hole.reason is StopReason.BACKEND_HOLE, (
        "a backend's hole lost the stop it is re-asked on"
    )
    for asks, made, why in ((1, Again, "a hole graded on its first ask"), (2, type(None), "a hole asked a third time")):
        assert type(inner_end(hole.reason, asks)) is made, why
