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
    defaulted_config,
    measurement,
    measurements,
    prompted,
    round_result,
    samples,
    scorer_of,
    sheet,
)
from pydantic import ValidationError

from promptpotter.application.bench.difficulty import JudgingRuler
from promptpotter.application.bench.held_out import verify_reading
from promptpotter.application.bench.line import pair_on_bench
from promptpotter.application.datasets.authored import defaults_config
from promptpotter.application.evidence.head_to_head import (
    GuardDifference,
    GuardMember,
    GuardState,
    OriginsRead,
    pair_guard,
)
from promptpotter.application.intelligence.rasch import responses_of
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, as_family, grade_measurands, read_arms
from promptpotter.domain.arms import ArmPosition, CutKind, walked_short
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign import BenchSet, Optimize, StoppingRule
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fitness_fold import fold_cells, level_band
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.origin_panel import origin_panel
from promptpotter.domain.paired_reading import (
    ArmKey,
    ArmName,
    CellSet,
    CellSetBasis,
    CellSetName,
    CoverageState,
    Measurand,
    MeasurandKind,
    MeasuredLift,
    PairedReading,
    ReadingState,
    UnreadPair,
)
from promptpotter.domain.results_health import is_deprecated
from promptpotter.domain.round import InRunCells
from promptpotter.domain.ruler import RulerScope, RulerStamp
from promptpotter.domain.scoring import ROW_GRADES, CellSheet, GradedCell, Scorer, UngradedCellError
from promptpotter.domain.spend import Budget
from promptpotter.domain.verification import VerifyPass, VerifyStrategy
from promptpotter.shared.measurement_context import RoleScope
from promptpotter.shared.statistics import paired_mean_t
from rules.scoring_values import _H2H_FORMULA, _objective, _read_pair, member_rows


def _keyed(cell: GradedCell, sample_key: str) -> GradedCell:
    return cell.filed(dataclasses.replace(cell.facts, sample_key=sample_key))


