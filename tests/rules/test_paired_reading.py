"""Paired readings over shared cells, an errored cell in a head-to-head included
(`application/scoring/paired.py::RoundPairs`, `shared/statistics.py::paired_mean_t`)."""

import dataclasses
from collections.abc import Callable, Sequence
from math import comb, sqrt
from statistics import fmean, stdev
from typing import Any, cast

import pytest
from factories import (
    arm_state,
    evaluator_over,
    fact_root,
    measurement,
    measurements,
    prompted,
    round_result,
    samples,
    sheet,
)

from promptpotter.application.bench.held_out import verify_reading
from promptpotter.application.bench.node_context import own_rows
from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.evidence.head_to_head import (
    GuardDifference,
    GuardMember,
    GuardState,
    OriginsRead,
    pair_guard,
)
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, as_family, grade_measurands, read_arms
from promptpotter.domain.arms import ArmPosition, CutKind, walked_short
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign import BenchSet, Optimize
from promptpotter.domain.campaign_config import StoppingRule
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    CellSet,
    CellSetBasis,
    CellSetName,
    CoverageState,
    PairedReading,
    ReadingState,
    UnreadPair,
)
from promptpotter.domain.pass_kinds import IndividualWalk, individual_cells
from promptpotter.domain.round import InRunCells
from promptpotter.domain.scoring import CellSheet, GradedCell
from promptpotter.domain.spend import Budget
from promptpotter.domain.verification import VerifyPass, VerifyStrategy
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.statistics import paired_mean_t
from rules.scoring_values import _H2H_FORMULA, _read_pair, member_rows


def _keyed(cell: GradedCell, sample_key: str) -> GradedCell:
    return cell.filed(dataclasses.replace(cell.facts, sample_key=sample_key))


def _reference_reading(
    reference: Sequence[float | None], arm: Sequence[float | None], *, cut: CutKind | None
) -> PairedReading:
    bank = samples(len(reference), "t")
    evaluator = evaluator_over(objective="0.6 * fitness")

    def rows(grades: Sequence[float | None]) -> CellSheet:
        return evaluator.graded(
            measurement(s.id, g, sample_key=s.key) for s, g in zip(bank, grades, strict=True) if g is not None
        )

    bar = OptSearchPoint()
    key, scored = (ArmKey("c1"), arm_state("C1.1", position=ArmPosition(round=1, idx=0, total=1), cut=cut))
    reference_rows = rows(reference)
    pairs = RoundPairs(
        path=(CycleHop(campaign_id="camp", cycle_id="cyc"),),
        instrument_id="bank",
        dataset_hash=Bank.of(bank).dataset_hash,
        measurands=tuple(grade_measurands(evaluator)),
    )
    parent = arm_state("parent")
    return pairs.read(
        pairs.member(ArmKey(bar.id), reference_rows, name=None, role=parent.role, cut=walked_short(parent)),
        pairs.member(
            key, rows(arm), name=ArmName(key=key, round=1, label="C1.1"), role=scored.role, cut=walked_short(scored)
        ),
        cell_set=CellSetName.REFERENCE_CELLS,
        cells=[cell.key for cell in reference_rows],
        measurands=pairs.measurands,
    )


_PAIRED_CAND = [0.90, 0.10, 0.85, 0.20, 0.75, 0.30, 0.95, 0.05]


