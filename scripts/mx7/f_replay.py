"""Question 3 on real answers: the hidden rows, answered in full by every prompt a run crowned. One prompt stands, up to 4 others
are its candidates; two thirds of the hidden rows are the pool a rule may ask, the rest judge. EVERY RULE HAS THE SAME BILL:
K rows x (M+1) prompts, a standing answer at the price of a candidate's (`--dear`: a candidate's is 1.5 times as dear).
Read by the standing prompt's level. usage: f_replay.py <half 0|1|all> [draws] [--dear]"""
import sys
from lib import *
args = [a for a in sys.argv[1:] if a[0] != "-"]
ONLY = "public" if "--public" in sys.argv else "own" if "--own" in sys.argv else None; G = {}
HALF = int(args[0]) if args and args[0] in "01" else None
DRAWS = int(args[1]) if len(args) > 1 else 150
C = 1.5 if "--dear" in sys.argv else 1.0
K = 20
rng = np.random.default_rng(11)
sv = lambda e: "s" if e[0] == "s" else "x"

M_, bank = defaultdict(dict), defaultdict(lambda: defaultdict(list))
for e in ALL:
    ds = {r["campaign"]: base(r["dataset"]) for r in load(e)["runs"]}
    for camp, v in held_out(e).items():
        for i, (arm, s) in enumerate(v):
            k = sv(e), ds[camp], tuple(sorted(s)); G[k] = group(e); M_[k].setdefault(arm, [s, i == 0]); M_[k][arm][1] &= i == 0

def weigh(d, a_i, q):
    """lift with misses and hits weighed to the shares q, 1-q; a side never asked counts as nothing known (0)"""
    m = a_i == 0
    return (q * d[:, m].mean(1) if m.any() else 0) + ((1 - q) * d[:, ~m].mean(1) if (~m).any() else 0)

def split(a, idx, n, share):
    """n rows out of idx, `share` of them misses, as far as there are any"""
    ms, hs = [i for i in idx if a[i] == 0], [i for i in idx if a[i] == 1]
    m = min(len(ms), max(int(round(n * share)), 1)); m = max(m, n - len(hs))
    return np.array(ms[:m] + hs[:n - m])

def rules(a, Y, P, M):
    n = len(a); o = rng.permutation(n); D = Y - a; bill = K * (M * C + 1)
    n = min(n, int(bill - M * C * K / 2))                       # a candidate always gets half a round at least
    out = {}
    out["blind, more rows (x1.25)"] = D[:, o[:25]].mean(1)
    i = o[:K]; out["blind, weighed by the level (60 old answers)"] = weigh(D[:, i], a[i], 1 - a[o[:min(n, K + 60)]].mean())
    for k, m in ((4, 40), (8, 40), (8, 60)):
        c = np.cumsum(a[o] == 0); N = int(np.argmax(c >= k)) + 1 if c[-1] >= k else n
        N = max(K, min(N, m, n)); r = int((bill - N) / (M * C)); q = (a[o[:N]] == 0).mean()
        ms = int((a[o[:N]] == 0).sum()); i = split(a, o[:N], r, min(ms, k, r * .6) / r)
        out[f"until {k} misses, at most {m} rows, weighed back"] = weigh(D[:, i], a[i], q)
    lv = a.mean(); sh = {0: 1 - lv, 1: 1 - lv, 2: .38, 3: .28, 4: .11}[band(lv)]      # best shares of b_anatomy
    N = min(n, {0: 22, 1: 23, 2: 25, 3: 28, 4: 28}[band(lv)]); r = int((bill - N) / (M * C))
    i = split(a, o[:N], r, sh); out["best split for the level, weighed back"] = weigh(D[:, i], a[i], (a[o[:N]] == 0).mean())
    N = min(n, 40); r = int((bill - N) / (M * C)); i = split(a, o[:N], r, 1.0)
    out["misses first, NOT weighed back"] = D[:, i].mean(1)
    if P is not None:
        z = np.log(P / (1 - P))
        # old draw: the ruler's Fisher information at the standing prompt's ability; P is the share of earlier prompts right
        dl = -z; dl = dl - dl.mean() + 0; f = lambda t: 1 / (1 + np.exp(-(t - dl)))
        t = min(np.linspace(-5, 5, 101), key=lambda t: abs(f(t).mean() - lv)); p = f(t); inf = p * (1 - p)
        j = o[np.argsort(-inf[o], kind="stable")][:K]; out["old draw: most informative at the level"] = D[:, j].mean(1)
        # the same knowledge, drawn by chance in proportion to sqrt(p(1-p)) and weighed back
        w = np.sqrt(inf); pi = np.minimum(1, K * w / w.sum())
        for _ in range(5): fx = pi >= 1; pi = np.where(fx, 1, np.minimum(1, (K - fx.sum()) * w / max(w[~fx].sum(), 1e-9)))
        u = (np.cumsum(pi[o]) + rng.random()); hit = np.floor(u) > np.floor(np.r_[u[0] - pi[o][0], u[:-1]]); j = o[hit]
        ww = 1 / pi[j]; out["bank: drawn by information, weighed back"] = (D[:, j] * ww).sum(1) / ww.sum()
    out["every row of the pool"] = D.mean(1)
    return out

