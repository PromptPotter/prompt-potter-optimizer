"""What the ruler rules share: an arm anchored on a known scale."""

from promptpotter.application.intelligence.rasch import RaschPosterior
from promptpotter.domain.ruler import DeltaRuler


def _anchored(delta: dict[str, float], *, mu: float = 0.0) -> DeltaRuler:
    fit = RaschPosterior(theta={}, theta_se={}, delta=delta, delta_se=dict.fromkeys(delta, 0.5), mu_delta=mu)
    return fit.anchored("1PL")