def _reference_reading(
    reference: Sequence[float | None], arm: Sequence[float | None], *, cut: CutKind | None
) -> PairedReading:
    bank = samples(len(reference), "t")
    scorer = scorer_of(per_cell="0.6 * fitness")

    def rows(grades: Sequence[float | None]) -> CellSheet:
        return sheet(
            (measurement(s.id, g, sample_key=s.key) for s, g in zip(bank, grades, strict=True) if g is not None),
            scorer.id,
        )

    bar = OptSearchPoint()
    key, scored = (ArmKey("c1"), arm_state("C1.1", position=ArmPosition(round=1, idx=0, total=1), cut=cut))
    reference_rows = rows(reference)
    pairs = RoundPairs(
        path=(CycleHop(campaign_id="camp", cycle_id="cyc"),),
        instrument_id="bank",
        dataset_hash=Bank.of(bank).dataset_hash,
        measurands=tuple(grade_measurands(scorer)),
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
    assert abs(mean_d - sum(c - p for c, p in zip(cand, prior, strict=True)) / n) < 1e-12
    assert p_two is not None and abs(p_two - reference) < 1e-12, "a difference that spreads reads the t exactly"
    assert lo is not None and hi is not None and lo < mean_d < hi
    assert (p_two < 0.05) == (lo > 0.0 or hi < 0.0), (
        "one posterior, one verdict: a p above 0.05 and a bracket clearing zero cannot coexist"
    )
    p_greater = paired_mean_t(cand, prior, tail="greater")[3]
    assert p_greater is not None and abs(p_greater - reference / 2.0) < 1e-12
    assert paired_mean_t(prior, cand)[3] == p_two, "a two-sided p is symmetric"
    assert paired_mean_t([0.5], [0.1])[1:] == (None,) * 4, "one cell brackets nothing"


def test_a_constant_paired_side_reads_the_exact_bound_on_the_cells_that_could_disagree() -> None:
    ties = paired_mean_t([1.0] * 20, [1.0] * 20)
    wins = paired_mean_t([1.0] * 20, [0.0] * 20)
    share = 1.0 - 0.025 ** (1 / 20)
    assert ties[:3] == pytest.approx((0.0, -share, share)) and round(share, 2) == 0.17, (
        "twenty ties bound the cells that could flip either way at the exact share, never a floored SE's t"
    )
    assert wins[:3] == pytest.approx((1.0, 1.0 - 2 * share, 1.0)) and round(1.0 - 2 * share, 2) == 0.66, (
        "twenty wins leave the same share that could each be a loss"
    )
    assert ties[3] == 1.0 and wins[3] == pytest.approx(2.0 / 2**20), "a constant side's p is the exact sign test's"
    assert ties[4] is None and wins[4] is None, "a constant side's SE is unknown, never a number"
    assert paired_mean_t([1.0] * 20, [0.0] * 20, tail="greater")[3] == pytest.approx(1.0 / 2**20)


def test_a_level_band_covers_its_level_at_the_ends_of_its_support() -> None:
    def band(grades: list[float], declared: bool) -> tuple[float | None, float | None]:
        # `label_match` declares its fitness two-valued; a bare sheet's scorer declares nothing.
        cells = measurements(grades)
        level = level_band(scorer_of().graded(cells) if declared else sheet(cells), "fitness")
        assert level is not None
        return level.ci_lo, level.ci_hi

    # scipy `beta.ppf(0.025, 20, 1)`, the exact Clopper-Pearson bound; the Wald-t read 0.974.
    assert band([1.0] * 20, True) == pytest.approx((0.831566, 1.0), abs=1e-6), (
        "a two-valued scorer's fitness band read its column's binariness, never its scorer's"
    )
    assert band([0.0] * 6, True) == pytest.approx((0.0, 0.459258), abs=1e-6)
    for declared in (True, False):
        covered = 0.0
        for k in range(21):
            lo, hi = band([1.0] * k + [0.0] * (20 - k), declared)
            assert lo is not None and hi is not None
            covered += comb(20, k) * 0.95**k * 0.05 ** (20 - k) * (lo <= 0.95 <= hi)
        assert covered >= 0.95, f"declared={declared}: the band covered p = 0.95 at n = 20 {covered:.0%} of the time"
    assert band([1.0], False) == (None, None), "one graded cell brackets nothing"


def _shared_pair() -> tuple[list[Sample], MemberRows, MemberRows, PairedReading]:
    # Samples 0 and 1 are one query under two truths: two cells, wherever a query would key one.
    bank = [Sample(id=i, query="same" if i < 2 else f"q{i}", ground_truth=f"t{i}") for i in range(7)]
    a = member_rows(
        "a",
        [*measurements([1.0, 0.0, 0.0, 1.0, 1.0]), measurement(5, None, error_category="SERVER"), measurement(6, 1.0)],
        bank,
    )
    b = member_rows(
        "b", [*measurements([1.0, 1.0, 1.0, 0.0, 1.0, 1.0]), measurement(6, None, unscored="no term")], bank
    )
    return bank, a, b, _read_pair(a, b, bank)


def test_a_pair_is_one_estimate_over_the_cells_both_members_scored() -> None:
    _, _, _, reading = _shared_pair()
    assert reading.state is ReadingState.READ
    lift, coverage = reading.headline, reading.coverage
    assert reading.cell_set.size == 7
    assert (coverage.shared, coverage.scored) == (7, 5), "the pair reads the cells both scored"
    assert (coverage.excluded_faulted, coverage.excluded_unscored) == (1, 1)
    assert coverage.state is CoverageState.PARTIAL
    t_mean, t_lo, t_hi, _, _ = paired_mean_t([1.0, 1.0, 1.0, 0.0, 1.0], [1.0, 0.0, 0.0, 1.0, 1.0])
    assert (lift.rate_a, lift.rate_b) == pytest.approx((0.6, 0.8))
    estimate = lift.estimate
    assert estimate.value == pytest.approx(t_mean), "the lift is the paired mean"
    assert (estimate.ci_lo, estimate.ci_hi) == pytest.approx((t_lo, t_hi))
    assert lift.p_value == 1.0, "2 gained and 1 lost is the exact sign test's 1.0, never the t's 0.62"

    assert lift.side == "spans"
    assert lift.p_floor == 0.25, "three cells differ, so no exact test can read below 2/2**3"
    assert (lift.flips.gained, lift.flips.lost, lift.flips.unchanged) == (2, 1, 2)


def test_the_floor_gates_a_pair_claim_whose_interval_clears_zero() -> None:
    sparse = samples(34, "t", query="w")
    read = _read_pair(
        member_rows("a", measurements([0.0] * 34), sparse),
        member_rows("b", measurements([1.0] * 4 + [0.0] * 30), sparse),
        sparse,
    )
    assert read.state is ReadingState.READ
    gained = read.headline
    assert (gained.estimate.ci_lo or 0.0) > 0.0
    assert (gained.side, gained.p_value) == ("spans", 0.125), (
        "the floor gates the claim: Student-t's interval clears zero, yet four differing cells cap p"
    )


def test_a_measurand_beside_the_headline_is_read_over_the_same_scored_cells() -> None:
    bank, a, b, reading = _shared_pair()
    assert reading.state is ReadingState.READ
    composite = Measurand(kind=MeasurandKind.GRADE, key="objective", scorer_id="s", binary=False, unit="score")
    paired = _read_pair(a, b, bank, measurands=[reading.headline.measurand, composite])
    assert paired.state is ReadingState.READ
    (beside,) = paired.beside
    assert not beside.measurand.binary
    assert beside.estimate.value == pytest.approx(0.6 * reading.headline.estimate.value), (
        "a measurand beside the headline is read over the SAME scored cells"
    )


def test_a_tables_pairs_share_one_holm_correction() -> None:
    bank, _, _, reading = _shared_pair()
    clear = _read_pair(
        member_rows("a", measurements([0.0] * 6), bank), member_rows("b", measurements([1.0] * 6), bank), bank
    )
    assert reading.state is ReadingState.READ and clear.state is ReadingState.READ
    p_wide, p_clear = reading.headline.p_value, clear.headline.p_value
    assert 2 * p_clear < p_wide
    spanning, unheld, tight = as_family([reading, UnreadPair(state=ReadingState.PENDING), clear], "table")
    assert unheld.state is not ReadingState.READ, "a pair nobody read is no test"
    assert spanning.state is ReadingState.READ and spanning.headline.family is not None
    assert tight.state is ReadingState.READ and tight.headline.family is not None
    assert (spanning.headline.family.n_tests, tight.headline.family.n_tests) == (2, 2), (
        "one table's pairs share one Holm correction"
    )
    assert tight.headline.family.p_adjusted == pytest.approx(2 * p_clear)
    assert spanning.headline.family.p_adjusted == pytest.approx(p_wide)


def test_an_arm_of_one_replicate_reads_its_declaration_and_a_pooled_one_the_t() -> None:
    bank = samples(8, "t", query="w")
    measurand = grade_measurands(scorer_of())[0]
    assert measurand.binary, "label_match declares its fitness two-valued"
    a = member_rows("a", measurements([1.0] * 2 + [0.0] * 6), bank)
    b = member_rows("b", measurements([1.0] * 7 + [0.0]), bank)
    b2 = member_rows("b2", measurements([1.0] * 6 + [0.0] * 2), bank)

    def lift(arm_a: list[MemberRows], arm_b: list[MemberRows]) -> MeasuredLift:
        read = read_arms(arm_a, arm_b, cells=[s.key for s in bank], measurand=measurand).lift
        assert read is not None
        return read

    single = lift([a], [b])
    assert (single.flips.gained, single.flips.lost) == (5, 0)
    assert single.p_value == pytest.approx(0.0625), "5 gained, 0 lost is exact McNemar's 2/2**5"
    pooled = lift([a], [b, b2])
    assert not pooled.measurand.binary, "a mean over two replicates is no 0/1 cell: the t reads it"


def test_a_cell_measured_twice_is_one_standing_row_to_every_reader() -> None:
    four = samples(4, "t")

    def unanswered(sid: int) -> GradedCell:
        return measurement(sid, None, error="HTTP 502", error_category="SERVER")

    walked = [
        *(measurement(0, 0.0), measurement(0, 1.0)),  # scored twice: the later stands
        *(measurement(1, 1.0), unanswered(1)),  # the scored row stands over a later fault
        *(unanswered(2), measurement(2, 0.0)),  # and over an earlier one
        measurement(3, 1.0),
    ]
    by_slot = {0: 1.0, 1: 1.0, 2: 0.0, 3: 1.0}
    standing = {four[sid].key: grade for sid, grade in by_slot.items()}
    worth = {four[sid].key: _objective(measurement(sid, g)) for sid, g in by_slot.items()}
    twice = member_rows("twice", walked, four)
    cells = twice.sheet
    assert cells.column(ROW_GRADES["fitness"]) == standing, "a second reading is a second row"
    assert cells.column(ROW_GRADES["objective"]) == worth
    assert responses_of(cells) == worth, "the ruler read another row than the column"
    fold = fold_cells(cells)
    assert (fold.total, fold.fitness) == (4, 0.75)
    assert fold.composite_fitness == pytest.approx(sum(worth.values()) / 4)
    level = level_band(cells, "fitness")
    assert level is not None and level.value == fold.fitness
    assert {key: row.grade.fitness for key, row in twice.by_key().items()} == standing
    once = member_rows("once", measurements(list(by_slot.values())), four)
    unmoved = _read_pair(once, twice, four)
    assert unmoved.state is ReadingState.READ
    lift, coverage = unmoved.headline, unmoved.coverage
    assert (coverage.scored, coverage.excluded_faulted) == (4, 0)
    assert (lift.rate_a, lift.rate_b, lift.estimate.value) == (0.75, 0.75, 0.0), (
        "paired against an individual that walked each cell once at those grades, nothing moved"
    )
    assert (lift.flips.gained, lift.flips.lost, lift.flips.unchanged) == (0, 0, 4)
    ungraded = member_rows("ungraded", [*walked[:-1], measurement(3, None, unscored="no latency recorded")], four)
    assert ungraded.sheet.column(ROW_GRADES["fitness"]) == {
        four[sid].key: grade for sid, grade in by_slot.items() if sid < 3
    }
    level = level_band(ungraded.sheet, "fitness")
    assert level is not None and level.value == pytest.approx(2 / 3)
    short = _read_pair(once, ungraded, four)
    assert short.state is ReadingState.READ and short.coverage.scored == 3, "an unscored cell left the pair"
    with pytest.raises(UngradedCellError):
        ROW_GRADES["fitness"].read(ungraded.sheet.cells[-1])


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
        (right(scorer_id="other"), {}, ReadingState.MEASURAND_DIFFERS),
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


def test_an_arm_is_read_on_the_cells_its_reference_was_read_on() -> None:
    whole_panel: list[float | None] = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0]
    for ref_grades, arm_grades, cut, coverage_state, scored, size, rates, level in (
        # The reference sat four of the six cells: 5/6 over the arm's own walk, 3/4 on those four.
        (
            [1.0, 0.0, 1.0, 0.0, None, None],
            [1.0, 1.0, 1.0, 0.0, 1.0, 1.0],
            None,
            CoverageState.COMPLETE,
            4,
            4,
            (0.5, 0.75),
            0.5,
        ),
        # An eliminated arm's stop read its answers to pick the cells, so no level is served.
        (
            whole_panel,
            [None, 1.0, None, 1.0, None, 1.0],
            "eliminated",
            CoverageState.SELECTED_BY_STOP,
            3,
            6,
            (0.0, 1.0),
            None,
        ),
        # A walk that ran its panel and lost a cell is short without having been chosen.
        (whole_panel, [1.0, 1.0, 1.0, 0.0, 1.0, None], None, CoverageState.PARTIAL, 5, 6, (0.6, 0.8), None),
    ):
        on_reference = _reference_reading(ref_grades, arm_grades, cut=cast(CutKind | None, cut))
        assert on_reference.state is ReadingState.READ, coverage_state
        lift, coverage, set_read = (on_reference.headline, on_reference.coverage, on_reference.cell_set)
        assert (set_read.name, set_read.size) == (CellSetName.REFERENCE_CELLS, size), coverage_state
        assert (coverage.state, coverage.scored) == (coverage_state, scored), coverage_state
        assert (lift.rate_a, lift.rate_b) == rates, f"{coverage_state}: rates over the shared cells"
        assert on_reference.reference_level("fitness") == level, (
            f"{coverage_state}: a reference level is served only on its whole cell set"
        )


