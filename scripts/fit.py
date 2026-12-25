"""Fit D = a + a1[t=1] + mu_dataset - beta*G + u_round + e_arm, by marginal likelihood over whole datasets.
D = a candidate's true lift over the adopted prompt; G = gain already made (sum of shrunken lifts of the crowned arms;
a posterior mean, so its error is Berkson and leaves beta unbiased). A stopped arm enters with the rows it has."""
from common import *
NAMES = ("a", "a1", "beta", "sd_ds", "sd_rnd1", "sd_rnd", "sd_arm1", "sd_arm")
GROUPS = {"public": PUB[:3], "p_old": PUB[3:], "house": C.HOUSE, "rules": C.HIDDEN}
def unpack(p): return dict(zip(NAMES, [p[0], p[1], p[2], *np.exp(p[3:])]))
def cov(r, q):
    one = r["t"] == 1
    return r["V"] * r["s2"] + (q["sd_rnd1"] if one else q["sd_rnd"]) ** 2 + np.eye(len(r["d"])) * (q["sd_arm1"] if one else q["sd_arm"]) ** 2
def mean(r, q): return q["a"] + (q["a1"] if r["t"] == 1 else 0) - q["beta"] * r["G"]
class Pack:
    """The rounds stacked by their number of arms, so one likelihood is a few batched solves."""
    def __init__(s, T):
        s.names = sorted({r["ds"] for r in T}); at = {d: i for i, d in enumerate(s.names)}; s.g = []; by = defaultdict(list)
        for r in T: by[len(r["d"])].append(r)
        for k, rs in by.items():
            s.g.append((k, np.array([r["V"] * r["s2"] for r in rs]), np.array([r["d"] for r in rs]), np.array([r["t"] == 1 for r in rs]),
                        np.array([r["G"] for r in rs]), np.array([at[r["ds"]] for r in rs])))
    def post(s, q):
        n = len(s.names); prec = np.full(n, 1 / q["sd_ds"] ** 2); num = np.zeros(n); ll = np.zeros(n)
        for k, V, d, one, G, ix in s.g:
            tb = np.where(one, q["sd_rnd1"], q["sd_rnd"]) ** 2; tw = np.where(one, q["sd_arm1"], q["sd_arm"]) ** 2
            S = V + tb[:, None, None] + tw[:, None, None] * np.eye(k); x = d - (q["a"] + q["a1"] * one - q["beta"] * G)[:, None]
            Si = np.linalg.inv(S); xs = np.einsum("ri,rij->rj", x, Si)
            np.add.at(ll, ix, -.5 * np.linalg.slogdet(S)[1] - .5 * (xs * x).sum(1))
            np.add.at(prec, ix, Si.sum((1, 2))); np.add.at(num, ix, xs.sum(1))
        return num / prec, 1 / prec, ll + .5 * num ** 2 / prec - .5 * np.log(prec * q["sd_ds"] ** 2)
def prior(p): return .5 * np.sum(((p[3:] - np.log(.05)) / 1.5) ** 2) + .5 * p[2] ** 2
def update_G(T, q, mu):
    by = defaultdict(list)
    for r in T: by[r["exp"], r["camp"]].append(r)
    for rs in by.values():
        g = {}
        for r in rs:
            r["G"] = g.get(r["adopted"], 0.0); m = mean(r, q) + mu[r["ds"]]; S = cov(r, q)
            r["post"] = m + (S - r["V"] * r["s2"]) @ np.linalg.solve(S, r["d"] - m)
            for i, a in enumerate(r["arms"]): g[a] = r["G"] + r["post"][i]
def fit(T, weights=None, it=4, start=None):
    """-> parameters, penalised nll, {dataset: its own effect}, {dataset: posterior variance}"""
    p = np.array(start if start is not None else [-.02, .03, .1, -3, -2.8, -3.5, -2.8, -3.])
    for r in T: r.setdefault("G", 0.0)
    for _ in range(it):
        P = Pack(T); w = np.array([1.0 if weights is None else weights.get(d, 0) for d in P.names])
        p, F = nm(lambda p: prior(p) - w @ P.post(unpack(p))[2], p, .2, 400)
        q = unpack(p); m, v, _ = P.post(q); mu = dict(zip(P.names, m)); update_G(T, q, mu)
    return p, F, mu, dict(zip(P.names, v))
if __name__ == "__main__":
    g = sys.argv[1]; fmt = lambda p: " ".join(f"{k} {100 * v:.1f}" for k, v in unpack(p).items())
    T = table(GROUPS[g]); p, F, mu, _ = fit(T); P = Pack(T)
    print(g, len(P.names), "datasets |", fmt(p), "| nll", round(F, 1)); print("   mu", {d[-18:]: round(100 * m, 1) for d, m in sorted(mu.items(), key=lambda x: x[1])})
    for i, drop in ((1, "a1"), (2, "beta")):
        z, Fz = nm(lambda z: (lambda pp: prior(pp) - P.post(unpack(pp))[2].sum())(np.insert(z, i, 0.)), np.delete(p, i), .2, 400); print("   without", drop, "worse by", round(Fz - F, 1))
    for h in (0, 1):
        Th = [r for r in table(GROUPS[g]) if r["half"] == h]; print("   half", h, len({r["ds"] for r in Th}), fmt(fit(Th)[0]))
