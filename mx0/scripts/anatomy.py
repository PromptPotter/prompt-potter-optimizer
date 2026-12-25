"""Where the points of the real runs went: every number a posterior mean over sets, ± bootstrap over whole sets."""
from runs import *
A = ACC; T = lambda i: A[:, i]; pos = lambda x: np.maximum(x, 0)
CEIL = {}
for g in ("public", "own"):
    d = defaultdict(set)
    for e in GROUPS[g]:
        for R in RUNS[e]:
            d[R.set] |= {R.start} | {i for v in R.events for i in v.arms}
    for s, ii in d.items(): CEIL[s] = A[:, sorted(ii)].max(1)
def line(name, f, groups=("public", "own small (d)", "own rule (g)", "own")):
    print(f"{name:66}" + "".join(f"{fmt(by_set([R for e in GROUPS[g] for R in RUNS[e]], f)):>16}" for g in groups))
print(f"{'':66}" + "".join(f"{g:>16}" for g in ("public", "own small (d)", "own rule (g)", "own")))
line("hidden rows, start", lambda R: R.hid0); line("hidden rows, shipped", lambda R: R.hid1)
line("truth of the start", lambda R: T(R.start)); line("truth of the shipped prompt", lambda R: T(R.ship))
L = labels(); own = [R for e in G_EXPS for R in RUNS[e]]
gap = [abs(float(L[R.exp, R.camp]["held_out_origin"]) + float(L[R.exp, R.camp]["end_gain"]) - h) > .004 for R in own for h in (R.hid1,)]
old = [abs(float(L[R.exp, R.camp]["held_out_origin"]) + float(L[R.exp, R.camp]["end_gain"]) - R.hid_last_graded) > .004 for R in own]
print(f"g_ runs whose filed end differs: from the last crowned {sum(gap)}, from the last graded arm {sum(old)}, of {len(own)}; own rule sets by last graded arm {fmt(by_set(own, lambda R: R.hid_last_graded))}")
print("runs whose shipped prompt is not the last crowned:", sum(R.ship != R.adopted_last for e in RUNS for R in RUNS[e]))
allp = lambda R: sorted({R.start} | {i for v in R.events for i in v.arms})
line("best prompt any run ever made on the set, over the shipped", lambda R: CEIL[R.set] - T(R.ship) if R.set in CEIL else None)
line("PERFECT LAST PICK over every prompt of the run", lambda R: A[:, allp(R)].max(1) - T(R.ship))
line("   ... over the prompts asked every row of their round", lambda R: A[:, sorted({R.start} | {i for v in R.events for i, f in zip(v.arms, v.full) if f})].max(1) - T(R.ship))
line("   ... over the prompts that were once crowned", lambda R: A[:, sorted({R.start} | {v.after for v in R.events})].max(1) - T(R.ship))
print("\n-- one round's choice, summed over a run's closed rounds (own next step, no knock-on)")
cl = lambda R: [v for v in R.events if v.closed]
def reg(R, kind):
    s = np.zeros(len(A))
    for v in cl(R):
        b, n = T(v.adopted), T(v.after); arms = A[:, v.arms]; best = np.maximum(arms.max(1), b)
        full = [i for i, f in zip(v.arms, v.full) if f]; bf = np.maximum(A[:, full].max(1), b) if full else b
        if kind == "all": s += best - n
        if kind == "worse" and v.ending == "crowned": s += pos(b - n)
        if kind == "missed" and v.ending != "crowned": s += best - n
        if kind == "wrong one" and v.ending == "crowned": s += best - np.maximum(b, n)
        if kind == "race": s += best - bf
        if kind == "made": s += n - b
        if kind == "possible": s += best - b
    return s
for k, t in (("possible", "what the best proposal of each round offered over the standing"), ("made", "what the crowns truly brought"), ("all", "lost in the choice"), ("worse", "   crowned a prompt truly worse than the standing"), ("missed", "   crowned none though one was truly better"), ("wrong one", "   crowned one, a better one stood beside it"), ("race", "   best was stopped by the race (inside the lines above)")):
    line(t, lambda R, k=k: reg(R, k))
