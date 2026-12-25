"""Five rounds of five children, simulated, since no table holds a line of children all asked everything. Calibrated on the
public rounds: half right, two prompts of a round disagree on a quarter of the rows, true spread 7.4 points (first block)."""
import sys, numpy as np
from lib import ds_mean
def run(seed, K, tau, mu, R=5, m=5, Q=2400, reps=500):
    rng = np.random.default_rng(seed); out = {}
    for _ in range(reps):
        dl = rng.normal(0, .775, Q); e0 = rng.normal(0, .632, Q); half = Q // 2
        kids = [(rng.normal(mu / .4, tau / .4, m), rng.normal(0, .632, (m, Q))) for _ in range(R)]
        rho = .27
        for name, k, same in (("fresh", K, 0), ("same", K, 1), ("same, 6/5 rows", round(K * 6 / 5), 1), ("alternate two halves of the start", K, 2), ("fresh, 5/6 rows", round(K * 5 / 6), 0)):
            th, e = 0., e0
            for r in range(R):
                j = {0: slice(r * k, (r + 1) * k), 1: slice(0, k), 2: slice((r % 2) * k, (r % 2 + 1) * k)}[same]
                t, n = kids[r]; E = rho * e + (1 - rho ** 2) ** .5 * n
                y = (th - dl + e > 0); C = (th + t[:, None] - dl + E > 0)
                d = C[:, j].mean(1) - y[j].mean(); i = int(np.argmax(d + 1e-9 * rng.random(m)))
                if d[i] > 0:
                    th, e = th + t[i], E[i]
            out.setdefault(name, []).append((th - dl + e > 0)[half:].mean() - (-dl + e0 > 0)[half:].mean())
    return out
seed = int(sys.argv[1])
for K, tau, mu in ((20, .074, -.02), (20, .05, -.02), (40, .074, -.02)):
    o = run(seed, K, tau, mu); f = np.array(o["fresh"])
    print(f"rows {K} spread {tau} mean child {mu}: " + "; ".join(f"{n} {100 * np.mean(v):.2f} ({100 * np.mean(np.array(v) - f):+.2f}±{100 * np.std(np.array(v) - f) / len(f) ** .5:.2f})" for n, v in o.items()))
