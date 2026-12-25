"""Shared loading for the mx6 study. MECH = the folder holding cells.py and data/."""
import hashlib, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.environ.get("MECH", "../../mx/briefs/mech"))
import cells as C
EXPS = [e for g in (C.PUBLIC, C.HOUSE, C.HIDDEN) for e in g]
half = lambda n: int(hashlib.sha1(n.encode()).hexdigest(), 16) % 2
kind = lambda e: "public" if e.startswith("p_") else "own"
def table(k, exps=EXPS):
    out = []
    for e in exps:
        d = pd.DataFrame(C.load(e)[k]); d["exp"] = e; out.append(d)
    d = pd.concat(out, ignore_index=True)
    for c in ("seq","round","cached","tok_in","tok_out","usd","reasoning","prompt_chars","change_chars","from_critique","adopted_round","forked","rounds_closed"):
        if c in d: d[c] = pd.to_numeric(d[c], errors="coerce")
    if "score" in d: d["score"] = pd.to_numeric(d["score"], errors="coerce")
    return d
def boot(v, g, B=4000, seed=0):
    """mean over datasets of the dataset means, and its bootstrap standard error (whole datasets)."""
    m = pd.Series(np.asarray(v, float)).groupby(np.asarray(g)).mean().dropna().values
    if len(m) < 2: return (m.mean() if len(m) else np.nan), np.nan
    r = np.random.default_rng(seed)
    return m.mean(), m[r.integers(0, len(m), (B, len(m)))].mean(1).std()
import re
base = lambda n: re.sub(r"-s\d+$", "", n)   # the public sets come as three draws -s1..-s3: one dataset
def panel():
    """one row per (round, arm, row) of every closed round whose adopted prompt was asked again, first answer kept."""
    c = table("cells"); r = table("runs"); q = table("rounds")
    c = c[c.role.isin(["panel", "adopted"]) & (c["round"] > 0)]
    c = c.merge(r[["cycle","campaign","dataset","seed","forked","solver_model"]], on="cycle")
    q["electable"] = q.electable.fillna("")
    c = c.merge(q[["cycle","round","adopted_before","leading","ending","electable"]], on=["cycle","round"])
    c = c.sort_values("seq").drop_duplicates(["cycle","round","arm","row"], keep="last")
    c["ds"] = c.dataset.map(base); c["kind"] = c.exp.map(kind); c["is_ad"] = c.arm == c.adopted_before
    k = c[c.is_ad].groupby(["cycle","round"]).size()
    return c[pd.MultiIndex.from_frame(c[["cycle","round"]]).isin(k.index)].reset_index(drop=True)
