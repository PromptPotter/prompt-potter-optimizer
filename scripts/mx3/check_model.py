"""Does the model, raced by today's rule, look like the recorded races? Depths, cells, crowns, the survivors' lift."""
import sys
import numpy as np
from common import round_table
from race import in_step, today, worlds
g = sys.argv[1]
n = 80 if g == "hidden" else 20
b = n // 5 if n == 20 else 8
rs = [r for r in round_table(g) if len(r.rows) == n]
dep = [np.isfinite(r.score[:-1]).sum(1) for r in rs]
def out(name, depth, lifts, crowned):
    print(f"{g:7} {name:6} cells {100 * np.mean(depth) / n:.1f}%  depth shares {[round(float(np.mean(depth == k)), 3) for k in range(b, n, b)]} full {np.mean(depth == n):.3f}  survivors' lift {100 * np.mean(lifts):+.1f} sd {100 * np.std(lifts):.1f}  crown share {np.mean(crowned):.2f}")
lf = [np.nanmean(r.score[i] - r.score[-1]) for r, d in zip(rs, dep) for i in np.where(d == n)[0]]
cr = [max([np.nanmean(r.score[i] - r.score[-1]) for i in np.where(d == n)[0]], default=0) > 0 for r, d in zip(rs, dep)]
out("table", np.concatenate(dep), lf, cr)
W = worlds(g, 10 if n == 20 else 2, 3)
c, asked = in_step(W, today(0.05), b)
M = W["M"][:, 1:]
L = (W["Y"].sum(2, dtype=int) - W["Y"][:, :1].sum(2, dtype=int))[:, 1:] / n
full = M & (asked[:, 1:] == n)
out("model", asked[:, 1:][M], L[full], c > 0)
