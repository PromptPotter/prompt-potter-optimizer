"""Question 2: worth per ANSWER BOUGHT. One round, M candidates alive, the standing prompt asked N new rows, each candidate
n_miss of its misses and n_hit of its hits; every answer costs the same (measured below). Total variance of
  candidate - standing = q^2 v_m/n_m + p^2 v_h/n_h + (w+l)^2 q p/(N+N0),   N0 = answers of the standing prompt already paid;
  candidate - candidate = q^2 c_m/n_m + p^2 c_h/n_h + gap2 q p/(N+N0).
Best allocation by search, at the bill of a blind round of K rows: K(M+1). Printed: how many blind rows the round is worth."""
from b_anatomy import *

def var(p, m, which, nm, nh, N):
    q = 1 - p; v = m["v"] if which == "ca" else m["vcc"]
    g = sum(m["flip"]) ** 2 if which == "ca" else m["gap2"]
    return q * q * v[0] / nm + p * p * v[1] / nh + g * p * q / N

def worth(p, m, K, M, N0, which, rule="best", k=None):
    bill = K * (M + 1); q = 1 - p
    one = var(p, m, which, K * q, K * p, K)                       # today
    if rule == "level":                                           # today's rows, weighed by the level
        return K * one / var(p, m, which, K * q, K * p, K + N0), K, K * q
    best = (np.inf,)
    for N in np.arange(K, bill, 1.0):
        n = (bill - N) / M
        if n <= 0 or n > N: continue
        for nm in np.linspace(.02, .98, 49) * n:
            if nm > N * q or n - nm > N * p: continue
            x = var(p, m, which, nm, n - nm, N + N0)
            if x < best[0]: best = (x, N, nm, n)
    return K * one / best[0], best[1], best[2]

if __name__ == "__main__":
    # is an answer of the standing prompt as dear as a candidate's?
    x, d = [], []
    for e in ALL:
        for r in rounds(e):
            a = np.nanmean(r.usd[-1]); c = np.nanmean(r.usd[:-1])
            if a > 0 and c > 0: x.append(c / a); d.append(base(r.dataset))
    print("price of a candidate's answer over the standing prompt's: %.2f ±%.2f" % ds_mean(x, d)[:2])
    rs = collect()
    for g, K, M in (("public", 20, 4), ("own", 20, 4), ("own", 80, 2.5), (None, 20, 4)):
        X = [r for r in rs if g in (None, r["g"])]
        print(f"\n{g or 'all'}: a round of {K} rows, {M} candidates alive; worth in blind rows (standing rows bought N, misses each candidate answers)")
        for b in range(5):
            R = [r for r in X if band(r["p"]) == b]; ds = sorted({r["ds"] for r in R})
            if len(ds) < 2: continue
            by = {k: [r for r in R if r["ds"] == k] for k in ds}
            def one(smp):
                z = [r for k in smp for r in by[k]]; p = np.mean([r["p"] for r in z]); m = moments(z); o = []
                for which in ("ca", "cc"):
                    o += [worth(p, m, K, M, 0, which)[0], worth(p, m, K, M, 60, which, "level")[0], worth(p, m, K, M, 60, which)[0]]
                return o
            rng = np.random.default_rng(1); est = one(ds); se = np.nanstd([one(rng.choice(ds, len(ds))) for _ in range(25)], 0)
            z = [r for k in ds for r in by[k]]; p = np.mean([r["p"] for r in z]); m = moments(z)
            _, N, nm = worth(p, m, K, M, 0, "ca"); f = lambda i: "%.1f±%.1f" % (est[i], se[i])
            print(f"  {NAMES[b]:7} cand-standing: best {f(0)} (N {N:.0f}, misses {nm:.1f}, blind has {K * (1 - p):.1f}); with 60 old answers: level alone {f(1)}, best {f(2)}"
                  f" | cand-cand: best {f(3)}, with 60 old: level alone {f(4)}, best {f(5)}")
