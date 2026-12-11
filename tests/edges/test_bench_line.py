"""A bench line read off the passes a home files: why it reads nothing, the held-out area
(`application/bench/line.py::read_curve`)."""

from collections.abc import Sequence
from typing import Any

import pytest
from factories import arm_state, filed, filed_under, measurement, prompted, round_result, samples, scorer_of, workspace
from rules.scoring_values import _H2H_FORMULA

from promptpotter.application.bench.line import BenchLine, LineSpan, line_round_budget, read_bench, read_curve
from promptpotter.application.scoring.formula.compiler import auto_scorer_id
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.bench import BankPartition, DatasetSplit, LiveCycleRun, PassRefusal, PassStop
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import ArmKey, ArmName, ReadingState
from promptpotter.domain.phases import StopReason, WalkEnd
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.round import Round
from promptpotter.domain.scoring import GradedCell
from promptpotter.domain.verification import BenchPass, BenchPasses
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.measurement_context import MeasurementRole


def bench_line(
    selection: ArmName, *, selecting: bool = False, ending: StopReason | None = StopReason.ROUNDS_BUDGET, **line: Any
) -> BenchLine:
    """A line that closed one round on *selection*; *line* bends any other field."""
    fields: dict[str, Any] = {
        "hop": CycleHop(campaign_id="camp", cycle_id="cyc"),
        "on_live_cycle": True,
        "inner": False,
        "refused": None,
        "held_by": None,
        "trigger": "at_end",
        "drawn": PartitionRecord.of(
            BankPartition(DatasetSplit(bench=4, demo=0, tolerance=0), (), tuple(samples(4)), ()),
            dataset_hash="d",
            verifier_graded=False,
            two_valued_observations=frozenset(),
            instrument_id="i",
            cell_identity={},
        ),
        "spend": None,
        "files": True,
    } | line
    return BenchLine(
        run=LiveCycleRun(
            selecting=selecting,
            passing=False,
            pass_open=False,
            ending=ending,
            selection=selection,
            rounds_closed=1,
            reelection=None,
        ),
        **fields,
    )


def bench_passes(origin: BenchPass, *held: BenchPass, tolerance: int = 0) -> BenchPasses:
    return BenchPasses(
        tolerance=tolerance,
        origin=origin,
        reserve_usd=0.0,
        reserve_tokens=0,
        selections={taken.arm.key: taken for taken in held},
        refused={},
    )


def bench_pass(
    stores: Stores,
    individual: str,
    rows: Sequence[GradedCell],
    sample_keys: Sequence[str],
    *,
    filed_as: str | None = None,
    **bend: Any,
) -> BenchPass:
    """*individual*'s held-out pass, *rows* filed as its bench cells; *filed_as* parts two
    campaigns that send one individual."""
    round_num = int(individual != "origin")
    fields: dict[str, Any] = {
        "arm": ArmName(key=ArmKey(individual), round=round_num, label=f"C{round_num}"),
        "sp_hash": individual,
        "stop": None,
        "scorer_id": "",
        "reads_before": 0,
    } | bend
    under = filed_under(
        [("", NodeCall.model_validate({"individual": filed_as or f"bench_{individual}"}))], prompt_fields_id=individual
    )
    return BenchPass(
        cells=filed(stores.archive, [row.facts for row in rows], under, role=MeasurementRole.BENCH),
        sample_keys=list(sample_keys),
        **fields,
    )


def _bench_pass(
    stores: Stores, individual: str, reward: float | list[float], *, cells: int = 4, stop: PassStop | None = None
) -> BenchPass:
    """*reward* is every row's, or each row's in turn."""
    held_out = samples(4, query="b")
    rewards = reward if isinstance(reward, list) else [reward] * len(held_out)
    rows = [
        measurement(s.id, None, query=s.query, sample_key=f"key:{s.query}", pipeline_data={"env_reward": paid})
        for s, paid in zip(held_out[:cells], rewards, strict=False)
    ]
    return bench_pass(
        stores,
        individual,
        rows,
        [f"key:{s.query}" for s in held_out],
        stop=stop,
        scorer_id=auto_scorer_id(_H2H_FORMULA, None, judge_instrument=None),
    )


