import math
from collections import Counter
from collections.abc import Mapping
from typing import Literal, NamedTuple, get_args

from pydantic import Field

from promptpotter.application.evidence.metric_catalogue import CUSTOM_METRIC_KEY, MetricSpec, catalogue_for
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.application.scoring.formula.compiler import CompiledExpression
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, as_family, flipped_keys, grade_measurands
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.paired_reading import (
    CellSetName,
    Measurand,
    MeasurandKind,
    MeasurandUnit,
    PairedReading,
    ReadingState,
    level_text,
)
from promptpotter.domain.read_inputs import MEASURAND
from promptpotter.domain.ruler import AbilityReading
from promptpotter.domain.strict_model import StrictModel
from promptpotter.shared.statistics import min_detectable_effect, rank_correlation, two_way_effect_sds

_ORDER_CONFOUND_RHO = 0.9

ComparabilityReason = Literal["one_ruler", "rulers_differ", "ruler_unstamped", "datasets_differ"]


class SubjectMember(NamedTuple):
    rows: MemberRows
    masked: bool


def pair_subjects(a: SubjectMember, b: SubjectMember, measurand: Measurand) -> PairedReading:
    pairs = RoundPairs(
        path=a.rows.address.path, instrument_id=a.rows.instrument_id, dataset_hash=a.rows.dataset_hash, measurands=()
    )
    return pairs.read(
        a.rows,
        b.rows,
        cell_set=CellSetName.MEASURED_BY_BOTH,
        cells=None,
        measurands=[measurand],
        masked=a.masked or b.masked,
    )


def metric_measurand(spec: MetricSpec, compiled: CompiledExpression, evaluator: Evaluator) -> Measurand:
    """*compiled* is `resolve_metric`'s, proven against *evaluator*. It pins every part its names hold, and every part
    where it reads a part's reading (`ground_truth_rank`, whichever part filed it)."""
    kind = MeasurandKind.EXPR if spec.key == CUSTOM_METRIC_KEY else MeasurandKind.CHANNEL
    parts = {
        name: facts.id
        for name, facts in evaluator.facts.parts.items()
        if name in compiled.names or "ground_truth_rank" in compiled.names
    }
    return Measurand(
        kind=kind,
        key=spec.expression,
        parts=parts,
        binary=spec.key == MEASURAND and evaluator.role("fitness").binary,
        unit=spec.unit,
    )


class ConfigKeys(StrictModel):
    """Every configured key across two configs, in exactly one band."""

    differs: list[str] = Field(description="Both configure it, and not alike")
    one_sided: list[str] = Field(description="One alone configures it: a different pipeline, not a disagreement")
    same: list[str] = Field(description="Both configure it alike")

    @classmethod
    def of(cls, a: Mapping[str, str], b: Mapping[str, str]) -> ConfigKeys:
        bands = cls(differs=[], one_sided=[], same=[])
        for key in sorted({*a, *b}):
            band = (
                bands.one_sided if key not in a or key not in b else bands.differs if a[key] != b[key] else bands.same
            )
            band.append(key)
        return bands


class PairwiseComparison(StrictModel):
    """One roster pair, ``a`` the subject the read is graded by, else the older, so a lift reads over the origin or
    parent-to-descendant; a thin one says so in `state`."""

    subject_a: str
    subject_b: str
    reading: PairedReading = Field(
        description="`subject_b` over `subject_a` under the selected metric; its `family` is Holm across the table."
    )
    hit: PairedReading = Field(description="The same pair on the hit grade, whatever the metric; its `flips` net out.")
    gained: list[str] = Field(description="`Sample.key`s `subject_a` missed and `subject_b` hit.")
    lost: list[str] = Field(description="The cells `hit` counts as lost, as `Sample.key`s.")
    config_keys: ConfigKeys | None = Field(
        description="What the pair's two configs set apart; null where config was not asked or either recorded none."
    )


class MetricReading(StrictModel):
    """The selection under ONE metric, echoed with its catalogue so a stale render never mislabels new bars."""

    spec: MetricSpec
    catalogue: list[MetricSpec]
    namespace: list[str]
    scored_cells: list[str]
    covered_cells: list[str]
    pairwise: list[PairwiseComparison]
    n_tests: int


class Comparability(StrictModel):
    """Whether the selection's ABSOLUTE levels are one quantity, and why; ``verdict`` None is UNKNOWN, never True."""

    verdict: bool | None
    reason: ComparabilityReason
    note: str
    roster_note: str | None


class EvidenceVariance(StrictModel):
    """Cell + subject decomposition on shared cells; a subject SD at or below ``null_subject_scatter`` is noise."""

    cell_effect_sd: float
    subject_effect_sd: float
    residual_sd: float
    # Built: each SD in the evidence's measurand unit, which lives on the read, not here.
    cell_effect_sd_text: str
    subject_effect_sd_text: str
    residual_sd_text: str
    null_subject_scatter: float
    subject_sd_below_noise: bool
    n_cells: int
    n_subjects: int


