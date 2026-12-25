"""Every run as a path: after each round, what stands, what was seen, what it cost, and its worth on answers no choice read.
Worth: hidden rows (own `g_*` sets, graded at each adoption); on the others the origin's rows asked again (`overlap`), paired with the origin."""
from collections import defaultdict

import numpy as np

from common import base, held_out, load


def paths(exp):
    h = load(exp)
    ho = held_out(exp)
    camp = defaultdict(list)
    for r in h["runs"]:
        camp[r["campaign"]].append(r)
    cells, calls, rnds = defaultdict(list), defaultdict(float), defaultdict(dict)
    for c in h["cells"]:
        cells[c["cycle"]].append(c)
    for c in h["calls"]:
        calls[c["cycle"], int(c["round"] or 0)] += 100 * float(c["usd"] or 0)
    for r in h["rounds"]:
        rnds[r["cycle"]][int(r["round"])] = r
    out = []
    for name, cycles in camp.items():
        if len(cycles) > 1:
            continue  # restarted from an earlier round: two lines, read apart
        cyc = cycles[0]["cycle"]
        ox, ov, pan, usd = {}, defaultdict(dict), defaultdict(lambda: defaultdict(dict)), defaultdict(float)
        for c in cells[cyc]:
            if c["role"] == "bench":
                continue
            r = int(c["round"] or 0)
            if c["cached"] != "1":
                usd[r, c["role"]] += 100 * float(c["usd"] or 0)
            if c["score"] in ("", "err"):
                continue
            s = float(c["score"])
            if c["role"] == "origin":
                ox[c["row"]] = s
            elif c["role"] == "overlap":
                ov[c["arm"]][c["row"]] = s
            if c["role"] in ("panel", "adopted"):
                pan[r][c["arm"]][c["row"]] = s
        for r in pan:  # origin rows a walk had already asked belong to the reading of the origin's panel too
            for a, by in pan[r].items():
                for q, s in by.items():
                    if q in ox:
                        ov[a].setdefault(q, s)
        graded = {a: np.mean(list(v.values())) for a, v in ho.get(name, [])}
        o = rnds[cyc][0]["leading"]

        def worth(a):
            if a == o:
                return 0.0, graded.get(o)
            q = [k for k in ov[a] if k in ox]
            return (np.mean([ov[a][k] - ox[k] for k in q]) if len(q) >= 15 else np.nan), graded.get(a)

        steps = []
        for r in sorted(rnds[cyc]):
            e = rnds[cyc][r]
            stands = e["leading"] if e["ending"] in ("crowned", "adopted", "reelected") else e["adopted_before"]
            ad = pan[r].get(e["adopted_before"], {})
            lifts = {a: np.mean([v[q] - ad[q] for q in v if q in ad]) for a, v in pan[r].items() if a != e["adopted_before"] and len([q for q in v if q in ad]) >= 0.95 * len(ad) > 0}
            w, g = worth(stands)
            steps.append(dict(round=r, ending=e["ending"], stands=stands, adopted=np.mean(list(ad.values())) if ad else np.nan,
                              lift=lifts.get(e["leading"], 0.0) if e["ending"] == "crowned" else 0.0, best=max(lifts.values(), default=-1.0),
                              n=len(ad), origin=np.mean(list(ox.values())) if ox else np.nan, over=w, hidden=g,
                              cents=calls[cyc, r] + sum(v for k, v in usd.items() if k[0] == r), overlap_cents=usd[r, "overlap"]))
        out.append(dict(exp=exp, campaign=name, dataset=base(cycles[0]["dataset"]), origin=graded.get(o), steps=steps))
    return out
