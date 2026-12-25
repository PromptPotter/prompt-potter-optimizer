"""Replay on the prompts the real runs made: (1) a last pick on new rows, (2) what the 2nd, 3rd ... candidate of a round is worth."""
from replay_pick import *
from runs import _z
from itertools import combinations
Z = _z[0]; TH, DEL, ISET, NS = Z["theta"], Z["delta"], Z["iset"], len(Z["acc"]); SET = {s: i for i, s in enumerate(Z["sets"])}
def overlap_only(R, H={}):
    if R.exp not in H:
        h = load(R.exp); cy = {r["cycle"]: r["campaign"] for r in h["runs"]}; d = defaultdict(set); o = defaultdict(set)
        for c in h["cells"]: (o if c["role"] == "overlap" else d)[cy[c["cycle"]]].add((c["arm"], c["row"]))
        H[R.exp] = {k: o[k] - d[k] for k in d}
    return H[R.exp][R.camp]
def buy(R, k, m, reread, seed=0, reps=40):
    Y, par, gl, cr, fu = MAT.setdefault((R.exp, R.camp), matrix(R, R.exp)); Y = Y.copy()
    if not reread:
        h = overlap_only(R)
        if h:
            d = matrix(R, R.exp)  # same order of prompts and rows
            arms = [ARMN[g] for g in gl]; rows = ROWS(R)
            for a, q in h: Y[arms.index(a), rows[q]] = np.nan
    est = pooled(Y, par); f = np.where(fu)[0]; top = f[np.argsort(-est[f])][:k]; it = np.where(ISET == SET[R.set])[0]; r = np.random.default_rng((seed, R.start, len(gl), k, m)); g = np.zeros(reps)
    for n in range(reps):
        s = r.integers(NS); q = r.choice(it, m, replace=False); p = 1 / (1 + np.exp(-(TH[s][gl[top]][:, None] - DEL[s][q][None]))); u = np.where(r.random((k, m))[:len(top)] < .18, r.random(m)[None], r.random((k, m))[:len(top)])
        X = np.full((len(gl), m), np.nan); X[top] = u < p; e = pooled(np.hstack([Y, X]), par); g[n] = Z["acc"][s][gl[top[np.argmax(e[top])]]] - Z["acc"][s][R.ship]
    return np.full(len(ACC), g.mean())
ARMN = {i: a.split("\t")[1] for a, i in IX.items()}
def ROWS(R, H={}):
    if R.exp not in H:
        h = load(R.exp); cy = {r["cycle"]: r["campaign"] for r in h["runs"]}; d = defaultdict(set)
        for c in h["cells"]:
            if c["role"] in ("origin", "panel", "adopted", "overlap") and c["score"] not in ("", "err"): d[cy[c["cycle"]]].add(c["row"])
        H[R.exp] = {k: {q: j for j, q in enumerate(sorted(v))} for k, v in d.items()}
    return H[R.exp][R.camp]
if __name__ == "__main__":
    G = {"public": [R for e in GROUPS["public"] for R in RUNS[e]], "own": [R for e in GROUPS["own"] for R in RUNS[e]]}
    print("(1) gain over the shipped prompt, hunt / confirm / all")
    for k, m, rr in ((3, 20, False), (4, 15, False), (3, 40, False), (3, 40, True), (5, 40, False)):
        print(f"  {k} best x {m} new rows, re-reads {'kept' if rr else 'dropped':8}" + "".join(f" | {g} " + " ".join(fmt(by_set([R for R in rs if h is None or half(R.set) == h], lambda R: buy(R, k, m, rr))) for h in (0, 1, None)) for g, rs in G.items()), flush=True)
    print("(2) truth of the best of k siblings minus the standing prompt")
    for g in ("public", "own small (d)", "own rule (g)"):
        for r in (1, 2, 3):
            o = []
            for k in range(1, 4 if g[4:8] == "rule" else 6):
                def f(R):
                    v = [v for v in R.events if v.closed and v.round == r and len(v.arms) >= (3 if g[4:8] == "rule" else 5)]
                    return np.mean([np.mean([ACC[:, [x.arms[i] for i in c]].max(1) for c in combinations(range(min(len(x.arms), 5)), k)], 0) - ACC[:, x.adopted] for x in v], 0) if v else None
                o.append(fmt(by_set([R for e in GROUPS[g] for R in RUNS[e]], f)))
            print(f"  {g:14} round {r}: " + " | ".join(o))
