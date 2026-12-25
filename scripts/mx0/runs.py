"""One run as the ordered list of what it decided, with every prompt's posterior truth beside it."""
import sys, re
from collections import defaultdict
import numpy as np
sys.path.insert(0, sys.argv[1]); OUT = sys.argv[2]
from cells import DATA, load, held_out, labels
base = lambda d: re.sub(r"-s[123]$", "@old", d)
G_EXPS = tuple(sorted(p.name.split(".")[0] for p in DATA.glob("g_*.runs.csv.gz")))
GROUPS = {"public": ("p_ship", "p_ds", "p_K"), "old release": ("p_old",), "own small (d)": ("d_ship", "d_ds", "d_glmf", "d_glmw"), "own rule (g)": G_EXPS}
GROUPS["own"] = GROUPS["own small (d)"] + G_EXPS
_z = [dict(np.load(f"{OUT}/{f}.npz")) for f in ("main", "main2")]  # read once: an npz unpacks at every look-up
ACC = np.concatenate([z["acc"] for z in _z]); IX = {a: i for i, a in enumerate(_z[0]["arm"])}
class Ev:  # one round that was opened
    pass
def build(e):
    h = load(e); by = defaultdict(list)
    for r in h["runs"]: by[r["campaign"]].append(r)
    cells = defaultdict(lambda: defaultdict(dict))
    for c in h["cells"]:
        if c["score"] not in ("", "err"): cells[c["cycle"], int(c["round"] or 0), c["role"]][c["arm"]][c["row"]] = (float(c["score"]), int(c["seq"]), float(c["usd"] or 0) * (c["cached"] != "1"))
    ar = {(a["cycle"], a["arm"]): a["parents"].split("|")[0] for a in h["arms"]}
    ends = defaultdict(dict)
    for q in h["rounds"]: ends[q["cycle"]][int(q["round"])] = q
    ho = held_out(e); runs = []
    for camp, cyc in by.items():
        R = Ev(); R.exp = e; R.camp = camp; R.set = base(cyc[0]["dataset"]); R.events = []; R.forks = []
        ix = lambda a: IX[f"{R.set}\t{a}"]
        cyc.sort(key=lambda r: (int(r["forked"]), r["cycle"]))
        b = ho.get(camp)
        if not b: continue
        R.start = ix(b[0][0]); R.ship = ix(b[-1][0]); R.hid0 = np.mean(list(b[0][1].values())); R.hid1 = np.mean(list(b[-1][1].values()))
        R.adopted_last = None
        for n, r in enumerate(cyc):
            cy = r["cycle"]; E = ends[cy]
            rr = sorted({k[1] for k in cells if k[0] == cy and k[2] == "panel"})
            if n and E:  # a restart: what stands at its opening against what stood before
                first = min(rr) if rr else max(E) + 1
                was = [q for k, q in E.items() if k < first]
                if was:
                    q = max(was, key=lambda q: int(q["round"])); at = q["leading"] if q["ending"] in ("crowned", "adopted", "reelected") else q["adopted_before"]
                    R.forks.append((R.adopted_last, ix(at), len(R.events)))
                    R.adopted_last = ix(at)
            for k in rr:
                v = Ev(); q = E.get(k); pan = cells[cy, k, "panel"]; ad = cells[cy, k, "adopted"]
                v.round = k; v.closed = q is not None; v.fork = n
                v.arms = [ix(a) for a in pan]; v.rows = pan; v.names = list(pan)
                v.adopted_rows = next(iter(ad.values()), {}); nb = len(v.adopted_rows)
                v.full = [len(pan[a]) >= nb and nb > 0 for a in pan]
                v.adopted = ix(q["adopted_before"]) if q else (ix(next(iter(ad))) if ad else R.adopted_last)
                p = [ar.get((cy, a)) for a in pan]; p = [x for x in p if x]
                v.parent = ix(p[0]) if p else None
                v.ending = q["ending"] if q else "open"; v.leading = ix(q["leading"]) if q and q["leading"] else None
                v.after = v.leading if v.ending == "crowned" else v.adopted
                R.events.append(v); R.adopted_last = v.after
        # shipped = the last crowned prompt. The g_ runs grade every crowned prompt at the end, latest often first, so
        # the last arm of `held_out` is another prompt in 64 of them.
        g = {ix(x): np.mean(list(y.values())) for x, y in b}
        if R.adopted_last is None: R.adopted_last = R.ship
        R.last_graded = R.ship; R.hid_last_graded = R.hid1
        if R.adopted_last in g: R.ship = R.adopted_last; R.hid1 = g[R.ship]
        runs.append(R)
    return runs
RUNS = {e: build(e) for g in ("public", "old release", "own") for e in GROUPS[g]}
def boot(per_set, B=2000, seed=0):
    """per_set: {set: array over posterior draws of that set's mean}. -> mean, error (sets resampled whole, a draw each)"""
    M = np.array([per_set[s] for s in sorted(per_set)]); r = np.random.default_rng(seed); n, S = M.shape
    x = np.array([M[r.integers(n, size=n), r.integers(S)].mean() for _ in range(B)])
    return M.mean(), x.std()
def by_set(runs, f):
    """f(run) -> array over draws, or None: averaged over the runs of a set"""
    d = defaultdict(list)
    for R in runs:
        v = f(R)
        if v is not None: d[R.set].append(np.broadcast_to(v, (len(ACC),)))
    return {k: np.mean(v, 0) for k, v in d.items()}
def fmt(d, scale=100):
    if not d: return "   -"
    m, s = boot(d); return f"{scale*m:6.1f} ± {scale*s:.1f}"
