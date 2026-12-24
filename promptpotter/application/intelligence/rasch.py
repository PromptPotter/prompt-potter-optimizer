from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any, NamedTuple, cast

import numpy as np
from numpy.typing import NDArray

from promptpotter.domain.bank import Sample
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import CalibrationModel, DeltaRuler, Ruler, anchor_id_of, ruler_entry
from promptpotter.domain.scoring import CellSheet
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.statistics import logistic


class Observation(NamedTuple):
    """``response`` is the GRADED composite on its range, never a binarized hit; ``key`` is what the cell IS."""

    candidate_id: str
    key: str
    response: float


def responses_of(sheet: CellSheet) -> dict[str, float]:
    """The `composite` role's part on each cell holding it, never `fitness`'s: the one place a formula's cost term
    reaches the election. Read on its derived range, so a response lies in [0, 1]."""
    if not (held := sheet.column("composite")):
        return {}
    facts = sheet.evaluator.role("composite")
    assert facts.lo is not None and facts.hi is not None, "a composite with no range compiles to no evaluator"
    return {key: (value - facts.lo) / (facts.hi - facts.lo) for key, value in held.items()}


def responses_binary(sheet: CellSheet) -> bool:
    """Whether `responses_of` reads 0/1 on *sheet*: its evaluator's declaration, never the values."""
    return sheet.evaluator.role("composite").binary


_INIT_SIGMA_THETA = 1.5
_INIT_SIGMA_DELTA = 2.0

# Weak inverse-gamma hyperprior on each variance: stops σ → 0 under sparse data.
_EB_NU0 = 1.0
_EB_S0_SQ = 1.0
assert _EB_NU0 > 0 and _EB_S0_SQ > 0, "a zero prior lets a θ SE reach 0, and every gate fires"

# Where p saturates, an unbounded step jumps into the opposite saturation, hardest on the arms furthest above centre.
_MAX_NEWTON_STEP = 1.0
_TOL = 1e-4
_MAX_ITER = {False: 50, True: 100}  # by whether a is free (2PL)
_EB_MAX_ITER, _EB_TOL = 20, 1e-3
# log(aₛ) ~ N(0, σ_a²): collapses 2PL to 1PL absent evidence and identifies a against θ/δ spread.
_SIGMA_LOG_A = 0.5
_LOG_A_CLIP = 3.0
_GRADUATE_MARGIN, _N_FOLDS = 0.01, 5


def _newton_step(
    grad: NDArray[np.floating[Any]] | float, info: NDArray[np.floating[Any]] | float
) -> NDArray[np.floating[Any]]:
    return np.clip(grad / np.maximum(info, 1e-9), -_MAX_NEWTON_STEP, _MAX_NEWTON_STEP)


@dataclass
class RaschPosterior:
    """MAP + Laplace SE of a hierarchical Rasch fit; ``mean(theta) == 0``, ``sigma_*``/``mu_delta`` EB-estimated."""

    theta: dict[str, float]
    theta_se: dict[str, float]
    delta: dict[str, float]
    delta_se: dict[str, float]
    converged: bool = False
    sigma_theta: float = _INIT_SIGMA_THETA
    sigma_delta: float = _INIT_SIGMA_DELTA
    mu_delta: float = 0.0
    # Empty under 1PL (a ≡ 1).
    discrimination: dict[str, float] = field(default_factory=dict)

    def anchored(self, calibration_model: CalibrationModel) -> DeltaRuler:
        """Carries the fit's priors, lest an extension bend the scale; the anchor id is stamped once, here."""
        return DeltaRuler(
            delta=dict(self.delta),
            delta_se=dict(self.delta_se),
            discrimination={key: a for key, a in self.discrimination.items() if a != 1.0},
            mu_delta=self.mu_delta,
            sigma_delta=self.sigma_delta,
            sigma_theta=self.sigma_theta,
            calibration_model=calibration_model,
            anchor_id=anchor_id_of(self.delta, self.mu_delta, self.sigma_delta, calibration_model),
        )


class _Fit(NamedTuple):
    theta: NDArray[np.float64]
    delta: NDArray[np.float64]
    a: NDArray[np.float64]
    se_theta: NDArray[np.float64]
    se_delta: NDArray[np.float64]
    converged: bool


