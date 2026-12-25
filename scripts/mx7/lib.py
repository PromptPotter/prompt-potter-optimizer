"""Shared by the mx7 replays: every cell once, the level of a standing prompt read outside the round judged, errors over datasets."""
import hashlib, re, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "briefs" / "mech"))
from cells import HIDDEN, HOUSE, PUBLIC, SOLVER, held_out, load, rounds  # noqa: E402

ALL = PUBLIC + SOLVER + HOUSE + HIDDEN
BANDS = ((0, .5), (.5, .65), (.65, .8), (.8, .9), (.9, 1.01))
NAMES = ("0-50", "50-65", "65-80", "80-90", "90-100")
base = lambda n: re.sub(r"-s\d$", "", n)      # p_old files one name per seed
half = lambda n: int(hashlib.sha1(n.encode()).hexdigest(), 16) % 2
group = lambda e: "public" if e[0] in "ps" else "own"


def band(p):
    return next(i for i, (a, b) in enumerate(BANDS) if a <= p < b)


def unit(exp, ds):
    """The dataset as the unit; the ten sets answered by another solver are other tasks for a level, the same for an error."""
    return base(ds)


def ds_mean(vals, ds, B=2000, seed=0, w=None):
    by = defaultdict(list)
    for v, d in zip(vals, ds):
        if v is not None and not np.isnan(v):
            by[d].append(v)
    m = np.array([np.mean(v) for v in by.values()])
    if len(m) < 2:
        return (m.mean() if len(m) else np.nan), np.nan, len(m)
    rng = np.random.default_rng(seed)
    return m.mean(), m[rng.integers(0, len(m), (B, len(m)))].mean(1).std(), len(m)


def ratio(num, den, ds, B=2000, seed=0):
    """Pooled ratio (sum/sum), datasets drawn whole."""
    by = defaultdict(lambda: np.zeros(2))
    for n, d, k in zip(num, den, ds):
        by[k] += (n, d)
    x = np.array(list(by.values()))
    if not len(x):
        return np.nan, np.nan, 0
    rng = np.random.default_rng(seed)
    s = x[rng.integers(0, len(x), (B, len(x)))].sum(1)
    return x[:, 0].sum() / x[:, 1].sum(), np.nanstd(s[:, 0] / np.maximum(s[:, 1], 1e-9)), len(x)


def outside_level(exp):
    """(cycle, round) -> level of the prompt adopted before it, off its hidden rows where graded, else off every row it
    answered in the run outside the round judged AND outside the round that crowned it (that round's rows flatter it)."""
    d = load(exp)
    camp = {r["cycle"]: r["campaign"] for r in d["runs"]}
    bench, other = defaultdict(dict), defaultdict(dict)
    for c in d["cells"]:
        if c["score"] in ("", "err"):
            continue
        k = camp[c["cycle"]], c["arm"]
        if c["role"] == "bench":
            bench[k][c["row"]] = float(c["score"])
        else:
            other[k][c["row"], c["cycle"], c["round"], c["role"]] = float(c["score"])
    born = {}
    for a in d["arms"]:
        born.setdefault((camp[a["cycle"]], a["arm"]), a["round"])
    out = {}
    for r in d["rounds"]:
        k = camp[r["cycle"]], r["adopted_before"]
        if len(bench[k]) >= 40:
            out[r["cycle"], int(r["round"])] = (np.mean(list(bench[k].values())), "hidden", len(bench[k]))
            continue
        here = {q for (q, cy, rd, ro) in other[k] if rd == r["round"] and ro in ("panel", "adopted")}
        v = {q: s for (q, cy, rd, ro), s in other[k].items()
             if q not in here and (ro in ("overlap", "origin") or (rd != r["round"] and rd != born.get(k)))}
        if len(v) >= 15:
            out[r["cycle"], int(r["round"])] = (np.mean(list(v.values())), "rows", len(v))
    return out
