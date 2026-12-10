"""Escalation and stop, live and folded back on resume
(`application/optimizers/potter/escalation.py::decide_escalation`, `domain/origin_panel.py::round_advance`)."""

from itertools import product

from factories import arm_key, arm_state, defaulted_config, measurements, round_result, sheet

from promptpotter.application.mask.backprop import select_branch_round
from promptpotter.application.mask.record import SpineCycle
from promptpotter.application.optimizers.potter.escalation import (
    LadderAsk,
    NextAction,
    as_read_by,
    ask_l2_escalation,
    decide_escalation,
    l2_fired,
    l3_fired,
)
from promptpotter.application.optimizers.potter.knobs import EscalationLadder
from promptpotter.application.optimizers.potter.records import Ladder, LayerCounters
from promptpotter.application.run_stop import standing_tripped
from promptpotter.domain.arms import ArmPosition
from promptpotter.domain.campaign_config import OptimizationConfig
from promptpotter.domain.fork import ForkDecline
from promptpotter.domain.origin_panel import (
    ROUND_ADVANCE_INFO,
    OverlapReading,
    RoundAdvance,
    RoundEnding,
    StallEffect,
    round_advance,
)
from promptpotter.domain.paired_reading import ReadingState, UnreadPair
from promptpotter.domain.phases import StopReason
from promptpotter.domain.round import Round
from promptpotter.domain.run_standing import LineOutlay, LivesReading, stalls_left
from rules.scoring_values import _C0_PANEL, _CLEAN_PANEL, _line_read


def _stamped(rnd: int, stall: StallEffect) -> Round:
    """A round closed with *stall*, the one stream L1 patience, the lives and L2/L3 patience read: round 0 adopts,
    a crown advances unpaired, a hold counts, a crown whose pairing stopped skips."""
    closed = round_result(rnd, improved=stall is not StallEffect.COUNTS)
    election = closed.election
    assert election is not None and (stall is StallEffect.COUNTS or election.leading is not None)
    if stall is StallEffect.SKIPS and election.leading is not None:
        stopped = {election.leading: UnreadPair(state=ReadingState.PASS_STOPPED)}
        election = election.model_copy(update={"vs_reference": stopped, "stall": stall})
    assert election.stall is stall
    return closed.model_copy(update={"election": election})


def test_a_layer_resets_on_a_later_reset_round_and_stalls_on_any_other() -> None:
    effects = [StallEffect.STARTS, StallEffect.COUNTS, StallEffect.COUNTS, StallEffect.RESETS]
    effects += [StallEffect.SKIPS, StallEffect.COUNTS]
    line = [_stamped(i, s) for i, s in enumerate(effects)]

    def read(upto: int, held: LayerCounters) -> tuple[int, int | None]:
        asked = ask_l2_escalation(
            Ladder(l2=held),
            rounds=line[: upto + 1],
            escalation_ladder=EscalationLadder.FULL,
            l2_patience=9,
            l3_patience="unbounded",
        )
        return asked.l2.stall_count, asked.l2.entered_round

    assert read(1, LayerCounters(stall_count=4)) == (4, 1), "seeding changed the count"
    assert read(2, LayerCounters(stall_count=4, entered_round=1)) == (5, 1), "a COUNTS round held"
    assert read(3, LayerCounters(stall_count=4, entered_round=1)) == (0, 3), "RESETS did not reset"
    assert read(3, LayerCounters(stall_count=4, entered_round=3)) == (5, 3), (
        "a RESETS round at the entry itself reset a layer it seeded"
    )
    assert read(5, LayerCounters(stall_count=0, entered_round=3)) == (1, 3), "SKIPS and COUNTS after the entry stall it"


def test_a_round_that_counts_for_l1_never_resets_l2_or_l3() -> None:
    def climb(effect: StallEffect) -> list[str]:
        ladder, actions = Ladder(), []
        line = [_stamped(0, StallEffect.STARTS)]
        for rnd in range(1, 6):
            line.append(_stamped(rnd, effect))
            asked = ask_l2_escalation(
                ladder, rounds=line, escalation_ladder=EscalationLadder.FULL, l2_patience=2, l3_patience=1
            )
            actions.append(str(asked.next_action))
            if asked.next_action != NextAction.FIRE_L2:
                break
            ladder = l2_fired(ladder, asked.l2)
        return actions

    assert climb(StallEffect.COUNTS) == ["fire_l2", "fire_l2", "fire_l3"], "COUNTS reset a layer"
    assert climb(StallEffect.RESETS) == ["fire_l2"] * 5, "a RESETS line reached L3"