_BENCH_SPENT = PassStop(cause=StopReason.SPEND_BUDGET, warning=None)


_BENCH_REFUSED = PassStop(cause=WalkEnd.CLIENT_ERROR, warning=None)


def _check_bench_row(
    stores: Stores,
    banked: dict[str, Any] | None,
    run: dict[str, Any],
    state: ReadingState,
    can_run: bool,
    lift: float | None,
    series: tuple[float | None, list[float | None]],
    stopped: str | None,
) -> None:
    pick = prompted(instruction="the declared pick")
    scorer = scorer_of(_H2H_FORMULA)
    case = f"banked={banked} run={run}"
    passes: BenchPasses | None = None
    if banked is not None:
        origin_stop = banked.get("origin_stop")
        origin = _bench_pass(stores, "origin", 0.0, cells=4 - 4 * bool(origin_stop), stop=origin_stop)
        held_pick = banked.get("pick", pick.id)
        held = (
            []
            if held_pick == "origin"
            else [_bench_pass(stores, held_pick, 1.0, cells=banked.get("cells", 4), stop=banked.get("stop"))]
        )
        passes = bench_passes(origin, *held, tolerance=banked.get("tolerance", 0))
    chosen = "origin" if banked and banked.get("pick") == "origin" else pick.id
    line = bench_line(ArmName(key=ArmKey(chosen), round=1, label="C1.1"), on_live_cycle="held_by" not in run, **run)
    bench = read_bench(stores, passes, scorer, line=line).score
    assert (bench.status.state, bench.status.can_run) == (state, can_run), case
    read = bench.vs_origin
    assert (read.headline.estimate.value if read.state is ReadingState.READ else None) == lift, case
    assert bench.status.subject == stopped or not stopped, f"{case}: names who stopped"
    pick_arm = arm_state("C1.1", position=ArmPosition(round=1, idx=0, total=1), individual=pick)
    on_line = round_result(1, arms=[pick_arm], cells={})
    curve = read_curve(stores, passes, scorer, [LineSpan([on_line], None)], budget=1)
    assert ((None, []) if curve is None else (curve.origin, curve.levels)) == series, case


def test_a_bench_line_with_no_bank_says_why_it_reads_nothing() -> None:
    stores = workspace()
    for run, state, can_run in (
        ({"trigger": "manual"}, ReadingState.NOT_ASKED, True),
        ({"selecting": True, "ending": None}, ReadingState.PENDING, False),
        ({"ending": StopReason.CRASHED}, ReadingState.RUN_FAILED, True),
        ({}, ReadingState.NOT_ASKED, True),
        # A campaign its pass's admission refuses: no grade is offered.
        ({"refused": PassRefusal.NOT_ACTIVE}, ReadingState.NOT_ASKED, False),
        ({"held_by": "cyc_beside"}, ReadingState.HELD_ELSEWHERE, False),
    ):
        _check_bench_row(stores, None, run, state, can_run, None, (None, []), None)


def test_a_bench_line_reads_the_pick_it_holds_or_says_why_it_reads_nothing() -> None:
    stores = workspace()
    read, past, stop = ReadingState.READ, ReadingState.PAST_TOLERANCE, ReadingState.PASS_STOPPED
    rows: tuple[tuple[dict[str, Any], ReadingState, bool, float | None, float | None], ...] = (
        ({}, read, False, 1.0, 1.0),
        ({"pick": "origin"}, read, False, None, None),
        ({"pick": "displaced"}, ReadingState.NOT_ASKED, True, None, None),
        ({"cells": 3}, past, True, None, None),
        ({"cells": 3, "tolerance": 1}, read, False, 1.0, 1.0),
    )
    for banked, state, can_run, lift, level in rows:
        _check_bench_row(stores, banked, {}, state, can_run, lift, (0.0, [level]), None)
    spent = {"stop": _BENCH_SPENT}
    _check_bench_row(stores, spent, {}, stop, True, None, (0.0, [None]), "selected")
    refused = {"origin_stop": _BENCH_REFUSED}
    _check_bench_row(stores, refused, {}, stop, True, None, (None, [1.0]), "origin")
    # Passes read off another cycle than the line's holder (`head_to_head.py`'s read): the pair
    # reads while the status says the line is held elsewhere.
    held = ReadingState.HELD_ELSEWHERE
    _check_bench_row(stores, {}, {"held_by": "cyc_beside"}, held, False, 1.0, (0.0, [1.0]), None)


