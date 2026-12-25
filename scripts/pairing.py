"""Is the seed worth pairing on; can the standing version's runs be reused; flat sets without shared rounds; checks."""
import os, sys, itertools, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, os.environ["MECH"]); import cells
G = pd.read_pickle("g.pkl"); rng = np.random.default_rng(2)
for e in ("p_ship", "p_ds", "p_K", "p_old"):
    h = cells.held_out(e); t = {k: 100 * np.mean(list(v[-1][1].values())) for k, v in h.items()}; g = G[G.exp == e]; print(e, "end agrees with the last graded prompt in", int((abs(g.end - g.campaign.map(t)) < 1e-9).sum()), "of", len(g), round(g.end.mean(), 1))
print("== spread of A-B on one set: same seed / other seed (end); the same on the lift over the start")
for s, vs in (("C", ["K", "ds", "ship"]), ("D", ["ds", "ship", "glmf", "glmw"]), ("P", ["K", "ds", "ship"])):
    F = G[(G.set == s) & G["var"].isin(vs)]
    for m in ("end", "lift"):
        F = F.assign(lift=F.end - F.lvl0); W = F.pivot_table(index="ds", columns=["var", "seed"], values=m); sd = sorted(F.seed.unique()); ks = W.index
        def q(w):
            a, b = [], []
            for x, y in itertools.combinations(vs, 2):
                same = np.stack([w[x][i] - w[y][i] for i in sd], 1); oth = np.stack([w[x][i] - w[y][j] for i in sd for j in sd if i != j], 1); mu = same.mean()
                a.append(np.nanmean((same - mu) ** 2)); b.append(np.nanmean((oth - mu) ** 2))
            return np.mean(a), np.mean(b)
        a, b = q(W); bt = [q(W.loc[rng.choice(ks, len(ks))]) for _ in range(400)]
        for h in (0, 1):
            k = [z for z in ks if G[G.ds == z].half.iloc[0] == h]; aa, bb = q(W.loc[k]); print("   half", h, round(aa ** .5, 1), round(bb ** .5, 1), end="")
        print("\n", s, m, "same", round(a ** .5, 1), "other", round(b ** .5, 1), "variance ratio other/same", round(b / a, 2), "+-", round(np.std([y / x for x, y in bt]), 2))
print("== parts of a run's end: version x set and run, per kind (variances)")
for s, vs in (("C", ["K", "ds", "ship"]), ("D", ["ds", "ship", "glmf", "glmw"]), ("P", ["K", "ds", "ship"])):
    F = G[(G.set == s) & G["var"].isin(vs)]; ks = F.ds.unique()
    def comp(K):
        f = pd.concat([F[F.ds == k].assign(ds=f"{k}{i}") for i, k in enumerate(K)]); vr = f.groupby(["ds", "var"]).end.var(ddof=1).mean(); n = F.seed.nunique()
        w = f.groupby(["ds", "var"]).end.mean().unstack(); r = w.sub(w.mean(1), axis=0).sub(w.mean(0), axis=1) + w.mean().mean(); k, v = r.shape; return vr, (r ** 2).sum().sum() / ((k - 1) * (v - 1)) - vr / n
    a = comp(ks); b = np.array([comp(rng.choice(ks, len(ks))) for _ in range(200)]); print(s, "run sd", round(a[0] ** .5, 1), "set x version sd", round(np.sign(a[1]) * abs(a[1]) ** .5, 1), "80% of", np.round([np.sign(z) * abs(z) ** .5 for z in np.quantile(b[:, 1], [.1, .9])], 1))
print("== flat sets again: judged by pairs that share no round with the judge")
L = G[G.set == "L"]; E = L.pivot_table(index="ds", columns="var", values="end"); c = L.groupby("ds").marg.mean(); hf = L.groupby("ds").half.first()
for (a, b), oth in {("K", "ds"): [("K+P", "P"), ("K+P+R", "P+R")], ("K+P", "P"): [("K", "ds"), ("K+R", "R")]}.items():
    for cut in (3, 5, 10):
        fl = (E[a] - E[b]).abs() < cut
        for h in (0, 1, None):
            ix = E.index if h is None else E.index[hf == h]; o = pd.concat([E[x] - E[y] for x, y in oth], axis=1).loc[ix]; k = ~fl[ix]
            d = lambda z: z.stack().mean() / np.sqrt(z.var().mean()); print(a, b, "cut", cut, "half", h, "keep", k.sum(), "of", len(k), "d", round(d(o), 2), round(d(o[k]), 2) if k.sum() > 1 else None, "info per cent x", round((d(o[k]) / d(o)) ** 2 * k.mean() * c[ix].sum() / c[ix][k].sum(), 2) if k.sum() > 1 else None)
print("== dear sets"); C = G[G.set.isin(["L", "C"])]; z = C.groupby("ds").agg(c=("marg", "mean"), h=("half", "first")); z["cents_share"] = z.c / z.c.sum(); w = C[C["var"].isin(["K", "ds"])].pivot_table(index="ds", columns="var", values="end", aggfunc="mean"); z["Kds"] = w["K"] - w["ds"]
z = z.sort_values("c"); print(z.round(2).T.to_string()); print("cheap half of the sets: d K-ds", round(z.Kds[:12].mean() / z.Kds[:12].std(), 2), "cents", round(z.c[:12].mean(), 2), "| dear half", round(z.Kds[12:].mean() / z.Kds[12:].std(), 2), round(z.c[12:].mean(), 2))
print("== transfer"); 
def eff(s, a, b):
    F = G[G.set == s]; q = (F[F["var"] == a].set_index(["ds", "seed"]).end - F[F["var"] == b].set_index(["ds", "seed"]).end).dropna().groupby("ds").mean(); return q
A, Bb, Cc, Dd = eff("C", "ds", "ship"), eff("D", "ds", "ship"), eff("P", "ds", "ship"), eff("P", "K", "ds")
for n, q in (("C ds-ship", A), ("D ds-ship", Bb), ("P ds-ship", Cc), ("P K-ds", Dd), ("C K-ds", eff("C", "K", "ds")), ("L K-ds", eff("L", "K", "ds"))): print(n, round(q.mean(), 1), "+-", round(q.std() / len(q) ** .5, 1), "p sign", (q > 0).sum(), (q < 0).sum())
