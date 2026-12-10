"""Rules of the Rasch estimator (`intelligence/rasch.py`): the θ an arm's cells read, on the scale
they were drawn on."""

from typing import Any

import numpy as np
from factories import measurement, scorer_of

from promptpotter.application.bench.difficulty import JudgingRuler
from promptpotter.application.intelligence.rasch import Observation, fit_rasch, fit_theta, graduate_ruler_model
from promptpotter.domain.ruler import RulerScope, RulerStamp
from rules.ruler_values import _anchored


def _synth(
    theta: dict[str, float],
    delta: dict[str, float],
    *,
    n_per_pair: int,
    rng: np.random.Generator,
    disc: dict[str, float] | None = None,
) -> list[Observation]:
    obs: list[Observation] = []
    for cid, t in theta.items():
        for key, d in delta.items():
            p = 1.0 / (1.0 + np.exp(-(1.0 if disc is None else disc[key]) * (t - d)))
            obs.extend(Observation(cid, key, float(rng.random() < p)) for _ in range(n_per_pair))
    return obs


def test_the_estimator_recovers_the_scale_its_data_was_drawn_on() -> None:
    theta_true = {"strong": 1.5, "mid": 0.0, "weak": -1.5}
    delta_true = {"1": -1.0, "2": 0.0, "3": 1.0, "4": 2.0}
    posterior = fit_rasch(_synth(theta_true, delta_true, n_per_pair=80, rng=np.random.default_rng(42)))
    assert posterior.converged, "the joint fit stopped short of its root"
    assert abs(sum(posterior.theta.values()) / len(posterior.theta)) < 1e-6, "θ is mean-centred"
    # 0.5 logits is the noise floor at n=80 obs/pair: the guard is correctness, not precision.
    offset = sum(theta_true.values()) / len(theta_true)
    for cid, t_true in theta_true.items():
        assert abs(posterior.theta[cid] - (t_true - offset)) < 0.5, f"θ[{cid}] off its truth"
    for sid, d_true in delta_true.items():
        assert abs(posterior.delta[sid] - (d_true - offset)) < 0.5, f"δ[{sid}] off its truth"
    # The population the data was drawn from: the spread of each truth, and δ's centre on θ's scale.
    for fitted, truth, tol in (
        (posterior.sigma_theta, np.std(list(theta_true.values())), 0.6),
        (posterior.sigma_delta, np.std(list(delta_true.values())), 0.6),
        (posterior.mu_delta, np.mean(list(delta_true.values())) - offset, 0.4),
    ):
        assert abs(fitted - truth) < tol, "the population spread is not the one drawn"


_EASY, _HARD = ["1", "2", "3"], ["4", "5", "6"]


# δ −2 under the easy slots, +2 under the hard, 200 cells a slot.
_LEVELS = {f"{sid}.{i}": -2.0 if sid in _EASY else 2.0 for sid in _EASY + _HARD for i in range(200)}


def _drawn(theta: float, sids: list[str], rng: np.random.Generator) -> dict[str, float]:
    """An arm at *theta* answering every cell of *sids* on `_LEVELS`."""
    cells = [f"{sid}.{i}" for sid in sids for i in range(200)]
    p = 1.0 / (1.0 + np.exp(-(theta - np.array([_LEVELS[c] for c in cells]))))
    return dict(zip(cells, (rng.random(len(cells)) < p).astype(float).tolist(), strict=True))


def _theta_of(responses: dict[str, float], scale: Any, *, binary: bool = True) -> tuple[float, float]:
    read = fit_theta(responses, scale, binary=binary)
    assert read is not None, "an arm with cells on the ruler carried no θ"
    return read


def test_theta_on_a_fixed_ruler_ranks_arms_by_ability_never_by_the_subset_they_read() -> None:
    rng, ruler, theta_of = np.random.default_rng(7), _LEVELS, _theta_of
    able, weak = _drawn(1.5, _HARD, rng), _drawn(-0.5, _EASY, rng)
    assert np.mean(list(weak.values())) > np.mean(list(able.values())), (
        "guard: raw accuracy must INVERT the true ability here"
    )
    able_theta, weak_theta = theta_of(able, ruler)[0], theta_of(weak, ruler)[0]
    assert able_theta > weak_theta, "θ on a fixed ruler ranked the arms by their subset"
    assert abs(able_theta - 1.5) < 0.5 and abs(weak_theta + 0.5) < 0.5, "θ off its truth"
    same_easy = theta_of(_drawn(0.8, _EASY, rng), ruler)[0]
    same_hard = theta_of(_drawn(0.8, _HARD, rng), ruler)[0]
    assert abs(same_easy - same_hard) < 0.5, "one ability read differently on two subsets"


def test_a_cell_off_a_warm_ruler_enters_no_theta_and_a_cold_one_reads_logit_fitness() -> None:
    # δ=0 is a position on the scale, not neutral.
    ruler, theta_of = _LEVELS, _theta_of
    able = _drawn(1.5, _HARD, np.random.default_rng(7))
    assert fit_theta({"99": 1.0}, ruler, binary=True) is None, "a cell off the ruler carried a θ"
    assert fit_theta({**able, "99": 0.0}, ruler, binary=True) == fit_theta(able, ruler, binary=True), (
        "an off-ruler cell moved θ"
    )
    assert theta_of({"99": 1.0}, None)[0] > 0.0, "a COLD ruler reads plain logit-fitness: one hit is θ > 0"