def test_the_l1_only_arm_reaches_no_layer_above_it_over_the_whole_predicate_space() -> None:
    # A deferral that never fires in one run is no suppression.
    grid = list(product([0, 1, 5], [0, 3], [False, True], [False, True], [False, True]))

    def actions(ladder: EscalationLadder) -> set[NextAction]:
        return {
            decide_escalation(
                l1_stall_count=stall,
                l1_patience=patience,
                escalation_ladder=ladder,
                l1_mandatory_breach=mandatory,
                l1_zero_candidates=zero,
                evidence_starved=starved,
            ).next_action
            for stall, patience, mandatory, zero, starved in grid
        }

    assert actions(EscalationLadder.L1) == {NextAction.CONTINUE}, "the L1 arm escalated"
    assert NextAction.FIRE_L2 in actions(EscalationLadder.FULL), "not vacuous: the full ladder fires"


# Each stretch climbs the ladder the one before it left.
def test_a_heal_fire_spends_no_l3_patience() -> None:
    healed = Ladder()
    line = [_stamped(0, StallEffect.STARTS)]

    def stretch(first: StallEffect, *, heal_first: bool) -> LadderAsk:
        nonlocal healed
        asks: list[LadderAsk] = []
        while not asks or asks[-1].next_action is NextAction.FIRE_L2:
            line.append(_stamped(len(line), first if not asks else StallEffect.COUNTS))
            asked = ask_l2_escalation(
                healed, rounds=line, escalation_ladder=EscalationLadder.FULL, l2_patience=2, l3_patience=1
            )
            asks.append(asked)
            if asked.next_action is NextAction.FIRE_L2:
                healed = l2_fired(healed, asked.l2)
                if heal_first and len(asks) == 1:
                    healed = l3_fired(LadderAsk.held(healed).l3)
        return asks[-1]

    gate = stretch(StallEffect.COUNTS, heal_first=True)
    assert gate.next_action is NextAction.FIRE_L3, "the heal wiped L2; the gate reached is L3's FIRST"
    healed = l3_fired(gate.l3)
    gate = stretch(StallEffect.RESETS, heal_first=True)
    assert gate.next_action is NextAction.FIRE_L3, "a later heal must not re-base the comparison"
    healed = l3_fired(gate.l3)
    assert stretch(StallEffect.COUNTS, heal_first=False).next_action is NextAction.STOP_L3_PATIENCE, (
        "the patience a heal did not spend still binds a flat run"
    )


# Each fire lands on the ladder the fire before it left.
def test_a_landed_fire_moves_the_ladder_and_an_unlanded_one_moves_nothing() -> None:
    landed = Ladder()
    trace: list[tuple[int, int, int | None, int, int, int | None, int]] = []
    line = [_stamped(0, StallEffect.STARTS)] + [_stamped(i, StallEffect.COUNTS) for i in (1, 2, 3)]

    def snapshot() -> None:
        held = landed
        trace.append(
            (
                held.l2.fires,
                held.l2.stall_count,
                held.l2.entered_round,
                held.l3.fires,
                held.l3.stall_count,
                held.l3.entered_round,
                held.l1_stall_count,
            )
        )

    def ask_at(upto: int) -> LadderAsk:
        return ask_l2_escalation(
            landed, rounds=line[: upto + 1], escalation_ladder=EscalationLadder.FULL, l2_patience=3, l3_patience=2
        )

    landed = l2_fired(landed, ask_at(1).l2)
    snapshot()
    landed = l2_fired(landed, ask_at(2).l2)  # a COUNTS round reads a stall the landing commits
    snapshot()
    unlanded = ask_at(3)
    assert unlanded.l2.stall_count == 2, "the ask read the stall"
    assert as_read_by(landed, unlanded).l2.stall_count == 2, (
        "the prompt that fire composed still reported the verdict that asked for it"
    )
    snapshot()
    landed = l3_fired(LadderAsk.held(landed).l3)  # a heal: it bumps L3, the patience ratchet stays unset
    snapshot()
    landed = l3_fired(ask_at(3).l3)
    snapshot()
    assert trace == [
        (1, 0, 1, 0, 0, None, 0),
        (2, 1, 1, 0, 0, None, 0),
        (2, 1, 1, 0, 0, None, 0),
        (0, 0, None, 1, 0, None, 0),
        (0, 0, None, 2, 0, 3, 0),
    ], "an unparseable fire adopted something, or L3 firing kept L2's progress"


def test_a_pick_one_panel_cell_holed_reads_on_the_cells_both_scored() -> None:
    holed = _line_read(True, ("C1.1", [*_CLEAN_PANEL[:8], None]), c0=_C0_PANEL)
    lead = holed.panel.lead
    assert lead.state is ReadingState.READ
    assert (lead.coverage.scored, lead.coverage.excluded_faulted) == (8, 1)
    assert lead.headline.side == "above" and holed.election.advance is RoundAdvance.ADVANCED, (
        "one of nine panel cells errored: read on the eight both scored, and it decides"
    )