class EvidencePower(StrictModel):
    """What the instrument resolves at its width; ``cells_for_largest_gap`` prices resolving the roster's widest gap."""

    paired_se: float
    min_detectable_effect: float
    largest_subject_gap: float
    cells_per_subject: int
    cells_for_largest_gap: int | None


class ArmReplicate(StrictModel):
    """One arm's campaigns on one bank and models; ``level_spread`` is noise only at ``n_instruments == 1``."""

    arm_id: str
    campaign_ids: list[str]
    level_spread: float
    n_instruments: int


class OrderConfound(StrictModel):
    """Run order against outcome: the ruler and caches move with the calendar, so WHEN confounds the subject."""

    level_vs_order: float | None
    order_confounded: bool


def metric_reading(
    spec: MetricSpec,
    rows: list[SubjectReading],
    available: frozenset[str],
    *,
    members: Mapping[str, SubjectMember],
    measurand: Measurand,
    evaluator: Evaluator,
    graded_by: str | None,
) -> MetricReading:
    scored = [r for r in rows if r.values]
    pairwise = _pairwise(rows, members, measurand, evaluator, graded_by)
    return MetricReading(
        spec=spec,
        catalogue=list(catalogue_for(available, evaluator.part("fitness"))),
        namespace=sorted(available),
        scored_cells=sorted(set.intersection(*(set(r.values) for r in scored))) if scored else [],
        covered_cells=sorted({c for r in rows for c in (*r.values, *r.unscorable_cells)}),
        pairwise=pairwise,
        n_tests=sum(1 for p in pairwise if p.reading.state is ReadingState.READ),
    )


def _pairwise(
    rows: list[SubjectReading],
    members: Mapping[str, SubjectMember],
    measurand: Measurand,
    evaluator: Evaluator,
    graded_by: str | None,
) -> list[PairwiseComparison]:
    pairs = [(b, a) if b.key == graded_by else (a, b) for i, a in enumerate(rows) for b in rows[i + 1 :]]
    readings = as_family(
        [pair_subjects(members[a.key], members[b.key], measurand) for a, b in pairs], f"pairwise:{measurand.key}"
    )
    (hit,) = (m for m in grade_measurands(evaluator) if m.key == "hit")
    return [
        PairwiseComparison(
            subject_a=a.key,
            subject_b=b.key,
            reading=reading,
            hit=pair_subjects(members[a.key], members[b.key], hit),
            gained=(flips := flipped_keys(members[a.key].rows.sheet, members[b.key].rows.sheet)).gained,
            lost=flips.lost,
            config_keys=None if not (a.config and b.config) else ConfigKeys.of(a.config, b.config),
        )
        for (a, b), reading in zip(pairs, readings, strict=True)
    ]


class _RowVerdict(NamedTuple):
    comparable: bool | None
    reason: ComparabilityReason
    note: str


def _row_verdicts(rows: list[SubjectReading]) -> list[_RowVerdict]:
    if not rows:
        return []
    majority_bank = Counter(r.cycle.dataset_hash for r in rows).most_common(1)[0][0]
    majority_name = next(r.cycle.dataset_name for r in rows if r.cycle.dataset_hash == majority_bank)
    stamped = [r.ability for r in rows if isinstance(r.ability, AbilityReading)]
    majority_id = Counter(a.ruler.id for a in stamped).most_common(1)[0][0] if stamped else None
    majority = next((a for a in stamped if a.ruler.id == majority_id), None)

    def verdict(row: SubjectReading) -> _RowVerdict:
        if row.cycle.dataset_hash != majority_bank:
            return _RowVerdict(
                False,
                "datasets_differ",
                f"Measured on {row.cycle.dataset_name or 'another dataset'}, while the rest of this "
                f"selection is on {majority_name or 'a different one'} — they share no "
                f"question, so nothing here pairs and only its own level is readable.",
            )
        # Unknown, never a yes: an unstamped origin, or an unread θ, sits on no scale.
        if not isinstance(row.ability, AbilityReading) or majority is None:
            return _RowVerdict(None, "ruler_unstamped", "")
        if not row.ability.comparable_to(majority):
            return _RowVerdict(
                False,
                "rulers_differ",
                "Read on a cold ruler, or another than the rest of this selection — its cells "
                "still pair where they overlap, its absolute level is on another scale.",
            )
        return _RowVerdict(True, "one_ruler", "")

    return [verdict(r) for r in rows]


def stamp_comparable(rows: list[SubjectReading]) -> list[SubjectReading]:
    return [
        r.model_copy(update={"comparable": v.comparable, "comparable_note": v.note})
        for r, v in zip(rows, _row_verdicts(rows), strict=True)
    ]


