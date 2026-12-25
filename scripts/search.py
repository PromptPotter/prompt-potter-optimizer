"""Every shape's end gain and bill. search.py <group> <world>: world = all | half0 | half1 | cal (lifts shifted so today's end is the hidden one) | bN (bootstrap of datasets)
writes $OUT/<group>.<world>.npy-like json: {shape: [rounds][gain, cand answers, adopted answers, crowns]} averaged over datasets, and per dataset gains"""
import json
from check import *
OUT = os.environ.get("OUT", "out"); os.makedirs(OUT, exist_ok=True)
SIZES = dict(public=(8, 12, 20, 30, 45, 70, 110), house=(8, 12, 20, 30, 45, 70, 110), rules=(12, 20, 30, 45, 80, 120, 180))
ARMS = (1, 2, 3, 5, 8, 12); RMAX = 8
def make(g, world, n):
    if world == "full":  # stopped candidates left out: the number a reader gets who drops them
        T = table(GROUPS[g])
        for r in T:
            k = np.flatnonzero(r["depth"] == r["nrow"]); r["arms"] = [r["arms"][i] for i in k]; r["d"] = r["d"][k]; r["V"] = r["V"][np.ix_(k, k)]
        T = [r for r in T if len(r["d"])]; p, F, mu, v = fit(T); w = World(T, p, mu, v, n=n); w.tau = RACE_TAU[g]; w.w = np.full(w.D, 1 / w.D); return w
    if world[0] == "b":
        names = sorted({r["ds"] for r in table(GROUPS[g])}); k = np.random.default_rng(int(world[1:])).choice(names, len(names)); W = {d: float((k == d).sum()) for d in names}
        T = table(GROUPS[g]); p, F, mu, v = fit(T, W, it=3); w = World(T, p, mu, v, n=n); w.tau = RACE_TAU[g]; w.w = np.array([W[d] for d in w.names]) / len(names); return w
    w = __import__("sim").world(g, half=int(world[4]) if world[:4] == "half" else None, n=n)
    if world == "cal":
        K, m, R = TODAY[g]; H = hidden(GROUPS[g]); goal = np.mean([np.mean(H[d]["end"]) for d in w.names]); base = w.q["a"]; lo, hi = -.12, .12
        for _ in range(9):
            mid = (lo + hi) / 2; w.q["a"] = base + mid; e = run(w, [(K, m)] * R)["gain"].mean(); lo, hi = (mid, hi) if e < goal else (lo, mid)
        print(g, "calibrated shift", round(100 * mid, 1), "end", round(100 * e, 1), "goal", round(100 * goal, 1))
    w.w = np.full(w.D, 1 / w.D); return w
def add(res, key, w, shape, **k):
    r = run(w, shape, **k); G = np.array(r["path"][1:]); res[key] = dict(gain=(G @ w.w).tolist(), cand=(np.array(r["pcand"]) @ w.w).tolist(), adop=(np.array(r["padop"]) @ w.w).tolist(), crowns=(np.array(r["pcrown"]) @ w.w).tolist(), ds=np.round(G, 4).tolist() if k.pop("full", True) else None)
if __name__ == "__main__":
    g, world = sys.argv[1:3]; w = make(g, world, int(os.environ.get("N", 150))); res = {}; K, n, R = TODAY[g]
    for k in ARMS:
        for m in SIZES[g]: add(res, f"{k}x{m}", w, [(k, m)] * RMAX)
    for k1, m1 in ((K * 2, n), (K, 2 * n), (K * 2, 2 * n), (K, 4 * n), (K * 4, n)): add(res, f"first {k1}x{m1} then {K}x{n}", w, [(k1, m1)] + [(K, n)] * (RMAX - 1))
    for k1, m1, k2, m2 in ((K, n // 2, 2, n), (2 * K, n // 2, 2, n), (2 * K, n // 2, 2, 2 * n), (K, n // 2, 2, 2 * n), (2 * K, n // 2, 3, 3 * n)): add(res, f"look {k1}x{m1} keep {k2} to {m2}", w, [(k1, m2)] * RMAX, look=(m1, k2))
    add(res, "today, oracle", w, [(K, n)] * RMAX, choice="oracle"); add(res, "today, blind", w, [(K, n)] * RMAX, choice="random"); add(res, "today, no race", w, [(K, n)] * RMAX, race=False)
    json.dump(dict(names=w.names, q=w.q, res=res), open(f"{OUT}/{g}.{world}.json", "w"), default=float)