def _map_fit(
    rows: NDArray[np.int64],
    cols: NDArray[np.int64],
    responses: NDArray[np.float64],
    theta: NDArray[np.float64],
    delta: NDArray[np.float64],
    sigmas: tuple[float, float, float],
    *,
    free_a: bool,
) -> _Fit:
    """One MAP loop for both models: 1PL is 2PL with log(a) pinned at 0, where every a-weight is an
    exact 1.0, so the two share each float step. *sigmas* is (σ_θ, σ_δ, μ_δ)."""
    sigma_theta, sigma_delta, mu_delta = sigmas
    n_c, n_s = len(theta), len(delta)
    log_a = np.zeros(n_s)
    inv_var_theta = 1.0 / (sigma_theta * sigma_theta)
    inv_var_delta = 1.0 / (sigma_delta * sigma_delta)
    inv_var_a = 1.0 / (_SIGMA_LOG_A * _SIGMA_LOG_A)

    converged = False
    for _ in range(_MAX_ITER[free_a]):
        old_theta, old_delta, old_log_a = theta.copy(), delta.copy(), log_a.copy()
        a = np.exp(log_a)

        p = logistic(a[cols] * (theta[rows] - delta[cols]))
        grad_t = np.bincount(rows, weights=a[cols] * (responses - p), minlength=n_c) - inv_var_theta * theta
        info_t = np.bincount(rows, weights=a[cols] ** 2 * p * (1 - p), minlength=n_c) + inv_var_theta
        theta = theta + _newton_step(grad_t, info_t)

        p = logistic(a[cols] * (theta[rows] - delta[cols]))
        grad_d = -np.bincount(cols, weights=a[cols] * (responses - p), minlength=n_s) - inv_var_delta * (
            delta - mu_delta
        )
        info_d = np.bincount(cols, weights=a[cols] ** 2 * p * (1 - p), minlength=n_s) + inv_var_delta
        delta = delta + _newton_step(grad_d, info_d)

        if free_a:
            eta = a[cols] * (theta[rows] - delta[cols])
            p = logistic(eta)
            grad_la = np.bincount(cols, weights=(responses - p) * eta, minlength=n_s) - inv_var_a * log_a
            info_la = np.bincount(cols, weights=p * (1 - p) * eta * eta, minlength=n_s) + inv_var_a
            log_a = np.clip(log_a + _newton_step(grad_la, info_la), -_LOG_A_CLIP, _LOG_A_CLIP)

        shift = float(theta.mean())
        theta -= shift
        delta -= shift

        if (
            max(
                float(np.max(np.abs(theta - old_theta))) if n_c else 0.0,
                float(np.max(np.abs(delta - old_delta))) if n_s else 0.0,
                float(np.max(np.abs(log_a - old_log_a))) if n_s else 0.0,
            )
            < _TOL
        ):
            converged = True
            break

    a = np.exp(log_a)
    p = logistic(a[cols] * (theta[rows] - delta[cols]))
    w = a[cols] ** 2 * (p * (1.0 - p))
    info_t = np.bincount(rows, weights=w, minlength=n_c) + inv_var_theta
    info_d = np.bincount(cols, weights=w, minlength=n_s) + inv_var_delta
    se_theta = 1.0 / np.sqrt(np.maximum(info_t, 1e-9))
    se_delta = 1.0 / np.sqrt(np.maximum(info_d, 1e-9))
    return _Fit(theta, delta, a, se_theta, se_delta, converged)


