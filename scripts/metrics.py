"""Every reading of a run that could stand for 'how good is this version', in points (x100)."""
import numpy as np, pandas as pd, sys, warnings
warnings.filterwarnings("ignore")
def mets(r, x):
    b, c, m = x["bench"], x["cells"], {}
    lv = [100 * np.mean(list(b[a].values())) if a in b else np.nan for a in r.stand]
    m["lvl0"] = lv[0]
    R = min(3, len(lv) - 1)
    for t in range(1, len(lv)): m[f"h{t}"] = lv[t]
    m["end"] = lv[-1]; m["area"] = np.mean(lv[1:])
    if len(lv) > 3: m["area2"] = np.mean(lv[1:3]); m["h23"] = np.mean(lv[2:4])
    base = c[c.role == "adopted"]
    for t in range(1, len(lv)):
        g = c[c["round"] == t]; ad = g[(g.role == "adopted")].drop_duplicates("row").set_index("row")["score"].astype(float) * 100
        P = g[g.role == "panel"].pivot_table(index="row", columns="arm", values="score", aggfunc="first").astype(float) * 100
        if not len(ad) or not P.shape[1]: continue
        m[f"a{t}"] = ad.mean()                                  # the standing prompt on this round's fresh rows
        D = P.sub(ad.reindex(P.index), axis=0)
        dd = D.mean(); n = D.notna().sum(); m[f"ncut{t}"] = (n < len(ad)).mean()
        m[f"p{t}"] = ad.mean() + dd.mean()                      # its proposals' mean level, each paired on the rows it was asked
        v = (D.var() / n).fillna(2500); k = n / (n + 2500 / 64)
        m[f"b{t}"] = ad.mean() + (dd.mean() + k * (dd - dd.mean())).max()   # its best proposal, shrunk to the round's mean
        m[f"w{t}"] = 100 * (dd > 0).mean()                      # share of proposals above the standing prompt
        first = g[g.role == "panel"].groupby("arm").apply(lambda q: tuple(q.sort_values("seq").row[:16]), include_groups=False)
        rows = first.iloc[0]
        m[f"f{t}"] = P.reindex(list(rows)).mean().mean() if all(set(z) == set(rows) for z in first) else np.nan
    ts = [t for t in range(1, len(lv)) if f"p{t}" in m]
    m["pmean"] = np.mean([m[f"p{t}"] for t in ts]); m["bmean"] = np.mean([m[f"b{t}"] for t in ts]); m["wmean"] = np.mean([m[f"w{t}"] for t in ts])
    if "a3" in m and "a2" in m: m["a23"] = (m["a2"] + m["a3"]) / 2
    return m
def table(D, X):
    M = pd.DataFrame([mets(r, X[r.exp, r.campaign]) for r in D.itertuples()], index=D.index)
    return pd.concat([D, M], axis=1)
if __name__ == "__main__":
    D, X = pd.read_pickle("base.pkl"); T = table(D, X); T.drop(columns="stand").to_pickle("t.pkl")
    print(T.groupby(["fam", "var"])[["lvl0", "h1", "h2", "h3", "area", "a2", "a3", "p1", "p2", "p3", "b1", "w1", "f1", "ncut1"]].mean().round(1).to_string())
    print(T.isna().groupby(T.fam).mean()[["h1","h2","h3","a2","a3","p1","f1"]])
