"""Designs that find a true +5: fixed, sequential, several challengers. Drawn from the real pair differences and from a normal."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from scipy import stats
G = pd.read_pickle("g.pkl"); rng = np.random.default_rng(11)
def pr(s, a, b): F = G[G.set == s]; return (F[F["var"] == a].set_index(["ds", "seed"]).end - F[F["var"] == b].set_index(["ds", "seed"]).end).dropna()
A = pr("C", "ds", "ship"); B = pr("C", "K", "ds"); P0 = pr("L", "P", "ds"); Q = pr("D", "ship", "ds")
SD = 14.5
def draws(kind, eff, n, N):
    if kind == "normal": return rng.normal(eff, SD, (N, n))
    z = {"ds-ship": A, "K-ds": B, "P-ds": P0, "house": Q}[kind].to_numpy(); z = (z - z.mean()) * SD / z.std(ddof=1)
    return z[rng.integers(len(z), size=(N, n))] + eff
def tstat(x): return x.mean(1) / (x.std(1, ddof=1) / np.sqrt(x.shape[1]) + 1e-9)
def power(kind, eff, n, one, N=6000):
    return (tstat(draws(kind, eff, n, N)) > stats.t.ppf(1 - one, n - 1)).mean()
def need(kind, one, eff=5, lo=3):
    for n in range(lo, 400, 1 if lo < 20 else 2):
        if power(kind, eff, n, one, 3000) >= .8: return n
print("pairs for +5 found in 4 of 5, sd", SD)
for one in (.025, .05, .2, .4999):
    a = {k: need(k, one, 5, max(2, int(((stats.norm.ppf(.8) + stats.norm.ppf(1 - one)) * SD / 5) ** 2 * .7))) for k in ("normal", "ds-ship", "K-ds", "P-ds")}; print("one-sided", one, a, "normal formula", round(((stats.norm.ppf(.8) + stats.norm.ppf(1 - one)) * SD / 5) ** 2, 1))
for n in (12, 24): print("n", n, {e: {o: round(power("normal", e, n, o), 2) for o in (.025, .2, .4999)} for e in (0, 3, 5, 10)})
# sequential: looks every `step` pairs up to nmax; go when z > c*sqrt(nmax/n) (O'Brien-Fleming), quit when the estimate is under `fut` * SE below the go target
def seq(kind, eff, step, nmax, c, fut, N=20000):
    x = np.cumsum(draws(kind, eff, nmax, N), 1); alive = np.ones(N, bool); go = np.zeros(N, bool); used = np.full(N, nmax)
    for n in range(step, nmax + 1, step):
        m = x[:, n - 1] / n; se = SD / np.sqrt(n); z = m / se
        g = alive & (z > c * np.sqrt(nmax / n)); go |= g; used[g] = n; alive &= ~g
        q = alive & ((5 - m) / se > fut) if n < nmax else alive; used[q] = n; alive &= ~q
    return go.mean(), used.mean(), np.quantile(used, .9)
best = {}
for a1, zc in ((.025, 1.96), (.05, 1.645), (.2, .84)):
    res = []
    for step in (6, 12):
        for nmax in range(step * 2, 169, step):
            for fut in (.8, 1.0, 1.25, 1.5, 2.0):
                lo, hi = zc * .8, zc * 1.2
                for c in np.linspace(lo, hi, 9):
                    p0 = seq("normal", 0, step, nmax, c, fut, 3000)[0]
                    if p0 > a1 * 1.03: continue
                    p5, n5, _ = seq("normal", 5, step, nmax, c, fut, 3000)
                    if p5 >= .8: n0 = seq("normal", 0, step, nmax, c, fut, 3000)[1]; res.append((round((n0 + n5) / 2, 1), step, nmax, fut, round(c, 2))); break
    r = sorted(res)[:1]
    for (_, step, nmax, fut, c) in r:
        print("sequential one-sided", a1, "step", step, "max", nmax, "quit z", fut, "c", c, {k: {e: tuple(np.round(seq(k, e, step, nmax, c, fut), 2)) for e in (-5, 0, 3, 5, 10)} for k in ("normal", "ds-ship", "K-ds")})
# several challengers beside the standing version: a run's own sd s = SD/sqrt2, the standing one shared. One is +5, the others 0.
def field(k, plan, good, N=20000, bar=None):
    """plan: [(pairs so far, challengers kept after it)], returns P(final pick is the good one and clears the bar), runs"""
    s = SD / np.sqrt(2); nmax = plan[-1][0]; eff = np.zeros(k); eff[0] = good
    tot = np.zeros((N, k)); ctl = np.zeros(N); n = 0; alive = np.ones((N, k), bool); runs = 0.
    for m, keep in plan:
        d = m - n; tot += rng.normal(0, s * np.sqrt(d), (N, k)) + eff * d; ctl += rng.normal(0, s * np.sqrt(d), N); runs += d * (alive.sum(1).mean() + 1); n = m
        v = np.where(alive, tot, -1e9); r = np.argsort(-v, 1); al = np.zeros_like(alive); np.put_along_axis(al, r[:, :keep], True, 1); alive &= al
    w = np.argmax(np.where(alive, tot, -1e9), 1); z = (tot[np.arange(N), w] - ctl) / n / (SD / np.sqrt(n))
    return ((w == 0) & (z > bar)).mean(), (z > bar).mean(), runs
for k in (3, 7):
    print("challengers", k)
    for bar, nm in ((1.96, "strict"), (.84, "loose")):
        for tag, mk in (("all to the end", lambda n: [(n, 1)]), ("half dropped at 1/4 and 1/2", lambda n: [(max(1, n // 4), (k + 1) // 2), (max(2, n // 2), 1 if k == 3 else 2), (n, 1)]), ("best one kept at 1/3", lambda n: [(max(1, n // 3), 1), (n, 1)])):
            for n in range(6, 400, 3):
                p, _, r = field(k, mk(n), 5, 4000, bar)
                if p >= .8: print(" ", nm, tag, "pairs", n, "runs", round(r), "found", round(p, 2), "any go when none is better", round(field(k, mk(n), 0, 8000, bar)[1], 3)); break