def test_the_paired_t_matches_ttest_rel_and_brackets_the_evidence_it_tests() -> None:
    cand = _PAIRED_CAND
    prior = [0.10, 0.85, 0.15, 0.80, 0.20, 0.70, 0.05, 0.90]
    reference = 0.8750918683549795  # scipy 1.17.1 `ttest_rel(cand, prior).pvalue`
    mean_d, lo, hi, p_two, se = paired_mean_t(cand, prior)
    n, diffs = len(cand), [c - p for c, p in zip(cand, prior, strict=True)]
    assert se is not None and abs(se - stdev(diffs) / n**0.5) < 1e-12, "it brackets on its SE"
    assert abs(mean_d - sum(diffs) / n) < 1e-12
    assert p_two is not None and abs(p_two - reference) < 1e-12, "a difference that spreads reads the t exactly"
    assert lo is not None and hi is not None and lo < mean_d < hi
    assert (p_two < 0.05) == (lo > 0.0 or hi < 0.0), (
        "one posterior, one verdict: a p above 0.05 and a bracket clearing zero cannot coexist"
    )
    p_greater = paired_mean_t(cand, prior, tail="greater")[3]
    assert p_greater is not None and abs(p_greater - reference / 2.0) < 1e-12
    assert paired_mean_t(prior, cand)[3] == p_two, "a two-sided p is symmetric"
    # A constant side bounds the share of cells that could flip at the exact 1 - 0.025**(1/n), 0.17 at twenty.
    share = 1.0 - 0.025 ** (1 / 20)
    for a, b, tail, read, why in (
        ([0.5], [0.1], "two", (0.4, None, None, None, None), "one cell brackets nothing"),
        ([1.0] * 20, [1.0] * 20, "two", (0.0, -share, share, 1.0, None), "twenty ties: never a floored SE's t"),
        ([1.0] * 20, [0.0] * 20, "two", (1.0, 1 - 2 * share, 1.0, 2 / 2**20, None), "twenty wins: the exact sign test"),
        ([1.0] * 20, [0.0] * 20, "greater", (1.0, 1 - 2 * share, 1.0, 1 / 2**20, None), "one tail of twenty wins"),
    ):
        assert paired_mean_t(a, b, tail=cast(Any, tail)) == pytest.approx(read), why

    # A pair reads the cells both members scored, its lift their paired mean; a fault or an unscored cell leaves
    # it, counted (rows: a's cells, b's, the bank → the cells both scored, faulted, unscored, flips, p and floor).
    read_pairs: list[PairedReading] = []
    for a_rows, b_rows, bank, (a_on, b_on), left, flips, p, side, why in (
        (
            [
                *measurements([1.0, 0.0, 0.0, 1.0, 1.0]),
                measurement(5, None, error_category="SERVER"),
                measurement(6, 1.0),
            ],
            [*measurements([1.0, 1.0, 1.0, 0.0, 1.0, 1.0]), measurement(6, None, unscored={"fitness": "no term"})],
            [Sample(id=i, query="same" if i < 2 else f"q{i}", ground_truth=f"t{i}") for i in range(7)],
            ([1.0, 0.0, 0.0, 1.0, 1.0], [1.0, 1.0, 1.0, 0.0, 1.0]),
            (1, 1),
            (2, 1, 2),
            (1.0, 0.25),
            "spans",
            "two cells under one query, one faulted, one unscored: 2 gained and 1 lost is the sign test's 1.0",
        ),
        (
            measurements([0.0] * 8 + [1.0]),
            [*measurements([1.0] * 8), measurement(8, None, error_category="SERVER")],
            samples(9, "t"),
            ([0.0] * 8, [1.0] * 8),
            (1, 0),
            (8, 0, 0),
            (2 / 2**8, 2 / 2**8),
            "above",
            "one of nine panel cells errored: read on the eight both scored, and it decides",
        ),
    ):
        reading = _read_pair(member_rows("a", a_rows, bank), member_rows("b", b_rows, bank), bank)
        assert reading.state is ReadingState.READ, why
        read_pairs.append(reading)
        lift, coverage = reading.headline, reading.coverage
        t_mean, t_lo, t_hi, _, _ = paired_mean_t(b_on, a_on)
        assert (reading.cell_set.size, coverage.shared, coverage.state) == (len(bank), len(bank), CoverageState.PARTIAL)
        assert (coverage.scored, coverage.excluded_faulted, coverage.excluded_unscored) == (len(a_on), *left), why
        assert (lift.rate_a, lift.rate_b) == pytest.approx((fmean(a_on), fmean(b_on))), why
        assert (lift.estimate.value, lift.estimate.ci_lo, lift.estimate.ci_hi) == pytest.approx((t_mean, t_lo, t_hi))
        assert (lift.flips.gained, lift.flips.lost, lift.flips.unchanged) == flips, why
        assert (lift.p_value, lift.p_floor) == pytest.approx(p) and lift.side == side, why

    # A table's read pairs share one Holm correction; a pair nobody read is no test.
    spanning, unheld, tight = as_family([read_pairs[0], UnreadPair(state=ReadingState.PENDING), read_pairs[1]], "t")
    assert unheld.state is not ReadingState.READ, "a pair nobody read is no test"
    assert spanning.state is ReadingState.READ and spanning.headline.family is not None
    assert tight.state is ReadingState.READ and tight.headline.family is not None
    assert [(r.family.n_tests, r.family.p_adjusted) for r in (spanning.headline, tight.headline) if r.family] == (
        pytest.approx([(2, 1.0), (2, 2 * 2 / 2**8)])
    ), "one table's pairs share one Holm correction"

    # An arm is read on the cells its reference was read on (rows: reference, arm, cut → coverage, rates, level).
    panel: list[float | None] = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0]
    for ref_grades, arm_grades, cut, state, scored, size, rates, level in (
        # The reference sat four of the six cells: 5/6 over the arm's own walk, 3/4 on those four.
        (
            [1.0, 0.0, 1.0, 0.0, None, None],
            [1.0] * 3 + [0.0] + [1.0] * 2,
            None,
            CoverageState.COMPLETE,
            4,
            4,
            (0.5, 0.75),
            0.5,
        ),
        # An eliminated arm's stop read its answers to pick the cells, so no level is served.
        (panel, [None, 1.0] * 3, "eliminated", CoverageState.SELECTED_BY_STOP, 3, 6, (0.0, 1.0), None),
        # A walk that ran its panel and lost a cell is short without having been chosen.
        (panel, [1.0, 1.0, 1.0, 0.0, 1.0, None], None, CoverageState.PARTIAL, 5, 6, (0.6, 0.8), None),
    ):
        on_reference = _reference_reading(ref_grades, arm_grades, cut=cast(CutKind | None, cut))
        assert on_reference.state is ReadingState.READ, state
        lift, coverage, set_read = (on_reference.headline, on_reference.coverage, on_reference.cell_set)
        assert (set_read.name, set_read.size) == (CellSetName.REFERENCE_CELLS, size), state
        assert (coverage.state, coverage.scored) == (state, scored), state
        assert (lift.rate_a, lift.rate_b) == rates, f"{state}: rates over the shared cells"
        assert on_reference.reference_level("fitness") == level, f"{state}: a level is served only on its whole set"