def replicates(rows: list[SubjectReading], campaign_of: Mapping[str, str]) -> list[ArmReplicate]:
    by_arm: dict[tuple[str, str, tuple[tuple[str, str], ...]], list[SubjectReading]] = {}
    for row in rows:
        if row.kind == "campaign":
            ran = (row.cycle.arm_id, row.cycle.dataset_hash, tuple(sorted(row.models.items())))
            by_arm.setdefault(ran, []).append(row)
    return [
        ArmReplicate(
            arm_id=arm,
            campaign_ids=[campaign_of[r.key] for r in same],
            level_spread=max(levels) - min(levels),
            n_instruments=len({r.cycle.instrument_id for r in same}),
        )
        for (arm, _, _), same in sorted(by_arm.items())
        if len(levels := [r.estimate.value for r in same if r.estimate is not None]) > 1
    ]


# In PRECEDENCE order: the first reason any row carries is the selection's.
_SELECTION_VERDICT: dict[ComparabilityReason, tuple[bool | None, str]] = {
    "datasets_differ": (
        False,
        "Comparability NO — this selection spans several datasets, which measure different things. The values are not "
        "one quantity and no pairing rescues them; the roster and spend still compare, the numbers do not.",
    ),
    "ruler_unstamped": (
        None,
        "Comparability UNKNOWN — at least one subject carries no level on a δ ruler, which is not "
        "the same as yes. Absolute levels above may sit on different δ scales: pair on cells, "
        "do not read the value column across campaigns.",
    ),
    "rulers_differ": (
        False,
        "Comparability NO — these subjects' levels were read on different δ rulers, so their "
        "absolute values are not one quantity. Only within-ruler comparisons hold.",
    ),
    "one_ruler": (
        True,
        "Comparability YES — these subjects' levels were read on one δ ruler, so their values are directly comparable.",
    ),
}
assert set(_SELECTION_VERDICT) == set(get_args(ComparabilityReason))


def comparability(rows: list[SubjectReading]) -> Comparability:
    verdicts = _row_verdicts(rows)
    carried = {v.reason for v in verdicts}
    notes = {v.note for v in verdicts}
    # An empty selection is UNKNOWN, never a yes.
    reason: ComparabilityReason = next((c for c in _SELECTION_VERDICT if c in carried), "ruler_unstamped")
    verdict, note = _SELECTION_VERDICT[reason]
    return Comparability(
        verdict=verdict,
        reason=reason,
        note=note,
        roster_note=(next(iter(notes)) if len(notes) == 1 and all(v.comparable is False for v in verdicts) else None),
    )


def variance(by_subject: dict[str, dict[str, float]], unit: MeasurandUnit) -> EvidenceVariance | None:
    if (decomposed := two_way_effect_sds(by_subject)) is None:
        return None
    cell_sd, subject_sd, residual = decomposed
    n_cells = len(set.intersection(*(set(v) for v in by_subject.values())))
    null_scatter = residual / (n_cells**0.5)
    return EvidenceVariance(
        cell_effect_sd=cell_sd,
        subject_effect_sd=subject_sd,
        residual_sd=residual,
        cell_effect_sd_text=level_text(cell_sd, unit),
        subject_effect_sd_text=level_text(subject_sd, unit),
        residual_sd_text=level_text(residual, unit),
        null_subject_scatter=null_scatter,
        subject_sd_below_noise=subject_sd <= null_scatter,
        n_cells=n_cells,
        n_subjects=len(by_subject),
    )


def power(decomposition: EvidenceVariance | None, rows: list[SubjectReading]) -> EvidencePower | None:
    """Pairing removes the cell effect and leaves the residual on both arms: SE = residual * sqrt(2 / cells)."""
    levels = [r.estimate.value for r in rows if r.estimate is not None]
    if decomposition is None or len(levels) < 2 or decomposition.n_cells < 1:
        return None
    se = decomposition.residual_sd * (2.0 / decomposition.n_cells) ** 0.5
    # At Holm's first step, the bar the family's widest pair meets.
    mde = min_detectable_effect(se, alpha=0.05 / math.comb(len(rows), 2))

    gap = max(levels) - min(levels)
    # Same k the MDE used, re-solved for the cell count: n = 2 * (k * residual / gap)^2.
    needed = math.ceil(2.0 * ((mde / se) * decomposition.residual_sd / gap) ** 2) if gap > 0.0 and se > 0.0 else None
    return EvidencePower(
        paired_se=se,
        min_detectable_effect=mde,
        largest_subject_gap=gap,
        cells_per_subject=decomposition.n_cells,
        cells_for_largest_gap=needed,
    )


def order_confound(rows: list[SubjectReading]) -> OrderConfound | None:
    """*rows* is already oldest-first, so the index IS the chronology."""
    if len(rows) < 3:
        return None
    levels = [r.estimate.value for r in rows if r.estimate is not None]
    level_rho = rank_correlation([float(i) for i in range(len(rows))], levels) if len(levels) == len(rows) else None
    return OrderConfound(
        level_vs_order=level_rho, order_confounded=level_rho is not None and abs(level_rho) >= _ORDER_CONFOUND_RHO
    )
