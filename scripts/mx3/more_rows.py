"""The race and the size of the draw together: lift a round against cents a round (candidates and the adopted), per group."""
import sys
import numpy as np
from common import boot
from race import catch_up, in_step, today, worlds
g = sys.argv[1]
base_n = 80 if g == "hidden" else 20
print(g, "rows | rule | lift a round | cents % of shipped")
ref = None
for n in ((20, 28, 40, 60) if base_n == 20 else (40, 80, 120)):
    W = worlds(g, 4 if base_n == 20 else 1, 5, n)
    ds = np.array([m[2] for m in W["meta"]])
    i = np.arange(len(ds))
    b = max(4, n // 10) if base_n == 20 else 8
    for name, cut in {"p_best .05": today(.05), "p_best .10": today(.10), "p_best .15": today(.15), "catch up .2": catch_up(.2), "catch up .3": catch_up(.3)}.items():
        c, asked = in_step(W, cut, b)
        cents = (asked * W["C"]).sum(1)
        per = np.array([cents[ds == d].mean() for d in np.unique(ds)])
        if ref is None or (n == base_n and name == "p_best .05"):
            ref = per
        m, e = boot(100 * (W["T"][i, c] - W["T"][:, 0]), ds)
        print(f"  {n:3} {name:12} {m:6.2f}   {100 * (per / ref).mean():6.1f}")
