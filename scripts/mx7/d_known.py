"""Rows chosen by what is known beforehand. `bank` = other campaigns on the same set with the same solver (never this one's).
1. can "hard and hopeless" be told from "hard and helpful": of the standing prompt's misses, the share a candidate solves,
   by how many earlier prompts solved the row; 2. the worth of the best split over (standing's answer x bank), fitted on
   one half of the sets and read on the other; 3. the same inside one run, on hidden rows (no bank)."""
from b_anatomy import *
solver = lambda e: "s" if e[0] == "s" else "x"
bank = defaultdict(lambda: defaultdict(dict))
for e in ALL:
    d = load(e); run = {r["cycle"]: r for r in d["runs"]}
    for c in d["cells"]:
        if c["score"] not in ("", "err"):
            r = run[c["cycle"]]; bank[solver(e), base(r["dataset"]), c["row"]][e + r["campaign"]][c["arm"]] = float(c["score"])
def rate(e, ds, q, camp, drop):
    by = {}
    for k, v in bank[solver(e), ds, q].items():
        if k != e + camp: by.update(v)
    for a in drop: by.pop(a, None)
    return sum(by.values()), len(by)

rec = []   # band, ds, standing answer, solved k of n, flips, pair second moment, n candidates
for e in ALL:
    lv = outside_level(e)
    for r in rounds(e):
        ok = ~np.isnan(r.score).any(0)
        if len(r.arms) < 3: continue
        ds = base(r.dataset)
        for j in np.flatnonzero(ok):
            k, n = rate(e, ds, r.rows[j], r.campaign, r.arms); y = r.score[:-1, j]; a = r.score[-1, j]
            s = y.mean(); m = len(y); pair = 2 * s * (1 - s) * m / (m - 1) if m > 1 else np.nan
            rec.append((band(lv[r.cycle, r.round][0]), ds, group(e), a, k, n, (y != a).mean(), pair))
B = np.array([x[0] for x in rec]); D = np.array([x[1] for x in rec]); A = np.array([x[3] for x in rec])
K, N, F, V = (np.array([x[i] for x in rec], float) for i in (4, 5, 6, 7)); half_ = np.array([half(d) for d in D])
known = N >= 4; P = (K + .5) / (N + 1)
print("rows asked with 4 or more other prompts' answers in a bank: %.2f of %d" % (known.mean(), len(rec)))
bins = lambda p: np.digitize(p, [.1, .35, .65, .9])
print("\nshare of the standing prompt's MISSES a candidate solves, and of its HITS a candidate loses, by the share of earlier prompts that were right")
print(f"{'band':8}" + "".join(f"{t:>21}" for t in ("nobody (<10%)", "10-35%", "35-65%", "65-90%", "nearly all")))
for b in range(5):
    for a, t in ((0, "miss"), (1, "hit")):
        o = []
        for h in range(5):
            m = known & (B == b) & (A == a) & (bins(P) == h); al = known & (B == b) & (A == a)
            o.append("%.2f±%.2f (%2.0f%%)" % (*ratio(F[m], np.ones(m.sum()), D[m], 300)[:2], 100 * m.sum() / max(1, al.sum())) if m.sum() >= 25 else "-")
        print(f"{NAMES[b] + ' ' + t:12}" + "".join(f"{x:>21}" for x in o))
print("\nbest split over standing x bank against the best split over the standing prompt's answer alone (candidate-candidate; R over nature's split)")
for b in range(5):
    out = {}
    for name, S in (("standing", A.astype(int)), ("bank", bins(P)), ("standing x bank", bins(P) * 2 + A.astype(int))):
        R, dd = [], []
        for h in (0, 1):
            fit = known & (B == b) & (half_ != h) & ~np.isnan(V)
            sd = {s: np.sqrt((V[fit & (S == s)].sum() + V[fit].mean() * 10) / ((fit & (S == s)).sum() + 10)) for s in range(10)}
            for d in np.unique(D[known & (B == b) & (half_ == h)]):
                m = known & (B == b) & (D == d) & ~np.isnan(V)
                if m.sum() < 30: continue
                w = {s: (S[m] == s).mean() for s in np.unique(S[m])}; z = sum(w[s] * sd[s] for s in w)
                des = sum(w[s] * V[m][S[m] == s].mean() / (sd[s] / z) for s in w)
                if des > 0: R.append((V[m].mean(), des)); dd.append(d)
        x = np.array(R); out[name] = "%.2f±%.2f (%d sets)" % ratio(x[:, 0], x[:, 1], dd, 500) if len(x) > 1 else "-"
    print(f"{NAMES[b]:8}", out)
print("\ninside one run, hidden rows: the standing prompt's misses, solved by the NEXT crowned prompt, by whether an earlier prompt of the run ever solved the row")
T = defaultdict(list)
for e in ALL:
    ds = {r["campaign"]: base(r["dataset"]) for r in load(e)["runs"]}
    for camp, v in held_out(e).items():
        for i in range(1, len(v) - 1):
            a, c, old = v[i][1], v[i + 1][1], [x[1] for x in v[:i]]
            q = [z for z in a if z in c and all(z in o for o in old)]
            if len(q) < 40: continue
            b = band(np.mean([a[z] for z in q]))
            for z in q:
                if a[z] == 0: T[b, max(o[z] for o in old)].append((c[z], ds[camp]))
for b in range(5):
    print(f"{NAMES[b]:8}", {t: "%.2f±%.2f (n %d, %d sets)" % (*ratio([x[0] for x in T[b, k]], np.ones(len(T[b, k])), [x[1] for x in T[b, k]], 500)[:2], len(T[b, k]), len({x[1] for x in T[b, k]})) for k, t in ((1., "solved before"), (0., "never solved")) if len(T[b, k]) > 20})
