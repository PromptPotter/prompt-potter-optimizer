"""The standing version's runs kept and used against every challenger; cheap sets; prices of the designs."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
G = pd.read_pickle("g.pkl"); rng = np.random.default_rng(8)
C = G[G.set.isin(["L", "C"])]; c = C.groupby("ds").marg.mean(); hf = C.groupby("ds").half.first(); med = c.median()
def df(s, prs):
    F = G[G.set == s]; o = []
    for a, b in prs: q = (F[F["var"] == a].set_index(["ds", "seed"]).end - F[F["var"] == b].set_index(["ds", "seed"]).end).reset_index(); q["pr"] = a; o.append(q)
    return pd.concat(o)
Q = {"L K": df("L", [("K", "ds"), ("K+P", "P"), ("K+R", "R"), ("K+P+R", "P+R")]), "C K": df("C", [("K", "ds")]), "C ds-ship": df("C", [("ds", "ship")])}
def ratio(sets_all, cc):
    cheap = cc[sets_all] < med; w = []
    for q in Q.values():
        z = pd.concat([q[q.ds == d].assign(cheap=cheap.iloc[i]) for i, d in enumerate(sets_all)] or [q[:0]]); d = {}
        for k, g in (("all", z), ("cheap", z[z.cheap])): d[k] = g.end.mean() / np.sqrt(g.groupby("pr").end.var().mean()) if len(g) > 2 else np.nan
        w.append(d)
    a = pd.DataFrame(w).mean(); s = cc[sets_all]; return a["cheap"] / a["all"], (a["cheap"] / a["all"]) ** 2 * s.mean() / s[cheap.values].mean()
for h in (0, 1, None):
    K = np.array(c.index if h is None else c.index[hf == h]); b = np.array([ratio(rng.choice(K, len(K)), c) for _ in range(150)]); r = ratio(K, c)
    print("cheap half of the sets, half", h, "n", len(K), "d ratio", round(r[0], 2), "info per cent x", round(r[1], 2), "80%", np.nanquantile(b[:, 1], [.1, .9]).round(2))
f = lambda F: {k: round(float(F[k].mean()), 4) for k in ("marg", "shared", "row")}
ds = C[(C["var"] == "ds")]; pr = {"rules ds": f(ds), "rules ds cheap12": f(ds[ds.ds.map(c) < med]), "rules ship": f(C[C["var"] == "ship"]), "house ds": f(G[(G.set == "D") & (G["var"] == "ds")]), "public ds": f(G[(G.set == "P") & (G["var"] == "ds")])}; print(pr)
print("today a pair in cents (ds on rules; ship on rules):", [round(2 * F.marg.mean() + F.shared.mean() + F.c_bench0.mean() + 2 * (F.c_bench - F.c_bench0).mean(), 2) for F in (C[(C["var"] == "ds") & (C.set == "C")], C[C["var"] == "ship"])])
S0 = 14.5 / np.sqrt(2)
def seqbank(eff, N0, kmax, c, fut, sv=0., N=20000, S=S0, sets=12):
    off = rng.normal(0, S / np.sqrt(N0), N) + rng.normal(0, sv / np.sqrt(sets), N) if N0 else 0; tot = np.zeros(N); used = np.full(N, kmax * sets); al = np.ones(N, bool); go = np.zeros(N, bool); full = np.sqrt(S * S / N0 + S * S / (kmax * sets))
    for k in range(1, kmax + 1):
        n = k * sets; tot += rng.normal(eff * sets, S * np.sqrt(sets), N); m = tot / n - off; se = np.sqrt(S * S / N0 + S * S / n)
        g = al & (m > c * full * (full / se if 0 else 1) * (se / full) ** 0) & (m / se > c); go |= g; used[g] = n; al &= ~g
        q = al & ((5 - m) / se > fut) if k < kmax else al; used[q] = n; al &= ~q
    return round(go.mean(), 3), round(used.mean(), 1)
for nm, a in (("strict 2.5%", .025), ("5%", .05), ("loose 20%", .2)):
    for N0 in (24, 36, 60, 120):
        best = None
        for kmax in range(1, 13):
            for fut in (.8, 1.2, 1.6, 2.0):
                for cc in np.arange(.7, 2.8, .05):
                    if seqbank(0, N0, kmax, cc, fut, N=2500)[0] <= a:
                        p5, n5 = seqbank(5, N0, kmax, cc, fut, N=2500)
                        if p5 >= .8:
                            n0 = seqbank(0, N0, kmax, cc, fut, N=2500)[1]
                            if best is None or n0 + n5 < best[0]: best = (n0 + n5, kmax, fut, round(cc, 2))
                        break
        if best: print(nm, "standing runs", N0, "looks", best[1], "quit", best[2], "go z", best[3], {e: seqbank(e, N0, *best[1:2], best[3], best[2]) for e in (-5, 0, 3, 5, 10)}, "with set x version sd 5:", {e: seqbank(e, N0, best[1], best[3], best[2], 5.) for e in (0, 5)})
        else: print(nm, "standing runs", N0, "not reachable")