def test_theta_se_reads_the_dispersion_its_scorer_declares() -> None:
    # A GRADED response varies less about its mean than Bernoulli.
    ruler, theta_of, easy, hard = _LEVELS, _theta_of, _EASY, _HARD
    graded = {f"{sid}.{i}": 0.5 + 0.02 * i for i, sid in enumerate(easy * 6)}
    spread = {f"{sid}.{i}": float(i % 2) for i, sid in enumerate(easy * 6)}
    assert theta_of(graded, ruler, binary=False)[1] < theta_of(spread, ruler)[1], (
        "a graded response was read as noisy as a coin flip"
    )
    # Hits far below θ and misses far above: φ fitted on them is ≪ 1. Through `frontier`, a sheet
    # under `label_match` holds φ = 1 by its scorer's declaration; the same cells under `rr` fit it.
    separated = [(f"{s}.{i}", float(s in easy)) for i, s in enumerate([*easy, *hard] * 6)]
    cells = [measurement(n, y, objective=y, sample_key=k) for n, (k, y) in enumerate(separated)]
    stamp = RulerStamp(id="v", version=0, own=None, scope=RulerScope(scorer="s", dataset="ds"), excluded=())
    judging = JudgingRuler(_anchored(ruler), stamp)
    rate, score = (
        judging.frontier(scorer_of(formula).graded(cells))
        for formula in ("label_match(predicted, ground_truth)", "rr(ground_truth_rank)")
    )
    assert rate is not None and score is not None and score.se < 0.8 * rate.se, (
        "θ_se read one φ under a two-valued scorer and a graded one"
    )
    # φ is the scorer's declaration, never read off the values: a 0.999 for a 1.0 is still Bernoulli.
    hits = {f"{sid}.{i}": float(i % 3 != 0) for i, sid in enumerate(easy * 4)}
    nudged = theta_of({**hits, next(k for k, y in hits.items() if y): 0.999}, ruler)[1]
    assert abs(nudged - theta_of(hits, ruler)[1]) < 0.01 * nudged, "a 0.999 re-read φ off the values"

    flat = {f"{sid}.{i}": 0.5 for i, sid in enumerate(easy * 6)}
    assert theta_of(flat, ruler, binary=False)[1] > 0.1, (
        "no residual spread read as infinite confidence: every gate would fire"
    )


def test_theta_holds_across_a_2pl_graduation_and_converges_five_logits_out() -> None:
    theta_of = _theta_of
    # A 1PL entry and a 2PL entry at a = 1 are one ruler.
    bare = {str(s): 0.2 * s - 1.0 for s in range(8)}
    on_unit_a = {s: (d, 1.0) for s, d in bare.items()}
    for arm in ({str(s): float(s % 2 == 0) for s in range(8)}, {str(s): float(s % 3 == 0) for s in range(8)}):
        assert abs(theta_of(arm, bare)[0] - theta_of(arm, on_unit_a)[0]) < 1e-9, "every θ shifts at 2PL graduation"

    # Every δ sits five logits from the θ=0 seed, where an undamped `grad / info` step limit-cycles.
    far = dict.fromkeys(map(str, range(20)), 5.55)
    parent_theta, parent_se = theta_of(dict.fromkeys(far, 0.20), far, binary=False)
    better_theta, better_se = theta_of(dict.fromkeys(far, 0.45), far, binary=False)

    assert 2.0 < parent_theta < better_theta < 7.0 and parent_theta < 5.55, (parent_theta, better_theta)
    assert parent_se < 1.0 and better_se < 1.0, "an SE in the hundreds: the iteration never converged"


def test_the_ruler_graduates_to_2pl_only_where_2pl_wins_held_out() -> None:
    theta = {f"c{i}": float(t) for i, t in enumerate(np.linspace(-2.5, 2.5, 20))}
    delta = {str(s): float(d) for s, d in enumerate(np.linspace(-2.0, 2.0, 12))}
    varied = _synth(
        theta,
        delta,
        n_per_pair=8,
        rng=np.random.default_rng(2),
        disc={s: 2.5 if int(s) % 2 == 0 else 0.4 for s in delta},
    )
    unit_a = _synth(theta, delta, n_per_pair=8, rng=np.random.default_rng(3))
    sparse = [Observation("a", "1", True), Observation("a", "2", False), Observation("b", "1", False)]
    for data, model, why in (
        (varied, "2PL", "varied discrimination never graduated"),
        (unit_a, "1PL", "2PL won on true a≡1"),
        (sparse, "1PL", "too sparse to hold a cell out, yet graduated"),
    ):
        graduated, post = graduate_ruler_model(data)
        assert graduated == model, why
        assert bool(post.discrimination) == (model == "2PL"), "the posterior is not the model named"
