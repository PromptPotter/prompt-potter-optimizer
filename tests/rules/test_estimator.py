"""Rules of the Rasch estimator (`intelligence/rasch.py`): the θ an arm's cells read, on the scale
they were drawn on."""

from typing import Any

import numpy as np
from factories import evaluator_over, measurement, measurements, sheet

from promptpotter.application.bench.difficulty import JudgingRuler
from promptpotter.application.intelligence.rasch import (
    Observation,
    fit_rasch,
    fit_theta,
    graduate_ruler_model,
    most_informative,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.ruler import AbilityReading, RulerScope, RulerStamp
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


def test_the_estimator_recovers_the_scale_its_data_was_drawn_on() -> None:
    theta_true = {"strong": 1.5, "mid": 0.0, "weak": -1.5}
    delta_true = {"1": -1.0, "2": 0.0, "3": 1.0, "4": 2.0}
    posterior = fit_rasch(_synth(theta_true, delta_true, n_per_pair=80, rng=np.random.default_rng(42)), binary=True)
    assert posterior.converged, "the joint fit stopped short of its root"
    assert abs(sum(posterior.theta.values()) / len(posterior.theta)) < 1e-6, "θ is mean-centred"
    # 0.5 logits is the noise floor at n=80 obs/pair: the guard is correctness, not precision.
    offset = sum(theta_true.values()) / len(theta_true)
    for cid, t_true in theta_true.items():
        assert abs(posterior.theta[cid] - (t_true - offset)) < 0.5, f"θ[{cid}] off its truth"
    for sid, d_true in delta_true.items():
        assert abs(posterior.delta[sid] - (d_true - offset)) < 0.5, f"δ[{sid}] off its truth"
    # The population the data was drawn from: the spread of each truth, and δ's centre on θ's scale.
    for fitted, drawn_from, tol in (
        (posterior.sigma_theta, np.std(list(theta_true.values())), 0.6),
        (posterior.sigma_delta, np.std(list(delta_true.values())), 0.6),
        (posterior.mu_delta, np.mean(list(delta_true.values())) - offset, 0.4),
    ):
        assert abs(fitted - drawn_from) < tol, "the population spread is not the one drawn"

    # On a fixed ruler θ is the arm's ability, never its subset's ease (rows: truth, the slots it answered).
    rng = np.random.default_rng(7)
    drawn = [
        (truth, _drawn(truth, sids, rng)) for truth, sids in ((1.5, _HARD), (-0.5, _EASY), (0.8, _EASY), (0.8, _HARD))
    ]
    (_, able), (_, weak) = drawn[:2]
    assert np.mean(list(weak.values())) > np.mean(list(able.values())), "guard: raw accuracy INVERTS the ability"
    thetas = [_theta_of(responses, _LEVELS)[0] for _, responses in drawn]
    for (truth, _), theta in zip(drawn, thetas, strict=True):
        assert abs(theta - truth) < 0.5, f"θ {theta:.2f} off its truth {truth}: ranked by its subset"
    assert abs(thetas[2] - thetas[3]) < 0.5, "one ability read differently on two subsets"
    # δ=0 is a position on the scale, not neutral: a cell off a warm ruler enters no θ.
    for got, want, why in (
        (fit_theta({"99": 1.0}, _LEVELS, binary=True), None, "a cell off the ruler carried a θ"),
        (fit_theta({**able, "99": 0.0}, _LEVELS, binary=True), fit_theta(able, _LEVELS, binary=True), "it moved θ"),
    ):
        assert got == want, why
    assert _theta_of({"99": 1.0}, None)[0] > 0.0, "a COLD ruler reads plain logit-fitness: one hit is θ > 0"

    # θ_se reads the dispersion its composite part's walk derives: a GRADED response varies less about its mean than Bernoulli.
    graded = {f"{sid}.{i}": 0.5 + 0.02 * i for i, sid in enumerate(_EASY * 6)}
    spread = {f"{sid}.{i}": float(i % 2) for i, sid in enumerate(_EASY * 6)}
    assert _theta_of(graded, _LEVELS, binary=False)[1] < _theta_of(spread, _LEVELS)[1], (
        "a graded response was read as noisy as a coin flip"
    )
    # Hits far below θ and misses far above: φ fitted on them is ≪ 1. Through `frontier`, a sheet
    # under `label_match` holds φ = 1 by its part's two-valued walk; the same cells under `rr` fit it.
    separated = [(f"{s}.{i}", float(s in _EASY)) for i, s in enumerate([*_EASY, *_HARD] * 6)]
    cells = [measurement(n, y, objective=y, sample_key=k) for n, (k, y) in enumerate(separated)]
    stamp = RulerStamp(id="v", version=0, own=None, scope=RulerScope(part="s", dataset="ds"), excluded=())
    rate, score = (
        JudgingRuler(_anchored(_LEVELS), stamp).frontier(evaluator_over(fitness=formula).graded(cells))
        for formula in ("clamp(label_match(predicted, ground_truth))", "clamp(rr(ground_truth_rank))")
    )
    assert isinstance(rate, AbilityReading) and isinstance(score, AbilityReading) and score.se < 0.8 * rate.se, (
        "θ_se read one φ under a two-valued part and a graded one"
    )
    # φ is the part's derived value set, never read off the values: a 0.999 for a 1.0 is still Bernoulli.
    hits = {f"{sid}.{i}": float(i % 3 != 0) for i, sid in enumerate(_EASY * 4)}
    nudged = _theta_of({**hits, next(k for k, y in hits.items() if y): 0.999}, _LEVELS)[1]
    assert abs(nudged - _theta_of(hits, _LEVELS)[1]) < 0.01 * nudged, "a 0.999 re-read φ off the values"
    flat = {f"{sid}.{i}": 0.5 for i, sid in enumerate(_EASY * 6)}
    assert _theta_of(flat, _LEVELS, binary=False)[1] > 0.1, (
        "no residual spread read as infinite confidence: every gate would fire"
    )

    # A merge of two reads of one cell fits θ on one row: θ over the merge is θ over the cells it stands on.
    judging = JudgingRuler(None, stamp)
    merged = sheet(measurements([float(i % 2) for i in range(10)])).merged(sheet(measurements([1.0, 0.0], [0, 1])))
    assert len(merged) == 10, "a merge held one cell twice"
    reading = judging.frontier(merged)
    folded = judging.frontier(sheet(measurements([1.0, 0.0, *[float(i % 2) for i in range(2, 10)]])))
    assert isinstance(reading, AbilityReading) and reading.cells == 10, "θ was fit on a cell's duplicate"
    assert isinstance(folded, AbilityReading) and (reading.theta, reading.se) == (folded.theta, folded.se), (
        "θ over the merge is not θ over the cells it stands on"
    )

    # The ruler graduates to 2PL only where 2PL wins held out.
    abilities = {f"c{i}": float(t) for i, t in enumerate(np.linspace(-2.5, 2.5, 20))}
    delta = {str(s): float(d) for s, d in enumerate(np.linspace(-2.0, 2.0, 12))}
    disc = {s: 2.5 if int(s) % 2 == 0 else 0.4 for s in delta}
    varied = _synth(abilities, delta, n_per_pair=8, rng=np.random.default_rng(2), disc=disc)
    unit_a = _synth(abilities, delta, n_per_pair=8, rng=np.random.default_rng(3))
    sparse = [Observation("a", "1", True), Observation("a", "2", False), Observation("b", "1", False)]
    for data, model, why in (
        (varied, "2PL", "varied discrimination never graduated"),
        (unit_a, "1PL", "2PL won on true a≡1"),
        (sparse, "1PL", "too sparse to hold a cell out, yet graduated"),
    ):
        graduated, post = graduate_ruler_model(data)
        assert graduated == model, why
        assert bool(post.discrimination) == (model == "2PL"), "the posterior is not the model named"


def test_a_walk_sends_first_the_row_an_answer_at_its_theta_tells_most() -> None:
    # 1PL: an answer tells θ p(1-p), most where δ = θ; hand-worked at θ 0 and 2.5 on δ -2, 0.5, 3, summed over
    # both. A row off the ruler tells nothing, and a cold ruler tells every row alike: a tie keeps the draw's order.
    rows = [Sample(id=i, query=q, ground_truth=None) for i, q in enumerate(("easy", "even", "hard", "unseen"))]
    keyed = {s.key: s.query for s in rows}
    by_query = {q: k for k, q in keyed.items()}
    ruler = _anchored({by_query["easy"]: -2.0, by_query["even"]: 0.5, by_query["hard"]: 3.0})
    for thetas, scale, order in (
        ([0.0], ruler, ["even", "easy", "hard", "unseen"]),
        ([2.5], ruler, ["hard", "even", "easy", "unseen"]),
        ([0.0, 2.5], ruler, ["even", "hard", "easy", "unseen"]),
        ([2.5], None, ["easy", "even", "hard", "unseen"]),
    ):
        led = [keyed[s.key] for s in most_informative(rows, thetas, scale)]
        assert led == order, f"θ {thetas} on {'a cold' if scale is None else 'a warm'} ruler led with {led}"