def test_the_origin_panel_holds_the_size_it_is_given_of_the_cells_c0_walked() -> None:
    # Unset, `round_origin_panel` passes the round's own size: every offline leg runs that default.
    for size in (20, 30, 40):
        held = origin_panel(
            range(40), line_cells=(), poolable=range(50), benchmark_of=dict.fromkeys(range(50)), size=size
        )
        assert len(held) == size and set(held) <= set(range(40)), f"a panel of {size} held {held}"
    with pytest.raises(ValidationError):
        defaulted_config({"origin_panel_cells": 41})  # past the origin's 40 cells


def test_c0_is_topped_up_on_a_scope_the_line_drew_never_paired_on_its_own_scope_only() -> None:
    # C0 sat scope `a` alone; the line drew `b`.
    seated = [Sample(id=i, query=f"q{i}", ground_truth=None, measured_dataset=ds) for i, ds in enumerate("aabb")]
    assert origin_panel(
        [0, 1], line_cells=range(4), poolable=range(4), benchmark_of=dict(enumerate("aabb")), size=2
    ) == [0, 1, 2, 3], "a scope the line drew and C0 never sat was left off the panel"
    reader = dataclasses.replace(scorer_of(per_cell="0.6 * fitness"), id="s")
    pairs = RoundPairs(path=(), instrument_id="i", dataset_hash=None, measurands=tuple(grade_measurands(reader)))
    on_bench = pair_on_bench(
        pairs,
        member_rows("c0", measurements([0.0, 1.0, 0.0, 0.0]), seated, scope=RoleScope.BENCH, dataset_hash=None),
        member_rows("c1", measurements([1.0, 1.0, 1.0, 0.0]), seated, scope=RoleScope.BENCH, dataset_hash=None),
        sample_keys=[s.key for s in seated],
    ).lift("fitness")
    assert on_bench is not None and on_bench.estimate.value == pytest.approx(0.5), "the lift lost its pairing"


