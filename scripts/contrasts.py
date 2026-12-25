"""Paired contrasts of versions: effect, spread over datasets, and their ratio, per reading."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
T = pd.read_pickle("t.pkl")
G = T[T.exp.str[0] == "g"].copy(); G["set"] = np.where(G.fam == "g_l", "L", "C")
def pair(F, a, b, ms):
    A = F[F["var"] == a].set_index(["ds", "seed"])[ms]; B = F[F["var"] == b].set_index(["ds", "seed"])[ms]
    return (A - B).dropna(how="all")
def comps(x):
    """x: Series over (ds, seed), 2 seeds: between-dataset variance, within-dataset (run) variance of a paired difference"""
    w = x.unstack(); 
    if w.shape[1] < 2: return np.nan, np.nan
    vw = (w.iloc[:, 0] - w.iloc[:, 1]).var(ddof=0) / 2 if 0 else ((w.iloc[:, 0] - w.iloc[:, 1]) ** 2).mean() / 2
    return w.mean(axis=1).var(ddof=1) - vw / 2, vw
MS = ["end", "area", "area2", "h1", "h2", "h23", "a2", "a3", "a23", "p1", "p2", "p3", "pmean", "b1", "bmean", "w1", "wmean", "f1"]
C = [("L K-ds", "L", "K", "ds"), ("L KP-P", "L", "K+P", "P"), ("L KR-R", "L", "K+R", "R"), ("L KPR-PR", "L", "K+P+R", "P+R"), ("L P-ds", "L", "P", "ds"), ("L KP-K", "L", "K+P", "K"), ("L R-ds", "L", "R", "ds"), ("L KR-K", "L", "K+R", "K"), ("C K-ds", "C", "K", "ds"), ("C ds-ship", "C", "ds", "ship"), ("C K-ship", "C", "K", "ship")]
if __name__ == "__main__":
    out = {}
    for n, s, a, b in C:
        P = pair(G[G.set == s], a, b, MS)
        out[n] = P
        print(n, len(P))
        print(pd.DataFrame({"eff": P.mean(), "sd": P.std(), "d": P.mean() / P.std(), "sd_int": [np.sqrt(max(0, comps(P[m])[0])) if s == "C" else np.nan for m in MS], "sd_run": [np.sqrt(comps(P[m])[1]) if s == "C" else np.nan for m in MS]}).round(2).T.to_string())
