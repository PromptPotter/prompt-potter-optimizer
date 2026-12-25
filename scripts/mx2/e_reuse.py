"""Several rounds in a row: fresh rows each round (today), or the same panel again, where the standing prompt's answers are
already paid. Prompts and answers from the hidden matrices (no race); the end is judged on the other half of the rows."""
import sys
from lib import *
import b_replay as b

H = int(sys.argv[1]) if sys.argv[1] in "01" else None
K, DRAWS, NEAR = int(sys.argv[2]), int(sys.argv[3]), "near" in sys.argv
b.HALF = H; rng = np.random.default_rng(11)

def climb(Y, s0, rounds_, panels, start):
    s = s0; cost = 0; paid = set(start)  # rows the standing prompt has answered: today's draw holds none of the start's
    for cand, p in zip(rounds_, panels):
        cost += len(cand) * len(p) + len(set(p) - paid)
        d = Y[cand][:, p] - Y[s][p]; lift = d.mean(1); i = int(np.argmax(lift + 1e-9 * rng.random(len(lift))))
        if lift[i] > 0:
            s = cand[i]; paid = set(p)
        else:
            paid |= set(p)
    return s, cost

res = defaultdict(lambda: defaultdict(list))
for ds, rows, arms, Y, camps, orig in b.matrices():
    new = np.array([i for i in range(len(arms)) if not orig[i]])
    if NEAR:
        lv = Y[new].mean(1); new = new[lv > lv.max() - .12]
    R, m = (3, 3) if len(new) >= 9 else (2, 3) if len(new) >= 6 else (2, 2) if len(new) >= 4 else (0, 0)
    if not R:
        continue
    for _ in range(DRAWS):
        Q = Y.shape[1]; perm = rng.permutation(Q); pool, J = perm[:Q // 2], perm[Q // 2:]
        c = rng.permutation(new); cs = [c[j * m:(j + 1) * m] for j in range(R)]
        rest = [i for i in range(len(arms)) if i not in c[:R * m]]
        s0 = orig.index(True) if any(orig) and not NEAR else (rng.choice(rest) if rest else c[0])
        k = min(K, len(pool) // R); fresh = [pool[j * k:(j + 1) * k] for j in range(R)]
        k2 = min(len(pool), round(k * (m + 1) / m)); h = k // 2
        plans = {"fresh rows (today)": fresh, "the same rows": [pool[:k]] * R,
                 "the same rows, saved answers spent on more": [pool[:k2]] * R,
                 "half kept, half fresh": [np.r_[pool[:h], pool[h + j * (k - h):h + (j + 1) * (k - h)]] for j in range(R)],
                 "every pool row (upper end)": [pool] * R}
        ref = None
        for n, p in plans.items():
            s, cost = climb(Y, s0, cs, p, () if n == "fresh rows (today)" else p[0]); v = Y[s][J].mean() - Y[s0][J].mean()
            ref = (v, cost) if ref is None else ref
            res[ds][n].append((v, v - ref[0], cost / ref[1]))
        v = np.mean([Y[i][J].mean() for i in cs[-1]]) - Y[s0][J].mean(); res[ds]["no information (a random last candidate)"].append((v, v - ref[0], 0))
print(f"half={H} k={K} near={NEAR} datasets={len(res)}")
for n in next(iter(res.values())):
    x = [np.mean(v[n], 0) for v in res.values()]; g = [ds.startswith("unw") for ds in res]
    f = lambda sel: "%+.2f ±%.2f" % tuple(100 * z for z in ds_mean([y[1] for y, t in zip(x, g) if sel(t)], range(sum(map(sel, g)))))
    print(f"  {n:46} gain {100 * np.mean([y[0] for y in x]):6.2f}  against fresh {f(lambda t: True)}  (own rule sets {f(lambda t: t)}, others {f(lambda t: not t)})  answers x{np.mean([y[2] for y in x]):.2f}")
