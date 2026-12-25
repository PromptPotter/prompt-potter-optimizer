"""The loop, simulated from the fitted model with one stage at a time made perfect (or a mechanism put in its place).
Every variant sees the same candidates' luck as long as its tree is the same (seeded per run, repeat, round).
usage: loop.py MECH OUT GROUP REPS  -> OUT/loop_GROUP.npz"""
from runs import *; from runs import _z
from pool import pooled
import multiprocessing as mp, time
GRP, REPS = sys.argv[3], int(sys.argv[4]); z = _z[0]
D = len(z["sets"]); HY = z["hyper"]; B3 = HY.shape[1] - 18 - 3 * D; COL = {re.sub(r"np\.int64\((\d+)\)", r"\1", str(c)): i for i, c in enumerate(z["cols"])}
SET = {s: i for i, s in enumerate(z["sets"])}; DEL = z["delta"]; TH = z["theta"]; FIRST = z["first"]; ISET = z["iset"]
sig = lambda x: 1 / (1 + np.exp(-x)); hg = {"p": 0, "d": 1, "g": 2}
SHARE = .18  # part of the answers' noise prompts of one run have in common: brings pair disagreement to what is observed
KAP = {"p": 1.85, "d": 2.2, "g": 1.4}  # width of the race's belief, set so that it stops the recorded share (.34, .30, .42)
VAR = {
 "real loop": {}, "perfect choice (no race)": dict(choice="best", race=0), "perfect choice among the survivors": dict(choice="best"),
 "never crowns a worse one": dict(noworse=1), "never misses a better one": dict(nomiss=1), "the best of the better ones": dict(bestbetter=1),
 "no race, every row bought": dict(race=0), "race never stops the best": dict(keepbest=1),
 "perfect last pick": dict(last="best"), "perfect choice and last pick": dict(choice="best", race=0, last="best"),
 "no information: crown at random": dict(choice="random"),
 "proposals never worse than parent on average": dict(floor=1), "twice the candidates": dict(n=2), "twice the candidates, perfect choice": dict(n=2, choice="best", race=0),
 "twice the rows": dict(rows=2), "one round fewer": dict(rounds=-1), "one round more": dict(rounds=1), "two rounds more": dict(rounds=2),
 "start 10 points better": dict(start=.10),
 "M pooled last pick": dict(last="pool"), "M pooled crown each round": dict(choice="pool"), "M pooled crown and last pick": dict(choice="pool", last="pool"),
 "M last pick, 3 best x 40 rows": dict(last="buy", k=3, m=40), "M last pick, 3 best x 80 rows": dict(last="buy", k=3, m=80), "M last pick, 5 best x 40 rows": dict(last="buy", k=5, m=40),
 "M one round fewer, 3 best x 80 rows": dict(rounds=-1, last="buy", k=3, m=80),
}
SWAP = {
 "real loop": {}, "today's crown (any lift)": dict(loose=1),
 "no re-read of the start's rows": dict(loose=1, overlap=0),
 "A last pick, 3 best x 20 new rows, no re-read": dict(loose=1, overlap=0, last="buy", k=3, m=20),
 "A last pick, 4 best x 15 new rows, no re-read": dict(loose=1, overlap=0, last="buy", k=4, m=15),
 "A last pick, 3 best x 40 new rows, no re-read": dict(loose=1, overlap=0, last="buy", k=3, m=40),
 "A last pick, 5 best x 40 new rows, no re-read": dict(loose=1, overlap=0, last="buy", k=5, m=40),
 "A free pooled last pick": dict(loose=1, last="pool"),
 "B 1.6x candidates, 0.6x rows": dict(loose=1, n=1.6, rows=.6), "B 2x candidates, 0.5x rows": dict(loose=1, n=2, rows=.5), "B 2x candidates": dict(loose=1, n=2),
 "B 1.6x candidates, one round fewer": dict(loose=1, n=1.6, rounds=-1), "B 2x candidates in round 1 only": dict(loose=1, n1=2),
 "B 2x in round 1, one round fewer": dict(loose=1, n1=2, rounds=-1), "B 3x in round 1, one round fewer": dict(loose=1, n1=3, rounds=-1),
 "A+B 1.6x cand., 0.6x rows, 3 x 20, no re-read": dict(loose=1, n=1.6, rows=.6, overlap=0, last="buy", k=3, m=20),
 "A+B 2x cand., 0.5x rows, 3 x 40, no re-read": dict(loose=1, n=2, rows=.5, overlap=0, last="buy", k=3, m=40),
 "A+B 2x cand., 3 x 40, no re-read": dict(loose=1, n=2, overlap=0, last="buy", k=3, m=40),
}
if len(sys.argv) > 5: VAR = SWAP
def sim(R, s, v, seed):
    g = hg[R.exp[0]]; h = HY[s]; d = SET[R.set]; bt = h[:B3]; t = h[B3 + 18:]; tau, ae = t[d], t[D + d]
    om, piw, mw, sw = h[B3 + 3 + g], h[B3 + 9 + g], h[B3 + 12 + g], h[B3 + 15 + g]
    dl = DEL[s][ISET == d]; ev = [e for e in R.events if e.closed]; n_ = {"p": 5, "d": 5, "g": 3}[R.exp[0]] * v.get("n", 1)
    rows = round({"p": 20, "d": 20, "g": 80}[R.exp[0]] * v.get("rows", 1)); blk = {"p": 4, "d": 4, "g": 8}[R.exp[0]]; n0 = 40 if g == 0 else (100 if g == 1 else 80)
    th = [TH[s][R.start]]; root = th[0]; A = lambda x: sig(x - dl).mean(); root_at = th[0]
    if v.get("start"):
        tgt = min(A(root) + v["start"], .98); lo, hi = root, root + 8
        for _ in range(25): mid = (lo + hi) / 2; lo, hi = (mid, hi) if A(mid) < tgt else (lo, mid)
        th = [lo]
    tru = [A(th[0])]; par = [-1]; r0 = np.random.default_rng((seed, 0)); common = r0.random(len(dl)); Ans = [{}]
    def ask(p, q, r):
        new = [i for i in q if i not in Ans[p]]
        if new:
            u = np.where(r.random(len(new)) < SHARE, common[new], r.random(len(new)))
            for i, y in zip(new, u < sig(th[p] - dl[new])): Ans[p][i] = float(y)
        return np.array([Ans[p][i] for i in q])
    order = r0.permutation(len(dl)); start_rows = order[:n0]; ask(0, start_rows, r0); ptr = n0
    ad = line = 0; full = {0}; got = []; cut = tot = 0; lost = 0; crowned_ever = {0}; spent = len(start_rows)
    def pool(field):
        ps = list(range(len(th))); rr = sorted({i for a in Ans for i in a}); at = {i: j for j, i in enumerate(rr)}; Y = np.full((len(ps), len(rr)), np.nan)
        for p in ps:
            for i, y in Ans[p].items(): Y[p, at[i]] = y
        est = pooled(Y, par); f = sorted(field); return sorted(f, key=lambda p: -est[p])
    for k in range(1, max(1, len(ev) + v.get("rounds", 0)) + 1):
        n = round(n_ * (v.get("n1", 1) if k == 1 else 1)); r = np.random.default_rng((seed, k)); xb = bt[COL[str(("exp", R.exp))]] + (bt[COL[str(("round", ["pub", "house", "rule"][g], min(k, 5 if g == 0 else 3)))]] if k >= 2 else 0)
        mean = xb + ae + r.standard_normal() * om + (FIRST[s][R.start] if line == 0 else bt[B3 - 3 + g] * (th[line] - root_at))
        eps = np.where(r.random(20) < piw, mw + sw * r.standard_normal(20), tau * r.standard_normal(20))[:n] + mean
        if v.get("floor"): eps = eps + max(0, -eps.mean())
        kids = []
        for e in eps: th.append(th[line] + e); tru.append(A(th[-1])); par.append(line); Ans.append({}); kids.append(len(th) - 1)
        q = order[np.arange(ptr, ptr + rows) % len(order)]; ptr += rows; ra = np.random.default_rng((seed, k, 1))
        Yb = ask(ad, q, ra); Y = np.array([ask(c, q, ra) for c in kids]); live = np.ones(len(kids), bool); m = np.full(len(kids), rows)
        best_k = int(np.argmax([tru[c] for c in kids]))
        if v.get("race", 1):
            for b in range(blk, rows, blk):
                S_ = np.vstack([Y[live][:, :b], Yb[None, :b]]); mu = (S_.sum(1) + .5) / (b + 1); sd = np.sqrt(KAP[R.exp[0]] * mu * (1 - mu) / (b + 2))
                x = mu[None] + sd[None] * ra.standard_normal((160, len(mu))); pb = np.bincount(x.argmax(1), minlength=len(mu))[:-1] / 160
                for c, p in zip(np.where(live)[0], pb):
                    if p < .05 and not (v.get("keepbest") and c == best_k): live[c] = False; m[c] = b
        for c, mm in zip(kids, m):  # rows a stopped candidate was never asked are forgotten
            if mm < rows:
                for i in q[mm:]: Ans[c].pop(i, None)
        cut += (~live).sum(); tot += len(kids); spent += m.sum() + (rows if ad else rows)
        lift = np.where(live, (Y - Yb).mean(1), -9); ld = int(np.argmax(lift + 1e-6 * ra.random(len(kids)))); w = (Y[ld] > Yb).sum(); l = (Y[ld] < Yb).sum()
        ok = live[ld] and w > l and (g != 2 or v.get("loose") or (w - l) / np.sqrt(w + l) >= 1.9); before = tru[ad]
        surv = [c for c, a in zip(kids, live) if a]; full |= set(surv); top = max(surv or kids, key=lambda c: tru[c]); new = kids[ld] if ok else None
        ch = v.get("choice")
        if ch == "best": new = top if tru[top] > before else None
        elif ch == "random": new = kids[r.integers(len(kids))]
        elif ch == "pool": p = pool(full)[0]; new = p if p != ad else None
        if v.get("noworse") and new is not None and tru[new] < before: new = None
        if v.get("nomiss") and new is None and tru[top] > before: new = top
        if v.get("bestbetter") and new is not None and tru[new] > before: new = top
        if new is not None:
            ad = line = new; crowned_ever.add(new)
            if g < 2 and v.get("overlap", 1): ask(new, start_rows[:20], ra); spent += 20
        elif live[ld] and lift[ld] >= 0 and ch is None: line = kids[ld]
        got.append(tru[ad])
    last = v.get("last")
    if last == "best": ad = int(np.argmax(tru))
    elif last == "pool": ad = pool(full)[0]
    elif last == "buy":
        top = pool(full)[:v["k"]]; ra = np.random.default_rng((seed, 99)); q = order[np.arange(ptr, ptr + v["m"]) % len(order)]
        for p in top: ask(p, q, ra)
        spent += v["m"] * len(top); ad = pool(top)[0]
    return tru[ad], tru[0], spent, cut / max(tot, 1), got[:6]