_RANKED = evaluator_over(fitness="clamp(rr(ground_truth_rank))")


def test_a_level_band_covers_its_level_at_the_ends_of_its_support() -> None:
    def band(grades: list[float], declared: bool) -> tuple[float | None, float | None]:
        # `label_match`'s fitness is two-valued by its walk; `rr`'s is not.
        cells = measurements(grades)
        level = role_level("fitness", (evaluator_over() if declared else _RANKED).graded(cells))
        assert level is not None
        return level.ci_lo, level.ci_hi

    # scipy `beta.ppf`, the exact Clopper-Pearson bounds; the Wald-t read 0.974 on twenty hits.
    for grades, read, why in (
        ([1.0] * 20, (0.831566, 1.0), "a two-valued fitness part's band read its column's binariness"),
        ([0.0] * 6, (0.0, 0.459258), "six misses bound the level from above"),
        ([1.0] * 4, (0.397635, 1.0), "a level recorded on four cells is a wide band, never a point"),
    ):
        assert band(grades, True) == pytest.approx(read, abs=1e-6), why
    for declared in (True, False):
        covered = 0.0
        for k in range(21):
            lo, hi = band([1.0] * k + [0.0] * (20 - k), declared)
            assert lo is not None and hi is not None
            covered += comb(20, k) * 0.95**k * 0.05 ** (20 - k) * (lo <= 0.95 <= hi)
        assert covered >= 0.95, f"declared={declared}: the band covered p = 0.95 at n = 20 {covered:.0%} of the time"
    assert band([1.0], False) == (None, None), "one graded cell brackets nothing"