def _banked(strategy: VerifyStrategy = "random", round_num: int = 3) -> VerifyPass:
    return VerifyPass(
        arm=ArmName(key=ArmKey("c"), round=round_num, label="C3.1"),
        sp_hash="h",
        cells=[(f"k{sid}", f"r.{sid}", False) for sid in range(100, 110)],
        sample_keys=[f"k{sid}" for sid in range(100, 110)],
        stop=None,
        scorer_id="s",
        strategy=strategy,
        seed=1,
    )


@dataclasses.dataclass(frozen=True)
class _VerifyRig:
    scorer: Scorer
    keyed: Callable[[list[GradedCell]], CellSheet]
    verified: Callable[..., Any]


def _verify_rig() -> _VerifyRig:
    # Its sheets carry the declaration of the scorer that reads them: fitness two-valued.
    scorer = dataclasses.replace(scorer_of(per_cell="0.6 * fitness"), id="s")

    def keyed(rows: list[GradedCell]) -> CellSheet:
        return scorer.graded(_keyed(row, f"k{row.key}") for row in rows)

    recorded = keyed(measurements([1.0] * 20))
    fresh = keyed(measurements([1.0, 0.0] * 5, range(100, 110)))
    # The origin: half the round's cells, none of the fresh ones.
    c0_rows = keyed([*measurements([0.0, 1.0] * 10), *measurements([0.0] * 10, range(100, 110))])
    hop = CycleHop(campaign_id="camp", cycle_id="cyc")
    c0 = ArmName(key=ArmKey("c0"), round=0, label="C0")

    def verified(
        pass_: VerifyPass, fresh_rows: CellSheet = fresh, recorded: CellSheet = recorded, reader: Scorer = scorer
    ) -> Any:
        arm = c0 if pass_.arm.round == 0 else pass_.arm
        pairs = RoundPairs(
            path=(hop,), instrument_id="bank", dataset_hash=None, measurands=tuple(grade_measurands(reader))
        )
        return verify_reading(
            pass_,
            pairs=pairs,
            fresh=fresh_rows,
            recorded=recorded,
            measured=pairs.member(arm.key, recorded.merged(fresh_rows), name=arm, role=None, cut=False, report=10),
            origin=pairs.member(c0.key, c0_rows, name=c0, role=None, cut=False, report=0),
        )

    return _VerifyRig(scorer, keyed, verified)


