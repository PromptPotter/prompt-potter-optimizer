"""The ladder an arm may climb, and the ceiling stop
(`application/optimizers/potter/escalation.py::decide_escalation`, `application/run_stop.py::standing_tripped`)."""

from itertools import product

from factories import defaulted_config, measurements, round_result, sheet

from promptpotter.application.optimizers.potter.escalation import EscalationRule, decide_escalation
from promptpotter.application.optimizers.potter.knobs import EscalationLadder
from promptpotter.application.run_stop import standing_tripped
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ReadingState
from promptpotter.domain.phases import StopReason


def test_the_l1_only_arm_reaches_no_layer_above_it_over_the_whole_predicate_space() -> None:
    # A deferral that never fires in one run is no suppression.
    grid = list(product([0, 1, 5], [0, 3], [False, True], [False, True], [False, True], [False, True]))

    def fired(ladder: EscalationLadder) -> set[EscalationRule | None]:
        return {
            decide_escalation(
                l1_stall_count=stall,
                l1_patience=patience,
                escalation_ladder=ladder,
                l1_mandatory_breach=mandatory,
                l1_zero_candidates=zero,
                evidence_starved=starved,
                l1_edits_alike=alike,
            )
            for stall, patience, mandatory, zero, starved, alike in grid
        }

    assert fired(EscalationLadder.L1) == {None}, "the L1 arm escalated"
    assert EscalationRule.L1_TO_L2 in fired(EscalationLadder.FULL), "not vacuous: the full ladder fires"


_LIVED = defaulted_config({"optimization": {"lives": {"start": 2, "cap": 4}}}).optimization


def test_the_ceiling_stop_reads_the_adopted_picks_own_re_reads_never_the_origin_panel() -> None:
    # The adopted pick's cells on the rounds that re-read it past its crowning, pooled at their one-sided
    # anytime-valid lower bound, `halt_at_fitness` its target; no re-read, no stop. The panel decides nothing.
    crowned = round_result(1, improved=True)
    pick = crowned.election.selected
    assert pick is not None
    unread_panel = OverlapReading.unpaired(ReadingState.PASS_STOPPED)

    def outcome(hits: int | None, target: float) -> StopReason | None:
        line = [round_result(0, improved=False), crowned]
        if hits is not None:
            rows = sheet(measurements([1.0] * hits + [0.0] * (9 - hits)))
            held = {"adopted": pick, "adopted_round": 1}
            line.append(round_result(2, improved=False, voted=held, cells={pick: rows}, origin_panel=unread_panel))
        return standing_tripped(line, None, _LIVED.model_copy(update={"halt_at_fitness": target}))

    for hits, target, stop, why in (
        (None, 0.0, None, "a set target with no re-read yet stands unarmed"),
        (9, 0.55, StopReason.TARGET_HIT, "re-reads that clear it stop, the panel PASS_STOPPED beside them"),
        (9, 0.6, None, "9 of 9 at a 0.6 ceiling: a short draw's rate is no level"),
        (3, 0.0, StopReason.TARGET_HIT, "any re-read clears a zero ceiling"),
    ):
        assert outcome(hits, target) is stop, why
