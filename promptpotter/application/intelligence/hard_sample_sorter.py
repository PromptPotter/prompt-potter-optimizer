"""It fits nothing: a δ here is the ruler's, a θ the frontier's, read on it."""

from collections.abc import Collection, Mapping, Sequence

from promptpotter.application.intelligence.adaptive_queue_mechanism import pick_value
from promptpotter.application.intelligence.rasch import Observation
from promptpotter.domain.cell_rows import HardSampleOrder, HardSamples, SampleDifficulty
from promptpotter.domain.ruler import AbilityReading, DeltaRuler, RulerLack, RulerStanding, UnreadAbility


def build_hard_samples(
    observations: Sequence[Observation],
    ruler: DeltaRuler | RulerLack,
    *,
    frontier: AbilityReading | UnreadAbility | None,
    slots: Mapping[str, int],
) -> HardSamples:
    """*slots* places each ``Sample.key`` at its row in the dataset served: a cell no row holds is not drawn. A pick
    score is a guess at what one more answer tells, so it stands under any caveat of *frontier*'s θ."""
    theta = frontier if isinstance(frontier, AbilityReading) else None
    standing = RulerStanding.of(ruler)
    fitted = ruler if isinstance(ruler, DeltaRuler) else None
    carried = {} if fitted is None else {k: (d, fitted.delta_se[k]) for k, d in fitted.delta.items() if k in slots}
    measured = {o.key for o in observations if o.key in slots}

    def difficulty(key: str) -> SampleDifficulty:
        pick: float | None = None
        if fitted is None or key not in carried:
            return SampleDifficulty.on(standing, None, pick_score=pick)
        delta, se = carried[key]
        if theta is not None:
            mu, mu_se = theta.theta, theta.se
            var = fitted.sigma_theta * fitted.sigma_theta
            pick = pick_value(mu, var, mu, mu_se * mu_se, delta, se)
        return SampleDifficulty.on(standing, (delta, se), pick_score=pick)

    def rank(key: str) -> tuple[int, float, int]:
        return (0, -carried[key][0], slots[key]) if key in carried else (1, 0.0, slots[key])

    candidate_order = sorted({o.candidate_id for o in observations})
    held = sorted({*carried, *measured}, key=slots.__getitem__)
    return HardSamples(
        ruler=standing,
        frontier=frontier,
        candidate_order=candidate_order,
        positions={key: slots[key] for key in held},
        ranked_keys=sorted(measured, key=rank),
        samples={key: difficulty(key) for key in held},
        cells=[(o.candidate_id, o.key, o.response) for o in observations if o.key in slots],
    )


def rank_hard_samples(
    view: HardSamples, rows: Mapping[str, int], *, measured: Collection[str], order: HardSampleOrder
) -> tuple[HardSampleOrder, list[str]]:
    """*rows* places each sample key to rank at its row, which breaks every tie."""
    picks = {k: on.pick_score for k, on in view.samples.items() if on.pick_score is not None}
    deltas = {k: on.delta for k, on in view.samples.items() if on.delta is not None}
    resolved: HardSampleOrder = order if picks else "difficulty"
    keys = picks if resolved == "info_gain" else deltas

    # An unmeasured sample carries a δ it never earned in this scope, so it trails by row.
    def rank(key: str) -> tuple[int, float, int]:
        if key not in measured:
            return (2, 0.0, rows[key])
        return (0, -keys[key], rows[key]) if key in keys else (1, 0.0, rows[key])

    return resolved, sorted(rows, key=rank)
