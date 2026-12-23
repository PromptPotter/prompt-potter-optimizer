"""Electing a round winner: the crown and its bar (`application/optimizers/potter/election.py::RoundWinner`,
`knobs.py::ElectionKnobs`), and a peer's crown (`application/optimizer_contract.py::RankingSelector`)."""

from collections.abc import Mapping, Sequence
from typing import ClassVar, cast

from factories import PARENT, arm_key, arm_state, fact_root, measurements, round_result, sheet

from promptpotter.application.optimizer_contract import MeasuredRound, NodeContext, Ranking, RankingSelector, ReadArm
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.potter.election import RoundDecision, RoundWinner
from promptpotter.application.optimizers.potter.escalation import stand_decline
from promptpotter.application.optimizers.potter.knobs import ElectionKnobs, NextParent
from promptpotter.application.scoring.formula.compiler import compile_expression
from promptpotter.application.scoring.paired import MemberRows
from promptpotter.domain.arms import ArmPosition, is_leader_eligible
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.fork import Declined, ForkDecline
from promptpotter.domain.paired_reading import ArmKey, CellSetName, PairedReading, ReadPair, RoundArm
from promptpotter.domain.pipeline_schema import NodeKind
from promptpotter.domain.round import InRunCells, Round
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.run_standing import declared_selection, line_reference
from promptpotter.domain.scoring import CellSheet, GradedParts
from rules.scoring_values import _PAIRS


def election_knobs() -> ElectionKnobs:
    return cast(
        "ElectionKnobs", select_optimizer(bench_choice(fact_root(), "potter"), fact_root()).knobs("paired_election")
    )


def _winner(
    arms: list[ArmKey],
    adopted: ArmKey,
    *,
    crown: str,
    next_parent: NextParent = "crowned",
    parent: ArmKey | None = None,
) -> RoundWinner:
    return RoundWinner(
        arms=arms, parent=parent, coverage_floor=6, crown=crown, admission=0.85, elects_on="fitness", next_parent=next_parent, adopted=adopted, pairs=_PAIRS
    )  # fmt: skip


def _decide(
    vote: RoundWinner, rows: Mapping[ArmKey, CellSheet], adopted: CellSheet, before: Sequence[Round] = ()
) -> RoundDecision:
    def member(key: ArmKey, held: CellSheet) -> MemberRows:
        return vote.pairs.member(key, held, name=None, role=None, cut=False)

    against = member(vote.adopted, adopted)
    keys = vote.arms if vote.parent is None else [*vote.arms, vote.parent]
    subjects = vote.subjects({key: vote.pairs.over_reference(against, member(key, rows[key])) for key in keys})

    def read(text: str) -> dict[ArmKey, float | None]:
        field, held = {key: rows[key] for key in subjects}, {"adopted": adopted}
        compiled = compile_expression(text, source="crown")
        readings = compiled.read_field(field, held, admission=vote.admission, earlier=vote.carried(before))
        return {key: reading.value for key, reading in readings.items()}

    return vote.decide(subjects, read)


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
    shipped = election_knobs().crown
    flipped = {**rows, a: rows[parent], parent: rows[a]}
    # A crown calling `e_process` pools an uncrowned parent's cells: three won and none lost read an e-value of 3.75 a
    # round, the six pooled 18.1, past 2 / 0.15.
    pooled, stood, tied = ArmKey("pooled"), ArmKey("stood"), ArmKey("tied")
    base = [0.0] * 4 + [1.0] * 4
    two = {pooled: sheet(measurements(base)), stood: sheet(measurements([1.0] * 3 + base[3:])), tied: sheet(measurements(base))}  # fmt: skip
    pools = "e_process(fitness, over=rivals)"
    against = _PAIRS.member(pooled, two[pooled], name=None, role=None, cut=False)
    entered = _PAIRS.over_reference(against, _PAIRS.member(stood, two[stood], name=None, role=None, cut=False))
    rr = round_result(1, improved=False, voted={"moved_to": stood, "vs_reference": {stood: entered}}, cells=two)
    # (case, the vote, the arms' rows, the adopted's, the rounds before, the arm crowned)
    table: list[tuple[str, RoundWinner, Mapping[ArmKey, CellSheet], CellSheet, Sequence[Round], ArmKey | None]] = [
        ("a net panel gain over both arms", _winner([a, b], parent, crown=shipped), rows, rows[parent], (), a),
        ("a net panel gain alone", _winner([a], parent, crown=shipped), rows, rows[parent], (), a),
        ("a net panel loss", _winner([a], parent, crown=shipped), flipped, flipped[parent], (), None),
        ("a parent on one round's three cells", _winner([tied], pooled, crown=pools, parent=stood), two, two[pooled], (), None),
        ("a parent on the six cells it pooled", _winner([tied], pooled, crown=pools, parent=stood), two, two[pooled], [rr], stood),
    ]  # fmt: skip
    for case, vote, on, adopted, before, crowned in table:
        decided = _decide(vote, on, adopted, before)
        assert (decided.leading if decided.ending is RoundEnding.CROWNED else None) == crowned, case

    # A round crowning none hands on its leader and keeps its crown.
    c0, c1, origin = arm_key("c0"), arm_key("c1"), ArmKey("origin")
    crowned_rr, held_rr = round_result(1), round_result(2, improved=False)
    stepped = round_result(2, improved=False, voted={"moved_to": c1})
    assert line_reference([crowned_rr, held_rr], origin=origin) == RoundArm(round=1, arm=c0), "a held round moved"
    assert line_reference([crowned_rr, stepped], origin=origin) == RoundArm(round=2, arm=c1), "a leader not stood on"
    assert declared_selection([crowned_rr, stepped]) is crowned_rr, "an uncrowned leader became the pick"
    # A stop is no verdict: only an invalid measurement bars an arm from leading.
    for arm, eligible in (
        (arm_state("C1.3", cut="broken"), False),
        (arm_state("C1.5", invalid_reason=ValidationReason.NO_OP_VARIANT), False),
        (arm_state("C1.2", cut="eliminated", elimination={"p_best": 0.048, "epsilon": 0.05, "gate": "epsilon"}), True),
        (arm_state("C1.1", locked_in=True, elimination={"gate": "settled"}), True),
        (arm_state("C1.4"), True),
    ):
        assert is_leader_eligible(arm) is eligible, f"{arm.label} decides leading wrongly"
    # A survey round's starts and reference are its arms, its matrix their cells, a decision reads off them.
    starts = {arm_key(f"c{i}"): sheet(measurements([1.0, 0.0, float(i % 2)])) for i in range(3)}
    starts[PARENT] = sheet(measurements([0.0] * 3))
    survey = round_result(1, candidates_scored=3, improved=False, cells=starts)
    assert {key: survey.rows(key) for key in survey.arms} == starts, "a survey arm's rows are not its cells"
    assert survey.results == starts[PARENT], "a held survey headlines its reference's cells"
    assert [c.key for c in InRunCells([survey]).sheet(c1)] == [c.key for c in starts[c1]], "a start read off others"