def test_a_verify_reads_its_fresh_cells_alone_and_pairs_its_lift_over_the_origin() -> None:
    verify = _verify_rig().verified(_banked())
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
    assert verify.held is False, "the recorded level sits above the fresh band, so the round's claim did not survive"


def test_a_verify_holds_where_the_fresh_band_reaches_the_recorded_level() -> None:
    rig = _verify_rig()
    assert rig.verified(_banked(), rig.keyed(measurements([1.0] * 10, range(100, 110)))).held is True
    # 14/20 against 20/20 is Fisher's p 0.020: two bands overlapping is a ~0.6% test, not a 5% one.
    for hits, held in ((14, False), (19, True)):
        fell = rig.keyed(measurements([1.0] * hits + [0.0] * (20 - hits), range(100, 120)))
        assert rig.verified(_banked(), fell).held is held, f"{hits}/20 fresh against 20/20 recorded"


def test_a_level_recorded_on_four_cells_is_a_wide_band_never_a_point() -> None:
    rig = _verify_rig()
    four = rig.keyed(measurements([1.0] * 4))
    assert rig.verified(_banked(), recorded=four).held is True, (
        "a verify compared the fresh band against the recorded level's point"
    )


def test_a_constant_graded_side_reads_the_exact_share_of_cells_that_could_read_otherwise() -> None:
    # A side of n equal cells bounds the share that could read anywhere on [0, 1]: 0.52 at five, 0.17 at twenty.
    rig = _verify_rig()
    graded = dataclasses.replace(rig.scorer, two_valued=frozenset({"hit"}))
    for level, n, held in ((0.79, 5, True), (0.30, 5, True), (0.70, 20, True), (0.30, 20, False)):
        fell, stood = (
            graded.graded(_keyed(row, f"k{row.key}") for row in measurements([value] * n, keys))
            for value, keys in ((level, range(100, 100 + n)), (0.80, range(n)))
        )
        assert rig.verified(_banked(), fell, stood, graded).held is held, f"{n}x{level} vs {n}x0.80"


