"""Where a round's gains and losses sit, and what each split of the rows would do to the noise of a comparison.
Noise is the variance of a paired difference; `R` = blind variance / design variance at the same number of rows,
so a design needs 1/R of today's rows."""
import sys
from lib import *

rs = load_rounds(complete_only="--complete" in sys.argv)
for h in "01":
    if "--half" + h in sys.argv:
        rs = [r for r in rs if half(r["ds"]) == int(h)]
bank = Bank()
print("rounds", len(rs), "datasets", len({r["ds"] for r in rs}))

def strat(r, how):
    if how == "adopted":
        return r["a"].astype(int)
    p = np.array([bank.rate(r["ds"], q, r["camp"]) for q in r["rows"]])
    s = np.digitize(p[:, 0], [0.15, 0.4, 0.6, 0.85])
    s[p[:, 1] < 3] = -1
    if how == "bank":
        return s
    return s * 2 + r["a"].astype(int)

def collect(how):
    """per dataset: stratum -> [weight, sum of within-pair second moments]; differences candidate-candidate and candidate-adopted"""
    acc = {}
    for r in rs:
        s = strat(r, how)
        if (s == -1).mean() > 0.2 and how != "adopted":
            continue
        Y, a = r["Y"], r["a"]
        cc = [Y[i] - Y[j] for i in range(len(Y)) for j in range(i)]
        ca = [y - a for y in Y]
        d = acc.setdefault((r["group"], r["ds"]), dict(n=0, S={}))
        d["n"] += len(a)
        for h in set(s):
            m = s == h
            e = d["S"].setdefault(int(h), [0, [], [], [], []])
            e[0] += m.sum()
            e[1].append((np.mean([(x[m] ** 2).sum() for x in cc]), m.sum()))
            e[2].append((np.mean([(x[m] ** 2).sum() for x in ca]), m.sum()))
            e[3].append((np.mean([x[m].sum() for x in ca]), m.sum()))
        d.setdefault("tot_cc", []).append((np.mean([(x ** 2).mean() - x.mean() ** 2 for x in cc]) * len(a) / (len(a) - 1), len(a)))
        d.setdefault("tot_ca", []).append((np.mean([(x ** 2).mean() - x.mean() ** 2 for x in ca]) * len(a) / (len(a) - 1), len(a)))
    return acc

w = lambda L: sum(x for x, _ in L) / max(1, sum(n for _, n in L))
W = lambda L: sum(x * n for x, n in L) / sum(n for _, n in L)
for how in ("adopted", "bank", "both"):
    acc = collect(how)
    print("\n== strata by", how, "datasets", len(acc))
    for g in ("public", "house", "hidden-rule", "all"):
        ks = [k for k in acc if g in (k[0], "all")]
        if not ks:
            continue
        hs = sorted({h for k in ks for h in acc[k]["S"]})
        for h in hs:
            print(f"  {g:11} stratum {h:2}: share {np.mean([acc[k]['S'].get(h, [0])[0] / acc[k]['n'] for k in ks]):.2f}"
                  f"  disagree cand-cand {np.nanmean([w(acc[k]['S'][h][1]) if h in acc[k]['S'] else np.nan for k in ks]):.3f}"
                  f"  cand-adopted {np.nanmean([w(acc[k]['S'][h][2]) if h in acc[k]['S'] else np.nan for k in ks]):.3f}"
                  f"  net lift {np.nanmean([w(acc[k]['S'][h][3]) if h in acc[k]['S'] else np.nan for k in ks]):+.3f}")
        # oracle Neyman per dataset (upper end), and one pooled Neyman rule (the group's mean stratum spreads)
        pooled = {h: np.nanmean([w(acc[k]["S"][h][1]) if h in acc[k]["S"] else np.nan for k in ks]) for h in hs}
        Ro, Rp, Rr = [], [], []
        for k in ks:
            S = acc[k]["S"]; n = acc[k]["n"]
            wh = {h: S[h][0] / n for h in S}; v = {h: w(S[h][1]) for h in S}
            blind = W(acc[k]["tot_cc"])
            Ro.append(blind / sum(wh[h] * v[h] ** .5 for h in S) ** 2)
            q = {h: wh[h] * pooled[h] ** .5 for h in S}; z = sum(q.values())
            Rp.append(blind / sum(wh[h] ** 2 * v[h] / (q[h] / z) for h in S if v[h] > 0))
            Rr.append(blind / sum(wh[h] * v[h] for h in S))
        f = lambda x: "%.2f ±%.2f" % ds_mean(x, range(len(x)))
        print(f"  {g:11} R choosing among candidates: proportional {f(Rr)}, one fixed best split {f(Rp)}, best split per dataset {f(Ro)}  (n={len(ks)})")
# share of rows on which this round's prompts all agree: the end no foresight can pass
for g in GROUPS:
    x = [r for r in rs if r["group"] == g]
    al = [np.mean(np.ptp(np.vstack([r["Y"], r["a"]]), axis=0) == 0) for r in x]
    print(g, "rows every prompt of the round answers alike: %.2f ±%.2f" % ds_mean(al, [r["ds"] for r in x]),
          "candidates' true spread sd: %.3f" % np.sqrt(max(0, np.mean([np.cov(r["Y"][:, ::2].mean(1), r["Y"][:, 1::2].mean(1))[0, 1] for r in x]))))

# in waves: what the standing prompt and two candidates of the same round answered, read before the others are asked
R, D = [], []
for r in rs:
    if len(r["Y"]) < 4:
        continue
    Y = r["Y"]; c = r["a"] + Y[0] + Y[1]; al = (c == 0) | (c == 3); x = Y[2:]
    v = np.mean([(x[i] - x[j]) ** 2 for i in range(len(x)) for j in range(i)], 0)
    R.append((al.mean(), v[al].sum(), al.sum(), v[~al].sum(), (~al).sum())); D.append(r["ds"])
by = defaultdict(list)
for x, d in zip(R, D):
    by[d].append(x)
o = []
for d, x in by.items():
    x = np.array(x).sum(0); w = x[2] / (x[2] + x[4]); a, b_ = x[1] / x[2], x[3] / max(x[4], 1); o.append((w, a, b_, (w * a + (1 - w) * b_) / (w * a ** .5 + (1 - w) * b_ ** .5) ** 2))
if o:
    o = np.array(o); print("waves: datasets %d, rows the first three agree on %.2f, later prompts differ there %.3f, elsewhere %.3f, R at the best split %.2f ±%.2f" % (len(o), *o[:, :3].mean(0), *ds_mean(o[:, 3], range(len(o)))))
