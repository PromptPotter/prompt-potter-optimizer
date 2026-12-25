"""The model against what was recorded: rows bought, arms cut, crowns, hidden score by round, the slots of one reply."""
from sim import *
TODAY = dict(public=(5, 20, 4), p_old=(4, 20, 4), house=(5, 20, 3), rules=(3, 80, 3))
def hidden(exps):
    """dataset -> {round r: hidden gain of the last CROWNED prompt after r} (cells.held_out's own last entry is not it on g_*)"""
    out = defaultdict(lambda: defaultdict(list))
    for e in exps:
        L = C.load(e); ho = C.held_out(e); ds = {r["campaign"]: dsname(r["dataset"]) for r in L["runs"]}; cyc = {r["cycle"]: r["campaign"] for r in L["runs"]}
        lead = defaultdict(dict)
        for r in sorted(L["rounds"], key=lambda r: (r["cycle"], int(r["round"]))):
            if r["ending"] in ("adopted", "crowned", "reelected"): lead[cyc[r["cycle"]]][int(r["round"])] = r["leading"]
        for c, v in ho.items():
            s = {a: np.mean(list(x.values())) for a, x in v}; z = s[v[0][0]]; last = 0.
            for t in range(0, 6):
                if lead[c].get(t) in s: last = s[lead[c][t]] - z
                out[ds[c]][t].append(last)
            out[ds[c]]["end"].append(last if e[0] == "g" else s[v[-1][0]] - z)
    return out
if __name__ == "__main__":
    g = sys.argv[1]; K, n, R = TODAY[g]; T = table(GROUPS[g]); p, F, mu, v = fit(T); w = World(T, p, mu, v); H = hidden(GROUPS[g]); r = run(w, [(K, n)] * R)
    print(g, f"model: depth share {np.mean(r['cand'])/(K*n*R):.2f}, arms cut {r['cut']:.2f}, crowns/round {np.mean(r['crowns'])/R:.2f}")
    print("   recorded: depth share", np.mean([(x["depth"] / x["nrow"]).mean() for x in T]).round(2), "arms cut", np.mean(np.concatenate([x["depth"] < x["nrow"] for x in T])).round(2), "crowns/round", np.mean([x["ending"] == "crowned" for x in T]).round(2))
    B = [np.mean(x["end"]) for x in H.values()]
    print("   model gain by round", [f"{100*v.mean():.1f}" for v in r["path"]], "| hidden end", f"{100*np.mean(B):.1f} +- {100*np.std(B)/np.sqrt(len(B)):.1f}", "| hidden by round", [f"{100*np.mean([np.mean(x[t]) for x in H.values()]):.1f}" for t in range(R + 1)] if g == "rules" else "")
    last = {}
    for x in T: last[x["exp"], x["camp"]] = (x["ds"], x["G"] + (x["post"][x["arms"].index(x["crowned"])] if x["ending"] == "crowned" and x["crowned"] in x["arms"] else 0))
    E = defaultdict(list); [E[d].append(z) for d, z in last.values()]
    raw = defaultdict(list)
    P = dict(zip(w.names, r["path"][-1])); k = [d for d in w.names if d in H]
    print("   dataset: hidden / shrunken gain read off the run's own rounds / simulated"); print("   ", "; ".join(f"{d.replace('unwritten-rules/','')[:16]} {100*np.mean(H[d]['end']):.0f}/{100*np.mean(E[d]):.0f}/{100*P[d]:.0f}" for d in k))
    print("   means", *[f"{100*np.mean(z):.1f}" for z in ([np.mean(H[d]["end"]) for d in k], [np.mean(E[d]) for d in k], [P[d] for d in k])], "corr", np.corrcoef([P[d] for d in k], [np.mean(H[d]["end"]) for d in k])[0, 1].round(2))
    slot = defaultdict(lambda: defaultdict(list))
    for x in T:
        for i, a in enumerate(x["post"]): slot[i][x["ds"]].append(a)
    print("   shrunken lift by slot", [f"{100*np.mean([np.mean(v) for v in s.values()]):.1f}" for i, s in sorted(slot.items())][:K])
