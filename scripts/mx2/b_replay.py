"""The uncensored replay: the hidden rows were answered by every prompt a run crowned, no race in between.
A draw takes one matrix (prompts x rows), one prompt as the standing one, up to 4 others as candidates, half the rows
as the pool a design may pick k from, the other half as judge. What a design may read before it picks: the standing
prompt's answers on the pool, and other campaigns' prompts (none of the drawn ones) on it."""
import sys
from lib import *

HALF = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] in "01" else None
K = int(sys.argv[2]) if len(sys.argv) > 2 else 20
DRAWS = int(sys.argv[3]) if len(sys.argv) > 3 else 200
rng = np.random.default_rng(7)
bank = Bank()


def matrices():
    M = defaultdict(dict)
    for e in ALL:
        ds = {r["campaign"]: base(r["dataset"]) for r in load(e)["runs"]}
        for camp, v in held_out(e).items():
            for i, (arm, s) in enumerate(v):
                M[ds[camp], tuple(sorted(s))].setdefault(arm, ({}, set(), i == 0))
                M[ds[camp], tuple(sorted(s))][arm][0].update(s)
                M[ds[camp], tuple(sorted(s))][arm][1].add(e + camp)
    for (ds, rows), v in M.items():
        if len(v) >= 4 and (HALF is None or half(ds) == HALF):
            yield ds, rows, list(v), np.array([[v[a][0][q] for q in rows] for a in v]), [v[a][1] for a in v], [v[a][2] for a in v]


def foreign(ds, rows, camps):
    """Per row: smoothed rate over every other prompt that answered it (`camps`: the drawn prompts, left out), their
    number, and how it separates good prompts from bad. The drawn prompts' own runs stay: their parents are known before."""
    P, N, arms = np.zeros(len(rows)), np.zeros(len(rows)), defaultdict(dict)
    for j, q in enumerate(rows):
        by = {}
        for a in bank.c[ds, q].values():
            by.update(a)
        for a in camps:
            by.pop(a, None)
        for a, s in by.items():
            arms[a][j] = s
        N[j] = len(by); P[j] = (sum(by.values()) + .5) / (len(by) + 1)
    disc = np.zeros(len(rows))
    full = [a for a in arms if len(arms[a]) >= 10]
    if len(full) >= 3:
        level = {a: np.mean(list(arms[a].values())) for a in full}
        for j in range(len(rows)):
            x = [(arms[a][j], level[a] - arms[a][j] / len(arms[a])) for a in full if j in arms[a]]
            if len(x) >= 3:
                y, l = np.array(x).T
                disc[j] = np.mean((y - y.mean()) * (l - l.mean())) * len(x) / (len(x) + 3)
    return P, N, disc


def take(strata, alloc, k):
    """Row picks, `alloc[h]` the share of k a stratum gets, and each pick's weight back to the pool's shares."""
    hs = [h for h in np.unique(strata)]
    size = np.array([(strata == h).sum() for h in hs])
    want = np.array([alloc[h] * (n if alloc.get("per_row") else 1) for h, n in zip(hs, size)], float)
    want = want / want.sum() * k if want.sum() else size / size.sum() * k
    n = np.minimum(np.maximum(np.floor(want), [1 if alloc[h] > 0 else 0 for h in hs]), size).astype(int)
    while n.sum() < min(k, size.sum()):
        room = np.where((n < size), want - n, -np.inf); n[np.argmax(room)] += 1
    while n.sum() > k:
        n[np.argmax(n - want)] -= 1
    idx, w = [], []
    for h, m, N in zip(hs, n, size):
        if m:
            idx += list(rng.permutation(np.flatnonzero(strata == h))[:m]); w += [N / m] * m
    w = np.array(w); return np.array(idx), w / w.sum()


def designs(a, P, N, disc, k):
    n = len(a); fail = a < .5
    for kk in (0.5, 0.7, 0.85, 1, 1.2, 1.5, 2):
        i = rng.permutation(n)[:int(round(kk * k))]; yield f"random x{kk}", i, None
    for f in (None, .5, .65, .8):
        al = {0: f, 1: 1 - f} if f else {0: fail.mean(), 1: 1 - fail.mean()}
        i, w = take((~fail).astype(int), al, k)
        yield f"standing's misses {f or 'as in nature'}, weighted back", i, w
        if f:
            yield f"standing's misses {f}, not weighted", i, None
    if fail.sum() >= 3:
        yield "only the standing's misses", rng.permutation(np.flatnonzero(fail))[:k], None
    if (N >= 3).mean() > .8:
        s = np.digitize(P, [.1, .3, .7, .9]); spread = dict(zip(range(5), (.38, .5, .55, .45, .27))); spread["per_row"] = 1
        i, w = take(s, spread, k); yield "bank strata, best split, weighted back", i, w
        both = s * 2 + (~fail)
        sp = {h: v ** .5 for h, v in enumerate((.15, .27, .26, .27, .29, .22, .30, .16, .30, .09))}; sp["per_row"] = 1
        i, w = take(both, sp, k); yield "bank x standing, best split, weighted back", i, w
        mid = np.flatnonzero((P > .1) & (P < .9))
        yield "skip rows all or none got right", (rng.permutation(mid)[:k] if len(mid) >= k else np.r_[mid, rng.permutation(np.setdiff1d(np.arange(n), mid))[:k - len(mid)]]), None
        yield "rows earlier prompts disagreed on most", np.lexsort((rng.random(n), -P * (1 - P)))[:k], None
        yield "rows that separate good from bad (2PL-like), top k", np.lexsort((rng.random(n), -disc))[:k], None
        i = rng.permutation(n)[:k]; w = P[i] * (1 - P[i]) + .05; yield "random rows, weighed by disagreement", i, w / w.sum()
        w = np.maximum(disc[i], 0) + .01; yield "random rows, weighed by separation", i, w / w.sum()
    yield "every row of the pool", np.arange(n), None


