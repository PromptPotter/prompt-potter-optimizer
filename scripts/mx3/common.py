"""Shared: the table, dataset names and halves, bootstrap over datasets, and the round model.

Model of one round r (arms a, rows s), fitted to every answer bought, cut arms included. The race stops on answers it
saw, so the stopping is ignorable for a likelihood: a cut arm is simply less well known, not biased.
  logit P(right) = b_rs + [a is a candidate] * (c_rs + u_r + e_ra)
  b_rs ~ N(mu_r, sb_dataset^2)   row difficulty for the adopted prompt
  c_rs ~ N(0, w^2)               what all candidates of a round share on a row (they come from one critique)
  u_r  ~ N(x_r . m + s_dataset, tu^2)   the round's proposals as a group; x = 1, round 1, level reached, rounds past the second
  e_ra ~ t4 * te                 one candidate against its siblings
"""
import hashlib
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.environ.get("MECH", "/tmp/mech"))
from cells import HIDDEN, HOUSE, PUBLIC, held_out, labels, load, rounds  # noqa: E402,F401

GROUPS = {"public": ("p_ship", "p_ds", "p_K"), "house": HOUSE, "hidden": HIDDEN, "old": ("p_old",)}


def base(name: str) -> str:
    return re.sub(r"([-_.]s(eed)?-?\d+)$", "", name)


def half(name: str) -> int:
    return int(hashlib.sha1(name.encode()).hexdigest(), 16) % 2


