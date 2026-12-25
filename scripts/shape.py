"""Rounds, hidden rows, cents: what a cent of comparison buys. Marginal cents of a run beside another version on the same set and seed."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from contrasts import T
D, X = pd.read_pickle("base.pkl"); D["i"] = D.index
G = T.copy(); G["set"] = G.fam.map({"g_l": "L", "g_c": "C", "g_s": "C", "d": "D", "p": "P"})
rows = []
for r in D.itertuples():
    x = X[r.exp, r.campaign]; c = x["cells"]; g = c.groupby(["round", "role"]).usd.sum() * 100
    last = r.stand[-1]; q = None
    o = {"shared": g.get((0, "origin"), 0) + g.get((1, "adopted"), 0)}
    opt = G.c_r1[r.i], G.c_r2[r.i], G.c_r3[r.i]
    o["m1"] = opt[0] - g.get((1, "adopted"), 0); o["m2"] = opt[1]; o["m3"] = opt[2]; o["over"] = g.xs("overlap", level="role").sum() if "overlap" in g.index.get_level_values(1) else 0
    o["row"] = G.c_bench[r.i] / max(1, sum(len(v) for v in x["bench"].values()))
    o["rest"] = sum(G[f"c_r{t}"][r.i] for t in (4, 5) if f"c_r{t}" in G) ; rows.append(o)
G = pd.concat([G, pd.DataFrame(rows, index=G.index)], axis=1)
G["marg"] = G.m1 + G.m2 + G.m3 + G.rest - G.over
if __name__ == "__main__":
    print(G.groupby(["set", "var"])[["shared", "m1", "m2", "m3", "rest", "over", "marg", "row"]].mean().round(4).to_string())
    G.to_pickle("g.pkl")
    # per-round efficiency
    CON = {"L K": ("L", [("K", "ds"), ("K+P", "P"), ("K+R", "R"), ("K+P+R", "P+R")]), "C K": ("C", [("K", "ds")]), "C ds-ship": ("C", [("ds", "ship")])}
    def df(s, prs, half=None):
        F = G[G.set == s]; F = F if half is None else F[F.half == half]; o = []
        for a, b in prs:
            q = F[F["var"] == a].set_index(["ds", "seed"])[["h1", "h2", "h3"]] - F[F["var"] == b].set_index(["ds", "seed"])[["h1", "h2", "h3"]]; q["pr"] = a; o.append(q.reset_index())
        return pd.concat(o)
    rng = np.random.default_rng(1)
    def dd(q): return q[["h1", "h2", "h3"]].mean() / np.sqrt(q.groupby("pr")[["h1", "h2", "h3"]].var().mean())
    for h in (0, 1, None):
        F = [df(*v, half=h) for v in CON.values()]; pt = pd.concat([dd(q) for q in F], axis=1); pt.columns = list(CON)
        o = []
        for _ in range(500):
            z = []
            for q in F:
                by = [g for _, g in q.groupby("ds")]; z.append(dd(pd.concat([by[i] for i in rng.integers(len(by), size=len(by))])))
            m = pd.concat(z, axis=1).mean(axis=1); o.append(m / m["h3"])
        o = pd.DataFrame(o); pt["rel"] = pt.mean(axis=1) / pt.mean(axis=1)["h3"]; pt["lo"] = o.quantile(.1); pt["hi"] = o.quantile(.9)
        c = G[G.set.isin(["L", "C"]) & (G["var"] != "ship")][["m1", "m2", "m3", "row"]].mean(); cost = np.cumsum([c.m1, c.m2, c.m3]) + 150 * c.row
        pt["cents"] = cost; pt["eff_per_cent_rel"] = pt.rel ** 2 / pt.cents * pt.cents.iloc[2]; print("half", h); print(pt.round(3))
    for s, prs in (("L", CON["L K"][1]), ("C", CON["C K"][1]), ("C", CON["C ds-ship"][1])):
        q = df(s, prs); print(s, "effect", q[["h1", "h2", "h3"]].mean().round(1).to_dict(), "sd", np.sqrt(q.groupby("pr")[["h1", "h2", "h3"]].var().mean()).round(1).to_dict())
    # public: old v ship, on the endpoint of the same seeds
    P = G[G.set == "P"].copy(); P["sd2"] = np.where(P["var"] == "old", P.ds.str.extract(r"-s(\d)$")[0], P.seed); P["d2"] = P.ds.str.replace(r"-s\d$", "", regex=True)
    q = P.pivot_table(index=["d2", "sd2"], columns="var", values="end"); q0 = P.pivot_table(index=["d2", "sd2"], columns="var", values="lvl0")
    for a, b in (("ship", "old"), ("ship", "ds"), ("K", "ds")):
        for nm, v in (("end", q[a] - q[b]), ("lift", q[a] - q0[a] - q[b] + q0[b])):
            v = v.dropna(); w = v.unstack().mean(axis=1); print(a, b, nm, len(v), round(v.mean(), 1), "+-", round(w.std() / np.sqrt(len(w)), 1), "sd", round(v.std(), 1))
    # flat sets
    z = P[P["var"] != "old"].groupby("d2").agg(start=("lvl0", "mean"), gain=("end", "mean")); z["gain"] -= z.start
    z["sd_pair"] = pd.concat([(q[a] - q[b]) for a, b in (("ship", "ds"), ("K", "ds"), ("ship", "K"))], axis=1).pow(2).mean(axis=1).groupby("d2").mean().pow(.5); print(z.round(1))
    for s in "LCD":
        F = G[G.set == s]; q = F.pivot_table(index=["ds", "seed"], columns="var", values="end"); z = F.groupby("ds").agg(start=("lvl0", "mean"), half=("half", "first"), cents=("marg", "mean"))
        for v in q: z[v] = q[v].groupby("ds").mean()
        print(z.round(1).to_string())