def test_a_pair_that_cannot_be_read_says_why_instead_of_reading_zero() -> None:
    six = samples(6, "t")
    panel = six[:4]
    left = member_rows("a", measurements([1.0, 0.0, 1.0, 0.0]), six)

    def right(rows: list[GradedCell] | None = None, **read_under: Any) -> MemberRows:
        return member_rows("b", measurements([1.0, 1.0, 1.0, 0.0]) if rows is None else rows, six, **read_under)

    for member, asked, state in (
        (right(), {}, ReadingState.READ),
        (right(scope=RoleScope.REPORT), {}, ReadingState.SCOPE_DIFFERS),
        (right(instrument_id="other"), {}, ReadingState.INSTRUMENT_DIFFERS),
        (right(dataset_hash="other"), {}, ReadingState.DATASET_DIFFERS),
        (right(evaluator_id="other"), {}, ReadingState.MEASURAND_DIFFERS),
        (right(cell_set_id="another-split"), {}, ReadingState.CELL_SET_DIFFERS),
        (right(address=left.address), {}, ReadingState.SAME_INDIVIDUAL),
        (right(), {"cells": []}, ReadingState.NOT_HELD),
        (right([measurement(i, None, error_category="SERVER") for i in range(4)]), {}, ReadingState.MEMBER_UNSCOREABLE),
        (right(measurements([1.0], [0])), {}, ReadingState.UNDER_TWO_CELLS),
        # Two members that measured nothing in common hold no set to be empty.
        (
            right(measurements([1.0, 1.0], [4, 5])),
            {"cells": None, "cell_set": CellSetName.MEASURED_BY_BOTH},
            ReadingState.UNDER_TWO_CELLS,
        ),
    ):
        assert _read_pair(left, member, panel, **asked).state is state, f"{state} misread"


def _banked(strategy: VerifyStrategy = "random", round_num: int = 3) -> VerifyPass:
    return VerifyPass(
        arm=ArmName(key=ArmKey("c"), round=round_num, label="C3.1"),
        sp_hash="h",
        cells=[(f"k{sid}", f"r.{sid}", False) for sid in range(100, 110)],
        sample_keys=[f"k{sid}" for sid in range(100, 110)],
        stop=None,
        evaluator_id=_READER.id,
        strategy=strategy,
        seed=1,
    )


# Its sheets carry the facts of the evaluator that reads them: fitness two-valued.
_READER = evaluator_over(objective="0.6 * fitness")


@dataclasses.dataclass(frozen=True)
class _VerifyRig:
    keyed: Callable[[list[GradedCell]], CellSheet]
    verified: Callable[..., Any]


def _verify_rig() -> _VerifyRig:
    def keyed(rows: list[GradedCell]) -> CellSheet:
        return _READER.graded(_keyed(row, f"k{row.key}") for row in rows)

    recorded = keyed(measurements([1.0] * 20))
    fresh = keyed(measurements([1.0, 0.0] * 5, range(100, 110)))
    # The origin: half the round's cells, none of the fresh ones.
    c0_rows = keyed([*measurements([0.0, 1.0] * 10), *measurements([0.0] * 10, range(100, 110))])
    hop = CycleHop(campaign_id="camp", cycle_id="cyc")
    c0 = ArmName(key=ArmKey("c0"), round=0, label="C0")

    def verified(pass_: VerifyPass, fresh_rows: CellSheet = fresh, recorded: CellSheet = recorded) -> Any:
        arm = c0 if pass_.arm.round == 0 else pass_.arm
        pairs = RoundPairs(
            path=(hop,), instrument_id="bank", dataset_hash=None, measurands=tuple(grade_measurands(_READER))
        )
        return verify_reading(
            pass_,
            pairs=pairs,
            fresh=fresh_rows,
            recorded=recorded,
            measured=pairs.member(arm.key, recorded.merged(fresh_rows), name=arm, role=None, cut=False, report=10),
            origin=pairs.member(c0.key, c0_rows, name=c0, role=None, cut=False, report=0),
        )

    return _VerifyRig(keyed, verified)


def test_a_verify_reads_its_fresh_cells_alone_and_pairs_its_lift_over_the_origin() -> None:
    rig = _verify_rig()
    verify = rig.verified(_banked())
    assert verify.fresh.fitness is not None and verify.recorded.fitness is not None
    assert verify.fresh.fitness.value == pytest.approx(0.5), "the fresh cells, never the pool"
    assert verify.recorded.fitness.value == pytest.approx(1.0)
    assert verify.fitness_difference is not None
    assert verify.fitness_difference.value == pytest.approx(-0.5)
    pair = verify.vs_origin
    assert pair.state is ReadingState.READ
    assert (verify.fresh.n, verify.recorded.n, pair.coverage.scored) == (10, 20, 30)
    assert pair.headline.estimate.value == pytest.approx(0.5), (
        "paired per cell both scored, never the difference of two rates over different cells"
    )
    # Rows: the pass, its fresh hits of n (else the rig's 5/10) → held, and its pair over the origin.
    for banked, fresh, held, vs_origin, why in (
        (_banked(), None, False, ReadingState.READ, "the recorded level sits above the fresh band: the claim fell"),
        (_banked(), (10, 10), True, ReadingState.READ, "a fresh band reaching the recorded level holds"),
        (_banked(), (14, 20), False, ReadingState.READ, "14/20 against 20/20 is Fisher's p 0.020, overlapping bands"),
        (_banked(), (19, 20), True, ReadingState.READ, "19/20 fresh against 20/20 recorded holds"),
        (_banked("hard"), None, None, ReadingState.READ, "hard picks sit below the level: no verdict from the level"),
        (_banked(round_num=0), None, False, ReadingState.SAME_INDIVIDUAL, "the origin has nothing to be lifted over"),
    ):
        hits, n = fresh or (0, 0)
        fell = rig.keyed(measurements([1.0] * hits + [0.0] * (n - hits), range(100, 100 + n)))
        verify = rig.verified(banked) if fresh is None else rig.verified(banked, fell)
        assert (verify.held, verify.vs_origin.state) == (held, vs_origin), why


