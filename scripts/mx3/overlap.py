"""The cents of the origin-panel re-asks (`overlap`), which no election, crown or stop reads, as a share of a run without its hidden rows."""
import numpy as np
from common import GROUPS, base, boot, load
for g in ("p_ship", "p_ds", "p_K", "house", "hidden"):
    tot, ov = {}, {}
    for e in GROUPS.get(g, (g,)):
        h = load(e)
        who = {r["cycle"]: (e, r["campaign"], base(r["dataset"])) for r in h["runs"]}
        for c in h["cells"]:
            if c["role"] != "bench" and c["cached"] != "1":
                u = 100 * float(c["usd"] or 0); k = who[c["cycle"]]
                tot[k] = tot.get(k, 0) + u
                ov[k] = ov.get(k, 0) + u * (c["role"] == "overlap")
        for c in h["calls"]:
            tot[who[c["cycle"]]] = tot.get(who[c["cycle"]], 0) + 100 * float(c["usd"] or 0)
    ks = list(tot)
    print(g, "run %.2f cents, overlap %.3f = " % (np.mean(list(tot.values())), np.mean([ov.get(k, 0) for k in ks])) + "%.1f%% +- %.1f" % boot([100 * ov.get(k, 0) / tot[k] for k in ks], [k[2] for k in ks]))