def work(a):
    name, i, R = a; o = []
    for rep in range(REPS):
        s = (rep * 37 + i) % len(HY); o.append(sim(R, s, VAR[name], 1000 * i + rep)[:4])
    return name, i, np.array(o)
if __name__ == "__main__":
    RR = [R for e in GROUPS[GRP] for R in RUNS[e]]; t0 = time.time()
    with mp.Pool(4) as p: res = p.map(work, [(n, i, R) for n in VAR for i, R in enumerate(RR)], chunksize=8)
    import hashlib; hf = lambda s: int(hashlib.sha1(s.encode()).hexdigest(), 16) % 2
    E = {n: np.zeros((len(RR), REPS, 4)) for n in VAR}
    for n, i, o in res: E[n][i] = o
    np.savez_compressed(f"{OUT}/{'swap' if VAR is SWAP else 'loop'}_{GRP.split()[0]}{len(RR)}.npz", sets=np.array([R.set for R in RR]), **E)
    sets = sorted({R.set for R in RR}); w = np.array([[R.set == s for R in RR] for s in sets], float); w /= w.sum(1, keepdims=True)
    def agg(x):  # x runs x reps: sets resampled whole
        m = w @ x.mean(1); r = np.random.default_rng(0); b = [m[r.integers(len(m), size=len(m))].mean() for _ in range(2000)]; return 100 * m.mean(), 100 * np.std(b), 100 * (x.std(1) / np.sqrt(REPS)).mean() / np.sqrt(len(RR))
    b = E["real loop"]; H = np.array([hf(s) for s in sets])
    halves = lambda x: " / ".join(f"{100 * (w @ x.mean(1))[H == h].mean():+.2f}" for h in (0, 1))
    print(f"{GRP}: {len(RR)} runs x {REPS}, {time.time()-t0:.0f}s | truth start {100*(w@b[:,:,1].mean(1)).mean():.1f}, end {agg(b[:,:,0])[0]:.1f} ± {agg(b[:,:,0])[1]:.1f}, real shipped truth {fmt(by_set(RR, lambda R: ACC[:, R.ship]))}; share stopped {b[:,:,3].mean():.2f}; answers {b[:,:,2].mean():.0f}")
    for n in VAR:
        m, se, mc = agg(E[n][:, :, 0] - b[:, :, 0]); print(f"  {n:46} {m:+6.2f} ± {se:.2f} (simulation {mc:.2f})  answers {E[n][:,:,2].mean()-b[:,:,2].mean():+5.0f}  halves {halves(E[n][:, :, 0] - b[:, :, 0])}")
