"""Does dropping the origin-panel re-asks only move their bill? Answers a later pass took from the bank that an `overlap` pass had bought in the same run."""
from common import load
for e in ("p_ship", "p_ds", "p_K", "d_ds"):
    h = load(e)
    runs = {r["campaign"] for r in h["runs"]}
    camp = {r["cycle"]: r["campaign"] for r in h["runs"]}
    seen, back, spent, by = set(), 0.0, 0.0, {}
    for c in sorted(h["cells"], key=lambda c: (c["cycle"], int(c["seq"]))):
        k = (camp[c["cycle"]], c["arm"], c["row"])
        u = 100 * float(c["usd"] or 0)
        if c["role"] == "overlap" and c["cached"] != "1":
            seen.add(k); spent += u
        elif c["cached"] == "1" and k in seen:
            seen.discard(k); back += u; by[c["role"]] = by.get(c["role"], 0) + 1
    print(e, "overlap %.3f cents a run, of it reused later %.3f, net %.3f" % (spent / len(runs), back / len(runs), (spent - back) / len(runs)), by)