def test_no_pair_to_read_stands_alone_and_a_pair_owed_refused_or_unlanded_is_no_evidence() -> None:
    lead = _line_read(True, ("C1.1", _CLEAN_PANEL), c0=_C0_PANEL).panel.lead
    alone, no_evidence = RoundAdvance.ADVANCED_UNPAIRED, RoundAdvance.UNREAD
    promoted_on = {
        ReadingState.READ: RoundAdvance.ADVANCED,
        ReadingState.NOT_ASKED: no_evidence,
        ReadingState.PENDING: no_evidence,
        ReadingState.NOT_HELD: alone,
        ReadingState.HELD_ELSEWHERE: alone,
        ReadingState.NO_SELECTION: alone,
        ReadingState.SAME_INDIVIDUAL: alone,
        ReadingState.PASS_STOPPED: no_evidence,
        ReadingState.PAST_TOLERANCE: no_evidence,
        ReadingState.MEMBER_UNSCOREABLE: no_evidence,
        ReadingState.UNDER_TWO_CELLS: no_evidence,
        ReadingState.RUN_FAILED: no_evidence,
        ReadingState.SCOPE_DIFFERS: no_evidence,
        ReadingState.MEASURAND_DIFFERS: no_evidence,
        ReadingState.DATASET_DIFFERS: no_evidence,
        ReadingState.CELL_SET_DIFFERS: no_evidence,
        ReadingState.INSTRUMENT_DIFFERS: no_evidence,
    }
    for state, advance in promoted_on.items():
        pair = lead if state is ReadingState.READ else UnreadPair(state=state)
        assert round_advance(RoundEnding.CROWNED, pair) is advance, state
        assert round_advance(RoundEnding.HELD, pair) is RoundAdvance.HELD, state
        assert round_advance(RoundEnding.MOVED, pair) is RoundAdvance.MOVED_UNCROWNED, state
        assert round_advance(RoundEnding.ADOPTED, pair) is RoundAdvance.ORIGIN, state
        # A re-election is picked after the round on rows the line read: it advances nothing, its pairing aside.
        assert round_advance(RoundEnding.REELECTED, pair) is RoundAdvance.REELECTED, state
    assert RoundAdvance.REELECTED.stall("resets") is StallEffect.COUNTS


def test_no_advance_word_names_the_origin_panel_which_decides_none() -> None:
    switch = OptimizationConfig.model_fields["not_separated_stall"].description or ""
    for said in [info.sentence for info in ROUND_ADVANCE_INFO.values()] + [switch]:
        assert "origin panel" not in said.lower() and "origin-panel" not in said.lower(), said


_LIVED = defaulted_config({"optimization": {"lives": {"start": 2, "cap": 4}}}).optimization


_UNPAID = LineOutlay(search_usd=None, worked_s=None)


def test_the_bench_stops_a_line_on_spent_lives() -> None:
    lives = _LIVED.lives
    assert lives is not None
    origin_arm = arm_state("C0", position=ArmPosition(round=0, idx=0, total=1))
    origin = round_result(0, arms=[origin_arm], cells={})

    def stop_after(*closes: tuple[bool, int]) -> tuple[int | None, StopReason | None]:
        line = [
            origin,
            *(
                round_result(n, improved=improved, voted={"electable": [arm_key(f"c{i}") for i in range(electable)]})
                for n, (improved, electable) in enumerate(closes, 1)
            ),
        ]
        left = stalls_left(line, lives.bank)
        return left, standing_tripped(line, LivesReading(left=left, cap=lives.cap), _LIVED)

    held, promoted, uncompared = (False, 2), (True, 2), (False, 0)
    for closes, expected, why in (
        ((held,), (1, None), "one held round spends one life"),
        ((held, held), (0, StopReason.LIVES_EXHAUSTED), "the bank empties and stops"),
        ((held, uncompared), (1, None), "a round no arm reached the election of costs no life"),
        ((promoted, promoted, promoted, held, held), (2, None), "the bank fills to its cap"),
    ):
        assert stop_after(*closes) == expected, why


def test_the_ceiling_stop_reads_the_adopted_picks_own_re_reads_never_the_origin_panel() -> None:
    # The adopted pick's cells on the rounds that re-read it past its crowning, pooled at their one-sided
    # anytime-valid lower bound, `halt_at_fitness` its target; no re-read, no stop. The panel decides nothing.
    crowned = round_result(1, improved=True)
    assert crowned.election is not None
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


def test_a_fork_no_spine_node_may_take_is_declined_with_its_reason() -> None:
    # A fresh store's line whose levels are all withheld: the proposal used to vanish unsaid.
    def spine(level: float | None) -> list[SpineCycle]:
        return [
            SpineCycle(
                cycle_id="c",
                parent_cycle_id=None,
                cut_round=None,
                level_by_round={0: None, 1: level, 2: None},
                pick_by_round={1: "C0", 2: "p2"},
            )
        ]

    def branch(level: float | None, *, at: int = 2, changing: bool = False) -> int | ForkDecline:
        return select_branch_round(spine(level), cycle_id="c", current_round=at, origin_id="C0", changing=changing)

    assert (branch(None), branch(0.4), branch(0.4, changing=True), branch(0.4, at=3)) == (
        ForkDecline.NO_LEVEL,
        ForkDecline.NOTHING_NEW,
        1,
        ForkDecline.NO_PICK,
    ), "a fork the spine cannot take was declined without the reason its record names"