if __name__ == "__main__":
    res = defaultdict(lambda: defaultdict(list)); tau = defaultdict(list)
    for ds, rows, arms, Y, camps, orig in matrices():
        g = "public" if "/" not in ds or ds.startswith("just") else "house" if ds.startswith("house") else "hidden-rule"
        Q = len(rows); m = min(5, len(arms) - 1 if len(arms) < 6 else 5)
        for _ in range(DRAWS):
            new = [i for i in range(len(arms)) if not orig[i]]  # an origin is never a candidate, as in a round
            if len(new) < 3:
                continue
            pick = [*rng.permutation(new)[:5]]
            if rng.random() < .3 and any(orig):  # the first round's standing prompt is the origin
                pick = [orig.index(True), *pick[:4]]
            skip = {arms[i] for i in pick}
            perm = rng.permutation(Q); pool, judge = perm[:Q // 2], perm[Q // 2:]
            a, C = Y[pick[0]], Y[pick[1:]]
            key = tuple(sorted(skip))
            if (ds, rows, key) not in (cache := globals().setdefault("CACHE", {})):
                cache[ds, rows, key] = foreign(ds, rows, skip)
            P, N, D = (x[pool] for x in cache[ds, rows, key])
            tau[g, ds].append(np.cov(C[:, pool].mean(1), C[:, judge].mean(1))[0, 1] if len(C) > 1 else np.nan)
            J, ja = C[:, judge].mean(1), a[judge].mean()
            hard = cache[ds, rows, key][0][judge] < .5
            blind = []
            for name, i, w in [("blind", rng.permutation(len(pool))[:K], None) for _ in range(6)] + list(designs(a[pool], P, N, D, K)):
                d = (C[:, pool][:, i] - a[pool][i]) @ (np.full(len(i), 1 / len(i)) if w is None else w)
                b = int(np.argmax(d + 1e-9 * rng.random(len(d)))); on = d[b] > 1e-12
                out = np.array((J[b] - J.mean(), J[b] - ja if on else 0.0,
                                         (C[b][judge][hard].mean() - C[:, judge][:, hard].mean()) if hard.any() else np.nan,
                                         (C[b][judge][~hard].mean() - C[:, judge][:, ~hard].mean()) if (~hard).any() else np.nan))
                if name == "blind":
                    blind.append(out); continue
                res[g, ds][name].append(np.r_[out, out - np.mean(blind, 0)])
            i = int(np.argmax(J)); top = np.array((J[i] - J.mean(), max(J[i] - ja, 0), np.nan, np.nan))
            res[g, ds]["best on the judge's own rows (flattered end)"].append(np.r_[top, top - np.mean(blind, 0)])
            z = np.array((0, 0, 0, 0)); res[g, ds]["no information"].append(np.r_[z, z - np.mean(blind, 0)])
    print(f"k={K} half={HALF} datasets={len(res)}; true spread of the candidates (sd, points):",
          {g: round(100 * np.sqrt(max(0, np.mean([np.nanmean(v) for (h, _), v in tau.items() if h == g]))), 1) for g in GROUPS})
    names = list(dict.fromkeys(n for v in res.values() for n in v))
    print(f"{'points: best candidate over the average one':52}" + "".join(f"{g:>24}" for g in (*GROUPS, "all")) + "   standing after | on hard / easy rows")
    for n in names:
        line = f"{n:52}"
        for g in (*GROUPS, "all"):
            r = [np.nanmean(np.array(v[n]), 0) for (h, _), v in res.items() if g in (h, "all") and n in v]
            if not r:
                line += f"{'-':>21}"; continue
            m, s = ds_mean([x[4] for x in r], range(len(r)))
            line += f"{100 * np.mean([x[0] for x in r]):7.2f} ({100 * m:+.2f}±{100 * s:.2f})"
        print(line + "  " + " | ".join("%+.2f±%.2f" % tuple(100 * z for z in ds_mean([x[c] for x in r], range(len(r)))) for c in (5, 6, 7)))
