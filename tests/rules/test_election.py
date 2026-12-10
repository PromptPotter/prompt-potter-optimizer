"""Electing a round winner: the crown, its bar and the verdict it heads
(`application/optimizers/potter/election.py::RoundWinner`, `domain/crowning_bar.py::CrowningBar`)."""

import re
from collections.abc import Mapping
from typing import cast

from factories import PARENT, arm_key, arm_state, fact_root, measurements, round_result, score_summary, sheet

from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.potter.election import PooledParent, RoundDecision, RoundWinner
from promptpotter.application.optimizers.potter.escalation import stand_decline
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs
from promptpotter.application.scoring.paired import MemberRows
from promptpotter.application.views.render.ansi import render_round_verdict
from promptpotter.application.views.render.phase import round_verdict_basis
from promptpotter.domain.arms import ArmPosition, is_leader_eligible
from promptpotter.domain.crowning_bar import CrowningBar, NextParent
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.fork import Declined, ForkDecline
from promptpotter.domain.paired_reading import ArmKey, CellSetName, PairedReading, ReadPair, RoundArm
from promptpotter.domain.round import InRunCells
from promptpotter.domain.round_ending import RoundAdvance, RoundEnding, round_advance
from promptpotter.domain.run_standing import declared_selection, line_reference
from promptpotter.domain.scoring import CellSheet
from promptpotter.shared.measurement_context import RoleScope
from rules.scoring_values import _PAIRS


def election_knobs() -> ElectionKnobs:
    return cast("ElectionKnobs", select_optimizer(bench_choice("potter"), fact_root()).knobs("paired_election"))


def _winner(
    arms: list[ArmKey],
    adopted: ArmKey,
    *,
    bar: CrowningBar,
    next_parent: NextParent = "crowned",
    parent: PooledParent | None = None,
) -> RoundWinner:
    return RoundWinner(
        arms=arms, parent=parent, coverage_floor=6, bar=bar, next_parent=next_parent, adopted=adopted, pairs=_PAIRS
    )


def _decide(vote: RoundWinner, rows: Mapping[ArmKey, CellSheet], adopted: CellSheet) -> RoundDecision:
    def member(key: ArmKey, held: CellSheet) -> MemberRows:
        return vote.pairs.member(key, held, name=None, role=None, cut=False)

    against = member(vote.adopted, adopted)
    read = vote.arms if vote.parent is None else [*vote.arms, vote.parent.arm]
    pairings = {key: vote.pairs.over_reference(against, member(key, rows[key])) for key in read}
    return vote.decide(vote.subjects(pairings))


def _crown(vote: RoundWinner, rows: Mapping[ArmKey, CellSheet], adopted: CellSheet) -> ArmKey | None:
    decided = _decide(vote, rows, adopted)
    return decided.leading if decided.ending is RoundEnding.CROWNED else None


def test_a_round_crowned_on_the_origin_panel_heads_its_verdict_with_that_reading() -> None:
    # A live run's round: crowned 75% against 65% on the panel's 20 cells, 25% on its own draw.
    c0 = arm_key("c0")

    def member(key: ArmKey, rows: CellSheet) -> MemberRows:
        return _PAIRS.member(key, rows, name=None, role=None, cut=False)

    pick = sheet(measurements([1.0] * 15 + [0.0] * 5, range(20)))
    parent = sheet(measurements([1.0] * 13 + [0.0] * 7, range(20)))
    pair = _PAIRS.read(
        member(PARENT, parent),
        member(c0, pick),
        cell_set=CellSetName.ORIGIN_PANEL,
        cells=[str(i) for i in range(20)],
        measurands=_PAIRS.measurands,
    )
    assert isinstance(pair, ReadPair)
    won = round_result(1, voted={"electable": [arm_key("c0")], "deciding_pair": pair})
    won = won.model_copy(update={"folds": {**won.folds, c0: score_summary(fitness=0.25)}})
    said = re.sub(r"\x1b\[[0-9;]*m", "", render_round_verdict(won, round_verdict_basis(won), None, cell_formula=None))
    (selected,) = [line for line in said.splitlines() if "SELECTED" in line]
    assert pair.decided_text in selected and "25" not in selected, selected
    assert said.count("lift") == 1 and "stopped before" not in said, said


