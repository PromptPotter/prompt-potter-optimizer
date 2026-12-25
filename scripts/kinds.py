import numpy as np, pandas as pd, itertools, warnings; warnings.filterwarnings("ignore")
from contrasts import T, pair, comps
D, X = pd.read_pickle("base.pkl")
G = T.copy(); G["set"] = G.fam.map(lambda f: {"g_l": "L", "g_c": "C", "g_s": "C", "d": "D", "p": "P"}[f])
G["c_run"] = G.c_ans + G.c_opt
print(G.groupby(["set", "var"])[["c_run", "c_opt", "c_bench", "c_r1", "c_r2", "c_r3"]].mean().round(3))
# noise of the graded rows themselves inside a pair: sd over rows of (A-B) / sqrt(n)
def rown(s, a, b):
    F = G[G.set == s]; out = []
    A = {(r.ds, r.seed): r for r in F[F["var"] == a].itertuples()}; B = {(r.ds, r.seed): r for r in F[F["var"] == b].itertuples()}
    S = D.set_index(["exp", "campaign"]).stand
    for k in A.keys() & B.keys():
        x, y = A[k], B[k]; bx, by = X[x.exp, x.campaign]["bench"], X[y.exp, y.campaign]["bench"]
        u, v = bx.get(S[x.exp, x.campaign][-1]), by.get(S[y.exp, y.campaign][-1])
        if u and v:
            q = [u[i] - v[i] for i in u if i in v]
            if len(q) > 20: out.append(np.var(q, ddof=1))
    return 1e4 * np.mean(out) if out else np.nan
rows = []
for s, prs in {"L": [("K","ds"),("K+P","P"),("K+R","R"),("P","ds"),("K+P","K"),("R","ds"),("K+R","K")], "C": [("K","ds"),("ds","ship"),("K","ship")], "D": list(itertools.combinations(["glmw","glmf","ship","ds"],2)), "P": [("K","ds"),("ship","ds"),("ship","K"),("ship","old"),("ds","old")]}.items():
    for a, b in prs:
        P = pair(G[G.set == s], a, b, ["end"])["end"].dropna(); vi, vr = comps(P); rv = rown(s, a, b)
        zero = (P == 0).mean()
        rows.append((s, a, b, len(P), P.mean(), P.unstack().mean(axis=1).std() / np.sqrt(P.index.get_level_values(0).nunique()), P.std(), np.sqrt(max(vi, 0)) if vi == vi else np.nan, np.sqrt(vr), np.sqrt(rv), np.sqrt(rv / {"L":150,"C":150}.get(s,100)), zero))
print(pd.DataFrame(rows, columns="set a b n eff se sd sd_set sd_run sd_row noise_rows zero".split()).round(2).to_string())
