"""The shapes priced: cheapest one that ends as high as today's, best one at a bill, how flat; with the spread over re-drawn datasets."""
import json, os, sys
import numpy as np
OUT = os.environ.get("OUT", "out")
# cents: one answer, a round's fixed optimizer calls, the proposal's reply per candidate, start rows, rows re-asked per new crown
PRICE = {("public", "ship"): (.00337, .16, .0103, 40, 17), ("public", "ds"): (.00368, .027, .0019, 40, 17), ("house", "ship"): (.00048, .115, .0104, 100, 20),
         ("house", "ds"): (.00047, .022, .0016, 100, 20), ("rules", "ship"): (.00100, .16, .0085, 80, 0), ("rules", "ds"): (.00092, .039, .0020, 80, 0)}
TODAY = dict(public=("5x20", 4), house=("5x20", 3), rules=("3x80", 3))
def load(g, w): return json.load(open(f"{OUT}/{g}.{w}.json"))
def bill(g, o, key, r, R, overlap=True):
    a, F, c, start, top = PRICE[g, o]; K = r["cand"][0]; k1 = kr = None
    import re
    m = re.findall(r"(\d+)x(\d+)", key) or [("5", "20")] if "today" not in key else [TODAY[g][0].split("x")]
    k = [int(m[0][0])] + [int(m[-1][0])] * (R - 1)
    return a * (start + r["cand"][R - 1] + r["adop"][R - 1] + (top * r["crowns"][R - 1] if overlap else 0)) + F * R + c * sum(k)
def table(g, o, res): return [(k, R, bill(g, o, k, r, R), 100 * r["gain"][R - 1]) for k, r in res.items() if "oracle" not in k and "blind" not in k for R in range(1, 9)]
if __name__ == "__main__":
    for g, o in PRICE:
        d = load(g, "all")["res"]; tk, tR = TODAY[g]; t = d[tk]; B0 = bill(g, o, tk, t, tR); G0 = 100 * t["gain"][tR - 1]; A = table(g, o, d)
        print(f"== {g} {o}: today {tk} x{tR} rounds: {G0:.1f} points, {B0:.2f} c | oracle {100*d['today, oracle']['gain'][tR-1]:.1f} blind {100*d['today, blind']['gain'][tR-1]:.1f} no race {100*d['today, no race']['gain'][tR-1]:.1f} | rows re-asked {PRICE[g,o][0]*PRICE[g,o][4]*t['crowns'][tR-1]:.3f} c")
        plain = [x for x in A if "first" not in x[0] and "look" not in x[0]]
        for f in (.5, 1, 2):
            for nm, X in (("plain", plain), ("any", A)):
                C = sorted([x for x in X if x[2] <= f * B0 * 1.02], key=lambda x: -x[3]); near = [x for x in C if x[3] > C[0][3] - 1]
                print(f"  at {f}x {nm:5}: " + "; ".join(f"{k} x{R} {G:.1f} ({b:.2f}c)" for k, R, b, G in C[:3]) + f" | within 1 point: {len(near)} shapes" )
        C = sorted([x for x in A if x[3] >= G0 - .3], key=lambda x: x[2])[:4]; print("  cheapest as high as today:", "; ".join(f"{k} x{R} {G:.1f} ({b:.2f}c)" for k, R, b, G in C))