if __name__ == "__main__":
    ans = defaultdict(dict)
    for e in ALL:
        d = load(e); ds = {r["cycle"]: base(r["dataset"]) for r in d["runs"]}
        for c in d["cells"]:
            if c["score"] not in ("", "err"): ans[sv(e), ds[c["cycle"]], c["row"]][c["arm"]] = float(c["score"])
    res = defaultdict(lambda: defaultdict(list))
    for (s, ds, rows), v in M_.items():
        if HALF is not None and half(ds) != HALF or ONLY not in (None, G[s, ds, rows]): continue
        arms = list(v); new = [i for i, a in enumerate(arms) if not v[a][1]]
        if len(new) < 3 or len(rows) < 60: continue
        Y = np.array([[v[a][0][q] for q in rows] for a in arms]); lv = Y.mean(1); Q = len(rows)
        CNT = np.array([[sum(ans[s, ds, q].values()), len(ans[s, ds, q])] for q in rows])
        for at in range(len(arms)):
            b = band(lv[at]); cand = [i for i in new if i != at]
            if len(cand) < 2: continue
            for _ in range(max(6, DRAWS // len(arms))):
                pick = rng.permutation(cand)[:4]; M = len(pick); pm = rng.permutation(Q); po, ju = pm[:2 * Q // 3], pm[2 * Q // 3:]
                k = CNT[po, 0] - Y[[at, *pick]][:, po].sum(0); n = CNT[po, 1] - M - 1
                P = (k + .5) / (n + 1) if (n >= 4).mean() > .9 else None
                if P is not None: P = np.clip(P, .03, .97)
                J, ja = Y[pick][:, ju].mean(1), Y[at][ju].mean()
                a, X = Y[at][po], Y[pick][:, po]
                def got(d):
                    w = int(np.argmax(d + 1e-9 * rng.random(M))); return np.array((J[w] - J.mean(), J[w] - ja if d[w] > 1e-12 else 0))
                bl = np.mean([got((X - a)[:, rng.permutation(len(po))[:K]].mean(1)) for _ in range(8)], 0)
                res[b, "blind, 20 rows (today)"][s + ds].append(np.r_[bl, 0, 0])
                for name, d in rules(a, X, P, M).items():
                    g = got(d); res[b, name][s + ds].append(np.r_[g, g - bl])
                res[b, "no information"][s + ds].append(np.r_[0, 0, -bl])
    names = list(dict.fromkeys(n for _, n in res))
    print(f"sets {ONLY or "all"}, half {HALF}, candidate's answer x{C}: points against 20 blind rows at the same bill, `pick` = chosen over the average candidate / `stands` = what stands after the round")
    for b in range(5):
        x = res[b, names[0]]
        if len(x) < 3: continue
        m = [np.mean(v, 0) for v in x.values()]; print(f"\n{NAMES[b]}: {len(m)} sets; today: pick {100 * np.mean([z[0] for z in m]):.1f}, stands {100 * np.mean([z[1] for z in m]):+.1f}")
        for n in names[1:]:
            y = [np.mean(v, 0) for v in res[b, n].values()]; f = lambda i: "%+.2f±%.2f" % tuple(100 * q for q in ds_mean([z[i] for z in y], range(len(y)))[:2])
            print(f"   {n:52}{f(2):>14}{f(3):>14}   {len(y)} sets")