def test_a_re_election_onto_an_arm_under_the_arm_stood_on_is_declined_with_its_reading() -> None:
    # A live run: L3 stood a fork on an arm 5 points under the pick on the 20 cells both held.
    c1 = arm_key("c1")

    def read(wins: int, on: range) -> PairedReading:
        return _PAIRS.read(
            _PAIRS.member(
                PARENT, sheet(measurements([1.0] * 14 + [0.0] * 6, range(20))), name=None, role=None, cut=False
            ),
            _PAIRS.member(
                c1, sheet(measurements([1.0] * wins + [0.0] * (20 - wins), on)), name=None, role=None, cut=False
            ),
            cell_set=CellSetName.MEASURED_BY_BOTH,
            cells=None,
            measurands=_PAIRS.measurands[:1],
        )

    under, level, apart = read(13, range(20)), read(14, range(20)), read(14, range(20, 40))
    assert isinstance(under, ReadPair) and isinstance(level, ReadPair), "guard: both read"
    walked = arm_state("c1", position=ArmPosition(round=1, idx=0, total=1))
    cut = arm_state("c1", position=ArmPosition(round=1, idx=0, total=1), cut="eliminated")
    for arm, reading, declined in (
        (walked, under, Declined(ForkDecline.BELOW, under.decided_text)),
        (walked, level, None),
        (walked, apart, Declined(ForkDecline.UNPAIRED, apart.state.value)),
    ):
        assert stand_decline(arm, reading) == declined, (arm, reading.state, declined)
    assert stand_decline(cut, level) == Declined(ForkDecline.CUT), "a cut arm stood a re-election"


def test_a_point_reading_crowns_the_green_bar_its_interval_spans() -> None:
    # Campaign justlogic.d234__0dcfd7, round 1, C1.3: panel 18 vs 16 of 34 (3 gained, 1 lost),
    # its draw tied, θ level (lift -0.001). Arm b gains 2, loses 1, on a θ lift of +0.5.
    a, b, parent = ArmKey("C1.3"), ArmKey("b"), ArmKey("parent")
    draw = [float(i % 2) for i in range(34)]
    held = [1.0] * 16 + [0.0] * 18
    rows = {
        parent: sheet(measurements(held + draw)),
        a: sheet(measurements([*held[:15], 0.0, 1.0, 1.0, 1.0, *held[19:], *draw])),
        b: sheet(measurements([*held[:15], 0.0, 1.0, 1.0, *held[18:], *draw])),
    }
    bar = CrowningBar(statistic="paired_point", admission=election_knobs().admission)
    flipped = {**rows, a: rows[parent], parent: rows[a]}
    for arms, on, crowned in (([a, b], rows, a), ([a], rows, a), ([a], flipped, None)):
        vote = _winner(arms, parent, bar=bar)
        assert _crown(vote, on, on[parent]) == crowned, f"over {arms}: a net panel loss or the rank moved"


def test_a_round_crowning_none_moves_on_only_to_a_leader_the_adopted_did_not_beat() -> None:
    # Every arm is read against the adopted on the round's draw: a pick is only ever a crown over
    # it, and a leader the adopted beat never moves the line.
    parent, tied, lost, won = ArmKey("parent"), ArmKey("tied"), ArmKey("lost"), ArmKey("won")
    base = [1.0] * 10 + [0.0] * 10
    rows = {
        parent: sheet(measurements(base)),
        tied: sheet(measurements([0.0, 1.0, *base[2:10], 1.0, *base[11:]])),
        lost: sheet(measurements([0.0, 0.0, *base[2:10], 1.0, *base[11:]])),
        won: sheet(measurements([*base[:10], 1.0, *base[11:]])),
    }
    bar = CrowningBar(statistic="paired_point", admission=election_knobs().admission)
    crowned, moved, held = RoundEnding.CROWNED, RoundEnding.MOVED, RoundEnding.HELD
    table: tuple[tuple[list[ArmKey], NextParent, RoundEnding, ArmKey | None], ...] = (
        ([won, tied], "not_lost", crowned, won),
        ([tied], "not_lost", moved, tied),
        ([lost], "not_lost", held, None),
        ([lost], "leading", moved, lost),
        ([tied], "crowned", held, None),
    )
    for arms, next_parent, ending, stands_on in table:
        on = {k: rows[k] for k in arms}
        vote = _winner(arms, parent, bar=bar, next_parent=next_parent)
        decided = _decide(vote, on, rows[parent])
        assert decided.ending is ending, f"{next_parent} over {arms}"
        assert vote.stands_on([decided.ending, decided.leading]) == stands_on, (
            "a replay's counterfactual is not the arm the round ends on"
        )