def test_an_individuals_cells_are_one_set_its_later_reading_standing() -> None:
    def walk(tag: str, graded: dict[int, float]) -> CellSheet:
        return sheet(measurement(sid, g, answer=f"{tag}.{sid}", sample_key=f"k{sid}") for sid, g in graded.items())

    def read(cells: CellSheet) -> dict[str, object]:
        return {cell.key: cell.grade.parts.get("fitness") for cell in cells}

    origin_sp, edit_sp = prompted(instruction="origin"), prompted(instruction="edit")
    origin = ArmKey(origin_sp.id)
    rounds = [
        round_result(0, candidates_scored=0, cells={origin: walk("r0", {0: 1.0, 1: 0.0, 2: 1.0})}),
        round_result(
            1,
            candidates_scored=0,
            cells={ArmKey(edit_sp.id): walk("c1", {2: 1.0, 3: 1.0}), origin: walk("r1", {2: 0.0, 3: 1.0})},
        ),
    ]
    # Two samples asking one thing are two cells, whatever slot each walk sat them at.
    a, b = (Sample(id=i, query="is it so?", ground_truth=truth) for i, truth in enumerate(("yes", "no")))

    def sat(grade: float, *seats: tuple[Sample, int]) -> IndividualWalk[tuple[str, GradedCell]]:
        cells = [(s.key, measurement(slot, grade, query=s.query, sample_key=s.key)) for s, slot in seats]
        return IndividualWalk("c0", frozenset({MeasurementRole.ORIGIN}), cells)

    def standing(*walks: IndividualWalk[tuple[str, GradedCell]]) -> dict[str, object]:
        return read(sheet(cell for _, cell in individual_cells(walks, RoleScope.REPORT)).standing())

    first, later = sat(0.0, (a, 0), (b, 1)), sat(1.0, (b, 7), (a, 9))
    whole = {"k0": 1.0, "k1": 0.0, "k2": 0.0, "k3": 1.0}
    for got, want, why in (
        (read(InRunCells(rounds).sheet(origin_sp.id)), whole, "ONE set: the later reading of cell 2 stands"),
        (read(rounds[1].sheet_of(origin_sp.id)), {"k2": 0.0, "k3": 1.0}, "a round's sheet holds its own cells"),
        (read(own_rows(rounds, origin)), whole, "a parent's own rows are its latest cell per sample, no other arm's"),
        (read(own_rows([], origin)), {}, "a parent no round walked has no rows"),
        (standing(first), {a.key: 0.0, b.key: 0.0}, "one query, two cells"),
        (standing(first, later), {a.key: 1.0, b.key: 1.0}, "the same two samples at other slots, at the later read"),
    ):
        assert got == want, why


