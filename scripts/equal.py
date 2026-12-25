"""Shapes at equal money: end gain interpolated along the rounds to today's bill x f. Lead over today in the main world,
the calibrated one, each half (the best is hunted on half 0 and read on half 1) and over re-drawn datasets."""
from analyse import *
def at(g, o, d, key, B):
    r = d[key]; b = [bill(g, o, key, r, R) for R in range(1, 9)]
    if B < b[0] * .98 or B > b[-1]*1.02: return np.nan
    return 100 * np.interp(B, b, r["gain"])
W = ["all", "cal", "half0", "half1"] + [f"b{i}" for i in range(8)]
few = lambda k: max(int(m.split("x")[0]) for m in k.replace("look ", "").split(" ") if "x" in m) <= 5
if __name__ == "__main__":
    for g, o in PRICE:
        if len(sys.argv) > 1 and g not in sys.argv[1:]: continue
        D = {w: load(g, w)["res"] for w in W}; tk, tR = TODAY[g]; keys = [k for k in D["all"] if "today" not in k]
        B0 = {w: bill(g, o, tk, D[w][tk], tR) for w in W}; print(f"== {g} {o}: today {tk} x{tR}, {B0['all']:.2f} c, end {100*D['all'][tk]['gain'][tR-1]:.1f} (cal {100*D['cal'][tk]['gain'][tR-1]:.1f}, halves {100*D['half0'][tk]['gain'][tR-1]:.1f} {100*D['half1'][tk]['gain'][tR-1]:.1f})")

        for f in (.5, 1, 2):
            base = {w: 100 * D[w][tk]["gain"][tR - 1] for w in W}; L = {k: np.array([at(g, o, D[w], k, f * B0[w]) - base[w] for w in W]) for k in keys}
            for nm, ks in (("any", keys), ("<=5 candidates", [k for k in keys if few(k)])):
                ks = [k for k in ks if np.isfinite(L[k][:4]).all()]
                if not ks: continue
                o1 = sorted(ks, key=lambda k: -L[k][:2].mean()); h = max(ks, key=lambda k: L[k][2]); n = sum(L[k][:2].mean() > L[o1[0]][:2].mean() - 1 for k in ks)
                show = lambda k: f"{k}: {L[k][0]:+.1f} (cal {L[k][1]:+.1f}, halves {L[k][2]:+.1f} {L[k][3]:+.1f}, redrawn {np.nanmean(L[k][4:]):+.1f} sd {np.nanstd(L[k][4:]):.1f})"
                print(f" {f}x {nm}, {len(ks)} shapes, {n} within a point"); [print("     ", show(k)) for k in o1[:4]]; print("      hunted on half 0:", show(h))
            if f <= 1 and tk in L: print("      today's shape:", np.round(L[tk][:4], 1), "| one round:", {k: round(100*D['all'][k]['gain'][0]-base['all'],1) for k in ("5x20","5x45","5x110","12x110") if k in D['all'] })
