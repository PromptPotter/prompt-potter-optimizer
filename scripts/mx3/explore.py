"""Shapes that decide how to replay: score kinds, forks, dollars by role and round, how deep each arm was asked."""
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.environ.get("MECH", "/tmp/mech"))
from cells import HIDDEN, HOUSE, PUBLIC, load, rounds

for e in PUBLIC + HOUSE + HIDDEN[:1] + HIDDEN[4:5] + HIDDEN[8:9]:
    h = load(e)
    s = [c["score"] for c in h["cells"]]
    v = np.array([float(x) for x in s if x not in ("", "err")])
    print("\n", e, "graded share %.3f" % np.mean((v > 0) & (v < 1)), "err", sum(x in ("", "err") for x in s))
    graded = Counter()
    ds = {r["cycle"]: r["dataset"] for r in h["runs"]}
    for c in h["cells"]:
        if c["score"] not in ("", "err", "0", "1", "0.0", "1.0"):
            graded[ds[c["cycle"]]] += 1
    print(" graded sets", dict(graded))
    n = len({r["campaign"] for r in h["runs"]})
    usd = defaultdict(float)
    for c in h["cells"]:
        if c["cached"] != "1":
            usd[c["role"], c["round"] if c["role"] != "bench" else "-"] += float(c["usd"] or 0) * 100 / n
    for c in h["calls"]:
        usd[c["node"], c["round"]] += float(c["usd"] or 0) * 100 / n
    print(" cents a run", {f"{k[0]}/{k[1]}": round(x, 3) for k, x in sorted(usd.items())})
    print(" forked", Counter(r["forked"] for r in h["runs"]))
    depth = Counter()
    for r in rounds(e):
        for i, a in enumerate(r.arms[:-1]):
            depth[int(np.isfinite(r.score[i]).sum()), len(r.rows)] += 1
    print(" depth", dict(sorted(depth.items())[-14:]))
h = load("p_ship")
for cyc in ("p_ship000", "p_ship001", "p_ship002"):
    print([(r["round"], r["adopted_before"][:5], r["adopted_round"], r["leading"][:5], r["ending"]) for r in h["rounds"] if r["cycle"] == cyc])
    print(Counter((c["round"], c["role"], c["arm"][:5], c["cached"]) for c in h["cells"] if c["cycle"] == cyc and c["role"] != "panel"))
