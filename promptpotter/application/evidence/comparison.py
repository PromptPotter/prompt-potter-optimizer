import math
from collections import Counter
from collections.abc import Mapping

from pydantic import Field

from promptpotter.application.evidence.head_to_head import GuardDifference
from promptpotter.application.evidence.metric_catalogue import CUSTOM_METRIC_KEY, MetricSpec, catalogue_for
from promptpotter.application.evidence.subjects import SubjectReading
from promptpotter.application.scoring.formula.compiler import CompiledExpression
from promptpotter.application.scoring.paired import MemberRows, RoundPairs, as_family, flipped_keys, grade_measurands
from promptpotter.domain.change import Change, changes
from promptpotter.domain.cycle_paths import Subject
from promptpotter.domain.evaluator import Evaluator
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.paired_reading import CellSetName, Measurand, MeasurandKind, PairedReading, ReadingState
from promptpotter.domain.ruler import AbilityReading
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.units import MeasurandUnit, level_text
from promptpotter.shared.statistics import min_detectable_effect, rank_correlation, two_way_effect_sds

ORDER_CONFOUND_RHO = 0.9


def pair_subjects(a: MemberRows, b: MemberRows, measurand: Measurand, *, masked: bool) -> PairedReading:
    pairs = RoundPairs(path=a.address.path, instrument_id=a.instrument_id, measurands=())
    return pairs.read(a, b, cell_set=CellSetName.MEASURED_BY_BOTH, cells=None, measurands=[measurand], masked=masked)


def metric_measurand(spec: MetricSpec, compiled: CompiledExpression, evaluator: Evaluator) -> Measurand:
    """*compiled* is `resolve_metric`'s, proven against *evaluator*. It pins every part its names hold, and every part
    where it reads a part's reading (`ground_truth_rank`, whichever part filed it)."""
    kind = MeasurandKind.EXPR if spec.key == CUSTOM_METRIC_KEY else MeasurandKind.CHANNEL
    parts = {
        name: facts.id
        for name, facts in evaluator.facts.parts.items()
        if name in compiled.names or "ground_truth_rank" in compiled.names
    }
    return Measurand(kind=kind, key=spec.expression, parts=parts, binary=spec.binary, unit=spec.unit)


class PairwiseComparison(StrictModel):
    """Two points of ONE search, ``a`` the subject the read is graded by, else the older, so a lift reads over the
    origin or parent-to-descendant; a thin one says so in `state`. Two searches compare in the head-to-head alone."""

    subject_a: str
    subject_b: str
    reading: PairedReading = Field(
        description="`subject_b` over `subject_a` under the selected metric; its `family` is Holm across the table."
    )
    hit: PairedReading = Field(description="The same pair on the hit grade, whatever the metric; its `flips` net out.")
    gained: list[str] = Field(description="`Sample.key`s `subject_a` missed and `subject_b` hit.")
    lost: list[str] = Field(description="The cells `hit` counts as lost, as `Sample.key`s.")
    settings_changed: list[Change] = Field(
        description="Each setting `subject_b` runs at another value than `subject_a`; what their prompts differ in is "
        "each candidate's own `changed_from`."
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


class EvidenceVariance(StrictModel):
    """Cell + subject decomposition on shared cells; a subject SD at or below ``null_subject_scatter`` is noise."""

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


def metric_reading(
    spec: MetricSpec,
    rows: list[SubjectReading],
    available: frozenset[str],
    *,
    members: Mapping[str, MemberRows],
    measurand: Measurand,
    points: Mapping[str, OptSearchPoint],
    evaluator: Evaluator,
    units: Mapping[str, MeasurandUnit],
    graded_by: str | None,
) -> MetricReading:
    scored = [r for r in rows if r.values]
    pairs = [
        (b, a) if b.key == graded_by else (a, b)
        for i, a in enumerate(rows)
        for b in rows[i + 1 :]
        if _search(members[a.key]) == _search(members[b.key])
    ]

    def paired(a: SubjectReading, b: SubjectReading, asked: Measurand) -> PairedReading:
        masked = any(Subject.parse(r.key).samples for r in (a, b))
        return pair_subjects(members[a.key], members[b.key], asked, masked=masked)

    readings = as_family([paired(a, b, measurand) for a, b in pairs], f"pairwise:{measurand.key}")
    (hit,) = (m for m in grade_measurands(evaluator) if m.key == "hit")
    pairwise = [
        PairwiseComparison(
            subject_a=a.key,
            subject_b=b.key,
            reading=reading,
            hit=paired(a, b, hit),
            gained=(flips := flipped_keys(members[a.key].sheet, members[b.key].sheet)).gained,
            lost=flips.lost,
            settings_changed=[c for c in changes(points[b.key], points[a.key]) if c.kind == "config"],
        )
        for (a, b), reading in zip(pairs, readings, strict=True)
    ]
    return MetricReading(
        spec=spec,
        catalogue=list(catalogue_for(available, evaluator, units)),
        namespace=sorted(available),
        scored_cells=sorted(set.intersection(*(set(r.values) for r in scored))) if scored else [],
        covered_cells=sorted({c for r in rows for c in (*r.values, *r.unscorable_cells)}),
        pairwise=pairwise,
        n_tests=sum(1 for p in pairwise if p.reading.state is ReadingState.READ),
    )


def _search(member: MemberRows) -> tuple[object, ...]:
    """The campaign whose search measured it, at its whole path: a fork's rounds are its campaign's."""
    *outer, hop = member.address.path
    return *outer, hop.campaign_id


def levels_apart(rows: list[SubjectReading]) -> dict[str, GuardDifference]:
    """Why a level is not one quantity with most of *rows*', by its subject's key; one that is has none."""
    bank = Counter(r.cycle.dataset_hash for r in rows).most_common(1)[0][0]
    stamped = [r.ability for r in rows if isinstance(r.ability, AbilityReading)]
    on = Counter(a.ruler.id for a in stamped)
    scale = max(stamped, key=lambda a: on[a.ruler.id], default=None)

    def apart(row: SubjectReading) -> GuardDifference | None:
        if row.cycle.dataset_hash != bank:
            return GuardDifference.DATASET_HASH
        # Unknown, never a yes: an unstamped origin, or an unread θ, sits on no scale.
        if not isinstance(row.ability, AbilityReading) or scale is None:
            return GuardDifference.RULER_UNSTAMPED
        return None if row.ability.comparable_to(scale) else GuardDifference.RULERS_DIFFER

    return {r.key: why for r in rows if (why := apart(r)) is not None}


def variance(by_subject: dict[str, dict[str, float]], unit: MeasurandUnit) -> EvidenceVariance | None:
    if (decomposed := two_way_effect_sds(by_subject)) is None:
        return None
    cell_sd, subject_sd, residual = decomposed
    n_cells = len(set.intersection(*(set(v) for v in by_subject.values())))
    null_scatter = residual / (n_cells**0.5)
    return EvidenceVariance(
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
    # At Holm's first step were every two of the roster one family, the bar its widest gap would meet.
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


def level_vs_order(rows: list[SubjectReading]) -> float | None:
    """Run order against outcome: the ruler and caches move with the calendar, so WHEN confounds the subject.
    *rows* is already oldest-first, so the index IS the chronology."""
    levels = [r.estimate.value for r in rows if r.estimate is not None]
    if not 3 <= len(rows) == len(levels):
        return None
    return rank_correlation([float(i) for i in range(len(rows))], levels)
