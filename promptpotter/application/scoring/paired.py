"""Every pair is `read_pair`'s answer; a state only a pass or a run knows (stopped) is the caller's ``unread``."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from statistics import fmean
from typing import NamedTuple

from promptpotter.application.scoring.formula.compiler import (
    CompiledExpression,
    compile_expression,
)
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.fitness_fold import cell_channels_of
from promptpotter.domain.paired_reading import (
    ROUND_LIFT_SPEC,
    ArmKey,
    ArmName,
    CellSet,
    CellSetBasis,
    CellSetName,
    Coverage,
    CoverageState,
    Estimate,
    EstimatorSpec,
    FlipCounts,
    Measurand,
    MeasurandKind,
    MeasuredLift,
    MemberAddress,
    PairedReading,
    PairMember,
    ReadingState,
    ReadPair,
    TestFamily,
    UnreadPair,
    UnreadState,
    interval_side,
)
from promptpotter.domain.results_health import truth_graded
from promptpotter.domain.round_health import ConstantFloor
from promptpotter.domain.scoring import (
    ROW_GRADES,
    CellSheet,
    GradeColumn,
    GradedCell,
    Scorer,
    ScoringFormulaError,
    constant_answer,
    enumerable_truth_labels,
)
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.statistics import (
    declared_two_valued,
    discordant_counts,
    holm_adjusted,
    p_floor,
    paired_diff_posterior,
    paired_mean_t,
    sign_test_p,
)


@dataclass(frozen=True, kw_only=True)
class MemberRows:
    """A pair asked under anything but what its rows were READ under is refused, never coerced."""

    address: MemberAddress
    sheet: CellSheet
    bought: int
    cut: bool
    scope: RoleScope
    instrument_id: str
    dataset_hash: str | None
    # ``None`` where it holds whatever it measured.
    cell_set_id: str | None

    def by_key(self) -> dict[str, GradedCell]:
        return self.sheet.by_key()


def fresh_cells(sheet: CellSheet) -> int:
    return sum(1 for cell in sheet if not cell.facts.cached)


class RoundPairs(FrozenModel):
    """What every pair one read makes shares: its cycle path, instrument and bank (``None`` where
    no member's bank is checked), and the measurands, fitness first. A pair is read in its
    members' scope: a bench pass's, else decision, else a report read's."""

    path: tuple[CycleHop, ...]
    instrument_id: str
    dataset_hash: str | None
    measurands: tuple[Measurand, ...]

    def member(
        self,
        key: ArmKey,
        rows: CellSheet,
        *,
        name: ArmName | None,
        role: MeasurementRole | None,
        cut: bool,
        report: int | None = None,
        cell_set_id: str | None = None,
    ) -> MemberRows:
        """*report* is what a report read paid for it, which its rows' fresh cells are not; a
        bench pass (*role*) is read on its own split, *cell_set_id*."""
        return MemberRows(
            address=MemberAddress(path=self.path, individual_id=key, arm=name, pass_role=role),
            sheet=rows,
            bought=fresh_cells(rows) if report is None else report,
            cut=cut,
            scope=RoleScope.BENCH
            if role is MeasurementRole.BENCH
            else RoleScope.DECISION
            if report is None
            else RoleScope.REPORT,
            instrument_id=self.instrument_id,
            dataset_hash=self.dataset_hash,
            cell_set_id=cell_set_id,
        )

    def read(
        self,
        a: MemberRows,
        b: MemberRows,
        *,
        cell_set: CellSetName,
        cells: Collection[str] | None,
        measurands: Sequence[Measurand],
        unread: UnreadState | None = None,
        masked: bool = False,
    ) -> PairedReading:
        return read_pair(
            a=a,
            b=b,
            cell_set=cell_set,
            cells=cells,
            masked=masked,
            dataset_hash=self.dataset_hash,
            measurands=measurands,
            scope=a.scope,
            instrument_id=self.instrument_id,
            unread=unread,
        )


def grade_measurands(scorer: Scorer) -> list[Measurand]:
    """Fitness first: a pair's headline is its first measurand."""
    return [
        Measurand(
            kind=MeasurandKind.GRADE,
            key=key,
            scorer_id=scorer.id,
            binary=key in scorer.two_valued,
            unit=scorer.fitness_unit if column.unit is None else column.unit,
        )
        for key, column in ROW_GRADES.items()
    ]


def read_pair(
    *,
    a: MemberRows,
    b: MemberRows,
    cell_set: CellSetName,
    cells: Collection[str] | None,
    masked: bool,
    dataset_hash: str | None,
    measurands: Sequence[Measurand],
    scope: RoleScope,
    instrument_id: str,
    unread: UnreadState | None = None,
) -> PairedReading:
    """Every pair is read under one estimator, its own (`ROUND_LIFT_SPEC`); *unread* is a state
    only its caller knows, which names the members and set as a tried read does."""
    if not measurands:
        raise ValueError("a pair is read on one measurand or more")
    readers = [_Reader(m) for m in measurands]
    held_a, held_b = a.by_key(), b.by_key()
    basis = (
        CellSetBasis.MASKED
        if masked
        else CellSetBasis.INCIDENTAL
        if cells is None
        else CellSetBasis.DECLARED
    )
    keys = held_a.keys() & held_b.keys() if cells is None else set(cells)
    named = CellSet.of(cell_set, basis, keys, dataset_hash=dataset_hash)

    read_a = {k: readers[0](held_a[k]) for k in keys & held_a.keys()}
    read_b = {k: readers[0](held_b[k]) for k in keys & held_b.keys()}
    shared = sorted(read_a.keys() & read_b.keys())
    scored = [k for k in shared if read_a[k] is not None and read_b[k] is not None]
    member_a = _member(a, read_a)
    member_b = _member(b, read_b)

    def absent(state: UnreadState) -> PairedReading:
        return UnreadPair.of(
            state, a=member_a, b=member_b, cell_set=named, scope=scope, instrument_id=instrument_id
        )

    members = (a, b)
    if unread is not None:
        return absent(unread)
    if any(m.scope is not scope for m in members):
        return absent(ReadingState.SCOPE_DIFFERS)
    if any(m.instrument_id != instrument_id for m in members):
        return absent(ReadingState.INSTRUMENT_DIFFERS)
    if dataset_hash is not None and any(
        m.dataset_hash is not None and m.dataset_hash != dataset_hash for m in members
    ):
        return absent(ReadingState.DATASET_DIFFERS)
    # A member holding no cell was graded under nothing, and differs from no measurand.
    if any(
        m.sheet and m.sheet.scorer_id != asked.scorer_id for m in members for asked in measurands
    ):
        return absent(ReadingState.MEASURAND_DIFFERS)
    if basis is CellSetBasis.DECLARED and any(
        m.cell_set_id is not None and m.cell_set_id != named.id for m in members
    ):
        return absent(ReadingState.CELL_SET_DIFFERS)
    if a.address == b.address:
        return absent(ReadingState.SAME_INDIVIDUAL)
    if not named.size:
        # Two members sharing nothing hold no set to be empty: that is a width, not a split.
        return absent(
            ReadingState.UNDER_TWO_CELLS
            if basis is CellSetBasis.INCIDENTAL
            else ReadingState.NOT_HELD
        )
    if not member_a.n or not member_b.n:
        return absent(ReadingState.MEMBER_UNSCOREABLE)
    if len(scored) < 2:
        return absent(ReadingState.UNDER_TWO_CELLS)

    unscored = sum(
        1
        for k in shared
        if any(
            value is None and (cell.grade.unscored is not None or not cell.facts.errored)
            for value, cell in ((read_a[k], held_a[k]), (read_b[k], held_b[k]))
        )
    )
    lifts = [
        _lift(
            measurand,
            [_owed(read(held_a[k]), measurand) for k in scored],
            [_owed(read(held_b[k]), measurand) for k in scored],
            ROUND_LIFT_SPEC,
        )
        for measurand, read in zip(measurands, readers, strict=True)
    ]
    return ReadPair(
        a=member_a,
        b=member_b,
        cell_set=named,
        instrument_id=instrument_id,
        scope=scope,
        coverage=Coverage(
            state=(
                CoverageState.INCIDENTAL
                if basis is CellSetBasis.INCIDENTAL
                else CoverageState.COMPLETE
                if len(scored) == named.size
                else CoverageState.SELECTED_BY_STOP
                if a.cut or b.cut
                else CoverageState.PARTIAL
            ),
            shared=len(shared),
            scored=len(scored),
            excluded_unscored=unscored,
            excluded_faulted=len(shared) - len(scored) - unscored,
        ),
        headline=lifts[0],
        beside=tuple(lifts[1:]),
    )


def as_family(readings: Sequence[PairedReading], family_id: str) -> list[PairedReading]:
    """A reading that was not read was not tested: it carries no family and counts for none."""
    lifts = iter(
        in_family([r.headline for r in readings if r.state is ReadingState.READ], family_id)
    )
    return [
        r.model_copy(update={"headline": next(lifts)}) if r.state is ReadingState.READ else r
        for r in readings
    ]


def in_family(lifts: Sequence[MeasuredLift | None], family_id: str) -> list[MeasuredLift | None]:
    tested = [lift for lift in lifts if lift is not None]
    adjusted = iter(holm_adjusted([lift.p_value for lift in tested]))
    return [
        None
        if lift is None
        else lift.model_copy(
            update={
                "family": TestFamily(
                    id=family_id, n_tests=len(tested), method="holm", p_adjusted=next(adjusted)
                )
            }
        )
        for lift in lifts
    ]


class ArmsReading(NamedTuple):
    """Arm *b* over arm *a*, each its replicates' mean per cell: the cell is the cluster."""

    differences: dict[str, float]
    lift: MeasuredLift | None
    se_clustered: float | None
    se_naive: float | None


def read_arms(
    a: Sequence[MemberRows],
    b: Sequence[MemberRows],
    *,
    cells: Collection[str],
    measurand: Measurand,
) -> ArmsReading:
    """On the *cells* every replicate of both arms scored; under two of them, no lift."""
    read = _Reader(measurand)

    def scored(member: MemberRows) -> dict[str, float]:
        held = member.by_key()
        return {k: v for k in cells if k in held and (v := read(held[k])) is not None}

    sides = [[scored(m) for m in side] for side in (a, b)]
    keys = sorted(set(cells).intersection(*(rows.keys() for side in sides for rows in side)))
    by_cell = [[[rows[k] for rows in side] for k in keys] for side in sides]
    means = [[fmean(values) for values in side] for side in by_cell]
    differences = {k: hi - lo for k, lo, hi in zip(keys, *means, strict=True)}
    if len(keys) < 2:
        return ArmsReading(differences, None, None, None)
    pairs = [(x, y) for xs, ys in zip(*by_cell, strict=True) for x in xs for y in ys]
    return ArmsReading(
        differences,
        mean_lift(measurand, means[0], means[1], pooled=len(a) > 1 or len(b) > 1),
        paired_diff_posterior(means[1], means[0])[1],
        paired_diff_posterior([y for _, y in pairs], [x for x, _ in pairs])[1],
    )


class FlippedCells[K](NamedTuple):
    """``kept`` are `a`'s hits `b` hit too; a cell both missed is none of the three."""

    gained: list[K]
    lost: list[K]
    kept: list[K]


def flipped_keys(a: Mapping[str, GradedCell], b: Mapping[str, GradedCell]) -> FlippedCells[str]:
    hit = ROW_GRADES["hit"]
    flipped = FlippedCells[str]([], [], [])
    for key, cell in b.items():
        was = _graded(hit, a[key]) if key in a else None
        now = _graded(hit, cell)
        if was is None or now is None:
            continue
        if now > was:
            flipped.gained.append(key)
        elif was:
            (flipped.kept if now else flipped.lost).append(key)
    return flipped


def _graded(grade: GradeColumn, cell: GradedCell) -> float | None:
    return grade.read(cell) if cell.scored else None


def _member(member: MemberRows, read: Mapping[str, float | None]) -> PairMember:
    return PairMember(
        address=member.address,
        n=sum(1 for value in read.values() if value is not None),
        bought=member.bought,
    )


class _Reader:
    def __init__(self, measurand: Measurand) -> None:
        self._expression: CompiledExpression | None = None
        self._grade: GradeColumn | None = None
        if measurand.kind is MeasurandKind.GRADE:
            grade = ROW_GRADES.get(measurand.key)
            if grade is None:
                raise ValueError(f"{measurand.key!r} is not a grade a row carries")
            self._grade = grade
        else:
            self._expression = compile_expression(measurand.key, source="paired measurand")

    def __call__(self, cell: GradedCell) -> float | None:
        if self._grade is not None:
            return _graded(self._grade, cell)
        assert self._expression is not None
        try:
            channels = cell_channels_of(cell.facts, cell.grade)
            return self._expression.evaluate(channels, "this cell")
        except ScoringFormulaError:
            return None


def _owed(value: float | None, measurand: Measurand) -> float:
    if value is None:
        raise ValueError(
            f"measurand {measurand.key!r} cannot be read on every cell the headline scored: "
            "it is its own reading"
        )
    return value


def origin_floor(rows: CellSheet) -> ConstantFloor | None:
    """The origin's fitness over the constant answer on its cells with a truth, read only on a
    fitness that reads a cell right or wrong as the constant's own 0/1 does
    (`ConstantAnswer.score`, `CellSheet.reads_right`): any other scale leaves it unknown."""
    paired = truth_graded(rows)
    truth = enumerable_truth_labels(paired) if rows.reads_right else None
    if truth is None or len(paired) < 2:
        return None
    constant, fitness = constant_answer(truth), ROW_GRADES["fitness"]
    measurand = Measurand(
        kind=MeasurandKind.GRADE,
        key="fitness",
        scorer_id=rows.scorer_id,
        binary="fitness" in rows.two_valued,
        unit="score",
    )
    against, own = [constant.score(c) for c in paired], [fitness.read(c) for c in paired]
    lift = _lift(measurand, against, own, ROUND_LIFT_SPEC)
    return ConstantFloor(
        label=constant.label,
        floor=constant.share,
        lift=lift.estimate,
        below=lift.side == "below",
    )


def mean_lift(
    measurand: Measurand,
    a_values: list[float],
    b_values: list[float],
    *,
    pooled: bool,
) -> MeasuredLift:
    """Per-cell means: where one *pooled* replicates it lies between 0 and 1, so the t reads it;
    where every mean is a single cell it IS that cell, and the measurand's declaration stands."""
    if pooled:
        measurand = measurand.model_copy(update={"binary": False})
    return _lift(measurand, a_values, b_values, ROUND_LIFT_SPEC)


def _lift(
    measurand: Measurand, a_values: list[float], b_values: list[float], spec: EstimatorSpec
) -> MeasuredLift:
    n = len(a_values)
    mean, lo, hi, p, se = paired_mean_t(b_values, a_values, alpha=spec.alpha)
    assert lo is not None and hi is not None and p is not None
    floor = p_floor(b_values, a_values)
    signed = (declared_two_valued(v) if measurand.binary else v for v in (b_values, a_values))
    gained, lost = discordant_counts(*signed)
    if measurand.binary:
        # Exact McNemar on the cells that flipped, never the t: 7 gained, 1 lost is 0.070, not 0.030.
        p = min(1.0, 2.0 * sign_test_p(max(gained, lost), min(gained, lost)))
    return MeasuredLift(
        measurand=measurand,
        rate_a=sum(a_values) / n,
        rate_b=sum(b_values) / n,
        estimate=Estimate(
            value=mean, ci_lo=lo, ci_hi=hi, n=n, se=se, unit=measurand.unit, form="lift"
        ),
        side=interval_side(mean, max(p, floor), spec.alpha),
        p_value=max(p, floor),
        p_floor=floor,
        flips=FlipCounts(gained=gained, lost=lost, unchanged=n - gained - lost),
        family=None,
    )
