"""Whole runs from the fitted round model: level -> proposals -> race -> crown -> level. Turns a round's rule into points at a run's end.
python simulate.py <group> [half]"""
import pickle
import sys
import numpy as np
from common import boot, half, level, sig
from race import catch_up, failures_first, in_step, today
from runs import paths
from common import HIDDEN, HOUSE


def world(g, h=None, copies=6, tie=1.0):
    f = pickle.load(open(f"/tmp/mx3_{g}.pkl", "rb"))
    exps = {"public": ("p_ds", "p_K"), "house": HOUSE, "hidden": HIDDEN}[g]
    P = [p for e in exps for p in paths(e)]
    cell = 100 * np.nanmean(f["cost"][:, 1:], 1)
    per = {d: np.nanmean([cell[i] for i, m in enumerate(f["meta"]) if m[2] == d]) for d in f["sets"]}
    calls = np.mean([s["cents"] for p in P for s in p["steps"][1:]])  # placeholder scale, replaced below
    from common import load
    tot = sum(100 * float(c["usd"] or 0) for e in exps for c in load(e)["calls"])
    calls = tot / sum(len(p["steps"]) - 1 for e in exps for p in paths(e))
    first = [i for i, m in enumerate(f["meta"]) if m[3] == 1 and (h is None or half(m[2]) == h)]
    runs = []
    meta, D, R = f["meta"], f["D"], len(f["meta"])
    r1 = np.array([m[3] == 1 for m in meta], float)
    start = {(m[6]): i for i, m in enumerate(meta) if m[3] == 1}
    at = np.array([start.get(m[6], -1) for m in meta])
    dm = np.eye(len(f["sets"]))[D]
    coef = []
    for d in f["draws"][:: max(1, len(f["draws"]) // copies)][:copies]:
        ok = at >= 0
        climb = d["mu"] - d["mu"][at]
        X = np.c_[r1, d["mu"][at], climb, np.ones(R), dm][ok]
        pen = np.diag([1e-3, 1.0, 1e-3, 1e-3] + [tie] * dm.shape[1])
        co = np.linalg.solve(X.T @ X + pen, X.T @ d["u"][ok])
        res = d["u"][ok] - X @ co
        e = np.where(f["real"], d["e"], np.nan)
        s1, s2 = (np.sqrt(np.nanmean(np.clip(e[r1 == k], -3, 3) ** 2)) / np.sqrt(2.0) for k in (1, 0))
        coef.append(np.r_[co[:4], res.std(), s1, s2])
        for i in first:
            k = D[i]
            runs.append((d["mu"][i], d["sb"][k], co[4 + k], d["w"], res.std(), s1, s2, *co[:4], per[f["sets"][k]], f["sets"][k]))
    print("  proposals: round 1 %+.2f, start level %+.2f, climb %+.2f, mean %+.2f, tu %.2f, spread round 1 %.2f later %.2f" % tuple(np.mean(coef, 0)))
    num = np.array([r[:-1] for r in runs], float)
    return dict(num=num, ds=np.array([r[-1] for r in runs]), calls=calls)


def run(W, policy, rounds, seed=1):
    """policy: dict(n, arms, race=callable(Wround)->(crown, asked), stop=callable(hist, r)->bool array). Common random numbers across policies."""
    mu, sb, sd, w, tu, s1, s2, m1, m2, m3, m0, cent = W["num"].T
    N = len(mu)
    lev, start = mu.copy(), level(mu, sb)
    cents, going, hist = np.zeros(N), np.ones(N, bool), []
    curve = [np.zeros(N)]
    for r in range(1, rounds + 1):
        rng = np.random.default_rng((seed, r))
        n, A = policy["n"](r), policy["arms"](r)
        Z = rng.standard_normal((N, 8)); lam = rng.gamma(2.5, 0.4, (N, 7))
        te = s1 if r == 1 else s2
        u = m0 + m1 * (r == 1) + m2 * mu + m3 * (lev - mu) + sd + tu * Z[:, 0]
        e = te[:, None] * Z[:, 1:] / np.sqrt(lam)
        B, C, U = rng.standard_normal((N, 160)), rng.standard_normal((N, 160)), rng.random((N, 8, 160))
        b, c = lev[:, None] + sb[:, None] * B[:, :n], w[:, None] * C[:, :n]
        eta = np.concatenate([b[:, None], (b + c)[:, None] + (u[:, None] + e[:, :A])[:, :, None]], 1)
        Y = (U[:, : A + 1, :n] < sig(eta)).astype(np.int8)
        R = dict(Y=Y, M=np.ones((N, A + 1), bool), n=n, A=A + 1)
        k, asked = policy["race"](R)
        i = np.arange(N)
        gain = np.where(k > 0, u + e[i, np.maximum(k - 1, 0)], 0)
        cents += going * (asked.sum(1) * cent + W["calls"])
        ad = Y[:, 0].mean(1)
        hist.append(dict(crowned=k > 0, adopted=ad, lift=np.where(k > 0, Y[i, k].mean(1) - ad, 0.0)))
        lev = np.where(going, lev + gain, lev)
        curve.append(level(lev, sb) - start)
        if policy.get("stop"):
            going = going & ~policy["stop"](hist, r)
    return 100 * np.array(curve), cents


def main(g, h):
    W = world(g, h, 6 if g != "hidden" else 3)
    ds, R = W["ds"], 5 if g == "public" else 3
    n0, A0 = (80, 3) if g == "hidden" else (20, 5)
    bl = lambda n: 8 if g == "hidden" else 4
    step = lambda cut, n: (lambda Q: in_step(Q, cut, bl(n)))
    P = lambda n=n0, A=A0, cut=None, stop=None, race=None: dict(n=lambda r: n, arms=lambda r: A, race=race or step(cut or today(.05), n), stop=stop)
    cr = lambda H, k: np.sum([~x["crowned"] for x in H[-k:]], 0) == k if len(H) >= k else np.zeros(len(ds), bool)
    rd = lambda H: H[-1]["adopted"] + H[-1]["lift"]
    pol = {"today": P()}
    pol |= {"p_best 0.10": P(cut=today(.10)), "catch up 0.15": P(cut=catch_up(.15)), "catch up 0.2": P(cut=catch_up(.2)), "catch up 0.3": P(cut=catch_up(.3)),
            "failures first, exact": P(race=lambda Q: failures_first(Q, 0, bl(0))), "failures first 0.1": P(race=lambda Q: failures_first(Q, .1, bl(0)))}
    for n in ((24, 28, 40) if n0 == 20 else (40, 60, 120)):
        pol |= {f"{n} rows, catch up 0.2": P(n=n, cut=catch_up(.2)), f"{n} rows, catch up 0.3": P(n=n, cut=catch_up(.3))}
    for k in (1, 2):
        pol[f"stop: {k} without a crown"] = P(stop=lambda H, r, k=k: cr(H, k))
    for x in (.9, .95, 1.0):
        pol[f"stop: crown read >= {x}"] = P(stop=lambda H, r, x=x: rd(H) >= x)
    pol["stop: 2 without, or read >= .95"] = P(stop=lambda H, r: cr(H, 2) | (rd(H) >= .95))
    for k in range(1, R):
        pol[f"stop: after round {k}"] = P(stop=lambda H, r, k=k: np.full(len(ds), r >= k))
    pol["one round more"] = P() | {"rounds": R + 1}
    s95 = lambda H, r: rd(H) >= .95
    n1, n2 = (24, 28) if n0 == 20 else (80, 100)
    pol[f"{n1} rows, catch up 0.3, stop .95"] = P(n=n1, cut=catch_up(.3), stop=s95)
    pol[f"{n2} rows, catch up 0.3, stop .95"] = P(n=n2, cut=catch_up(.3), stop=s95)
    pol["catch up 0.2, stop .95"] = P(cut=catch_up(.2), stop=s95)
    pol["one round more, catch up 0.3, stop .95"] = P(cut=catch_up(.3), stop=s95) | {"rounds": R + 1}
    print(f"\n{g} half {h}: simulated runs {len(ds)}, sets {len(set(ds))}, optimizer calls {W['calls']:.3f} cents a round")
    ref = refc = None
    if len(sys.argv) > 3:  # only the named ones, for the halves
        pol = {k: v for k, v in pol.items() if k == "today" or k in sys.argv[3].split("|")}
    for name, p in pol.items():
        c, cents = run(W, p, p.get("rounds", R))
        if ref is None:
            ref, refc = c[-1], cents
            print("  today's curve:", [f"{boot(x, ds)[0]:+.1f}" for x in c], f"cents after the start {cents.mean():.3f}")
        m, e = boot(c[-1] - ref, ds)
        print(f"  {name:40} end {boot(c[-1], ds)[0]:+6.2f}  against today {m:+.2f} +- {e:.2f}   cents {100 * cents.mean() / refc.mean():6.1f}%")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None)
