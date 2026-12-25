"""What tells a good proposal from a bad one before it is measured? Truth of the child minus the mean of its round's siblings."""
from runs import *
import hashlib
half = lambda s: int(hashlib.sha1(s.encode()).hexdigest(), 16) % 2
for g in ("public", "own"):
    rows = []
    for e in GROUPS[g]:
        info = {}
        for a in load(e)["arms"]:
            if a["parents"]: info[a["arm"]] = a
        for R in RUNS[e]:
            for v in R.events:
                if not v.closed or len(v.arms) < 3: continue
                t = ACC[:, v.arms]; d = (t - t.mean(1, keepdims=True)).mean(0); gain = (t - ACC[:, [v.adopted]]).mean(0)
                par_len = int(next((info[n]["prompt_chars"] for n in v.names if n in info), 0) or 0)
                for i, n in enumerate(v.names):
                    if n not in info: continue
                    a = info[n]; rows.append((R.set, v.round, i, d[i], gain[i], int(a["prompt_chars"] or 0), int(a["change_chars"] or 0), a["loci"], a["from_critique"], len(v.arms)))
    sets = sorted({r[0] for r in rows}); print(f"== {g}: {len(rows)} proposals")
    def by(name, key, sel=lambda r: True):
        out = []
        for k in sorted({key(r) for r in rows if sel(r)}, key=str):
            pr = {s: [100 * r[3] for r in rows if r[0] == s and sel(r) and key(r) == k] for s in sets}; m = np.array([np.mean(x) for x in pr.values() if len(x) >= 3])
            if len(m) >= 4: out.append(f"{k}: {m.mean():+.2f}±{m.std(ddof=1)/np.sqrt(len(m)):.2f} (n{sum(map(len, pr.values()))})")
        print(f"  {name:36}", " | ".join(out))
    by("place in the reply", lambda r: r[2])
    q = lambda x, c: int(np.searchsorted(c, x)); cc = np.quantile([r[6] for r in rows], (.25, .5, .75)); pc = np.quantile([r[5] for r in rows], (.25, .5, .75))
    by(f"size of the change, quarter {cc.round()}", lambda r: q(r[6], cc)); by(f"  same, round 2 on", lambda r: q(r[6], cc), lambda r: r[1] >= 2)
    by(f"length of the prompt, quarter {pc.round()}", lambda r: q(r[5], pc)); by("loci", lambda r: r[7][:40]); by("from the critique", lambda r: r[8])
