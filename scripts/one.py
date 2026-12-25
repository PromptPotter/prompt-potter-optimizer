"""One shape for every kind of set: points at the end at the same money (each group's bill today), group by group, worlds all / cal / half0 / half1 / full."""
from equal import *
G = list(PRICE); W = ["all", "cal", "half0", "half1", "full"]
D = {(g, w): load(g, w)["res"] for g in TODAY for w in W}; X = {}
for m in (.5, 1, 2):
    print(f"-- {m}x today's money: lead over the shape in use, columns {[a+' '+b for a, b in G]}")
    rows = []
    for k in ("3x20", "3x30", "3x45", "5x12", "5x20", "5x30", "5x45", "8x12", "8x20", "8x30", "8x45", "12x20", "12x30", "look 5x10 keep 2 to 20", "look 5x10 keep 2 to 40"):
        L = []
        for g, o in G:
            tk, tR = TODAY[g]; kk = k.replace("5x10", "3x40").replace("to 20", "to 80").replace("to 40", "to 160") if g == "rules" else k; l = []
            for w in W: d = D[g, w]; l.append(at(g, o, d, kk, m * bill(g, o, tk, d[tk], tR)) - 100 * d[tk]["gain"][tR - 1] if kk in d else np.nan)
            L.append(l)
        L = np.array(L); print(f"  {k:24}", " ".join(f"{x:+5.1f}" for x in L[:, 0]), "| cal", " ".join(f"{x:+5.1f}" for x in L[:, 1]), "| other half", " ".join(f"{x:+5.1f}" for x in L[:, 3]), "| complete only", " ".join(f"{x:+5.1f}" for x in L[:, 4]))
