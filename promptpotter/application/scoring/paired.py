"""Every pair is `RoundPairs.read`'s answer; a state only a pass or a run knows (stopped) is the caller's ``unread``."""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from statistics import fmean
from typing import NamedTuple, cast, get_args

from promptpotter.application.scoring.formula.compiler import CompiledExpression, compile_expression
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.evaluator import Evaluator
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
    BindingAbsentError,
    CellSheet,
    EvaluatorFacts,
    GradedCell,
    RoleWord,
    constant_answer,
    enumerable_truth_labels,
)
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
from promptpotter.shared.statistics import (
    TWO_VALUES,
    discordant_counts,
    holm_adjusted,
    mean_se,
    p_floor,
    paired_mean_t,
    sign_test_p,
    within_value_set,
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
    """What every pair one read makes shares (bank ``None`` where none is checked; measurands fitness first). A pair
    is read in its members' scope: a bench pass's, else decision, else a report read's."""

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
        """*report* is what a report read paid for it, which its rows' fresh cells are not; a bench pass (*role*) is
        read on its own split, *cell_set_id*."""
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
        """Every pair is read under one estimator (`ROUND_LIFT_SPEC`); *unread* is a state only its caller knows,
        which names the members and set as a tried read does."""
        scope = a.scope
        if not measurands:
            raise ValueError("a pair is read on one measurand or more")
        readers_a = [_Reader(m, a.sheet) for m in measurands]
        readers_b = [_Reader(m, b.sheet) for m in measurands]
        held_a, held_b = a.by_key(), b.by_key()
        basis = CellSetBasis.MASKED if masked else CellSetBasis.INCIDENTAL if cells is None else CellSetBasis.DECLARED
        keys = held_a.keys() & held_b.keys() if cells is None else set(cells)
        named = CellSet.of(cell_set, basis, keys, dataset_hash=self.dataset_hash)

        read_a = {k: readers_a[0](held_a[k]) for k in keys & held_a.keys()}
        read_b = {k: readers_b[0](held_b[k]) for k in keys & held_b.keys()}
        shared = sorted(read_a.keys() & read_b.keys())
        scored = [k for k in shared if read_a[k] is not None and read_b[k] is not None]
        member_a = _member(a, read_a)
        member_b = _member(b, read_b)

        def absent(state: UnreadState) -> PairedReading:
            return UnreadPair(
                state=state, a=member_a, b=member_b, cell_set=named, scope=scope, instrument_id=self.instrument_id
            )

        members = (a, b)
        if unread is not None:
            return absent(unread)
        if any(m.scope is not scope for m in members):
            return absent(ReadingState.SCOPE_DIFFERS)
        if any(m.instrument_id != self.instrument_id for m in members):
            return absent(ReadingState.INSTRUMENT_DIFFERS)
        if self.dataset_hash is not None and any(
            m.dataset_hash is not None and m.dataset_hash != self.dataset_hash for m in members
        ):
            return absent(ReadingState.DATASET_DIFFERS)
        # A member holding no cell was graded under nothing, and differs from no measurand.
        if any(m.sheet and not _reads_as_filed(m.sheet.evaluator, asked) for m in members for asked in measurands):
            return absent(ReadingState.MEASURAND_DIFFERS)
        if basis is CellSetBasis.DECLARED and any(
            m.cell_set_id is not None and m.cell_set_id != named.id for m in members
        ):
            return absent(ReadingState.CELL_SET_DIFFERS)
        if a.address == b.address:
            return absent(ReadingState.SAME_INDIVIDUAL)
        if not named.size:
            # Two members sharing nothing hold no set to be empty: that is a width, not a split.
            return absent(ReadingState.UNDER_TWO_CELLS if basis is CellSetBasis.INCIDENTAL else ReadingState.NOT_HELD)
        if not member_a.n or not member_b.n:
            return absent(ReadingState.MEMBER_UNSCOREABLE)
        if len(scored) < 2:
            return absent(ReadingState.UNDER_TWO_CELLS)

        unscored = sum(
            1
            for k in shared
            if any(
                value is None and (bool(cell.grade.unscored) or not cell.facts.errored)
                for value, cell in ((read_a[k], held_a[k]), (read_b[k], held_b[k]))
            )
        )
        lifts = [
            _lift(
                measurand,
                [_owed(read_on_a(held_a[k]), measurand) for k in scored],
                [_owed(read_on_b(held_b[k]), measurand) for k in scored],
                ROUND_LIFT_SPEC,
            )
            for measurand, read_on_a, read_on_b in zip(measurands, readers_a, readers_b, strict=True)
        ]
        return ReadPair(
            a=member_a,
            b=member_b,
            cell_set=named,
            instrument_id=self.instrument_id,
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

    def over_reference(self, reference: MemberRows, arm: MemberRows) -> PairedReading:
        """*arm* (`b`) over the round's *reference* read (`a`) on the reference's cells: the ONE
        pairing a round files (`Election.vs_reference`) and potter's crown replays."""
        return self.read(
            reference,
            arm,
            cell_set=CellSetName.REFERENCE_CELLS,
            cells=[cell.key for cell in reference.sheet],
            measurands=self.measurands,
        )


def _reads_as_filed(facts: EvaluatorFacts, measurand: Measurand) -> bool:
    """*facts* reads *measurand* as it was filed: each part it reads under its closure id, and a grade measurand's
    role on the part it names."""
    if measurand.kind is MeasurandKind.GRADE and set(measurand.parts) != {
        facts.graded_parts.part(cast("RoleWord", measurand.key))
    }:
        return False
    return all(name in facts.parts and facts.parts[name].id == held for name, held in measurand.parts.items())


def grade_measurands(evaluator: Evaluator) -> list[Measurand]:
    """One per role, fitness first: a pair's headline is its first measurand."""
    return [
        Measurand(
            kind=MeasurandKind.GRADE,
            key=role,
            parts={evaluator.part(role): evaluator.role(role).id},
            binary=evaluator.role(role).binary,
            unit=evaluator.role(role).unit,
        )
        for role in get_args(RoleWord)
    ]


def as_family(readings: Sequence[PairedReading], family_id: str) -> list[PairedReading]:
    """A reading that was not read was not tested: it carries no family and counts for none."""
    lifts = iter(in_family([r.headline for r in readings if r.state is ReadingState.READ], family_id))
    return [r.model_copy(update={"headline": next(lifts)}) if r.state is ReadingState.READ else r for r in readings]


def in_family(lifts: Sequence[MeasuredLift | None], family_id: str) -> list[MeasuredLift | None]:
    tested = [lift for lift in lifts if lift is not None]
    adjusted = iter(holm_adjusted([lift.p_value for lift in tested]))
    return [
        None
        if lift is None
        else lift.model_copy(
            update={"family": TestFamily(id=family_id, n_tests=len(tested), method="holm", p_adjusted=next(adjusted))}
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
    a: Sequence[MemberRows], b: Sequence[MemberRows], *, cells: Collection[str], measurand: Measurand
) -> ArmsReading:
    """On the *cells* every replicate of both arms scored; under two of them, no lift."""

    def scored(member: MemberRows) -> dict[str, float]:
        read, held = _Reader(measurand, member.sheet), member.by_key()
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
        mean_se([hi - lo for lo, hi in zip(*means, strict=True)]),
        mean_se([y - x for x, y in pairs]),
    )


class FlippedCells[K](NamedTuple):
    """``kept`` are `a`'s hits `b` hit too; a cell both missed is none of the three."""

    gained: list[K]
    lost: list[K]
    kept: list[K]


def flipped_keys(a: CellSheet, b: CellSheet) -> FlippedCells[str]:
    """Each sheet's `hit` role part, per standing cell; a cell either does not hold is none of the three."""
    held_a, part_a, part_b = a.by_key(), a.part("hit"), b.part("hit")
    flipped = FlippedCells[str]([], [], [])
    for key, cell in b.by_key().items():
        was = _graded(part_a, held_a[key]) if key in held_a else None
        now = _graded(part_b, cell)
        if was is None or now is None:
            continue
        if now > was:
            flipped.gained.append(key)
        elif was:
            (flipped.kept if now else flipped.lost).append(key)
    return flipped


def _graded(part: str, cell: GradedCell) -> float | None:
    return cell.value(part) if cell.scored(part) else None


def _member(member: MemberRows, read: Mapping[str, float | None]) -> PairMember:
    return PairMember(
        address=member.address, n=sum(1 for value in read.values() if value is not None), bought=member.bought
    )


class _Reader:
    """*measurand* read on the cells of *sheet*: a GRADE measurand reads the part *sheet*'s knob names for its role."""

    def __init__(self, measurand: Measurand, sheet: CellSheet) -> None:
        self._expression: CompiledExpression | None = None
        self._part: str | None = None
        self._fitness = sheet.part("fitness")
        if measurand.kind is MeasurandKind.GRADE:
            if measurand.key not in get_args(RoleWord):
                raise ValueError(f"{measurand.key!r} is not a role a part is read under")
            self._part = sheet.part(cast("RoleWord", measurand.key))
        else:
            self._expression = compile_expression(measurand.key, source="paired measurand")

    def __call__(self, cell: GradedCell) -> float | None:
        if self._part is not None:
            return _graded(self._part, cell)
        assert self._expression is not None
        try:
            channels = cell_channels_of(cell.facts, cell.grade, fitness=self._fitness)
            return self._expression.number(channels, "this cell")
        except BindingAbsentError:
            # A cell lacking a name the measurand reads holds no value; a wrong text raises.
            return None


def _owed(value: float | None, measurand: Measurand) -> float:
    if value is None:
        said = f"measurand {measurand.key!r} misses a cell the headline scored"
        raise ValueError(f"{said}: it is its own reading")
    return value


def origin_floor(rows: CellSheet) -> ConstantFloor | None:
    """The origin's fitness over the constant answer on its truth cells, read only on a fitness that reads right/wrong
    as the constant's own 0/1 does (`CellSheet.reads_right`): any other scale leaves it unknown."""
    paired = truth_graded(rows)
    truth = enumerable_truth_labels(paired) if rows.reads_right else None
    if truth is None or len(paired) < 2:
        return None
    constant, fitness = constant_answer(truth), rows.part("fitness")
    measurand = Measurand(
        kind=MeasurandKind.GRADE,
        key="fitness",
        parts={fitness: rows.evaluator.role("fitness").id},
        binary=rows.evaluator.role("fitness").binary,
        unit="score",
    )
    against, own = [constant.score(c) for c in paired], [c.value(fitness) for c in paired]
    lift = _lift(measurand, against, own, ROUND_LIFT_SPEC)
    return ConstantFloor(label=constant.label, floor=constant.share, lift=lift.estimate, below=lift.side == "below")


def mean_lift(measurand: Measurand, a_values: list[float], b_values: list[float], *, pooled: bool) -> MeasuredLift:
    """Per-cell means: where one *pooled* replicates it lies between 0 and 1, so the t reads it;
    where every mean is a single cell it IS that cell, and the measurand's declaration stands."""
    if pooled:
        measurand = measurand.model_copy(update={"binary": False})
    return _lift(measurand, a_values, b_values, ROUND_LIFT_SPEC)


def _lift(measurand: Measurand, a_values: list[float], b_values: list[float], spec: EstimatorSpec) -> MeasuredLift:
    n = len(a_values)
    mean, lo, hi, p, se = paired_mean_t(b_values, a_values, alpha=spec.alpha)
    assert lo is not None and hi is not None and p is not None
    floor = p_floor(b_values, a_values)
    signed = (within_value_set(v, TWO_VALUES) if measurand.binary else v for v in (b_values, a_values))
    gained, lost = discordant_counts(*signed)
    if measurand.binary:
        # Exact McNemar on the cells that flipped, never the t: 7 gained, 1 lost is 0.070, not 0.030.
        p = min(1.0, 2.0 * sign_test_p(max(gained, lost), min(gained, lost)))
    return MeasuredLift(
        measurand=measurand,
        rate_a=sum(a_values) / n,
        rate_b=sum(b_values) / n,
        estimate=Estimate(value=mean, ci_lo=lo, ci_hi=hi, n=n, se=se, unit=measurand.unit, form="lift"),
        side=interval_side(mean, max(p, floor), spec.alpha),
        p_value=max(p, floor),
        p_floor=floor,
        flips=FlipCounts(gained=gained, lost=lost, unchanged=n - gained - lost),
        family=None,
    )