def sig(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def boot(values, sets, n=2000, seed=0):
    """Mean over datasets of the dataset means, and its bootstrap error over whole datasets."""
    values, sets = np.asarray(values, float), np.asarray(sets)
    m = np.array([np.nanmean(values[sets == d]) for d in np.unique(sets)])
    rng = np.random.default_rng(seed)
    return float(m.mean()), float(m[rng.integers(0, len(m), (n, len(m)))].mean(1).std())


def round_table(group):
    return [r for e in GROUPS[group] for r in rounds(e) if len(r.arms) > 1]


def fit(rs, sweeps=1400, burn=600, keep=40, seed=0):
    """Metropolis within Gibbs, all rounds at once. Returns posterior draws of what a replay needs."""
    rng = np.random.default_rng(seed)
    R, A, S = len(rs), max(len(r.arms) for r in rs), max(len(r.rows) for r in rs)
    Y, H = np.zeros((R, A, S)), np.zeros((R, A, S))
    for i, r in enumerate(rs):  # arm 0 is the adopted prompt
        s = np.vstack([r.score[-1:], r.score[:-1]])
        Y[i, : len(s), : s.shape[1]] = np.nan_to_num(s)
        H[i, : len(s), : s.shape[1]] = np.isfinite(s)
    sets = sorted({base(r.dataset) for r in rs})
    D = np.array([sets.index(base(r.dataset)) for r in rs])
    real = H.any(2)[:, 1:]
    rowr = H.any(1)
    cand = np.r_[0.0, np.ones(A - 1)][None, :, None]
    r1 = np.array([r.round == 1 for r in rs], float)
    mu, b, c = np.zeros(R), np.zeros((R, S)), np.zeros((R, S))
    u, e = np.zeros(R), np.zeros((R, A - 1))
    sb, w, tu, te, ss = np.full(len(sets), 1.5), 0.7, 0.5, 0.5, 0.3
    lam, m, sd = np.ones((R, A - 1)), np.zeros(4), np.zeros(len(sets))
    late = np.maximum(0.0, np.array([r.round for r in rs]) - 2.0)
    step = {k: 1.0 for k in "bcue"}

    def ll(b, c, u, e):
        eta = b[:, None, :] + cand * (c[:, None, :] + u[:, None, None] + np.concatenate([np.zeros((R, 1)), e], 1)[:, :, None])
        return H * (Y * eta - np.logaddexp(0, eta))

    def ig(ss2, n, a0=1.0, b0=0.15):
        return np.sqrt((b0 + 0.5 * ss2) / rng.gamma(a0 + 0.5 * n))

    out = []
    cur = ll(b, c, u, e)
    for t in range(sweeps):
        for k in "bcue":
            old = {"b": b, "c": c, "u": u, "e": e}[k]
            new = old + step[k] * rng.standard_normal(old.shape)
            prop = ll(*(new if j == k else {"b": b, "c": c, "u": u, "e": e}[j] for j in "bcue"))
            diff = prop - cur
            if k == "b":
                la = diff.sum(1) - ((new - mu[:, None]) ** 2 - (old - mu[:, None]) ** 2) / (2 * sb[D][:, None] ** 2)
            elif k == "c":
                la = diff.sum(1) - (new**2 - old**2) / (2 * w * w)
            elif k == "u":
                mean = m[0] + m[1] * r1 + m[2] * mu + m[3] * late + sd[D]
                la = diff.sum((1, 2)) - ((new - mean) ** 2 - (old - mean) ** 2) / (2 * tu * tu)
            else:
                la = diff.sum(2)[:, 1:] - (new**2 - old**2) * lam / (2 * te * te)
            acc = np.log(rng.random(old.shape)) < la
            new = np.where(acc, new, old)
            if t < burn:
                step[k] = float(np.clip(step[k] * np.exp(0.1 * (acc.mean() - 0.4)), 0.05, 6))
            if k == "b":
                b = new
            elif k == "c":
                c = new
            elif k == "u":
                u = new
            else:
                e = new
            cur = ll(b, c, u, e)
        # group level
        n = rowr.sum(1)
        s2 = sb[D] ** 2
        # mu enters the rows and the regression of u on the level
        prec = n / s2 + 1 / 9 + m[2] ** 2 / tu**2
        mean = ((b * rowr).sum(1) / s2 + m[2] * (u - m[0] - m[1] * r1 - m[3] * late - sd[D]) / tu**2) / prec
        mu = mean + rng.standard_normal(R) / np.sqrt(prec)
        for d in range(len(sets)):
            at = D == d
            sb[d] = ig((((b - mu[:, None]) ** 2) * rowr)[at].sum(), rowr[at].sum(), 2.0, 2.0)
        b = np.where(rowr, b, mu[:, None] + sb[D][:, None] * rng.standard_normal(b.shape))
        w = ig(((c**2) * rowr).sum(), rowr.sum())
        X = np.c_[np.ones(R), r1, mu, late]
        P = X.T @ X / tu**2 + np.eye(4)
        m = np.linalg.solve(P, X.T @ (u - sd[D]) / tu**2) + np.linalg.solve(np.linalg.cholesky(P).T, rng.standard_normal(4))
        res = u - X @ m
        for d in range(len(sets)):
            p = (D == d).sum() / tu**2 + 1 / ss**2
            sd[d] = res[D == d].sum() / tu**2 / p + rng.standard_normal() / np.sqrt(p)
        ss = ig((sd**2).sum(), len(sets), 1.0, 0.1)
        tu = ig(((res - sd[D]) ** 2).sum(), R)
        lam = rng.gamma((4 + 1) / 2, 1 / ((4 + (e / te) ** 2) / 2))
        te = ig(((e**2) * lam * real).sum(), real.sum())
        cur = ll(b, c, u, e)
        if t >= burn and (t - burn) % max(1, (sweeps - burn) // keep) == 0:
            out.append(dict(mu=mu.copy(), u=u.copy(), e=e.copy(), sb=sb.copy(), w=w, tu=tu, te=te, ss=ss, m=m.copy(), sd=sd.copy(), b=b.copy(), c=c.copy()))
    return dict(draws=out, sets=sets, D=D, real=real, rowr=rowr, H=H, Y=Y, step=step)


_GH = np.polynomial.hermite_e.hermegauss(31)


def level(mean, sd):
    """E sigmoid(N(mean, sd^2)): the true score of a prompt over all rows."""
    x, wt = _GH
    return (sig(np.asarray(mean)[..., None] + np.asarray(sd)[..., None] * x) * wt).sum(-1) / wt.sum()
