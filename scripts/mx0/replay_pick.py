"""Replay: the last pick (or every crown) read off ALL the run's search answers instead of one round's rows. Free of charge."""
from runs import *
from pool import pooled
import hashlib, itertools
half = lambda s: int(hashlib.sha1(s.encode()).hexdigest(), 16) % 2
MAT = {}
def matrix(R, e, H={}):
    if e not in H:
        h = load(e); cy = {r["cycle"]: r["campaign"] for r in h["runs"]}; d = defaultdict(lambda: defaultdict(dict))
        for c in h["cells"]:
            if c["role"] in ("origin", "panel", "adopted", "overlap") and c["score"] not in ("", "err"): d[cy[c["cycle"]]][c["arm"]].setdefault(c["row"], float(c["score"]))
        p = {}
        for a in h["arms"]:
            if a["parents"]: p.setdefault((cy[a["cycle"]], a["arm"]), a["parents"].split("|")[0])
        H[e] = d, p
    d, p = H[e]; d = d[R.camp]; arms = list(d); at = {a: i for i, a in enumerate(arms)}; rows = {q: j for j, q in enumerate(sorted({q for a in d.values() for q in a}))}
    Y = np.full((len(arms), len(rows)), np.nan)
    for a, v in d.items():
        for q, s in v.items(): Y[at[a], rows[q]] = s
    par = [at.get(p.get((R.camp, a)), -1) for a in arms]
    par = [-1 if q == i else q for i, q in enumerate(par)]
    gl = np.array([IX[f"{R.set}\t{a}"] for a in arms]); crowned = {R.start, R.ship} | {v.after for v in R.events if v.closed}
    full = crowned | {i for v in R.events for i, f in zip(v.arms, v.full) if f}
    return Y, par, gl, np.array([g in crowned for g in gl]), np.array([g in full for g in gl])
def pick(R, kind, field, **k):
    key = (R.exp, R.camp)
    if key not in MAT: MAT[key] = matrix(R, R.exp)
    Y, par, gl, cr, fu = MAT[key]; ok = {"crowned": cr, "full": fu, "all": np.ones(len(gl), bool)}[field]
    est = pooled(Y, par, **k) if kind == "blup" else np.nanmean(Y, 1)
    j = np.where(ok)[0]; return gl[j[np.argmax(est[j])]]
if __name__ == "__main__":
    PUB = [R for e in GROUPS["public"] for R in RUNS[e]]; OWN = [R for e in GROUPS["own"] for R in RUNS[e]]
    show = lambda t, f: print(f"{t:58}" + "".join(f"{fmt(by_set([R for R in g if h is None or half(R.set) == h], f)):>16}" for g in (PUB, OWN) for h in (0, 1, None)))
    print(f"{'gain in truth over the shipped prompt':58}" + "".join(f"{a:>16}" for a in ("public hunt", "public confirm", "public all", "own hunt", "own confirm", "own all")))
    print("sets in the halves:", [(h, len({R.set for R in g if half(R.set) == h})) for g in (PUB, OWN) for h in (0, 1)])
    T = lambda i: ACC[:, i]
    show("perfect pick, every prompt", lambda R: ACC[:, matrix(R, R.exp)[2]].max(1) - T(R.ship))
    for field in ("crowned", "full", "all"):
        show(f"raw mean of all its answers, {field}", lambda R: T(pick(R, "raw", field)) - T(R.ship))
        for tau, drop in ((.05, .03), (.08, .03), (.08, .0), (.12, .03)):
            show(f"pooled fit, {field}, tau {tau} drop {drop}", lambda R: T(pick(R, "blup", field, tau=tau, drop=drop)) - T(R.ship))