def test_a_verify_of_hard_picks_reads_no_verdict_from_the_level() -> None:
    hard = _verify_rig().verified(_banked("hard"))
    assert hard.held is None, (
        "hard picks sit below the level whatever the candidate is worth: no verdict from the level"
    )


def test_a_verify_of_the_origin_has_nothing_to_be_lifted_over() -> None:
    at_origin = _verify_rig().verified(_banked(round_num=0))
    assert at_origin.vs_origin.state is ReadingState.SAME_INDIVIDUAL, (
        "the origin has nothing to be lifted over, and 0.0 there would read as no better than C0"
    )


def test_an_individuals_cells_are_one_set_its_later_reading_standing() -> None:
    def walk(tag: str, graded: dict[int, float]) -> CellSheet:
        return sheet(measurement(sid, g, answer=f"{tag}.{sid}", sample_key=f"k{sid}") for sid, g in graded.items())

    origin_sp, edit_sp = prompted(instruction="origin"), prompted(instruction="edit")
    as_origin = walk("r0", {0: 1.0, 1: 0.0, 2: 1.0})
    rounds = [
        round_result(0, candidates_scored=0, cells={ArmKey(origin_sp.id): as_origin}),
        round_result(
            1,
            candidates_scored=0,
            cells={
                ArmKey(edit_sp.id): walk("c1", {2: 1.0, 3: 1.0}),
                ArmKey(origin_sp.id): walk("r1", {2: 0.0, 3: 1.0}),
            },
        ),
    ]
    in_run = InRunCells(rounds)

    origin_read = {c.key: c.grade.fitness for c in in_run.sheet(origin_sp.id)}
    assert origin_read == {"k0": 1.0, "k1": 0.0, "k2": 0.0, "k3": 1.0}, "ONE set: the later reading of cell 2 stands"
    assert [cell.key for cell in rounds[1].sheet_of(origin_sp.id)] == ["k2", "k3"]


