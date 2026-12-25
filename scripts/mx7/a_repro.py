"""The reference numbers, and how many rounds stand in each level band."""
from lib import *
for e in ("p_ship", "p_old", "p_ds", "s_ship", "s_K"):
    ho = held_out(e); ds = {r["campaign"]: base(r["dataset"]) for r in load(e)["runs"]}
    f = [100 * np.mean(list(v[0][1].values())) for v in ho.values()]; l = [100 * np.mean(list(v[-1][1].values())) for v in ho.values()]
    k = [ds[c] for c in ho]
    print(e, "first %.1f last %.1f" % (ds_mean(f, k)[0], ds_mean(l, k)[0]), "runs", len(ho))
n = defaultdict(lambda: defaultdict(set)); c = defaultdict(int); src = defaultdict(int); miss = 0
for e in ALL:
    lv = outside_level(e)
    for r in rounds(e):
        x = lv.get((r.cycle, r.round))
        if x is None: miss += 1; continue
        n[group(e), band(x[0])]["ds"].add(base(r.dataset)); c[group(e), band(x[0])] += 1; src[group(e), x[1]] += 1
for g in ("public", "own"):
    print(g, {NAMES[b]: (c[g, b], len(n[g, b]["ds"])) for b in range(5)}, "rounds, sets")
print("level read off", dict(src), "no level", miss)
vals = [float(x["score"]) for e in ALL for x in load(e)["cells"] if x["score"] not in ("", "err")]
print("cells", len(vals), "graded strictly between 0 and 1: %.4f" % np.mean([(0 < v < 1) for v in vals]))
