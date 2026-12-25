"""Hierarchical model of every prompt's true accuracy, by Gibbs sampling (Polya-Gamma). numpy only.

  P(answer right) = sigma(theta_prompt - delta_row)
  theta_child = theta_parent + mean(experiment, round, level reached) + set effect + round effect u + own effect e
  a start's own children carry one more effect, the start's (how far any rewrite of it moves)
  e ~ (1-pi) N(0, tau_set^2) + pi N(m_w, s_w^2)
A prompt's TRUTH is its mean sigma(theta - delta) over all rows of its set. Stopping rules read only filed answers, so a
likelihood over all filed answers needs no correction for candidates the race stopped.

usage: model.py MECH_DIR OUT.npz [--drop-bench] [--gauss] [--iters N] [--seed N]
"""
import sys, re, argparse
from collections import defaultdict
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument("mech"); ap.add_argument("out")
ap.add_argument("--drop-bench", action="store_true"); ap.add_argument("--gauss", action="store_true")
ap.add_argument("--iters", type=int, default=1300); ap.add_argument("--burn", type=int, default=300); ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args(); sys.path.insert(0, a.mech)
from cells import DATA, load
rng = np.random.default_rng(a.seed)
EXPS = sorted({p.name.split(".")[0] for p in DATA.glob("*.csv.gz")} - {"labels"})
base = lambda d: re.sub(r"-s([123])$", "@old", d)  # the previous release grades the same prompt id otherwise (banking77 0% against 48%): sets of its own
group = lambda e: "pub" if e[0] == "p" else ("house" if e[0] == "d" else "rule")

arms, items, cell = {}, {}, {}
meta = {}  # arm key -> (parent key|None, exp, round, cycle)
for e in EXPS:
    h = load(e); run = {r["cycle"]: r for r in h["runs"]}
    camp_par = {}
    for r in h["arms"]:
        ds = base(run[r["cycle"]]["dataset"]); k = (ds, r["arm"])
        arms.setdefault(k, len(arms))
        if r["parents"] and k not in meta:
            meta[k] = ((ds, r["parents"].split("|")[0]), e, int(r["round"] or 0), run[r["cycle"]]["campaign"])
    for c in h["cells"]:
        if c["score"] in ("", "err") or (a.drop_bench and c["role"] == "bench"): continue
        ds = base(run[c["cycle"]]["dataset"]); k = (ds, c["arm"]); q = (ds, c["row"])
        arms.setdefault(k, len(arms)); items.setdefault(q, len(items))
        cell.setdefault((arms[k], items[q]), float(c["score"]))  # one answer a prompt and row: repeats agree 97%
for k, m in list(meta.items()):
    arms.setdefault(m[0], len(arms))
    if m[0] == k: del meta[k]
P, I = len(arms), len(items); keys = list(arms)
pi_ = np.array([k[0] for k in cell]); ii_ = np.array([k[1] for k in cell]); y = np.array(list(cell.values()))
sets = sorted({k[0] for k in arms}); sidx = {s: n for n, s in enumerate(sets)}; D = len(sets)
aset = np.array([sidx[k[0]] for k in keys]); iset = np.array([sidx[k[0]] for k in items])
gname = ["pub", "house", "rule"]
sg = np.zeros(D, int)
for e in EXPS:
    for r in load(e)["runs"]: sg[sidx[base(r["dataset"])]] = gname.index(group(e))
par = np.full(P, -1); arnd = np.zeros(P, int); aexp = np.full(P, -1); rkey = {}; runit = np.full(P, -1)
for k, (pk, e, r, camp) in meta.items():
    n = arms[k]; par[n] = arms[pk]; arnd[n] = r; aexp[n] = EXPS.index(e)
    runit[n] = rkey.setdefault((e, camp, r, arms[pk]), len(rkey))
depth = np.full(P, -1)
def dep(n, seen=()):
    if depth[n] >= 0: return depth[n]
    if n in seen: par[n] = -1
    depth[n] = 0 if par[n] < 0 else dep(par[n], seen + (n,)) + 1
    return depth[n]
for n in range(P): dep(n)
root = np.arange(P)
for n in np.argsort(depth):
    if par[n] >= 0: root[n] = root[par[n]]
