"""Which reading of a run separates two versions best: d = effect/spread of a paired difference, relative to the last hidden score."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from contrasts import T
half = T.drop_duplicates("ds").set_index("ds").half
G = T[T.exp.str[0] == "g"].copy(); G["set"] = np.where(G.fam == "g_l", "L", "C")
G["lift_room"] = 100 * (G.end - G.lvl0) / (100 - G.lvl0)
G["end_a3"] = (2 * G.end + G.a3) / 3; G["end_p3"] = (2 * G.end + G.p3) / 3; G["end_pm"] = (G.end + G.pmean) / 2; G["area_pm"] = (G.area + G.pmean) / 2
G["free"] = (G.a2 + G.a3) / 2; G["free_p"] = (G.a2 + G.a3 + G.p1 + G.p2 + G.p3) / 5; G["a3p3"] = (G.a3 + G.p3) / 2; G["a3b3"] = (G.a3 + G.b3) / 2
G["logend"] = np.log((G.end + 1) / (101 - G.end)) * 25; G["cap"] = G.end.clip(upper=90)
G["passed"] = 100 * (G.end - G.lvl0 > 15)
MS = ["end", "area", "h1", "h2", "h23", "a3", "free", "b3", "p1", "b1", "w1", "p3", "pmean", "bmean", "wmean", "free_p", "a3p3", "a3b3", "end_a3", "end_p3", "end_pm", "area_pm", "logend", "lift_room", "passed"]
CON = [("L", [("K", "ds"), ("K+P", "P"), ("K+R", "R"), ("K+P+R", "P+R")]), ("C", [("K", "ds")]), ("C", [("ds", "ship")])]
def diffs(s, prs):
    F = G[G.set == s]; out = []
    for a, b in prs:
        q = F[F["var"] == a].set_index(["ds", "seed"])[MS] - F[F["var"] == b].set_index(["ds", "seed"])[MS]; q["pr"] = a; out.append(q.reset_index())
    return pd.concat(out)
DF = [diffs(s, p) for s, p in CON]
def dvals(W):
    """W: list of per-contrast weight-expanded frames"""
    r = []
    for q in W:
        e = q[MS].mean(); sd = np.sqrt(q.groupby("pr")[MS].var().mean()); r.append(e / sd)
    return pd.concat(r, axis=1)
rng = np.random.default_rng(5)
def boot(sel, B=600):
    fr = [q[q.ds.map(half).isin(sel)] for q in DF]
    pt = dvals(fr); out = []
    for _ in range(B):
        W = []
        for q in fr:
            by = {k: g for k, g in q.groupby("ds")}; ks = list(by); W.append(pd.concat([by[ks[i]] for i in rng.integers(len(ks), size=len(ks))]))
        m = dvals(W).mean(axis=1); out.append(m / m["end"])
    o = pd.DataFrame(out)
    return pd.DataFrame({"L_K": pt[0], "C_K": pt[1], "C_dsship": pt[2], "mean_d": pt.mean(axis=1), "rel": pt.mean(axis=1) / pt.mean(axis=1)["end"], "lo": o.quantile(.1), "hi": o.quantile(.9)}).round(2)
if __name__ == "__main__":
    for nm, sel in (("hunt", [0]), ("confirm", [1]), ("all", [0, 1])): print(nm, {k: len(set(q.ds[q.ds.map(half).isin(sel)])) for k, q in zip("LCc", DF)}); print(boot(sel).to_string())