def fit_rasch(observations: Sequence[Observation], *, binary: bool, free_a: bool = False) -> RaschPosterior:
    """The 1PL fit with its empirical-Bayes priors; *free_a* then frees a from that fit. *binary* as `fit_theta`'s: a
    graded arm's θ SE is scaled by its own residuals' dispersion, on the freedom the δ fit on them leaves."""
    if not observations:
        return RaschPosterior(theta={}, theta_se={}, delta={}, delta_se={})
    candidate_ids = sorted({o.candidate_id for o in observations})
    keys = sorted({o.key for o in observations})
    c_idx = {cid: i for i, cid in enumerate(candidate_ids)}
    s_idx = {key: j for j, key in enumerate(keys)}
    n_c, n_s = len(candidate_ids), len(keys)
    design = (
        np.fromiter((c_idx[o.candidate_id] for o in observations), dtype=np.int64),
        np.fromiter((s_idx[o.key] for o in observations), dtype=np.int64),
        np.fromiter((o.response for o in observations), dtype=np.float64),
    )

    sigmas = (_INIT_SIGMA_THETA, _INIT_SIGMA_DELTA, 0.0)
    for _ in range(_EB_MAX_ITER):
        f = _map_fit(*design, np.zeros(n_c), np.full(n_s, sigmas[2]), sigmas, free_a=False)
        new_mu_delta = float(f.delta.mean())
        new_var_theta = (float(np.sum(f.theta * f.theta + f.se_theta * f.se_theta)) + _EB_NU0 * _EB_S0_SQ) / (
            n_c + _EB_NU0
        )
        d_centered = f.delta - new_mu_delta
        new_var_delta = (float(np.sum(d_centered * d_centered + f.se_delta * f.se_delta)) + _EB_NU0 * _EB_S0_SQ) / (
            n_s + _EB_NU0
        )
        new = (float(np.sqrt(new_var_theta)), float(np.sqrt(new_var_delta)), new_mu_delta)
        change = max(abs(n - o) for n, o in zip(new, sigmas, strict=True))
        sigmas = new
        if change < _EB_TOL:
            break

    f = _map_fit(*design, np.zeros(n_c), np.full(n_s, sigmas[2]), sigmas, free_a=False)
    if free_a:
        f = _map_fit(*design, f.theta, f.delta, sigmas, free_a=True)
    se_theta = f.se_theta
    if not binary:
        rows, cols, y = design
        p = logistic(f.a[cols] * (f.theta[rows] - f.delta[cols]))
        free = 1.0 - f.a[cols] ** 2 * p * (1.0 - p) * f.se_delta[cols] ** 2
        arms = [rows == i for i in range(n_c)]
        phi = [_dispersion(y[own], p[own], dof=max(float(free[own].sum()) - 1.0, 0.0)) for own in arms]
        se_theta = se_theta * np.sqrt(phi)
    return RaschPosterior(
        theta=dict(zip(candidate_ids, f.theta.tolist(), strict=True)),
        theta_se=dict(zip(candidate_ids, se_theta.tolist(), strict=True)),
        delta=dict(zip(keys, f.delta.tolist(), strict=True)),
        delta_se=dict(zip(keys, f.se_delta.tolist(), strict=True)),
        converged=f.converged,
        sigma_theta=sigmas[0],
        sigma_delta=sigmas[1],
        mu_delta=sigmas[2],
        discrimination=dict(zip(keys, f.a.tolist(), strict=True)) if free_a else {},
    )


def fit_theta(responses: Mapping[str, float], delta: Ruler | None, *, binary: bool) -> tuple[float, float] | None:
    """``delta=None`` is the cold ruler (θ = logit-fitness); a cell off a live ruler enters no fit, never at δ=0.
    Prior N(0, 1.5²). *binary*: the evaluator declares the responses 0/1 (`responses_binary`)."""
    graded = _cell_parameters(responses.keys(), delta)
    rows = [(*graded[key], y) for key, y in responses.items() if key in graded]
    if not rows:
        return None
    inv_var = 1.0 / (_INIT_SIGMA_THETA * _INIT_SIGMA_THETA)
    d_arr = np.fromiter((d for d, _, _ in rows), dtype=np.float64)
    a_arr = np.fromiter((a for _, a, _ in rows), dtype=np.float64)
    h_arr = np.fromiter((y for _, _, y in rows), dtype=np.float64)
    theta = 0.0
    for _ in range(50):
        p = logistic(a_arr * (theta - d_arr))
        grad = float(np.sum(a_arr * (h_arr - p))) - inv_var * theta
        info = float(np.sum(a_arr * a_arr * p * (1.0 - p))) + inv_var
        step = float(_newton_step(grad, info))
        theta += step
        if abs(step) < _TOL:
            break
    p = logistic(a_arr * (theta - d_arr))
    info = float(np.sum(a_arr * a_arr * p * (1.0 - p))) + inv_var
    # Never a pooled φ̄: that makes an arm's SE depend on which arms shared its round.
    # A declared Bernoulli's variance IS p(1−p): φ = 1, never read off how close the values sit to 0/1.
    phi = 1.0 if binary else _dispersion(h_arr, p, dof=max(len(rows) - 1, 1))
    return theta, float(np.sqrt(phi) / np.sqrt(max(info, 1e-9)))


