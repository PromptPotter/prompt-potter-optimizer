"""Can finished candidates' own rounds say who is better? Covariance over candidates of the scores on two halves of the rows:
the true variance where nothing was cut; the first block (before any cut) against the finished candidates."""
from lib import *
solver = defaultdict(set)
for e in PUBLIC:
    for r in load(e)["runs"]:
        solver[r["solver_model"].split("/")[1]].add(base(r["dataset"]))
print({k: sorted(v) for k, v in solver.items()})
rng = np.random.default_rng(3)
for g in GROUPS:
    for name, co in (("finished candidates", False), ("complete rounds", True)):
        x = [r for r in load_rounds(co) if r["group"] == g and len(r["Y"]) > 1]; c = []
        for r in x:
            v = []
            for _ in range(20):
                p = rng.permutation(len(r["a"])); h = len(p) // 2
                v.append(np.cov(r["Y"][:, p[:h]].mean(1), r["Y"][:, p[h:]].mean(1))[0, 1])
            c.append(np.mean(v))
        print(g, name, len(x), "covariance x1e4 %.1f ±%.1f" % tuple(1e4 * z for z in ds_mean(c, [r["ds"] for r in x])))
    c, d = [], []
    for e in GROUPS[g]:
        for r in rounds(e):
            Y = r.score[:-1]; b = max(4, len(r.rows) // 10); full = np.flatnonzero(~np.isnan(Y).any(0)) if len(Y) > 1 else []
            if len(full) < b:
                continue
            at = np.nanmin(r.order[:-1], axis=0); Z = Y[:, sorted(full, key=lambda j: at[j])[:b]]
            c.append(np.cov(Z[:, ::2].mean(1), Z[:, 1::2].mean(1))[0, 1]); d.append(base(r.dataset))
    print(g, "first block, nobody cut yet", len(c), "covariance x1e4 %.1f ±%.1f" % tuple(1e4 * z for z in ds_mean(c, d)))