def _guarded(**moved: Any) -> GuardMember:
    """One campaign's guard member, its standing defaults, *moved* laid over them."""
    bench = BenchSet(
        instrument_id="i",
        dataset_hash="d",
        split=None,
        bench_rows=CellSet.of(CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, ["k0", "k1"], dataset_hash="d"),
        scorer_id="s",
        models={},
        origin="o",
    )
    member = GuardMember(
        purpose=Optimize(),
        bench_set=bench,
        budget=defaults_config().optimization.budget,
        stopping=StoppingRule(lives=None),
        determinism=None,
        bench_defaults_pin="pin",
        optimizer_models=("m",),
        human_intervened=False,
        left_comparison=(),
    )
    return member.model_copy(update=moved)


def test_a_pair_differs_on_exactly_what_its_members_ran_apart_on() -> None:
    other_rows = CellSet.of(CellSetName.BENCH_SPLIT, CellSetBasis.DECLARED, ["k0", "k2"], dataset_hash="d")
    base = _guarded()
    assert base.bench_set is not None
    alike, unread = OriginsRead.ALIKE, OriginsRead.UNREAD
    for moved, origins, differs_on in (
        ({}, alike, []),
        # No line filed the pair's origins: unread is served as itself, and differs on nothing read.
        ({}, unread, []),
        (
            {"bench_set": base.bench_set.model_copy(update={"bench_rows": other_rows})},
            None,
            [GuardDifference.BENCH_ROWS],
        ),
        ({"budget": Budget(usd=1.0)}, alike, [GuardDifference.BUDGET]),
        ({"bench_defaults_pin": "moved"}, alike, [GuardDifference.DEFAULTS]),
        ({"optimizer_models": ("other/model",)}, alike, [GuardDifference.OPTIMIZER_MODELS]),
        ({"human_intervened": True}, alike, [GuardDifference.HUMAN_INTERVENED]),
        ({}, OriginsRead.APART, [GuardDifference.ORIGIN_READING]),
    ):
        guard = pair_guard([base, _guarded(**moved)], None, origins=origins)
        assert (guard.differs_on, guard.origins) == (differs_on, origins), f"{moved}, origins read {origins}"
        assert guard.state is (GuardState.DIFFERS if differs_on else GuardState.UNCONTROLLED)


def test_an_arm_differences_each_rows_replicate_means_and_clusters_on_the_row() -> None:
    bank = samples(6, "t", query="w")
    measurand = grade_measurands(scorer_of(_H2H_FORMULA))[0]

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