class _Ranked(RankingSelector):
    """A peer ranking as it is told: what is read is the backbone's crown off its ranking."""

    name: ClassVar[str] = "ranked"
    kind: ClassVar[NodeKind] = NodeKind.SELECTOR

    def __init__(self, ranking: Ranking) -> None:
        self.ranking = ranking

    def rank(self, ctx: NodeContext, measured: MeasuredRound) -> Ranking:  # noqa: ARG002 -- it ranks as told
        return self.ranking

    def elects_on(self, _selected: object, graded: GradedParts) -> str:
        return graded.composite


def test_a_ranking_crowns_the_top_of_its_standing_only_where_it_is_this_rounds_arm() -> None:
    """`application/optimizer_contract.py::RankingSelector.select`, the crown of capo, capo-pobb, gepa and levi:
    the top of the standing is crowned where it is this round's arm, the first walked on a tie. A tie never
    advances: the incumbent at the top holds, as does a round none stands in, leading with its best arm but the
    incumbent, the first walked on a tie."""
    inc, a, b, c = ArmKey("incumbent"), ArmKey("a"), ArmKey("b"), ArmKey("c")
    measured = MeasuredRound(
        arms={}, rows={}, adopted=ReadArm(inc, arm_state("incumbent"), sheet([])), parent=None, filed={}, folds={},
        vs_reference={}, electable=[], coverage_floor=0, cut=None, raced={}, pairs=_PAIRS,
    )  # fmt: skip
    crowned, held = RoundEnding.CROWNED, RoundEnding.HELD
    # (case, the standing it keeps, this round's arms in walk order on that score, the arm it leads with, its end)
    table: list[tuple[str, dict[ArmKey, float], dict[ArmKey, float], ArmKey | None, RoundEnding]] = [
        ("the top is this round's arm", {inc: 0.5, a: 0.7, b: 0.6}, {a: 0.7, b: 0.6}, a, crowned),
        ("a tie at the top crowns the first walked", {inc: 0.5, a: 0.7, b: 0.7}, {b: 0.7, a: 0.7}, b, crowned),
        ("a tie with the incumbent never advances", {inc: 0.7, a: 0.7}, {a: 0.7}, a, held),
        ("the incumbent on top leads with the first walked best", {inc: 0.9, a: 0.6, b: 0.6, c: 0.4}, {c: 0.4, b: 0.6, a: 0.6}, b, held),
        ("an incumbent raced as an arm leads none of its own", {inc: 0.9, a: 0.5}, {inc: 0.9, a: 0.5}, a, held),
        ("a round none stands in", {}, {}, None, held),
    ]  # fmt: skip
    for case, standing, arms, leading, ending in table:
        ranking = Ranking(standing=standing, arms=arms, ranked=[])
        picked = _Ranked(ranking).select(cast("NodeContext", None), measured)
        assert (picked.leading, picked.ending) == (leading, ending), case
