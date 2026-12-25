"""Replays stop rules for candidates on worlds drawn from the fitted round model (truth known).
python race.py <group> [worlds per round]   -> /tmp/mx3_race_<group>.pkl and a table"""
import math
import pickle
import sys

import numpy as np

from common import level, sig

erf = np.vectorize(math.erf, otypes=[float])
_X = np.linspace(-6, 6, 241)
_CDF = 0.5 * (1 + erf(_X / 2**0.5))


def Phi(x):
    return np.interp(x, _X, _CDF)


def worlds(g, per=8, seed=0, n=None):
    """Y[N, arm, row] with arm 0 the adopted prompt, rows fresh from the round's row population; true level; cents an answer."""
    f = pickle.load(open(f"/tmp/mx3_{g}.pkl", "rb"))
    rng = np.random.default_rng(seed)
    n = n or (80 if g == "hidden" else 20)
    real, cost = f["real"], f["cost"].copy()
    mean = np.nanmean(cost, 1, keepdims=True)
    cost = np.where(np.isfinite(cost), cost, mean) * 100
    A = real.shape[1]
    Y, T, C, M, at = [], [], [], [], []
    for d in f["draws"][:: max(1, len(f["draws"]) // per)][:per]:
        sb = d["sb"][f["D"]]
        R = len(sb)
        b = d["mu"][:, None] + sb[:, None] * rng.standard_normal((R, n))
        c = d["w"] * rng.standard_normal((R, n))
        th = d["u"][:, None] + d["e"]
        eta = np.concatenate([b[:, None], b[:, None] + c[:, None] + th[:, :, None]], 1)
        Y.append(rng.random(eta.shape) < sig(eta))
        T.append(np.c_[level(d["mu"], sb), level(d["mu"][:, None] + th, np.sqrt(sb**2 + d["w"] ** 2)[:, None] * np.ones_like(th))])
        C.append(cost)
        M.append(np.c_[np.ones(R, bool), real])
        at.append(np.arange(R))
    Y, T, C, M, at = (np.concatenate(x) for x in (Y, T, C, M, at))
    return dict(Y=Y.astype(np.int8), T=T, C=C, M=M, meta=[f["meta"][i] for i in at], n=n, A=A)


def p_best(Y, M):
    """`rasch.py::fit_rasch` + `p_best_shares` for binary answers, many rounds at once: Y[N, A, k], M[N, A] who is in the field."""
    N, A, k = Y.shape
    y, m = Y.astype(float), M[:, :, None].astype(float)
    nA = M.sum(1)
    th, de = np.zeros((N, A)), np.zeros((N, k))
    st, sd, mu = np.full(N, 1.5), np.full(N, 2.0), np.zeros(N)
    for _ in range(20):
        for _ in range(50):
            o1, o2 = th, de
            p = sig(th[:, :, None] - de[:, None])
            g = ((y - p) * m).sum(2) - th / st[:, None] ** 2
            i = (p * (1 - p) * m).sum(2) + 1 / st[:, None] ** 2
            th = np.where(M, th + np.clip(g / i, -1, 1), 0)
            p = sig(th[:, :, None] - de[:, None])
            g = -((y - p) * m).sum(1) - (de - mu[:, None]) / sd[:, None] ** 2
            i = (p * (1 - p) * m).sum(1) + 1 / sd[:, None] ** 2
            de = de + np.clip(g / i, -1, 1)
            s = th.sum(1) / nA
            th, de = np.where(M, th - s[:, None], 0), de - s[:, None]
            if max(np.abs(th - o1).max(), np.abs(de - o2).max()) < 1e-3:
                break
        p = sig(th[:, :, None] - de[:, None])
        w = p * (1 - p) * m
        se = 1 / np.sqrt(w.sum(2) + 1 / st[:, None] ** 2)
        sdel2 = 1 / (w.sum(1) + 1 / sd[:, None] ** 2)
        mu2 = de.mean(1)
        st2 = np.sqrt((((th**2 + se**2) * M).sum(1) + 1) / (nA + 1))
        sd2 = np.sqrt((((de - mu2[:, None]) ** 2 + sdel2).sum(1) + 1) / (k + 1))
        ch = max(np.abs(st2 - st).max(), np.abs(sd2 - sd).max(), np.abs(mu2 - mu).max())
        st, sd, mu = st2, sd2, mu2
        if ch < 5e-3:
            break
    lo, hi = np.where(M, th - 5 * se, 9).min(1), np.where(M, th + 5 * se, -9).max(1)
    x = lo[:, None] + (hi - lo)[:, None] * np.linspace(0, 1, 81)
    z = (x[:, None] - th[:, :, None]) / se[:, :, None]
    cdf = np.where(M[:, :, None], np.clip(Phi(z), 1e-12, 1), 1)
    pdf = np.exp(-0.5 * z * z) / se[:, :, None] * M[:, :, None]
    share = (pdf * cdf.prod(1, keepdims=True) / cdf).sum(2)
    return share / share.sum(1, keepdims=True)




def crown(net, live):
    """-> index of the crowned arm, 0 = the adopted prompt stays. Ties go to the first walked."""
    s = np.where(live, net, -999)
    s[:, 0] = 0
    best = s[:, 1:].argmax(1) + 1
    return np.where(s[np.arange(len(s)), best] > 0, best, 0)


def in_step(W, cut, block):
    """Every arm walks the same rows a block at a time; cut(Yk, live, k, n) -> arms to drop. Candidates' cells asked, live at the end."""
    Y, M, n = W["Y"], W["M"], W["n"]
    live, asked = M.copy(), np.where(M, n, 0)
    for k in range(block, n, block):
        on = live[:, 1:].any(1)
        if not on.any():
            break
        drop = np.zeros_like(live)
        drop[on] = cut(Y[on, :, :k], live[on], k, n) & live[on]
        drop[:, 0] = False
        asked[drop] = k
        live &= ~drop
    net = Y.sum(2, dtype=int) - Y[:, :1].sum(2, dtype=int)
    return crown(net, live), asked


def today(eps):
    def cut(Y, live, k, n):
        out = np.zeros_like(live)
        for i in range(0, len(Y), 2000):
            out[i : i + 2000] = p_best(Y[i : i + 2000], live[i : i + 2000]) < eps
        return out
    return cut


def catch_up(tau, over="all"):
    """Drop an arm whose deficit to the leader (or to the adopted) equal play over the rows left would make up with chance < tau; 0 = cannot."""
    def cut(Y, live, k, n):
        S = np.where(live, Y.sum(2, dtype=int), -1)
        lead = S.argmax(1) if over == "all" else np.zeros(len(S), int)
        i = np.arange(len(S))
        D, m = S[i, lead][:, None] - S, n - k
        q = ((Y != Y[i, lead][:, None]).sum(2) + 1) / (k + 2)
        return (D > m) | ((D > 0) & (Phi(-(D - 0.5) / np.sqrt(m * q)) < tau))
    return cut


def paired_z(z):
    def cut(Y, live, k, n):
        S = np.where(live, Y.sum(2, dtype=int), -1)
        i, lead = np.arange(len(S)), S.argmax(1)
        D = S[i, lead][:, None] - S
        return D / np.sqrt((Y != Y[i, lead][:, None]).sum(2) + 1) > z
    return cut


def e_value(alpha):
    """Uniform-mixture e-process of the adopted over the arm: anytime-valid (Robbins; Howard et al., arXiv 1810.08240)."""
    lg = np.array([math.lgamma(i + 1) for i in range(200)])

    def cut(Y, live, k, n):
        L = ((Y == 0) & (Y[:, :1] == 1)).sum(2)
        w = ((Y == 1) & (Y[:, :1] == 0)).sum(2)
        d = L + w
        e = d * np.log(2) + lg[L] + lg[w] - lg[d + 1]
        return (e > np.log((live.sum(1, keepdims=True) - 1).clip(1) / alpha)) & (L > w)
    return cut


def halving(plan):
    """Successive halving (Karnin et al. 2013): {rows asked: arms kept}, the adopted always walks on."""
    def cut(Y, live, k, n):
        keep = plan.get(k)
        if keep is None:
            return np.zeros_like(live)
        S = np.where(live, Y.sum(2, dtype=int), -99).astype(float)
        S[:, 0] = -999
        rank = (-S + 1e-3 * np.arange(S.shape[1])).argsort(1, kind="stable").argsort(1)
        return rank >= keep
    return cut


def failures_first(W, tau=0.0, block=4, win_stop=False, need_best=True):
    """The adopted prompt answers all rows first. Each arm then walks the rows it failed, then those it got right, a block at a
    time. net = fixed - broken. Dropped once net + failures left cannot exceed zero or a rival's certain net (exact), or is
    unlikely to (tau). win_stop: a lone arm whose net can no longer fall to zero is crowned without the rest."""
    Y, M, n = W["Y"], W["M"], W["n"]
    N, A = M.shape
    key = Y[:, 0].astype(int)
    order = key.argsort(1, kind="stable")
    Z = np.take_along_axis(Y, order[:, None], 2)
    F = n - key.sum(1)
    live, asked = M.copy(), np.where(M, n, 0)
    asked[:, 0] = n
    done = np.zeros(N, bool)
    d = Z.astype(int) - Z[:, :1]
    cum = np.concatenate([np.zeros((N, A, 1), int), d.cumsum(2)], 2)
    final = np.zeros((N, A), int)
    for k in list(range(block, n, block)) + [n]:
        net = cum[:, :, k]
        f, p = np.maximum(F - k, 0)[:, None], n - np.maximum(F, k)[:, None]
        up, low = net + f, net - p
        L = np.where(live, low, -999)
        L[:, 0] = 0
        top = L.max(1, keepdims=True)
        drop = (up <= 0) | (up < top)
        if tau > 0 and k < n:
            # what is left, at this round's own pooled rates of fixing and breaking, shrunk by one row each
            kf, kp = np.minimum(k, F)[:, None], np.maximum(k - F, 0)[:, None]
            fix, brk = cum[np.arange(N)[:, None], np.arange(A)[None], kf], -(net - cum[np.arange(N)[:, None], np.arange(A)[None], kf])
            on = live.copy(); on[:, 0] = False
            c = np.maximum(on.sum(1, keepdims=True), 1)
            pf = ((fix * on).sum(1, keepdims=True) + 1) / (kf * c + 3)
            pb = ((brk * on).sum(1, keepdims=True) + 0.4) / (kp * c + 4)
            af, ab = (fix + 4 * pf) / (kf + 4), (brk + 4 * pb) / (kp + 4)
            mean, var = net + f * af - p * ab, f * af * (1 - af) + p * ab * (1 - ab) + (f * f * af * (1 - af)) / (kf + 5) + (p * p * ab * (1 - ab)) / (kp + 5)
            s = np.where(on, mean, -999.0)
            s[:, 0] = 0
            lead = s.argmax(1)[:, None]
            gap = np.take_along_axis(s, lead, 1) - mean
            v = var + np.where(lead > 0, np.take_along_axis(var, lead, 1), 0)
            drop |= Phi(-(gap - 0.5) / np.sqrt(v + 1e-9)) < tau
        drop &= live & ~done[:, None]
        drop[:, 0] = False
        asked[drop] = np.minimum(asked[drop], k)
        live &= ~drop
        if win_stop and k < n:
            on = live.copy(); on[:, 0] = False
            one = (on.sum(1) == 1) & ~done & ((np.where(on, low, 999).min(1)) > 0)
            asked[one[:, None] & on] = k
            done |= one
    net = cum[:, :, n]
    c = crown(net, live)
    solo = done & (c == 0)
    c = np.where(solo, live[:, 1:].argmax(1) + 1, c)
    return c, asked


def serial(W, tau, margin, block=4):
    """One arm after another against the adopted; the first that ends `margin` rows ahead is crowned and the rest are never asked."""
    Y, M, n = W["Y"], W["M"], W["n"]
    N, A = M.shape
    asked = np.zeros((N, A), int)
    asked[:, 0] = n
    won, best = np.zeros(N, int), np.zeros(N, int)
    cut = catch_up(tau, "adopted")
    for a in range(1, A):
        go = M[:, a] & (won == 0)
        alive = go.copy()
        dep = np.where(go, n, 0)
        for k in range(block, n, block):
            c = cut(Y[:, [0, a], :k], np.ones((N, 2), bool), k, n)[:, 1] & alive
            dep[c] = k
            alive &= ~c
        asked[:, a] = dep
        net = (Y[:, a].sum(1, dtype=int) - Y[:, 0].sum(1, dtype=int)) * alive
        won = np.where(alive & (net >= margin), a, won)
        up = alive & (net > 0) & (net > best % 1000)
        best = np.where(up, a * 1000 + net, best)
    return np.where(won > 0, won, best // 1000), asked


def rules(n, A):
    b = 4 if n == 20 else 8
    out = {"no race": lambda W: in_step(W, lambda Y, l, k, n: np.zeros_like(l), n)}
    for e in (0.02, 0.05, 0.10, 0.15):
        out[f"today p_best {e}" + (" (shipped)" if e == 0.05 else "")] = lambda W, e=e: in_step(W, today(e), b)
    if n == 20:
        out["today p_best 0.05, blocks of 6"] = lambda W: in_step(W, today(0.05), 6)
        out["catch up 0.2, blocks of 6"] = lambda W: in_step(W, catch_up(0.2), 6)
    for t in (0.0, 0.02, 0.05, 0.10, 0.15, 0.2, 0.3):
        out[f"catch up {t}"] = lambda W, t=t: in_step(W, catch_up(t), b)
    for t in (0.0, 0.1, 0.2):
        out[f"catch up the adopted only {t}"] = lambda W, t=t: in_step(W, catch_up(t, "adopted"), b)
    for z in (1.0, 1.5, 2.0):
        out[f"paired z {z}"] = lambda W, z=z: in_step(W, paired_z(z), b)
    for a in (0.1, 0.3, 0.5):
        out[f"e-value {a}"] = lambda W, a=a: in_step(W, e_value(a), b)
    plans = ({4: 3, 12: 1}, {8: 2, 12: 1}, {8: 3, 12: 2}, {8: 2}, {12: 2}) if n == 20 else ({16: 2, 40: 1}, {24: 2, 48: 1}, {40: 1}, {40: 2}, {56: 1})
    for p in plans:
        out[f"halving {p}"] = lambda W, p=p: in_step(W, halving(p), b)
    for t in (0.0, 0.03, 0.06, 0.10, 0.15, 0.2, 0.3):
        out[f"failures first {t}"] = lambda W, t=t: failures_first(W, t, b)
    out["failures first 0 + win stop"] = lambda W: failures_first(W, 0.0, b, True)
    out["failures first 0.1 + win stop"] = lambda W: failures_first(W, 0.1, b, True)
    for m in ((1, 2, 3) if n == 20 else (1, 4, 8)):
        out[f"serial, first {m} ahead"] = lambda W, m=m: serial(W, 0.05, m, b)
    return out


def main(g, per):
    W = worlds(g, per)
    i = np.arange(len(W["Y"]))
    res = {}
    for name, rule in rules(W["n"], W["A"]).items():
        c, asked = rule(W)
        lift = W["T"][i, c] - W["T"][:, 0]
        res[name] = dict(crown=c, lift=lift, cells=asked[:, 1:].sum(1), cents=(asked * W["C"])[:, 1:].sum(1))
    best = np.where(W["M"], W["T"], -9).argmax(1)
    first = np.minimum(1, W["M"][:, 1:].sum(1))
    res["ANY ARM, unasked"] = dict(crown=first, lift=W["T"][i, first] - W["T"][:, 0], cells=0 * i, cents=0.0 * i)
    res["PERFECT CHOICE"] = dict(crown=best, lift=W["T"][i, best] - W["T"][:, 0], cells=0 * i, cents=0.0 * i)
    pickle.dump(dict(res=res, meta=W["meta"], full=(W["M"][:, 1:].sum(1) * W["n"]), C=W["C"], n=W["n"]), open(f"/tmp/mx3_race_{g}.pkl", "wb"))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 8)
