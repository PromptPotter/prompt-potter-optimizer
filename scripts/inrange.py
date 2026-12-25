"""Shapes inside the record (at most 5 candidates and the group's recorded rounds), and one round against several."""
from equal import *
for g, o in PRICE:
    D = {w: load(g, w)["res"] for w in W}; tk, tR = TODAY[g]; b0 = bill(g, o, tk, D["all"][tk], tR); e0 = {w: 100 * D[w][tk]["gain"][tR - 1] for w in W}
    print(f"== {g} {o} today {tk} x{tR} {b0:.2f}c {e0['all']:.1f} (cal {e0['cal']:.1f})"); S = []
    for k in D["all"]:
        if "today" in k: continue
        for R in range(1, 9):
            d = {w: 100 * D[w][k]["gain"][R - 1] - e0[w] for w in W}; S.append((k, R, bill(g, o, k, D["all"][k], R), d))
    f = lambda x: f"{x[0]} x{x[1]} {x[2]:.2f}c {x[3]['all']:+.1f}/{x[3]['cal']:+.1f} halves {x[3]['half0']:+.1f}/{x[3]['half1']:+.1f} sd {np.std([x[3][w] for w in W[4:]]):.1f}"
    M = dict(public=5, house=3, rules=3)[g]; ok = [x for x in S if few(x[0]) and x[1] <= M]
    print("  cheapest within half a point, in the record:", " ; ".join(map(f, sorted([x for x in ok if min(x[3]['all'], x[3]['cal']) > -.5], key=lambda x: x[2])[:3])))
    one = [x for x in S if x[1] == 1 and x[2] <= 1.05 * b0]; print("  best single round at today's bill:", f(max(one, key=lambda x: x[3]["all"])), "; up to 5 candidates:", f(max([x for x in one if few(x[0])], key=lambda x: x[3]["all"])))
    want = [("5x20", 3), ("3x20", 3), ("5x30", 3), ("3x30", 3), ("5x20", 4)] if g == "rules" else [("5x20", R) for R in range(1, 7)] + [("5x30", 2), ("5x30", 3)]
    for x in S:
        if (x[0], x[1]) in want: print("    ", f(x))
