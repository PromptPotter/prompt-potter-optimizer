"""Fits the round model for each group, prints its parameters and whether it reproduces what the table shows."""
import pickle
import sys
from multiprocessing import Pool

import numpy as np

from common import base, fit, level, round_table, sig


def main(g):
    rs = round_table(g)
    f = fit(rs)
    f["meta"] = [(r.exp, r.campaign, base(r.dataset), r.round, len(r.rows), len(r.arms) - 1, r.cycle) for r in rs]
    cost = np.full(f["H"].shape[:2], np.nan)
    for i, r in enumerate(rs):
        usd = np.vstack([r.usd[-1:], r.usd[:-1]])
        cost[i, : len(usd)] = np.nanmean(usd, 1)
    f["cost"] = cost
    q = lambda k: "%.2f +- %.2f" % (np.mean([d[k] for d in f["draws"]]), np.std([d[k] for d in f["draws"]]))
    msg = [f"{g}: rounds {len(rs)}, sets {len(f['sets'])}; w {q('w')} tu {q('tu')} te {q('te')} ss {q('ss')} sb {np.mean([d['sb'].mean() for d in f['draws']]):.2f}"
           f" m {np.mean([d['m'] for d in f['draws']], 0).round(2)} steps { {k: round(v, 2) for k, v in f['step'].items()} }"]
    # posterior predictive on the cells bought: discordance of candidate/adopted and candidate/candidate, spread of arm means
    H, Y, rng = f["H"], f["Y"], np.random.default_rng(1)

    def stats(Y):
        oa = H[:, 1:] * H[:, :1]
        ad = (oa * (Y[:, 1:] != Y[:, :1])).sum() / oa.sum()
        cc = [(H[:, i] * H[:, j] * (Y[:, i] != Y[:, j])).sum() / max(1, (H[:, i] * H[:, j]).sum()) for i in range(1, H.shape[1]) for j in range(i + 1, H.shape[1])]
        lift = ((Y[:, 1:] - Y[:, :1]) * oa).sum(2) / np.maximum(oa.sum(2), 1)
        full = oa.sum(2) >= 0.99 * H.any(1).sum(1)[:, None]
        return np.array([ad, np.mean(cc), lift[full].mean(), lift[full].std()])

    sims = []
    for d in f["draws"]:
        eta = d["b"][:, None] + np.concatenate([np.zeros((len(rs), 1, 1)), np.ones((len(rs), H.shape[1] - 1, 1))], 1) * (
            d["c"][:, None] + d["u"][:, None, None] + np.concatenate([np.zeros((len(rs), 1)), d["e"]], 1)[:, :, None])
        sims.append(stats((rng.random(eta.shape) < sig(eta)).astype(float)))
    msg.append(f"   discord(cand,adopted) discord(cand,cand) lift(mean, sd; fully asked arms): table {stats(Y).round(3)} model {np.mean(sims, 0).round(3)} +- {np.std(sims, 0).round(3)}")
    T = []
    for d in f["draws"]:
        sb = d["sb"][f["D"]]
        t0 = level(d["mu"], sb)
        ta = level(d["mu"][:, None] + d["u"][:, None] + d["e"], np.sqrt(sb**2 + d["w"] ** 2)[:, None] * np.ones_like(d["e"]))
        T.append(np.where(f["real"], ta - t0[:, None], np.nan))
    T = np.array(T)
    rnd = np.array([x[3] for x in f["meta"]])
    for k in range(1, 6):
        if (rnd == k).any():
            t = T[:, rnd == k]
            msg.append(f"   round {k}: true lift mean {100 * np.nanmean(t):+.1f}, sd inside a round {100 * np.nanmean(np.nanstd(t, 2)):.1f}, best {100 * np.nanmean(np.nanmax(t, 2)):+.1f}, share beating the adopted {np.nanmean(np.where(np.isnan(t), np.nan, t > 0)):.2f}, a round with any {np.mean(np.nanmax(t, 2) > 0):.2f}, n {(rnd == k).sum()}")
    pickle.dump(f, open(f"/tmp/mx3_{g}.pkl", "wb"))
    return "\n".join(msg)


if __name__ == "__main__":
    with Pool(4) as p:
        for s in p.imap(main, sys.argv[1:] or ["public", "house", "hidden", "old"]):
            print(s, flush=True)
