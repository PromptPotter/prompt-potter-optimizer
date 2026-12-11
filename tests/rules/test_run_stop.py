"""Rules of how a run ends (`application/run_stop.py`, `domain/phases.py`): the stop a raise reads as,
and its words."""

import asyncio

import pytest
from factories import arm_state, measurement, refused_by, round_result

from promptpotter.application.run_stop import kept_end, panel_gate_tripped, run_end
from promptpotter.application.runner.round import panel_gate_on
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.domain.cycle_state import DECLARED
from promptpotter.domain.opt_search_point import VariationMode
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phases import (
    STOP_REASON_INFO,
    PauseCause,
    StopOutcome,
    StopReason,
    stop_mark,
    stop_reason_outcome,
    stop_said,
    worst_exit,
)
from promptpotter.domain.records.run_phase import Running, RunPhaseRecord
from promptpotter.domain.stop import RunEnd, StopLoop
from promptpotter.infrastructure.run_state import read_run_state
from promptpotter.shared.errors import PayloadInvalidError


def test_a_raise_ends_a_run_on_one_reading_of_its_stop_its_fault_and_its_owed_cancel() -> None:
    cancel, abort = (asyncio.CancelledError(), StopLoop(StopReason.OPTIMIZER_ABORT, detail="l2: gone"))
    crash = RuntimeError("boom")
    # raise → its stop, a fault filed, its pause's cause, the cancel owed its asker
    for exc, reason, faulted, cause, owed in (
        (crash, StopReason.CRASHED, True, PauseCause.INTERRUPT, None),
        (cancel, StopReason.PAUSED, False, PauseCause.CANCELLED, cancel),
        (KeyboardInterrupt(), StopReason.PAUSED, False, PauseCause.INTERRUPT, None),
        (abort, StopReason.OPTIMIZER_ABORT, False, PauseCause.INTERRUPT, None),
    ):
        end = run_end(exc)
        said = (end.reason, end.error is not None, end.cause, end.owed)
        assert said == (reason, faulted, cause, owed), f"{exc!r} ended its run as {said}"
    assert run_end(abort).detail == abort.detail, "a layer's stop lost its own words"


def _falls_over() -> None:
    raise RuntimeError("boom")


def test_a_crashed_runs_stop_names_the_function_that_raised_off_the_error_filed_before_it() -> None:
    # The stop said "boom" and no more: where it raised sat in a traceback no door served.
    with pytest.raises(RuntimeError) as raised:
        _falls_over()
    end = run_end(raised.value)
    assert end.error is not None
    stop = RunPhaseRecord.stop(end.reason, detail=end.detail)
    resumed, paused = RunPhaseRecord(state=Running()), RunPhaseRecord.stop(StopReason.PAUSED, cause=PauseCause.COMMAND)
    # ledger lines → the site its declared stop reads
    for lines, names_it in (([end.error, stop], True), ([end.error, stop, resumed, paused], False), ([stop], False)):
        fold = DECLARED.fold()
        for line in lines:
            fold.feed(line)
        declared = fold.value()
        state = read_run_state(
            last=declared.last,
            raised_in=declared.raised_in,
            claimed=None,
            asked=None,
            producing=False,
            scoring=False,
            graded=None,
        )
        assert state.stop is not None
        site = state.stop.site
        assert (site is not None and site.startswith("_falls_over (test_run_stop.py:")) is names_it, (lines, site)


def test_a_refused_value_stops_in_its_writers_words() -> None:
    # writer -> its stop's words name an optimizer; the step past it names its writer; an act it must not offer
    table: list[tuple[VariationMode, bool, str]] = [
        ("llm", True, "an optimizer wrote"),
        ("operator", False, "the operator wrote"),
    ]
    for writer, optimizers, wrote in table:
        with pytest.raises(PayloadInvalidError) as raised:
            refused_by(writer)
        end = run_end(raised.value)
        info = STOP_REASON_INFO[end.reason]
        said = f"{stop_said(end.reason, cause=None, detail=end.detail)} {info.next_step}"
        assert "stray" in said, f"the stop dropped the raiser's words: {said}"
        assert "run init" not in said and "nothing was searched" not in said, said
        assert ("optimizer" in said.lower()) is optimizers, f"{writer}'s refusal reads as another's: {said}"
        assert wrote in info.next_step, f"{writer}: {info.next_step}"
        if optimizers:
            assert "operator's input stands" in info.next_step
            assert all(act.kind is not CommandKind.START_RUN for act in info.next_acts), (
                "an optimizer's output was sent back to a resume that meets it again"
            )
        else:
            assert "optimizer" not in info.next_step
            assert all(act.field != "budget.usd" for act in info.next_acts), "a refused input was sent to the cap"