def test_a_pair_differs_on_exactly_what_its_members_ran_apart_on() -> None:
    bench = BenchSet(
        instrument_id="i",
        dataset_hash="d",
        split=None,
        bench_rows=CellSet.of(CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, ["k0", "k1"], dataset_hash="d"),
        evaluator_id="s",
        models={},
        origin="o",
    )
    base = GuardMember(
        purpose=Optimize(),
        bench_set=bench,
        budget=defaults_config(fact_root()).optimization.budget,
        stopping=StoppingRule(lives=None),
        determinism=None,
        bench_defaults={"run_seed": 0},
        optimizer_models=("m",),
        human_intervened=False,
        left_comparison=(),
        campaign_name=None,
        cell_identity={},
        run_seed=None,
        draw=None,
        bench_trigger="manual",
        halt_at_fitness=None,
        side=("o", ""),
        seen=(),
        target_models=frozenset({"m"}),
    )
    other_rows = CellSet.of(CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, ["k0", "k2"], dataset_hash="d")
    alike, unread = OriginsRead.ALIKE, OriginsRead.UNREAD
    for moved, origins, differs_on, uncontrolled_on in (
        ({}, alike, [], []),
        # No line filed the pair's origins: unread is served as itself, and differs on nothing read.
        ({}, unread, [], []),
        ({"bench_set": bench.model_copy(update={"bench_rows": other_rows})}, None, [GuardDifference.BENCH_ROWS], []),
        # Two sides whose picks run two models; one side's replicates may each elect their own.
        ({"target_models": frozenset({"n"}), "side": ("o", "t")}, alike, [GuardDifference.MODELS], []),
        ({"target_models": frozenset({"n"})}, alike, [], []),
        ({"budget": Budget(usd=1.0)}, alike, [], [GuardDifference.BUDGET]),
        ({"bench_defaults": {"run_seed": 1}}, alike, [], [GuardDifference.DEFAULTS]),
        ({"optimizer_models": ("other/model",)}, alike, [], [GuardDifference.OPTIMIZER_MODELS]),
        ({"human_intervened": True}, alike, [], [GuardDifference.HUMAN_INTERVENED]),
        ({}, OriginsRead.APART, [GuardDifference.ORIGIN_READING], []),
    ):
        guard = pair_guard([base, base.model_copy(update=moved)], None, origins=origins)
        assert (guard.differs_on, guard.uncontrolled_on, guard.origins) == (differs_on, uncontrolled_on, origins), moved
        assert guard.state is (GuardState.DIFFERS if differs_on else GuardState.UNCONTROLLED)


def test_an_arm_differences_each_rows_replicate_means_and_clusters_on_the_row() -> None:
    bank = samples(6, "t", query="w")
    measurand = grade_measurands(evaluator_over(fitness=f"clamp({_H2H_FORMULA})"))[0]

    def seeded(level: float, tilt: float) -> list[float]:
        return [level + 0.1 * (i % 2) + tilt * (i % 3) for i in range(len(bank))]

    def arm(*levels: tuple[float, float]) -> list[MemberRows]:
        return [
            member_rows(f"r{n}", [measurement(i, v, objective=v) for i, v in enumerate(seeded(*lv))], bank)
            for n, lv in enumerate(levels)
        ]

    older, newer = ((0.1, 0.0), (0.2, 0.0)), ((0.1, 0.4), (0.0, 0.4))
    read = read_arms(arm(*older), arm(*newer), cells=[s.key for s in bank], measurand=measurand)
    means = [[fmean(col) for col in zip(*(seeded(*lv) for lv in side), strict=True)] for side in (older, newer)]
    known = {s.key: b - a for s, a, b in zip(bank, *means, strict=True)}
    assert read.differences == pytest.approx(known), "each row: b's replicate mean less a's"
    assert read.lift is not None and read.lift.estimate.value == pytest.approx(fmean(known.values()))
    pairs = [
        y - x
        for i in range(len(bank))
        for x in (seeded(*lv)[i] for lv in older)
        for y in (seeded(*lv)[i] for lv in newer)
    ]
    assert (read.se_clustered, read.se_naive) == pytest.approx(
        (stdev(known.values()) / sqrt(len(known)), stdev(pairs) / sqrt(len(pairs)))
    ), "the row is the cluster: its replicate pairings are never independent rows"

    # One replicate reads its fitness part's two-valued walk; a mean over two is no 0/1 cell, so the t reads it.
    eight = samples(8, "t", query="w")
    a, b, b2 = (
        member_rows(n, measurements([1.0] * k + [0.0] * (8 - k)), eight) for n, k in (("a", 2), ("b", 7), ("b2", 6))
    )
    for arm_b, binary, p, why in (
        ([b], True, 2 / 2**5, "5 gained, 0 lost is exact McNemar's 2/2**5"),
        ([b, b2], False, 2 / 2**5, "two replicates' row means read the t, floored by the five cells that differ"),
    ):
        lift = read_arms([a], arm_b, cells=[s.key for s in eight], measurand=grade_measurands(evaluator_over())[0]).lift
        assert lift is not None and lift.measurand.binary == binary and lift.p_value == pytest.approx(p), why