def _adopting(rnd: int, individual: OptSearchPoint | None) -> Round:
    """Round *rnd* selecting *individual*, or selecting nothing."""
    if individual is None:
        return round_result(rnd, improved=False, cells={})
    arm = arm_state(f"C{rnd}.1", position=ArmPosition(round=rnd, idx=0, total=1), individual=individual)
    return round_result(rnd, arms=[arm], cells={})


def _area_passes(stores: Stores, first: str, second: str) -> tuple[BenchPass, ...]:
    """The origin's and two selections' passes over four held-out rows."""
    return (
        _bench_pass(stores, "origin", [0.2, 0.4, 0.2, 0.4]),
        _bench_pass(stores, first, [0.6, 0.4, 0.8, 0.6]),
        _bench_pass(stores, second, [1.0, 0.8, 0.6, 1.0]),
    )


def test_the_held_out_area_averages_each_row_over_the_round_budget_against_the_origin() -> None:
    stores = workspace()
    scorer = scorer_of(_H2H_FORMULA)
    first, second = prompted(instruction="first"), prompted(instruction="second")
    origin, first_pass, second_pass = _area_passes(stores, first.id, second.id)
    # Adopted at rounds 1 and 3 of a budget of 4: the second is held forward to round 4.
    spans = [LineSpan([_adopting(1, first), _adopting(2, None), _adopting(3, second)], None)]
    curve = read_curve(stores, bench_passes(origin, first_pass, second_pass), scorer, spans, budget=4)
    assert curve is not None and curve.area is not None
    area = curve.area.estimate
    assert curve.state is ReadingState.READ and area.value == pytest.approx(0.425), (
        "the area is not each row's mean over the budget less the origin's"
    )
    assert area.ci_lo is not None and area.ci_hi is not None and area.ci_lo < 0.425 < area.ci_hi
    assert curve.levels == pytest.approx([0.6, 0.6, 0.85, 0.85]), "a level is not its standing's"
    stopped = second_pass.model_copy(update={"stop": PassStop(cause=StopReason.SPEND_BUDGET, warning=None)})
    for passes, state in (
        (bench_passes(origin, first_pass, stopped), ReadingState.PASS_STOPPED),
        (bench_passes(origin, first_pass), ReadingState.NOT_ASKED),
    ):
        read = read_curve(stores, passes, scorer, spans, budget=4)
        assert read is not None and (read.state, read.area) == (state, None), (
            "an area read over a pass that read nothing"
        )
    held = [LineSpan([_adopting(rnd, None) for rnd in (1, 2, 3)], None)]
    never = read_curve(stores, bench_passes(origin), scorer, held, budget=4)
    assert never is not None and never.area is not None
    assert (never.state, never.area.estimate.value) == (ReadingState.READ, 0.0), (
        "a line that never adopted read anything but a zero area"
    )


def test_a_rebase_discarded_adoption_stays_in_the_held_out_area() -> None:
    stores = workspace()
    scorer = scorer_of(_H2H_FORMULA)
    first, second = prompted(instruction="first"), prompted(instruction="second")
    # The first cycle adopts twice; its fork cuts at round 2, standing on round 1's adoption.
    spans = [
        LineSpan([_adopting(1, first), _adopting(2, second)], None),
        LineSpan([_adopting(1, first), _adopting(2, None), _adopting(3, None)], 2),
    ]
    budget = line_round_budget(spans, 4)
    assert budget == 5, "the fork's cap did not add the round its line has left"
    passes = bench_passes(*_area_passes(stores, first.id, second.id))
    curve = read_curve(stores, passes, scorer, spans, budget=budget)
    assert curve is not None and curve.area is not None
    assert curve.levels == pytest.approx([0.6, 0.85, 0.6, 0.6, 0.6]), (
        "a round the rebase discarded is not read at the selection it stood on"
    )
    assert curve.area.estimate.value == pytest.approx(0.35)
