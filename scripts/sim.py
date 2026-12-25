"""Runs drawn from the fitted model: a shape in, the end's true gain and the answers bought out."""
from fit import *
RACE_TAU = dict(public=.08, p_old=.08, house=.08, rules=.03)  # the race's own shrinkage, set so it cuts as often as the recorded one
class World:
    """The datasets of one group: each keeps its own effect (drawn from its posterior), start level and row noise."""
    def __init__(s, T, p, mu, var, names=None, n=400, seed=0):
        s.q = unpack(p); s.names = names or sorted(mu); g = np.random.default_rng(seed); by = blocks(T)
        s.n = n; D = len(s.names); s.mu = np.concatenate([mu[d] + np.sqrt(var[d]) * g.standard_normal(n) for d in s.names])
        s.s2 = np.repeat([np.mean([r["s2"] for r in by[d]]) for d in s.names], n)
        s.L0 = np.repeat([np.mean([r["level"] - r["G"] for r in by[d]]) for d in s.names], n).clip(0, 1); s.D = D; s.seed = seed; s.tau = .08
def run(w, shape, race=True, choice="lift", nmin=6, eps=.05, look=None, trace=False):
    """shape: [(K, n), ...] a round each. look=(n1, k2): every arm asks n1 rows, only the best k2 go on to n.
    -> gain per dataset, answers (candidates, adopted), crowns; choice: lift | oracle | random"""
    g = np.random.default_rng(w.seed + 1); N = len(w.mu); G = np.zeros(N); q = w.q; cand = np.zeros(N); adop = np.zeros(N); crowns = np.zeros(N); tr = []
    ncut = narm = 0.; path = [G]; pc, pa, pk = [], [], []
    for t, (K, n) in enumerate(shape, 1):
        sb, sw = (q["sd_rnd1"], q["sd_arm1"]) if t == 1 else (q["sd_rnd"], q["sd_arm"])
        D = (q["a"] + (q["a1"] if t == 1 else 0) + w.mu - q["beta"] * G)[:, None] + sb * g.standard_normal((N, 1)) + sw * g.standard_normal((N, K))
        D = np.clip(w.L0[:, None] + G[:, None] + D, 0, 1) - (w.L0 + G)[:, None]
        true = np.c_[D, np.zeros(N)]; tot = np.zeros((N, K + 1)); m = 0; live = np.ones((N, K + 1), bool); sd = np.sqrt(w.s2)[:, None]
        stops = list(range(max(nmin, int(np.ceil(n / 10))), n, max(nmin, int(np.ceil(n / 10))))) + [n]
        if look: stops = [look[0], n]
        full = np.zeros((N, K + 1))
        for b in stops:
            k = b - m; tot += k * true + np.sqrt(k) * sd * g.standard_normal((N, K + 1)); m = b
            cand += k * live[:, :-1].sum(1); adop += k
            if b == n: break
            x = tot / m
            if look:
                y = np.where(live[:, :-1], x[:, :-1], -9); keep = np.argsort(np.argsort(-y, 1), 1) < look[1]; live[:, :-1] &= keep
            elif race:
                c = w.tau ** 2 / (w.tau ** 2 + w.s2[:, None] / m); xm = np.where(live, x, 0).sum(1, keepdims=True) / live.sum(1, keepdims=True)
                z = np.where(live, xm + c * (x - xm), -9)[:, :, None] + np.sqrt(c * w.s2[:, None] / m)[:, :, None] * g.standard_normal((1, K + 1, 100), dtype=np.float32)
                win = z.argmax(1); pb = np.stack([(win == i).mean(1) for i in range(K + 1)], 1); live[:, :-1] &= pb[:, :-1] >= eps
        x = tot / m; lift = np.where(live[:, :-1], x[:, :-1] - x[:, -1:], -9); ncut += (~live[:, :-1]).sum(); narm += N * K
        if choice == "oracle": i = D.argmax(1); take = D[np.arange(N), i] > 0
        elif choice == "random": i = np.zeros(N, int); take = np.ones(N, bool)
        else: i = lift.argmax(1); take = lift[np.arange(N), i] > 0
        G = G + np.where(take, D[np.arange(N), i], 0); crowns += take; path.append(G); pc.append(cand.copy()); pa.append(adop.copy()); pk.append(crowns.copy())
    by = lambda v: v.reshape(w.D, w.n).mean(1)
    return dict(raw=G, gain=by(G), cand=by(cand), adop=by(adop), crowns=by(crowns), cut=ncut / narm, path=[by(v) for v in path], pcand=[by(v) for v in pc], padop=[by(v) for v in pa], pcrown=[by(v) for v in pk])
def world(g, half=None, weights=None, seed=0, n=400):
    T = [r for r in table(GROUPS[g]) if half is None or r["half"] == half]; p, F, mu, v = fit(T, weights)
    w = World(T, p, mu, v, seed=seed, n=n); w.tau = RACE_TAU[g]; return w
