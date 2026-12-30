"""Rules of the L4 outer proxy (`domain/l4/proxies.py`): what one finished inner cycle scores, floors or
excludes, and which hole's stop ends it."""

from typing import Any

import pytest
from factories import cycle_result, evaluator_over, measurement, measurements, round_result, samples, sheet

from promptpotter.application.bench.line import LineSpan
from promptpotter.application.run_stop import panel_gate_tripped
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.l4.proxies import OuterSampleProxies, compute_outer_proxies, inner_cell_facts
from promptpotter.domain.optimizer_state import PARSE_FAILURE_MALFORMED, PARSE_FAILURE_TOOLING
from promptpotter.domain.paired_reading import ReadingState, UnreadPair
from promptpotter.domain.phases import StopReason
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import ThetaCaveat
from promptpotter.domain.stop import CycleResult
from promptpotter.shared.errors import CellUnscoreableError
from rules.scoring_values import _read_pair, member_rows


def cyc(
    levels: list[float | None], *, origin: float | None = 0.30, rounds: list[Round] | None = None, **kw: Any
) -> tuple[CycleResult, list[Round]]:
    """A finished cycle and the rounds its ledger closed, as `spawn.py` reads them."""
    ran = [round_result(i + 1) for i in range(len(levels))] if rounds is None else rounds
    return cycle_result(levels, origin, ran, **kw), ran


def test_an_inner_cell_scores_the_lift_it_ended_on_and_excludes_what_it_cannot_read() -> None:
    # The scored term is the run's own held-out pair (`BenchScore.vs_origin`): churn on the search
    # split's θ, its origin standing at the end, scores ZERO.
    churned = cyc([0.55, 0.55])
    churn = (inner_cell_facts(churned[0]).mean_round_delta, compute_outer_proxies(*churned).held_out_lift)
    assert [read and read.value for read in churn] == pytest.approx([0.25, 0.0])
    bank = samples(4)
    before, after = (measurements(grades) for grades in ([1.0, 0.0, 1.0, 0.0], [1.0, 1.0, 1.0, 0.0]))
    pair = _read_pair(member_rows("a", before, bank), member_rows("b", after, bank), bank)
    lifted = cyc([0.55, 0.55], vs_origin=pair)
    assert (held := compute_outer_proxies(*lifted).held_out_lift) and held.value == pytest.approx(0.25)

    # EXCLUDED, never floored: the -1 floor would punish the optimizer prompt for a slow provider.
    tooling = [round_result(1, parse_failure=PARSE_FAILURE_TOOLING)]
    for unscoreable in (
        cyc([0.40, 0.55], stop_reason=StopReason.TOKEN_BUDGET),
        cyc([0.40], rounds=tooling, stop_reason=StopReason.TOKEN_BUDGET),
        cyc([0.55], vs_origin=UnreadPair(state=ReadingState.PAST_TOLERANCE)),
    ):
        with pytest.raises(CellUnscoreableError):
            compute_outer_proxies(*unscoreable)
    # A series that differences nothing is a SERVED fact beside the scored term, never an exclusion.
    for unread in (cyc([0.40, 0.55], caveat=ThetaCaveat.COLD_RULER), cyc([0.40, None]), cyc([0.40, 0.55], origin=None)):
        facts = inner_cell_facts(unread[0])
        assert (held := compute_outer_proxies(*unread).held_out_lift) and held.value == pytest.approx(0.0), (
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
        rounds = [round_result(1), round_result(2, cells={"x": evaluator_over().sheet([cell.facts for cell in cells])})]
        return cyc([0.40, 0.55], rounds=rounds, stop_reason=StopReason.OPTIMIZER_ABORT)

    floor = OuterSampleProxies(floored=1, held_out_lift=None)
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
            line(LineSpan([round_result(1), spoiled(2)], None, None), LineSpan([spoiled(1), spoiled(2)], 1, None)),
            False,
            "the round a rebase discarded never judged whether a proposal reached a cell",
        ),
        (
            line(LineSpan([spoiled(1), spoiled(2)], None, None), LineSpan([spoiled(1), spoiled(2)], 1, None)),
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

    # Its end, read off its holed panel (`run_stop.py::panel_gate_tripped`): a hole of the backend's among
    # others stops it in the backend's words.
    holed = [measurement(arm, None, error=f"arm {arm}: no evidence", error_category="UNSCOREABLE") for arm in (0, 1)]
    backend = measurement(2, None, error="504: no reply in 164s", error_category="SERVER")
    hole = panel_gate_tripped([sheet([*holed, backend])], None, "strict")
    assert hole is not None and hole.reason is StopReason.BACKEND_HOLE, "a backend's hole lost its own stop"
