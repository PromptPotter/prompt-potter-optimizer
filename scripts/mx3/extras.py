"""The true level where the stop at a crown read of 95% fires, and how much run ends differ on one dataset (the size of a paid test)."""
import numpy as np
from common import HIDDEN, HOUSE
from runs import paths
for name, exps in {"hidden": HIDDEN, "hidden, ds alone (g_c, g_l variants pooled)": ("g_ca", "g_cb", "g_cc", "g_cd"), "house": HOUSE, "public": ("p_ds", "p_K")}.items():
    P = [p for e in exps for p in paths(e)]
    lev, rd, fired, end = [], [], 0, {}
    for p in P:
        S = p["steps"]
        r = next((r for r in range(1, len(S) - 1) if S[r]["adopted"] + S[r]["lift"] >= .95), None)
        if r is not None:
            fired += 1
            rd.append(S[r]["adopted"] + S[r]["lift"])
            if S[r]["hidden"] is not None:
                lev.append(S[r]["hidden"])
        if S[-1]["hidden"] is not None:
            end.setdefault(p["dataset"], []).append(100 * S[-1]["hidden"])
    within = np.sqrt(np.mean([np.var(v, ddof=1) for v in end.values() if len(v) > 1]))
    cents = np.mean([sum(s["cents"] for s in p["steps"]) for p in P])
    print(f"{name}: fired {fired}/{len(P)}; read {np.mean(rd) if rd else float('nan'):.3f}, hidden rows there {np.mean(lev) if lev else float('nan'):.3f} (n {len(lev)}); end score sd between runs of one set {within:.1f}; run {cents:.2f} cents; paired runs for +-1 point: {2 * within**2:.0f} pairs")
