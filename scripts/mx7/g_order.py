"""Question 4, the trace of it: were the rows of a draw asked in an order that followed their difficulty? Correlation, in a round, of a
row's place with how far its share of right answers (every other campaign's prompts) lies from the standing prompt's level."""
from d_known import bank, solver, rate
from lib import *
T = defaultdict(list)
for e in ALL:
    lv = outside_level(e)
    for r in rounds(e):
        x = np.array([rate(e, base(r.dataset), q, r.campaign, r.arms) for q in r.rows], float); p = (x[:, 0] + .5) / (x[:, 1] + 1); ok = x[:, 1] >= 4
        if ok.sum() < 12: continue
        o = np.nanmin(np.where(np.isnan(r.score), np.nan, r.order), 0); lo = lambda z: np.log(z / (1 - z)); L = min(max(lv[r.cycle, r.round][0], .03), .97)
        far = np.abs(lo(p) + lo(L) - lo(p.mean()))  # information p(1-p) at the standing level falls with it
        T[e, r.round].append((np.corrcoef(np.argsort(np.argsort(o[ok])), far[ok])[0, 1], base(r.dataset)))
for e in ALL:
    print(e, {k: "%+.2f±%.2f" % ds_mean([x[0] for x in T[e, k]], [x[1] for x in T[e, k]])[:2] for k in range(1, 6) if T[e, k]})
