"""Spread of a pair by kind of set; flat sets; early signs; cost differences."""
import numpy as np, pandas as pd, itertools, warnings; warnings.filterwarnings("ignore")
G = pd.read_pickle("g.pkl"); rng = np.random.default_rng(3)
def pr(s, a, b, m="end"):
    F = G[G.set == s]; return (F[F["var"] == a].set_index(["ds", "seed"])[m] - F[F["var"] == b].set_index(["ds", "seed"])[m]).dropna()
def cb(fn, ks, B=1000):
    v = [fn(rng.choice(ks, len(ks))) for _ in range(B)]; return np.round(np.nanstd(v), 2)
print("== run noise: seed 1 against seed 2 of one version on one set, sd of a run's end")
for s in "CDP":
    F = G[(G.set == s) & (G["var"] != "old")]
    for v, f in F.groupby("var"):
        w = f.pivot_table(index="ds", columns="seed", values="end"); w0 = f.pivot_table(index="ds", columns="seed", values="lvl0"); q = w.var(axis=1, ddof=1); q0 = (w - w0).var(axis=1, ddof=1)
        print(s, v, "sd end", round(np.sqrt(q.mean()), 1), "sd lift", round(np.sqrt(q0.mean()), 1), "cents", round(f.marg.mean(), 2))
print("== pair spread (dispersion about the pair's mean), rms over pairs")
for s, prs in {"C": [("K", "ds"), ("ds", "ship"), ("K", "ship")], "D": list(itertools.combinations(["ds", "ship", "glmf", "glmw"], 2)), "P": [("K", "ds"), ("ship", "ds"), ("ship", "K")], "L": [("P", "ds"), ("K", "ds"), ("K+P", "P"), ("K+R", "R"), ("K+P+R", "P+R"), ("K+P", "K")]}.items():
    Z = {p: pr(s, *p) for p in prs}; ks = sorted({k for z in Z.values() for k in z.index.get_level_values(0)})
    f = lambda K: np.sqrt(np.mean([np.concatenate([z.xs(k).to_numpy() for k in K]).var(ddof=1) for z in Z.values()]))
    print(s, round(f(ks), 1), "+-", cb(f, ks, 400), {h: round(f([k for k in ks if G[G.ds == k].half.iloc[0] == h]), 1) for h in (0, 1)})
print("== flat sets. L: a set is flat when K and ds end within 5 points; judged on P-less versions' three other pairs")
E0 = G[G.set == "L"].pivot_table(index="ds", columns="var", values="end"); c0 = G[G.set == "L"].groupby("ds").marg.mean(); hf = G.groupby("ds").half.first()
flat = (E0["K"] - E0["ds"]).abs() < 5
o = pd.concat([E0["K+P"] - E0["P"], E0["K+R"] - E0["R"], E0["K+P+R"] - E0["P+R"]], axis=1)
o2 = pd.concat([E0["P+R"] - E0["R"], E0["P"] - E0["R"], E0["K+P"] - E0["K+R"]], axis=1)
def rep(n, d, keep, c):
    a = d.mean(axis=1) if d.ndim > 1 else d
    dv = lambda z: (z.stack().mean() / np.sqrt(z.var().mean())) if z.ndim > 1 else z.mean() / z.std()
    A, B = dv(d), dv(d[keep]); print(f"{n}: keep {keep.sum()}/{len(keep)}, cents kept {c[keep].sum()/c.sum():.2f}, d {A:.2f} -> {B:.2f}, info per cent x{(B/A)**2*keep.sum()/len(keep)*c.sum()/c[keep].sum():.2f}")
print(pd.DataFrame({"flat": flat, "half": hf[flat.index], "cents": c0.round(2), "other": o.mean(axis=1).round(1)}).T.to_string())
for h in (0, 1, None):
    ix = E0.index if h is None else E0.index[hf[E0.index] == h]; rep(f"L half {h}", o.loc[ix], ~flat[ix], c0[ix])
F = G[G.set == "C"]; w = F.pivot_table(index="ds", columns=["seed", "var"], values="end"); c1 = F.groupby("ds").marg.mean()
for a, b in (("1", "2"), ("2", "1")):
    fl = (w[a].max(axis=1) - w[a].min(axis=1)) < 5; st = F.groupby("ds").lvl0.mean()
    for h in (0, 1, None):
        ix = w.index if h is None else w.index[hf[w.index] == h]
        for p, q in (("K", "ds"), ("K", "ship"), ("ds", "ship")): rep(f"C seed {a}->{b} half {h} {p}-{q} flat {list(fl.index[fl])}", (w[b][p] - w[b][q])[ix], ~fl[ix], c1[ix])
print("== early signs: correlation with the end inside a set (set-seed mean removed), and of version differences")
sg = ["h1", "h2", "b1", "p1", "w1", "f1", "a2", "b2", "p2", "a3", "p3", "b3"]
for s in "LCDP":
    F = G[(G.set == s) & (G["var"] != "old")].copy(); z = F[sg + ["end"]] - F.groupby(["ds", "seed"])[sg + ["end"]].transform("mean"); z["ds"] = F.ds
    print(s, {k: (round(z[k].corr(z.end), 2)) for k in sg}, "se", cb(lambda K: pd.concat([z[z.ds == k] for k in K])[["b1", "end"]].corr().iloc[0, 1], z.ds.unique(), 200))
print("== cents of a run: log ratio of a pair")
for s, a, b in (("C", "K", "ds"), ("C", "ds", "ship"), ("L", "P", "ds"), ("L", "K", "ds"), ("L", "K+P", "K"), ("D", "ds", "ship"), ("P", "K", "ds"), ("P", "ship", "ds")):
    G["lc"] = np.log(G.marg); z = pr(s, a, b, "lc"); print(s, a, b, "mean ratio", round(np.exp(z.mean()), 2), "sd log", round(z.std(), 2), "pairs for -25% at 80%:", int(np.ceil(7.85 * z.var() / np.log(.75) ** 2 + 2)))