def test_a_verifier_graded_charged_error_stays_paired_as_its_arms_miss() -> None:
    bank = samples(4, "t", query="w")
    measurand = grade_measurands(scorer_of(_H2H_FORMULA))[0]
    cut: dict[str, Any] = {"ground_truth": "", "error": "boom", "error_category": "HALTED"}

    def arm(name: str, failed: int | None) -> list[MemberRows]:
        cells = [
            measurement(i, None, **cut) if i == failed else measurement(i, 1.0, objective=1.0) for i in range(len(bank))
        ]
        return [member_rows(name, cells, bank)]

    read = read_arms(arm("a", None), arm("b", 0), cells=[s.key for s in bank], measurand=measurand)
    assert read.differences == {s.key: -1.0 if i == 0 else 0.0 for i, s in enumerate(bank)}, (
        "the arm shed its own failure: its cut cell left the pair instead of reading a miss"
    )


def test_a_two_valued_scorers_headline_separates_on_its_paired_flips() -> None:
    # `round_advance` reads separation off this side: 11 gained, 0 lost advances the line.
    bank = samples(12, "t")

    def member(name: str, grades: list[float]) -> MemberRows:
        rows = [measurement(i, g, objective=g) for i, g in enumerate(grades)]
        return member_rows(name, rows, bank)

    measurands = grade_measurands(dataclasses.replace(scorer_of(), id="s"))
    read = _read_pair(member("c0", [0.0] * 11 + [1.0]), member("c1", [1.0] * 12), bank, measurands=measurands)
    assert read.state is ReadingState.READ
    lift = read.headline
    assert lift.measurand.binary, "a matcher's 0/1 fitness read as graded"
    assert lift.side == "above", "11 gained, 0 lost read inside the noise"


def test_a_merge_of_two_reads_of_one_cell_fits_theta_on_one_row() -> None:
    stamp = RulerStamp(id="v", version=0, own=None, scope=RulerScope(scorer="s", dataset="ds"), excluded=())
    judging = JudgingRuler(None, stamp)
    first = sheet(measurements([float(i % 2) for i in range(10)]))
    merged = first.merged(sheet(measurements([1.0, 0.0], [0, 1])))
    assert len(merged) == 10, "a merge held one cell twice"
    reading = judging.frontier(merged)
    assert reading is not None and reading.cells == 10, "θ was fit on a cell's duplicate"
    standing = sheet(measurements([1.0, 0.0, *[float(i % 2) for i in range(2, 10)]]))
    folded = judging.frontier(standing)
    assert folded is not None and (reading.theta, reading.se) == (folded.theta, folded.se), (
        "θ over the merge is not θ over the cells it stands on"
    )


def test_a_pairs_charged_and_deprecated_rows_are_its_misses_and_a_hole_is_counted_apart() -> None:
    """A row its provider dropped is the configuration's miss where charged or deprecated, and a
    hole (never graded) where not: the hole thins the pair, counted, and never scores either arm."""
    panel = samples(6, "t")
    empty: dict[str, Any] = {
        "predicted": "",
        "pipeline_data": {
            "terminal_node": "llm_only",
            "step_tokens": {"llm_only": {"finish_reason": "stop", "reasoning": 0}},
            "diagnostics": {"warnings": [{"step": "llm_only", "code": "content_empty"}]},
        },
    }
    dropped = [
        *(measurement(i, 1.0) for i in (0, 1, 5)),
        measurement(2, 0.0, error="pipeline raised", error_category="PIPELINE"),
        measurement(3, 0.0, **empty),
        measurement(4, None, error="HTTP 502", error_category="SERVER"),
    ]
    assert is_deprecated(dropped[4].facts), "vacuous: row 3 is no deprecated row"
    answered = member_rows("answered", measurements([1.0] * 6), panel)
    reading = _read_pair(answered, member_rows("dropped", dropped, panel), panel)
    assert reading.state is ReadingState.READ
    coverage, flips = reading.coverage, reading.headline.flips
    assert (coverage.scored, coverage.excluded_faulted, flips.lost, flips.gained) == (5, 1, 2, 0), (
        "a charged or deprecated row left the pair as a hole, or a hole was graded a miss"
    )
    assert coverage.state is CoverageState.PARTIAL, "a pair thinned by a hole read complete"