def _dispersion(y: NDArray[np.floating[Any]], p: NDArray[np.floating[Any]], *, dof: float) -> float:
    """Pearson φ of a graded response, shrunk toward 1."""
    misfit = float(np.sum((y - p) ** 2 / np.clip(p * (1.0 - p), 1e-6, None)))
    return (misfit + _EB_NU0 * _EB_S0_SQ) / (dof + _EB_NU0)


def _cell_parameters(keys: Collection[str], delta: Ruler | None) -> dict[str, tuple[float, float]]:
    if delta is None:
        return dict.fromkeys(keys, (0.0, 1.0))
    return {key: ruler_entry(delta[key]) for key in keys if key in delta}


def expected_score_gain(theta: float, move: float, keys: Collection[str], delta: Ruler | None) -> float:
    """Expected extra score over *keys* were θ to rise by *move*; a cell off the ruler adds none."""
    params = _cell_parameters(keys, delta)
    if not params:
        return 0.0
    d, a = (np.array([p[k] for p in params.values()], dtype=np.float64) for k in (0, 1))
    return float(np.sum(logistic(a * (theta + move - d)) - logistic(a * (theta - d))))


def expected_information(theta: float, keys: Collection[str], delta: Ruler | None) -> float:
    """Fisher information about θ that one answer on each of *keys* carries; a cell off the ruler adds none."""
    params = _cell_parameters(keys, delta)
    if not params:
        return 0.0
    d, a = (np.array([p[k] for p in params.values()], dtype=np.float64) for k in (0, 1))
    p = logistic(a * (theta - d))
    return float(np.sum(a * a * p * (1.0 - p)))


def most_informative(rows: Sequence[Sample], thetas: Collection[float], ruler: DeltaRuler | None) -> list[Sample]:
    """*rows* by the information an answer at each of *thetas* carries, summed, most first; a tie
    keeps *rows*' order, so a cold ruler, which tells every row alike, keeps it whole."""
    entries = None if ruler is None else ruler.entries()
    info = {key: sum(expected_information(theta, (key,), entries) for theta in thetas) for key in {s.key for s in rows}}
    return sorted(rows, key=lambda s: -info[s.key])


# θ draws per field member, enough that a p_best near ε reads the same across seeds.
_DRAWS = 4000


def p_best_shares[K: str](
    responses: Mapping[K, Mapping[str, float]], seed: int, *, binary: bool
) -> tuple[dict[K, float], dict[K, NDArray[np.float64]], RaschPosterior]:
    """Each member's posterior probability of being the field's best, each read on the cells it answered (by key, on
    its range): one hierarchical Rasch fit of the field, θ and δ together, so a cell a member never answered is no
    hole, and a Monte Carlo over its θ draws, seeded by *seed* (the count of cells read) so a replay draws the same.
    The shares sum to 1; the draws and the fit ride beside them, read and never written: one decision asks twice of
    one field (the race's fit, then the `p_best` row its text calls), so the last field's read is held."""
    observations = tuple(Observation(key, cell, y) for key, held in responses.items() for cell, y in held.items())
    read = _field_read(observations, seed, binary)
    return cast("tuple[dict[K, float], dict[K, NDArray[np.float64]], RaschPosterior]", read)


