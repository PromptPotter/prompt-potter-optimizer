"""mx8: one record per critique -- what it read, what the round's proposals did. First argument: folder briefs/mech.
"Read" = every cell of the round's PARENT (arms.parents) filed in the campaign's rounds before this one, latest per row:
the rule of `node_context.py::own_rows`. Overlap rows are NOT read:
`pass_kinds.py` files them for reports only, and the request does not grow with them (e2_overlap.py)."""
import hashlib, re, sys
from collections import defaultdict, Counter
from dataclasses import dataclass, field
import numpy as np
sys.path.insert(0, sys.argv[1])
import cells as C

HID = [e for e in C.HIDDEN if (C.DATA / f"{e}.runs.csv.gz").exists()]
GROUPS = {"public": list(C.PUBLIC), "flash": list(C.SOLVER), "house": list(C.HOUSE), "own": HID}
ALL = [e for g in GROUPS.values() for e in g]
GROUP = {e: g for g, es in GROUPS.items() for e in es}

def norm(d):  # one name a set: p_old names seeds, s_ and d_ name the solver / optimizer
    d = re.sub(r"-s\d$", "", d)
    if "/" in d and d.split("/")[1] in ("ds", "ship", "glmf", "glmw"): d = d.split("/")[0]
    return "justlogic/d234-held" if d == "justlogic-held" else re.sub(r"-ds$", "", d)
def half(d): return int(hashlib.sha1(d.encode()).hexdigest(), 16) % 2

@dataclass
class Ev:
    exp: str; group: str; camp: str; ds: str; solver: str; cyc: str; rnd: int
    parent: str; adopted: str; crowned: str; ending: str; came: str
    read: dict            # row -> score, what the critique read of its parent
    first: dict           # row -> round it was first missed / asked by the parent
    prop: dict            # candidate -> {row: score} in this round, in order asked
    adop: dict            # the adopted prompt's cells in this round
    stood: int            # rounds the parent stood before this critique
    pool: str = ""
    M: int = 0; n: int = 0
    price: float = 0.0

def cnum(s): return None if s in ("", "err") else float(s)

def build():
    evs, cellsby, bench, runs_of, orders, calls = [], defaultdict(lambda: defaultdict(list)), defaultdict(dict), {}, {}, {}
    for e in ALL:
        h = C.load(e); run = {r["cycle"]: r for r in h["runs"]}
        rd = {(r["cycle"], int(r["round"])): r for r in h["rounds"]}
        for x in h["calls"]: calls[e, x["cycle"], int(x["round"]), x["node"]] = tuple(float(x[k] or 0) for k in ("tok_in", "tok_out", "usd"))
        par = defaultdict(Counter)
        for a in h["arms"]:
            if a["round"] != "0" and a["parents"] and "llm" in a["made_by"]:
                par[a["cycle"], int(a["round"])][a["parents"]] += 1
        by = defaultdict(list)
        for c in h["cells"]: by[run[c["cycle"]]["campaign"]].append(c)
        cyc_of = defaultdict(list)
        for r in h["runs"]: cyc_of[r["campaign"]].append(r)
        for camp, cs in by.items():
            fork = {r["cycle"]: int(r["forked"]) for r in cyc_of[camp]}
            r0 = cyc_of[camp][0]; ds = norm(r0["dataset"])
            solver = Counter(r["solver_model"] for r in cyc_of[camp] if r["solver_model"]).most_common(1)[0][0]
            pool = f"{ds}|{solver}|{'old' if e == 'p_old' else 'new'}"
            cs.sort(key=lambda c: (fork[c["cycle"]], int(c["seq"])))
            runs_of[e, camp] = (ds, solver, pool)
            for c in cs:
                s = cnum(c["score"])
                if s is None: continue
                cellsby[pool][c["arm"]].append((c["row"], s, e, camp, c["cycle"], int(c["round"] or 99), c["role"], float(c["usd"] or 0)))
                if c["role"] == "bench": bench[e, camp].setdefault(c["arm"], {})[c["row"]] = s
            order = []
            for cyc in sorted(fork, key=fork.get):
                rs = sorted(r for (q, r) in rd if q == cyc and r > 0)
                for r in rs:
                    end = rd[cyc, r]; p = par.get((cyc, r))
                    if not p: continue
                    parent = p.most_common(1)[0][0]
                    read, first, prop, adop, usd = {}, {}, defaultdict(dict), {}, []
                    for c in cs:
                        s = cnum(c["score"])
                        if s is None or c["role"] == "bench": continue
                        cr = int(c["round"] or 0)
                        if cr < r and fork[c["cycle"]] <= fork[cyc] and c["arm"] == parent and c["role"] in ("origin", "panel", "adopted"):
                            read[c["row"]] = s; first.setdefault(c["row"], cr); usd.append(float(c["usd"] or 0))
                        if cr == r and c["cycle"] == cyc:
                            if c["role"] == "panel" and c["arm"] != end["adopted_before"]: prop[c["arm"]][c["row"]] = s
                            if c["role"] == "adopted" or (c["role"] == "panel" and c["arm"] == end["adopted_before"]): adop[c["row"]] = s
                    if not read or not prop: continue
                    prev = rd.get((cyc, r - 1))
                    ev = Ev(e, GROUP[e], camp, ds, solver, cyc, r, parent, end["adopted_before"], end["leading"], end["ending"],
                            prev["ending"] if prev else "?", read, first, dict(prop), adop, len(set(first.values())), pool)
                    ev.n = len(read); ev.M = sum(v < 0.5 for v in read.values()); ev.price = float(np.median(usd)) if usd else 0
                    evs.append(ev); order += [parent] if not order or order[-1] != parent else []
            orders[e, camp] = order
    return evs, cellsby, bench, runs_of, orders, calls

def others(cellsby, ev, skip_rows=(), after_only=False):
    """The parent's own scores on rows the critique did not read (any run of the pool), one a row."""
    out = {}
    for row, s, e, camp, cyc, r, role, _ in cellsby[ev.pool].get(ev.parent, ()):
        if row not in ev.read and row not in skip_rows: out[row] = s
    return out

BANDS = ((0, .5), (.5, .65), (.65, .8), (.8, .9), (.9, 1.01))
def band(x): return next(i for i, (a, b) in enumerate(BANDS) if a <= x < b)
def bname(i): return ("<50", "50-65", "65-80", "80-90", ">90")[i]

def boot(sets, f, n=1000, seed=0):
    """f(list of sets) -> number(s); error over whole sets."""
    rng = np.random.default_rng(seed); sets = list(sets)
    est = np.asarray(f(sets), float)
    b = np.array([f([sets[i] for i in rng.integers(0, len(sets), len(sets))]) for _ in range(n)], float)
    return est, np.nanstd(b, 0)