print("\n-- restarts (public, ships of p_ship and p_old)")
for e in ("p_ship", "p_old"):
    fk = [R for R in RUNS[e] if R.forks]; print(e, "runs restarted", len(fk), "of", len(RUNS[e]), "| lost at the restart (standing before - after)", fmt(by_set(fk, lambda R: sum(T(a) - T(b) for a, b, _ in R.forks if a is not None))),
        "| shipped - standing before the restart", fmt(by_set(fk, lambda R: T(R.ship) - T(R.forks[0][0]) if R.forks[0][0] is not None else None)), "| spread over a run", fmt(by_set(RUNS[e], lambda R: sum((T(a) - T(b) for a, b, _ in R.forks if a is not None), np.zeros(len(A))))))
print("\n-- the proposals of each round against the standing prompt")
for g in ("public", "own small (d)", "own rule (g)", "own"):
    print(g)
    for r in range(1, 6):
        ev = lambda R: [v for v in R.events if v.round == r and v.closed]
        mean = lambda f: (lambda R: np.mean([f(v) for v in ev(R)], 0) if ev(R) else None)
        rr = [R for e in GROUPS[g] for R in RUNS[e]]
        if sum(len(ev(R)) for R in rr) < 8: continue
        print(f"  round {r} (n {sum(len(ev(R)) for R in rr):3}) level {fmt(by_set(rr, mean(lambda v: T(v.adopted))))} | mean {fmt(by_set(rr, mean(lambda v: A[:, v.arms].mean(1) - T(v.adopted))))} | sd inside {fmt(by_set(rr, mean(lambda v: A[:, v.arms].std(1, ddof=1) if len(v.arms) > 1 else np.zeros(len(A)))))} | P(one beats) {fmt(by_set(rr, mean(lambda v: (A[:, v.arms] > T(v.adopted)[:, None]).mean(1))))} | best-standing {fmt(by_set(rr, mean(lambda v: pos(A[:, v.arms].max(1) - T(v.adopted)))))} | crowns bring {fmt(by_set(rr, mean(lambda v: T(v.after) - T(v.adopted))))} | crowned {np.mean([v.ending == 'crowned' for R in rr for v in ev(R)]):.2f} truly better {np.mean([(T(v.after) > T(v.adopted)).mean() for R in rr for v in ev(R) if v.ending == 'crowned'] or [np.nan]):.2f}")
print("\n-- by the level the standing prompt has reached")
for g in ("public", "own"):
    rr = [R for e in GROUPS[g] for R in RUNS[e]]
    for lo, hi in ((0, .3), (.3, .5), (.5, .7), (.7, .85), (.85, 1.01)):
        ev = lambda R: [v for v in R.events if v.closed and lo <= T(v.adopted).mean() < hi]
        mean = lambda f: (lambda R: np.mean([f(v) for v in ev(R)], 0) if ev(R) else None)
        n = sum(len(ev(R)) for R in rr)
        if n >= 5: print(f"  {g:7} level {lo:.2f}-{hi:.2f} rounds {n:3} | mean {fmt(by_set(rr, mean(lambda v: A[:, v.arms].mean(1) - T(v.adopted))))} | sd {fmt(by_set(rr, mean(lambda v: A[:, v.arms].std(1, ddof=1) if len(v.arms) > 1 else np.zeros(len(A)))))} | P(one beats) {fmt(by_set(rr, mean(lambda v: (A[:, v.arms] > T(v.adopted)[:, None]).mean(1))))} | best-standing {fmt(by_set(rr, mean(lambda v: pos(A[:, v.arms].max(1) - T(v.adopted)))))} | crowns bring {fmt(by_set(rr, mean(lambda v: T(v.after) - T(v.adopted))))}")
