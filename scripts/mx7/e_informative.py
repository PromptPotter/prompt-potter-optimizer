"""Question 4: what `row_choice: informative` can do, stage by stage. A row of the draw has a known difficulty only if somebody answered
it before the round: this campaign (all the table can prove), or another campaign on the same set (an archive that may be there)."""
from lib import *
other = defaultdict(set)
for e in ALL:
    d = load(e); run = {r["cycle"]: r for r in d["runs"]}
    for c in d["cells"]: other[e[0] == "s", base(run[c["cycle"]]["dataset"]), c["row"]].add(e + run[c["cycle"]]["campaign"])
T = defaultdict(list)
for e in ALL:
    d = load(e); lv = outside_level(e); before = defaultdict(set); fk = {r["cycle"]: (r["campaign"], int(r["forked"])) for r in d["runs"]}
    first = defaultdict(dict)
    for c in d["cells"]:
        if c["role"] in ("bench", "verify"): continue
        camp, f = fk[c["cycle"]]; k = (f, int(c["round"] or 0)); first[camp][c["row"]] = min(first[camp].get(c["row"], (99, 99)), k)
    for r in rounds(e):
        camp, f = fk[r.cycle]; b = band(lv[r.cycle, r.round][0])
        own = np.mean([first[camp][q] < (f, r.round) for q in r.rows]); arc = np.mean([len(other[e[0] == "s", base(r.dataset), q] - {e + camp}) > 0 for q in r.rows])
        asked = ~np.isnan(r.score[:-1]); cut = asked.sum(1) < .95 * len(r.rows)
        T[e[0] if e[0] != "s" else "p", b].append((own, arc, cut.mean(), 1 - asked.mean(), len(r.rows), base(r.dataset), r.round))
for g, t in (("p", "public"), ("d", "own, 20 rows"), ("g", "own, 80 rows")):
    print("\n" + t + ": rounds | rows of the draw this campaign had answered before | another campaign had | candidates cut | answers the cut saved (the only ones the ORDER can move)")
    for b in range(5):
        x = T[g, b]
        if len(x) < 3: continue
        f = lambda i: "%.2f±%.2f" % ds_mean([z[i] for z in x], [z[5] for z in x])[:2]
        print(f"  {NAMES[b]:7}{len(x):5} | {f(0)} | {f(1)} | {f(2)} | {f(3)}")
    for r in range(1, 6):
        x = [z for b in range(5) for z in T[g, b] if z[6] == r]
        if x: print("   round", r, "seen before by this campaign %.2f" % np.mean([z[0] for z in x]))
