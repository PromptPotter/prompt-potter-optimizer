"""Shared: the rounds as paired lifts over the adopted prompt, with their error matrix, and the dataset halves."""
import hashlib, os, re, sys
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.environ.get("MECH", "briefs/mech"))
import cells as C

PUB = ("p_ship", "p_ds", "p_K", "p_old")
OWN = C.HOUSE + C.HIDDEN
def dsname(d): return re.sub(r"-s[123]$", "", d)
def half(d): return int(hashlib.sha1(dsname(d).encode()).hexdigest(), 16) % 2

def gls(score):
    """Two-way layout (arm fixed, row random): lifts of the candidates over the last arm and their covariance (unit noise)."""
    A, n = score.shape; ok = ~np.isnan(score)
    # row effect as fixed (fully paired): normal equations of the arm contrasts
    N = np.zeros((A, A)); b = np.zeros(A); 
    for j in range(n):
        o = ok[:, j]; k = o.sum()
        if k < 2: continue
        y = score[o, j]; idx = np.flatnonzero(o)
        N[np.ix_(idx, idx)] += np.eye(k) - 1 / k
        b[idx] += y - y.mean()
    M = N[:-1, :-1]
    V = np.linalg.pinv(M); d = V @ b[:-1]
    full = np.append(d, 0.0); ss = df = 0.0
    for j in range(n):
        o = ok[:, j]; k = o.sum()
        if k < 2: continue
        r = score[o, j] - full[o]; r = r - r.mean(); ss += r @ r; df += k - 1
    return d, V, ss, df - (A - 1)

def table(exps):
    out = []
    for e in exps:
        L = C.load(e); size = {}
        by = defaultdict(list)
        for r in C.rounds(e):
            keep = [i for i in range(len(r.arms)) if (~np.isnan(r.score[i])).sum() >= 3]
            if len(keep) < 2 or keep[-1] != len(r.arms) - 1: continue
            s = r.score[keep]; d, V, ss, df = gls(s)
            if not np.all(np.isfinite(d)) or np.any(np.diag(V) <= 0): continue
            depth = (~np.isnan(s)).sum(1)
            by[r.campaign].append(dict(exp=e, camp=r.campaign, ds=dsname(r.dataset), half=half(r.dataset), t=r.round, cyc=r.cycle,
                arms=[r.arms[i] for i in keep][:-1], crowned=r.crowned, ending=r.ending, d=d, V=V, ss=ss, df=df,
                level=np.nanmean(s[-1]), depth=depth[:-1], nrow=depth[-1], score=s, usd=r.usd[keep], adopted=r.adopted))
        for v in by.values(): out += sorted(v, key=lambda x: (x["t"], x["cyc"]))
    # noise variance: pooled over the round, shrunk to the dataset's
    pool = defaultdict(lambda: [0.0, 0.0])
    for r in out: pool[r["exp"], r["ds"]][0] += r["ss"]; pool[r["exp"], r["ds"]][1] += r["df"]
    for r in out:
        a, b = pool[r["exp"], r["ds"]]; base = (a + 2 * .1) / (b + 2)
        r["s2"] = (r["ss"] + 20 * base) / (r["df"] + 20)
    return out

def nm(f, x0, step=.3, it=600):
    n = len(x0); P = [np.array(x0, float)] + [np.array(x0, float) + step * np.eye(n)[i] for i in range(n)]; F = [f(p) for p in P]
    for _ in range(it):
        o = np.argsort(F); P = [P[i] for i in o]; F = [F[i] for i in o]
        if F[-1] - F[0] < 1e-6: break
        c = np.mean(P[:-1], 0); r = 2 * c - P[-1]; fr = f(r)
        if fr < F[0]:
            e = 3 * c - 2 * P[-1]; fe = f(e); P[-1], F[-1] = (e, fe) if fe < fr else (r, fr)
        elif fr < F[-2]: P[-1], F[-1] = r, fr
        else:
            k = .5 * (c + P[-1]); fk = f(k)
            if fk < F[-1]: P[-1], F[-1] = k, fk
            else: P = [P[0]] + [.5 * (p + P[0]) for p in P[1:]]; F = [F[0]] + [f(p) for p in P[1:]]
    return P[0], F[0]
def blocks(T):
    b = defaultdict(list)
    for r in T: b[r["ds"]].append(r)
    return b
