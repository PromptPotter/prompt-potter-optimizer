"""The replay's loss from fewer rows, paired within the round (same rounds, same candidates offered). Rows judged are never rows chosen on."""
from replay import *
def paired(T, k, small, big, hold, draws=100, need=None):
    by = defaultdict(list)
    for r in T:
        full = [i for i in range(len(r["arms"])) if r["depth"][i] == r["nrow"] and not np.isnan(r["score"][i]).any()]; s = r["score"]; m = s.shape[1]
        if len(full) < (need or k) or np.isnan(s[-1]).any() or m < big + hold: continue
        v = []
        for _ in range(draws):
            q = g.permutation(m); a = g.choice(full, k, replace=False); d = s[a] - s[-1]; t = d[:, q[big:]].mean(1); o = []
            for n in (small, big): x = d[:, q[:n]].mean(1); i = x.argmax(); o.append(t[i] if x[i] > 0 else 0.)
            v.append((o[0], o[1], max(0, t.max())))
        by[r["half"], r["ds"]].append(np.mean(v, 0))
    m = {d: np.mean(v, 0) for d, v in by.items()}; a = np.array(list(m.values())); d = a[:, 0] - a[:, 1]; b = d[g.integers(len(d), size=(999, len(d)))].mean(1); h = [100 * np.mean([v[0] - v[1] for q, v in m.items() if q[0] == z]) for z in (0, 1)]
    return f"{k} candidates, {small} rows {100*a[:,0].mean():.1f} vs {big} rows {100*a[:,1].mean():.1f}: {100*d.mean():+.2f} +-{100*b.std():.2f} (halves {h[0]:+.2f} {h[1]:+.2f}; {len(a)} sets, {sum(map(len, by.values()))} rounds)"
R = table(C.HIDDEN); P = table(PUB[:3]); H = table(C.HOUSE)
for a in ((1, 20, 60, 20), (2, 20, 60, 20), (3, 20, 60, 20), (2, 30, 60, 20), (2, 10, 60, 20)): print("own rules:", paired(R, *a))
for a in ((1, 20, 60, 20), (2, 20, 60, 20), (3, 20, 60, 20)): print("own rules, rounds with 3 complete:", paired(R, *a, need=3))
for a in ((2, 8, 15, 5), (3, 8, 15, 5)): print("public:", paired(P, *a)); print("house:", paired(H, *a))
