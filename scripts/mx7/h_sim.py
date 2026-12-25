"""A run from a start level to where it stalls, simulated: rows of differing difficulty (a share of them hopeless: a wrong label),
M children a round around the standing prompt, a rule that asks rows and crowns. A prompt answers row j right when
theta - d_j + e_j > 0; a child keeps part of its parent's e. Every rule pays the same bill a round, K(M+1).
usage: h_sim.py <K> <mean child, points at 50%> <start level> <seed> [reps] [hopeless share] ; `cal` prints the flips to compare with b_anatomy"""
import sys
import numpy as np
from statistics import NormalDist
Q, SDE = 3000, .75
SDD = (1 - SDE ** 2) ** .5
RHO, TAU = .45, .185

def world(rng, start, hopeless):
    d = rng.normal(0, SDD, Q); d[rng.random(Q) < hopeless] = 99
    return d, NormalDist().inv_cdf(start / (1 - hopeless)), rng.normal(0, SDE, Q)

def children(rng, th, e, M, mu):
    # a better prompt is harder to better: the mean child falls with the ability, as mx0 measured (+0.6 points at first, -4 later)
    t = th + mu / .4 + rng.normal(0, TAU, M)
    return t, RHO * e + (1 - RHO ** 2) ** .5 * rng.normal(0, SDE, (M, Q))

def lift(rule, rng, a, Y, K, old):
    """the estimated lift of each child, on the rows the rule asks; a: standing answers, Y: children's; both on every row"""
    M = len(Y); bill = K * (M + 1); o = rng.permutation(Q)
    if rule == "blind": i = o[:K]; return (Y[:, i] - a[i]).mean(1)
    if rule == "blind, twice the bill": i = o[:2 * K]; return (Y[:, i] - a[i]).mean(1)
    if rule == "perfect choice": return Y.mean(1) - a.mean()
    if rule == "none": return rng.random(M)
    q = 1 - a.mean()
    if rule == "level": n, i, qh = K, o[:K], 1 - a[o[:K + old]].mean()
    else:
        c = np.cumsum(a[o[:3 * K]] == 0)
        if rule.startswith("until"):
            k, m = (int(x * K) for x in rule.split()[1:3] and (float(rule.split()[1]), float(rule.split()[2])))
            N = int(np.argmax(c >= k)) + 1 if c[-1] >= k else m; N = max(K, min(N, m)); ms = k
        elif rule == "misses only": N = 2 * K; ms = 10 ** 6
        else: N = int(K * np.interp(1 - q, [.5, .7, .85, .95], [1.1, 1.25, 1.4, 1.4])); ms = None
        r = int((bill - N) // M); idx = o[:N]; mi, hi = idx[a[idx] == 0], idx[a[idx] == 1]; qh = len(mi) / N
        if ms is None: ms = round(r * np.interp(1 - q, [.5, .57, .72, .84, .95], [.5, .49, .38, .28, .11]))
        x = min(len(mi), max(ms, 1), r) if rule == "misses only" else min(len(mi), max(ms, 1), max(1, int(.6 * r))); x = max(x, r - len(hi))
        i = np.r_[mi[:x], hi[:r - x]]
        if rule == "misses only": return (Y[:, i] - a[i]).mean(1)
    m = a[i] == 0; D = Y[:, i] - a[i]
    return (qh * D[:, m].mean(1) if m.any() else 0) + ((1 - qh) * D[:, ~m].mean(1) if (~m).any() else 0)

RULES = ("blind", "level", "until 0.4 2", "until 0.2 2", "best split for the level", "misses only", "blind, twice the bill", "perfect choice", "none")
if __name__ == "__main__":
    if sys.argv[1] == "cal":
        rng = np.random.default_rng(0)
        for L in (.35, .57, .72, .85, .95):
            f = []
            for _ in range(200):
                d, th, e = world(rng, L, .02); t, E = children(rng, th, e, 5, -.03); a = th - d + e > 0; Y = t[:, None] - d + E > 0
                f.append((Y[:, ~a].mean(), (~Y[:, a]).mean(), 100 * (Y.mean() - a.mean()), 100 * Y.mean(1).std(ddof=1)))
            print("level %.2f flips on misses %.2f, on hits %.2f, mean child %+.1f, spread %.1f points" % (L, *np.mean(f, 0)))
        sys.exit()
    K, mu, start, seed = int(sys.argv[1]), float(sys.argv[2]) / 100, float(sys.argv[3]), int(sys.argv[4])
    reps = int(sys.argv[5]) if len(sys.argv) > 5 else 200; hp = float(sys.argv[6]) if len(sys.argv) > 6 else .02
    R, M = 12, 5; end = {r: [] for r in RULES}
    for rep in range(reps):
        s = rng0 = seed * 100003 + rep; d, th0, e0 = world(np.random.default_rng(s), start, hp)
        for rule in RULES:
            rng = np.random.default_rng(s + 7); pick = np.random.default_rng(s + 13); th, e, cur, old = th0, e0, [], K * 2
            for _ in range(R):
                t, E = children(rng, th, e, M, mu); a = (th - d + e > 0).astype(float); Y = (t[:, None] - d + E > 0).astype(float)
                x = lift(rule, pick, a, Y, K, old); w = int(np.argmax(x + 1e-9 * pick.random(M)))
                if x[w] > 0: th, e, old = t[w], E[w], 0          # a new crown has no old answers but its next rounds'
                else: old += K
                cur.append(100 * (th - d + e > 0).mean())
            end[rule].append(cur)
    b = np.array(end["blind"]); print(f"K {K}, mean child {100 * mu:+.0f} at 50%, start {start:.0%}, hopeless {hp:.0%}, {reps} runs; today by round 3/5/8/12: " + " ".join("%.1f" % b[:, r - 1].mean() for r in (3, 5, 8, 12)))
    for rule in RULES[1:]:
        x = np.array(end[rule]) - b; f = lambda r: "%+.2f±%.2f" % (x[:, r - 1].mean(), x[:, r - 1].std() / reps ** .5)
        print(f"   {rule:28}" + "  ".join(f(r) for r in (3, 5, 8, 12)))
