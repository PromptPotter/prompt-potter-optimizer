"""(d): not harder rows but MORE rows as the level rises, at the same bill over the run (12 rounds; the twice-paid rounds are
paid for by the others). Same world as h_sim. usage: i_schedule.py <K> <start> <seed> <reps>"""
from h_sim import *
K, start, seed, reps = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
R = 12
flat = [K] * R; late = [round(K * x) for x in np.linspace(.5, 1.5, R)]; early = late[::-1]
S = {"flat (today)": flat, "few rows early, many late": late, "many early, few late": early}
end = {n: [] for n in S}
for rep in range(reps):
    s = seed * 100003 + rep; d, th0, e0 = world(np.random.default_rng(s), start, .02)
    for n, ks in S.items():
        rng, pick, th, e = np.random.default_rng(s + 7), np.random.default_rng(s + 13), th0, e0
        for k in ks:
            t, E = children(rng, th, e, 5, -.03); a = (th - d + e > 0).astype(float); Y = (t[:, None] - d + E > 0).astype(float)
            x = lift("blind", pick, a, Y, k, 0); w = int(np.argmax(x + 1e-9 * pick.random(5)))
            if x[w] > 0: th, e = t[w], E[w]
        end[n].append(100 * (th - d + e > 0).mean())
b = np.array(end["flat (today)"])
print(f"K {K}, start {start:.0%}, bills {[sum(v) for v in S.values()]}: today ends at {b.mean():.1f}; " + "; ".join("%s %+.2f±%.2f" % (n, (np.array(v) - b).mean(), (np.array(v) - b).std() / reps ** .5) for n, v in end.items() if n != "flat (today)"))