kid = np.where(par >= 0)[0]; U = len(rkey); G = sg[aset]
print(f"prompts {P} rows {I} cells {len(y)} sets {D} children {len(kid)} rounds {U} max depth {depth.max()}", flush=True)
# design for the children's mean: experiment x (round 1, later), round slope within group, level slope within group
cols = {}
def col(name): return cols.setdefault(name, len(cols))
trip = []
for n in kid:
    e = EXPS[aexp[n]]; g = gname[G[n]]
    trip.append((n, col(("exp", e)), 1.0))
    if arnd[n] >= 2: trip.append((n, col(("round", g, min(arnd[n], 5))), 1.0))
B = len(cols); X = np.zeros((P, B + 3))
for n, j, v in trip: X[n, j] = v
theta = np.zeros(P); delta = np.zeros(I); beta = np.zeros(B + 3); aset_eff = np.zeros(D); u = np.zeros(U); first = np.zeros(P); sigf = np.full(3, .8)
tau = np.full(D, .4); sigd = np.full(D, 1.5); om = np.full(3, .3); siga = np.full(3, .3)
piw = np.full(3, .15); mw = np.zeros(3); sw = np.full(3, 1.2); wide = np.zeros(P, bool)
kappa = y - .5; K = 14; kk = (np.arange(K) + .5) ** 2; tail_from = K
def pg(c):
    d = kk[None, :] + (c[:, None] ** 2) / (4 * np.pi ** 2)
    s = (rng.standard_exponential((len(c), K), dtype=np.float32) / d).sum(1)
    c2 = np.maximum(np.abs(c) / (2 * np.pi), 1e-6)
    return (s + (np.pi / 2 - np.arctan(K / c2)) / c2) / (2 * np.pi ** 2)  # tail replaced by its mean