def test_several_runs_exit_on_their_worst_end() -> None:
    ok, paused, halted, failed = (StopOutcome.SUCCESS, StopOutcome.PAUSED, StopOutcome.HALTED, StopOutcome.FAILED)
    for ends, code, why in (
        ([failed, ok], 1, "a failed arm fails the act"),
        ([ok, paused], 130, "a paused arm is no completion"),
        ([ok, None], 130, "an arm with no end filed is unobserved, never a success"),
        ([ok, halted], 0, "a halt concluded"),
        ([], 0, "nothing ran, nothing failed"),
    ):
        assert worst_exit(ends) == code, why


def test_a_holed_panel_stops_as_no_interrupt_and_the_backends_hole_on_its_own_stop() -> None:
    # The dyck shape: one UNSCOREABLE row per arm, its error set.
    holed = [measurement(arm, None, error=f"arm {arm}: no evidence", error_category="UNSCOREABLE") for arm in (0, 1)]
    stop = panel_gate_tripped(holed, None, "strict")
    assert stop is not None and stop_reason_outcome(stop.reason) is not StopOutcome.PAUSED, (
        "a hole no signal made paused the run, so it read as an interrupt"
    )
    backend = measurement(2, None, error="504: no reply in 164s", error_category="SERVER")
    served = panel_gate_tripped([*holed, backend], None, "strict")
    assert served is not None and served.reason is StopReason.BACKEND_HOLE, (
        "a backend's hole lost the stop its L4 outer re-asks on"
    )


def test_a_budget_cut_trips_the_panel_gate_only_where_it_left_an_eligible_arm_short() -> None:
    # The cut round's election: an arm a cut left short of its panel is crowned on a holed panel
    # unless the gate stops the round in the cut's words.
    cut = StopLoop(StopReason.SPEND_BUDGET, detail="the cycle's share is spent")
    at = ArmPosition(round=1, idx=0, total=1)
    short, whole = arm_state("c0", position=at, total=6), arm_state("c0", position=at, total=4)
    locked = arm_state("c0", position=at, total=6, locked_in=True)
    for arm, by, strict, holes, stops in (
        (short, cut, True, 2, True),
        (short, cut, False, 2, False),
        (short, None, True, 0, False),
        (short, None, False, 0, False),
        (locked, cut, True, 0, False),
        (whole, cut, True, 0, False),
    ):
        result = round_result(1, arms=[arm, arm_state("parent")])
        gate = panel_gate_on(result, by, "strict" if strict else "off")
        case = f"{arm.expected_samples} expected, cut={by is not None}, strict={strict}"
        assert gate.holes[ArmKey(arm.individual.id)] == holes, f"{case}: holes miscounted"
        assert (gate.tripped is cut) is stops, f"{case}: the gate's stop moved"


def test_a_concluding_stop_over_rounds_that_elected_no_child_reads_nothing_kept() -> None:
    # A run whose every round ended on its parent read `Rounds budget reached`, drawn as a success.
    origin_arm = arm_state("C0", position=ArmPosition(round=0, idx=0, total=1))
    origin = round_result(0, arms=[origin_arm], cells={})

    def ended(child: bool, closed: int, reason: StopReason) -> StopReason:
        line = [origin, *(round_result(n, improved=child and n == 1) for n in range(1, closed + 1))]
        return kept_end(line, RunEnd(reason)).reason

    for row, expected, why in (
        ((False, 2, StopReason.ROUNDS_BUDGET), StopReason.NOTHING_KEPT, "every round held"),
        ((True, 2, StopReason.ROUNDS_BUDGET), StopReason.ROUNDS_BUDGET, "a child was kept"),
        ((False, 0, StopReason.ROUNDS_BUDGET), StopReason.ROUNDS_BUDGET, "no round past C0 ran"),
        ((False, 2, StopReason.SPEND_BUDGET), StopReason.SPEND_BUDGET, "a halt is no conclusion"),
        ((False, 2, StopReason.REBASED), StopReason.REBASED, "a rebase grades no selection"),
    ):
        assert ended(*row) is expected, why
    # Concluded on its own terms: an L4 cell reads a run that kept nothing as a measured zero lift.
    assert STOP_REASON_INFO[StopReason.NOTHING_KEPT].outcome is StopOutcome.SUCCESS
    assert stop_mark(StopReason.NOTHING_KEPT)[1] == "warn" != stop_mark(StopReason.ROUNDS_BUDGET)[1]