def test_a_parent_short_of_the_bar_is_crowned_on_the_cells_it_pooled_and_on_neither_round_alone() -> None:
    # Three cells won and none lost reads an e-value of 3.75 a round; the six pooled read 18.1, past 2 / 0.15.
    adopted, parent, arm = ArmKey("parent"), ArmKey("stood"), ArmKey("tied")
    base = [0.0] * 4 + [1.0] * 4
    rows = {
        adopted: sheet(measurements(base)),
        parent: sheet(measurements([1.0, 1.0, 1.0, *base[3:]])),
        arm: sheet(measurements(base)),
    }
    bar = CrowningBar(statistic="e_process", admission=0.85)
    alone = _winner([arm], adopted, bar=bar, parent=PooledParent(arm=parent, wins=0, losses=0))
    first = _decide(alone, rows, rows[adopted])
    assert (first.ending, first.leading) == (RoundEnding.HELD, arm), "a parent crowned on one round's three cells"
    against = _PAIRS.member(adopted, rows[adopted], name=None, role=None, cut=False)
    stood = _PAIRS.over_reference(against, _PAIRS.member(parent, rows[parent], name=None, role=None, cut=False))
    entered = round_result(1, improved=False, voted={"moved_to": parent, "vs_reference": {parent: stood}})
    carried = PooledParent.carried(parent, adopted, [entered])
    assert (carried.wins, carried.losses) == (3, 0), "the round it led did not file what it won"
    pooled = _decide(_winner([arm], adopted, bar=bar, parent=carried), rows, rows[adopted])
    assert pooled == RoundDecision(parent, RoundEnding.CROWNED), "six pooled wins did not crown the parent"
    assert isinstance(stood, ReadPair) and stood.headline.side == "spans", "guard: its own draw does not separate"
    assert round_advance(RoundEnding.CROWNED, stood, "e_process") is RoundAdvance.ADVANCED, (
        "a crown on a confidence bar was read again on the interval"
    )
    assert round_advance(RoundEnding.CROWNED, stood, "paired_point") is RoundAdvance.NOT_SEPARATED


def test_a_round_that_crowns_none_hands_on_its_leader_and_keeps_its_crown() -> None:
    c0, c1, origin = arm_key("c0"), arm_key("c1"), ArmKey("origin")
    crowned = round_result(1)
    held = round_result(2, improved=False)
    stepped = round_result(2, improved=False, voted={"moved_to": c1})
    assert line_reference([crowned, held], origin=origin) == RoundArm(round=1, arm=c0), (
        "a round that ended on the parent it re-read moved the line"
    )
    assert line_reference([crowned, stepped], origin=origin) == RoundArm(round=2, arm=c1), (
        "the leader a round ended on is not what the next round stands on"
    )
    assert declared_selection([crowned, stepped]) is crowned, "an uncrowned leader became the pick"


def test_only_an_invalid_measurement_bars_an_arm_from_leading() -> None:
    # A STOP IS NOT A VERDICT.
    for arm, eligible in (
        (arm_state("C1.3", cut="broken"), False),
        (arm_state("C1.5", invalid_reason=ValidationReason.NO_OP_VARIANT), False),
        (arm_state("C1.2", cut="eliminated", elimination={"p_best": 0.048, "epsilon": 0.05, "gate": "epsilon"}), True),
        (arm_state("C1.1", locked_in=True, elimination={"gate": "settled"}), True),
        (arm_state("C1.4"), True),
    ):
        assert is_leader_eligible(arm) is eligible, f"{arm.label} decides leading wrongly"


def test_a_survey_rounds_starts_and_reference_are_arms_and_its_matrix_their_cells() -> None:
    starts = {arm_key(f"c{i}"): sheet(measurements([1.0, 0.0, float(i % 2)])) for i in range(3)} | {
        PARENT: sheet(measurements([0.0] * 3))
    }
    survey = round_result(1, candidates_scored=3, improved=False, cells=starts)
    assert {key: survey.rows(key) for key in survey.arms} == starts, (
        "a survey arm's rows are its cells, the reference's among them"
    )
    assert survey.results == starts[PARENT], "a held survey headlines its reference's cells"
    c1 = arm_key("c1")
    assert [c.key for c in InRunCells([survey]).sheet(c1, RoleScope.DECISION)] == [c.key for c in starts[c1]], (
        "a decision reads a survey start off the same cells"
    )
