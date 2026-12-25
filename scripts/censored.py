"""Candidate readings on the rows every candidate of the round was asked (no censoring), beside the paired reading on all asked rows."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
D, X = pd.read_pickle("base.pkl"); G = pd.read_pickle("g.pkl")
for t in (1, 3):
    v, k = [], []
    for r in D.itertuples():
        c = X[r.exp, r.campaign]["cells"]; P = c[(c["round"] == t) & (c.role == "panel")].pivot_table(index="row", columns="arm", values="score", aggfunc="first").astype(float).dropna() if r.exp[0] == "g" else pd.DataFrame()
        v.append(100 * P.mean().mean() if len(P) else np.nan); k.append(len(P))
    G[f"u{t}"] = v; G[f"k{t}"] = k
G["set"] = G["set"]; print("rows every candidate saw, median", G[G.exp.str[0] == "g"][["k1", "k3"]].median().to_dict())
for s, prs in (("L", [("K", "ds"), ("K+P", "P"), ("K+R", "R"), ("K+P+R", "P+R")]), ("C", [("K", "ds")]), ("C", [("ds", "ship")])):
    F = G[G.set == s]; z = []
    for a, b in prs: q = F[F["var"] == a].set_index(["ds", "seed"])[["end", "p1", "u1", "p3", "u3"]] - F[F["var"] == b].set_index(["ds", "seed"])[["end", "p1", "u1", "p3", "u3"]]; q["pr"] = a; z.append(q)
    z = pd.concat(z); m = z.drop(columns="pr"); print(s, prs[0], "d", (m.mean() / np.sqrt(z.groupby("pr")[list(m)].var().mean())).round(2).to_dict())
