"""Question 1 and 2, on the rounds: by level of the standing prompt, how noisy one row leaves a comparison, split into
what WEIGHING by the known level buys (nature's split, post-stratified) and what CHOOSING misses buys on top (Neyman).
Rows used: those every arm of the round answered (nothing cut before them); `--complete`: only rounds nobody was cut in.
Noise is per row; R = blind variance / design variance at the same number of rows a candidate answers."""
from lib import *
M = 4            # candidates alive over a round, about (public 4.8 start, two thirds of their rows asked)

def collect(complete=False):
    """one record a round: level, dataset, per stratum (miss, hit): n rows, cand-standing and cand-cand second moments"""
    out = []
    for e in ALL:
        lv = outside_level(e)
        for r in rounds(e):
            ok = ~np.isnan(r.score).any(0)
            if complete and not ok.mean() > .95: continue
            if ok.sum() < 8 or len(r.arms) < 3: continue
            Y, a = r.score[:-1][:, ok], r.score[-1][ok]
            rec = dict(exp=e, g=group(e), ds=base(r.dataset), p=lv[r.cycle, r.round][0], n=len(a), rnd=r.round, S=[])
            for s in (0, 1):
                m = a == s; X = Y[:, m]; n = X.shape[1]
                if n == 0: rec["S"].append(None); continue
                d1 = (X != s).mean(1)                              # flips per candidate
                t = lambda q: q * (1 - q) * n / (n - 1) if n > 1 else np.full_like(q, np.nan)
                pr = [(X[i] - X[j]) for i in range(len(X)) for j in range(i)]
                mu = [x.mean() for x in pr]
                rec["S"].append(dict(mu=mu, vp=[x.var(ddof=1) / n if n > 1 else np.nan for x in pr], n=n, flip=d1.mean(), v=np.mean(t(d1)), cc=np.mean([(x ** 2).mean() for x in pr]),
                                     vcc=np.mean([x.var(ddof=1) for x in pr]) if n > 1 else np.nan))
            A, B = rec["S"]                                       # the pairs' true gap between misses and hits, noise off
            g = [(x - y) ** 2 - u - w for x, y, u, w in zip(A["mu"], B["mu"], A["vp"], B["vp"])] if A and B else [np.nan]
            rec["gap2"] = np.mean(g)
            out.append(rec)
    return out

def moments(rs):
    """row-weighted over the rounds given: flip on misses / hits, within-variances for both comparisons"""
    f = lambda s, k: (lambda z: np.sum([x[k] * x["n"] for x in z]) / max(1, np.sum([x["n"] for x in z])))([r["S"][s] for r in rs if r["S"][s] and not np.isnan(r["S"][s][k])])
    m = {k: (f(0, k), f(1, k)) for k in ("flip", "v", "cc", "vcc")}
    z = [(r["gap2"], r["n"]) for r in rs if not np.isnan(r["gap2"])]
    m["gap2"] = max(0, sum(a * b for a, b in z) / max(1, sum(b for _, b in z)))
    return m

def designs(p, m, which):
    """variance per row asked: blind, nature's split with the level known, best split; and the best share of misses"""
    q = np.array([1 - p, p])
    v = np.array(m["v"] if which == "ca" else m["vcc"])
    if which == "ca":
        w, l = m["flip"]; blind = q[0] * w + q[1] * l - (q[0] * w - q[1] * l) ** 2
    else:
        blind = (q * v).sum() + q[0] * q[1] * m["gap2"]
    ps = (q * v).sum(); sd = q * np.sqrt(v); ney = sd.sum() ** 2
    return blind, ps, ney, sd[0] / sd.sum()

def table(rs, title):
    print(f"\n{title}\n{'band':8}{'rounds/sets':>12} {'flip miss':>10}{'flip hit':>9} | {'cand-standing: weighing':>24}{'choosing on top':>17}{'best miss share':>17}{'(nature)':>9} | {'cand-cand: weighing':>20}{'choosing':>14}{'share':>7}")
    for b in range(5):
        R = [r for r in rs if band(r["p"]) == b]; ds = sorted({r["ds"] for r in R})
        if len(ds) < 2: continue
        by = {d: [r for r in R if r["ds"] == d] for d in ds}
        def one(sample):
            x = [r for d in sample for r in by[d]]; p = np.mean([r["p"] for r in x]); m = moments(x)
            A, B = designs(p, m, "ca"), designs(p, m, "cc")
            return [m["flip"][0], m["flip"][1], A[0] / A[1], A[1] / A[2], A[3], 1 - p, B[0] / B[1], B[1] / B[2], B[3]]
        rng = np.random.default_rng(0); est = one(ds)
        se = np.nanstd([one(rng.choice(ds, len(ds))) for _ in range(400)], 0)
        f = lambda i: "%.2f±%.2f" % (est[i], se[i])
        print(f"{NAMES[b]:8}{len(R):>7}/{len(ds):<4} {f(0):>10}{f(1):>10} | {f(2):>24}{f(3):>17}{f(4):>17}{est[5]:>9.2f} | {f(6):>20}{f(7):>14}{f(8):>11}")

if __name__ == "__main__":
    rs = collect()
    for g in ("public", "own", None):
        table([r for r in rs if g in (None, r["g"])], g or "all")
    for h in (0, 1): table([r for r in rs if half(r["ds"]) == h], f"all, half {h}")
    table(collect(True), "all, rounds nobody was cut in")
    table([r for r in rs if r["rnd"] >= 2], "all, from round 2 on")