@lru_cache(maxsize=1)
def _field_read(
    observations: tuple[Observation, ...], seed: int, binary: bool
) -> tuple[dict[str, float], dict[str, NDArray[np.float64]], RaschPosterior]:
    fit = fit_rasch(observations, binary=binary)
    if not fit.theta:
        return {}, {}, fit
    rng = np.random.default_rng(seed)
    # In the fit's order (its sorted ids), the order the draws are seeded in.
    draws = {key: rng.normal(fit.theta[key], fit.theta_se[key], _DRAWS) for key in fit.theta}
    best = np.argmax(np.vstack(list(draws.values())), axis=0)
    shares = np.bincount(best, minlength=len(draws)) / _DRAWS
    return dict(zip(draws, map(float, shares), strict=True)), draws, fit


def theta_on_ruler(fit: RaschPosterior, ruler: DeltaRuler | None) -> dict[str, float]:
    """*fit*'s θ on *ruler*'s scale: shifted by the mean gap between the two δ of every cell the fit
    read that the ruler carries; where it carries none (a cold ruler among them), the fit's own scale."""
    gaps = [] if ruler is None else [ruler.delta[key] - d for key, d in fit.delta.items() if key in ruler.delta]
    if not gaps:
        return dict(fit.theta)
    shift = float(np.mean(gaps))
    return {key: theta + shift for key, theta in fit.theta.items()}


def _logp(y: float, theta: float, delta: float, a: float) -> float:
    p = min(max(float(logistic(a * (theta - delta))), 1e-9), 1.0 - 1e-9)
    return float(y * np.log(p) + (1.0 - y) * np.log(1.0 - p))


def _loglik(observations: list[Observation], post: RaschPosterior) -> float:
    return sum(
        _logp(o.response, post.theta[o.candidate_id], post.delta[o.key], post.discrimination.get(o.key, 1.0))
        for o in observations
    )


def _fold_of(o: Observation) -> int:
    """Hashed on the observation's identity, never its position: stride folds follow walk order."""
    return int(stable_hash([o.candidate_id, o.key]), 16) % _N_FOLDS


def _cv_loglik(observations: list[Observation]) -> tuple[float, float] | None:
    if len(observations) < _N_FOLDS * 4:
        return None
    folds: list[list[Observation]] = [[] for _ in range(_N_FOLDS)]
    for o in observations:
        folds[_fold_of(o)].append(o)
    ll_1, ll_2, n_eval = 0.0, 0.0, 0
    for k, test in enumerate(folds):
        train = [o for j, f in enumerate(folds) if j != k for o in f]
        if not test or not train:
            continue
        f1, f2 = fit_rasch(train, binary=True), fit_rasch(train, binary=True, free_a=True)
        for o in test:
            if o.candidate_id not in f1.theta or o.key not in f1.delta:
                continue
            ll_1 += _logp(o.response, f1.theta[o.candidate_id], f1.delta[o.key], 1.0)
            ll_2 += _logp(o.response, f2.theta[o.candidate_id], f2.delta[o.key], f2.discrimination[o.key])
            n_eval += 1
    return None if n_eval == 0 else (ll_1, ll_2)


def graduate_ruler_model(observations: list[Observation]) -> tuple[CalibrationModel, RaschPosterior]:
    # A ruler keeps δ and no θ SE, the one figure `binary` moves.
    base = fit_rasch(observations, binary=True)
    if len(base.delta) < 2:
        return "1PL", base
    full_2pl = fit_rasch(observations, binary=True, free_a=True)
    n_obs, n_s = len(observations), len(full_2pl.delta)
    bic_gain = 2.0 * (_loglik(observations, full_2pl) - _loglik(observations, base))
    if bic_gain <= n_s * float(np.log(max(n_obs, 2))):
        return "1PL", base
    cv = _cv_loglik(observations)
    if cv is not None and (cv[1] - cv[0]) > _GRADUATE_MARGIN * max(n_obs // _N_FOLDS, 1):
        return "2PL", full_2pl
    return "1PL", base


def observations_from_results(sheets_by_id: Mapping[str, CellSheet]) -> list[Observation]:
    return [
        Observation(candidate_id=cid, key=key, response=response)
        for cid, sheet in sheets_by_id.items()
        for key, response in responses_of(sheet).items()
    ]


def build_observations(rounds: Sequence[Round]) -> list[Observation]:
    return [o for rr in rounds for o in observations_from_results({key: rr.rows(key) for key in rr.proposed})]