def ig(shape, scale): return scale / rng.gamma(shape)
KA, KD, TR, hyper, FI = [], [], [], [], []
evens = [np.where(depth % 2 == q)[0] for q in (0, 1)]
for it in range(a.iters):
    w = pg(theta[pi_] - delta[ii_])
    # rows
    pr = np.bincount(ii_, w, I) + 1 / sigd[iset] ** 2
    m = np.bincount(ii_, w * theta[pi_] - kappa, I) / pr
    delta = m + rng.standard_normal(I) / np.sqrt(pr)
    for d in range(D):
        z = delta[iset == d]; sigd[d] = np.sqrt(ig(2 + len(z) / 2, 2 + (z @ z) / 2))
    lw = np.bincount(pi_, w, P); lm = np.bincount(pi_, w * delta[ii_] + kappa, P)
    # prompts, one parity of depth at a time; mean of a child: theta_par + b_g*(theta_par-theta_root) + X beta + a + u
    bl = beta[B:][G]
    var = np.where(wide, sw[G] ** 2, tau[aset] ** 2)
    isf = (par >= 0) & (par == root)
    off = X[:, :B] @ beta[:B] + aset_eff[aset] + np.where(isf, first[root], 0) + np.where(runit >= 0, u[runit], 0) + np.where(wide, mw[G], 0)
    for q in (0, 1):
        s = evens[q]
        prm = np.zeros(P); prv = np.full(P, 9.0)
        c = kid
        prm[c] = theta[par[c]] * (1 + bl[c]) - bl[c] * theta[root[c]] + off[c]; prv[c] = var[c]
        prec = lw + 1 / prv; num = lm + prm / prv
        slope = np.where(par[c] == root[c], 1.0, 1 + bl[c])  # the root's own children carry no level
        inter = np.where(par[c] == root[c], 0.0, -bl[c] * theta[root[c]])
        prec += np.bincount(par[c], slope ** 2 / var[c], P)
        num += np.bincount(par[c], slope * (theta[c] - off[c] - inter) / var[c], P)
        theta[s] = num[s] / prec[s] + rng.standard_normal(len(s)) / np.sqrt(prec[s])
        # (a root's effect through grandchildren's level term is left to the b prior; b is small)
    lev = theta[par[kid]] - theta[root[kid]]
    XX = X[kid].copy(); XX[np.arange(len(kid)), B + G[kid]] = lev
    dlt = theta[kid] - theta[par[kid]]; v = var[kid]; g = G[kid]; ds = aset[kid]; ru = runit[kid]; wm = np.where(wide[kid], mw[g], 0); fk = isf[kid]
    rt = root[kid]; r0 = dlt - XX @ beta - aset_eff[ds] - u[ru] - wm
    pr = np.bincount(rt, fk / v, P) + 1 / sigf[G] ** 2
    first = np.bincount(rt, fk * r0 / v, P) / pr + rng.standard_normal(P) / np.sqrt(pr)
    has = np.bincount(rt, fk, P) > 0
    for h in range(3):
        z = first[has & (G == h)]; sigf[h] = np.sqrt(ig(2 + len(z) / 2, .5 + z @ z / 2))
    dlt = dlt - fk * first[rt]
    res = dlt - aset_eff[ds] - u[ru] - wm
    A = (XX / v[:, None]).T @ XX + np.eye(B + 3); L = np.linalg.cholesky(np.linalg.inv(A))
    beta = np.linalg.solve(A, (XX / v[:, None]).T @ res) + L @ rng.standard_normal(B + 3)
    fx = XX @ beta
    res = dlt - fx - u[ru] - wm; pr = np.bincount(ds, 1 / v, D) + 1 / siga[sg] ** 2
    aset_eff = np.bincount(ds, res / v, D) / pr + rng.standard_normal(D) / np.sqrt(pr)
    res = dlt - fx - aset_eff[ds] - wm; ug = np.zeros(U, int); ug[ru] = g
    pr = np.bincount(ru, 1 / v, U) + 1 / om[ug] ** 2
    u = np.bincount(ru, res / v, U) / pr + rng.standard_normal(U) / np.sqrt(pr)
    e = dlt - fx - aset_eff[ds] - u[ru]
    for h in range(3):
        z = u[ug == h]; om[h] = np.sqrt(ig(2 + len(z) / 2, .1 + z @ z / 2))
        z = aset_eff[sg == h]; siga[h] = np.sqrt(ig(2 + len(z) / 2, .1 + z @ z / 2))
    if not a.gauss:
        l1 = np.log(piw[g]) - np.log(sw[g]) - (e - mw[g]) ** 2 / 2 / sw[g] ** 2
        l0 = np.log1p(-piw[g]) - np.log(tau[ds]) - e ** 2 / 2 / tau[ds] ** 2
        wk = rng.random(len(kid)) < 1 / (1 + np.exp(np.clip(l0 - l1, -500, 500))); wide[kid] = wk
        for h in range(3):
            z = e[wk & (g == h)]; nh = (g == h).sum()
            piw[h] = rng.beta(2 + len(z), 10 + nh - len(z))
            pr = len(z) / sw[h] ** 2 + 1; mw[h] = z.sum() / sw[h] ** 2 / pr + rng.standard_normal() / np.sqrt(pr)
            sw[h] = max(.5, np.sqrt(ig(4 + len(z) / 2, 4 + ((z - mw[h]) ** 2).sum() / 2)))
    else: wk = np.zeros(len(kid), bool)
    for d in range(D):
        z = e[(ds == d) & ~wk]; tau[d] = np.sqrt(ig(3 + len(z) / 2, .3 + z @ z / 2))
    if it >= a.burn and (it - a.burn) % 5 == 0:
        acc = np.empty(P)
        for d in range(D):
            pp = np.where(aset == d)[0]; acc[pp] = (1 / (1 + np.exp(-(theta[pp][:, None] - delta[iset == d][None])))).mean(1)
        KA.append(acc.astype(np.float32)); FI.append(first.astype(np.float32)); TR.append(theta.astype(np.float32)); KD.append(delta.astype(np.float32))
        hyper.append(np.r_[beta, sigf, om, siga, piw, mw, sw, tau, aset_eff, sigd])
    if it % 500 == 0: print(it, "first", sigf.round(2), "om", om.round(2), "pi", piw.round(2), "mw", mw.round(2), "sw", sw.round(2), "tau", tau.mean().round(2), "level", beta[B:].round(2), flush=True)
np.savez_compressed(a.out, first=np.array(FI), acc=np.array(KA), theta=np.array(TR), delta=np.array(KD), hyper=np.array(hyper), arm=np.array([f"{k[0]}\t{k[1]}" for k in keys]),
    item=np.array([f"{k[0]}\t{k[1]}" for k in items]), sets=np.array(sets), sg=sg, par=par, root=root, rnd=arnd, cols=np.array([str(c) for c in cols]), exps=np.array(EXPS), aexp=aexp, aset=aset, iset=iset)
