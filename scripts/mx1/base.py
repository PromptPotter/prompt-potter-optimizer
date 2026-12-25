"""One record per run: every prompt's cells by role, the crowns in order, the hidden rows. Read by every script here."""
import hashlib
import numpy as np
from collections import defaultdict
from cells import load, PUBLIC, HOUSE, HIDDEN

import re
def norm(ds): return re.sub(r"-s\d$", "", ds)
def half(ds): return int(hashlib.sha1(norm(ds).encode()).hexdigest(), 16) % 2
GROUPS = {"public": PUBLIC, "small": HOUSE, "rules": HIDDEN}

class Run: pass

def runs(exp):
    L = load(exp); by = defaultdict(list); out = []
    for r in L["runs"]: by[r["campaign"]].append(r)
    cells = defaultdict(list); rr = defaultdict(list)
    for c in L["cells"]: cells[c["cycle"]].append(c)
    for r in L["rounds"]: rr[r["cycle"]].append(r)
    for camp, cyc in by.items():
        R = Run(); R.exp, R.camp, R.seed = exp, camp, cyc[0]["seed"]
        R.ds = norm(cyc[0]["dataset"]); R.cycles = [c["cycle"] for c in cyc]
        R.ev = defaultdict(dict)      # (arm, role, cycleindex, round) -> {row: score}
        R.usd = defaultdict(float); R.bench = {}
        for i, c in enumerate(R.cycles):
            for x in cells[c]:
                rnd = int(x["round"] or 0)
                R.usd[x["role"]] += 0 if x["cached"] == "1" else float(x["usd"] or 0)
                if x["score"] in ("", "err"): continue
                if x["role"] == "bench": R.bench.setdefault(x["arm"], {})[x["row"]] = float(x["score"]); continue
                R.ev[x["arm"], x["role"], i, rnd][x["row"]] = float(x["score"])
        R.rounds = [(i, int(z["round"]), z["adopted_before"], z["leading"], z["ending"]) for i, c in enumerate(R.cycles) for z in sorted(rr[c], key=lambda z: int(z["round"]))]
        out.append(R)
    return out

def boot(vals, n=4000, seed=0):
    """vals: {dataset: [numbers]} -> mean over datasets, and its error over datasets."""
    m = np.array([np.mean(v) for v in vals.values() if len(v)])
    if len(m) < 2: return (float(m.mean()) if len(m) else np.nan), np.nan
    g = np.random.default_rng(seed); b = m[g.integers(0, len(m), (n, len(m)))].mean(1)
    return float(m.mean()), float(b.std())
