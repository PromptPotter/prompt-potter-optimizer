"""No model: choose on n random rows of a recorded round, read the pick on the rows not used. Complete arms only; per dataset, then halves."""
from common import *
g = np.random.default_rng(0)
def value(r, n, k, draws=60):
    full = [i for i in range(len(r["arms"])) if r["depth"][i] == r["nrow"] and not np.isnan(r["score"][i]).any()]; s = r["score"]; m = s.shape[1]
    if len(full) < k or np.isnan(s[-1]).any() or n >= m: return None
    v = []
    for _ in range(draws):
        q = g.permutation(m); a = g.choice(full, k, replace=False); d = s[a] - s[-1]; x = d[:, q[:n]].mean(1); i = x.argmax(); v.append(d[i, q[n:]].mean() if x[i] > 0 else 0.)
    return np.mean(v)
def line(T, n, k, t=None):
    by = defaultdict(list)
    for r in T:
        if t and r["t"] not in t: continue
        v = value(r, n, k)
        if v is not None: by[r["half"], r["ds"]].append(v)
    m = {d: np.mean(v) for d, v in by.items()}; a = np.array(list(m.values())); b = a[g.integers(len(a), size=(999, len(a)))].mean(1)
    return f"{100*a.mean():+5.1f} +-{100*b.std():.1f} ({'/'.join(f'{100*np.mean([v for d, v in m.items() if d[0] == h]):+.1f}' for h in (0, 1))})"
if __name__ == "__main__":
    R = table(C.HIDDEN); P = table(PUB[:3] + C.HOUSE)
    print("own rule sets, 80 rows a round: points a round, by rows at the choice (hunt half / other half)")
    for k in (1, 2, 3): print(f"  {k} candidates", " | ".join(f"{n}: {line(R, n, k)}" for n in (10, 20, 40, 60)))
    for t in ((1,), (2, 3)): print("  rounds", t, "2 candidates", " | ".join(f"{n}: {line(R, n, 2, t)}" for n in (10, 20, 40, 60)))
    print("public + house, 20 rows a round")
    for k in (1, 2, 3, 4): print(f"  {k} candidates", " | ".join(f"{n}: {line(P, n, k)}" for n in (5, 10, 15)))
