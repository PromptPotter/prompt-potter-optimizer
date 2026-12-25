from check import *
g = sys.argv[1]; T = table(GROUPS[g]); p, F, mu, v = fit(T); w = World(T, p, mu, v, n=150); K, n, R = TODAY[g]
print(g, "recorded", np.mean([(x["depth"] / x["nrow"]).mean() for x in T]).round(2), np.mean(np.concatenate([x["depth"] < x["nrow"] for x in T])).round(2))
for t in (.03, .045, .06, .08, .1): w.tau = t; r = run(w, [(K, n)] * R); o = run(w, [(K, n)] * R, race=False); print("  tau", t, "depth", (r["cand"].mean() / (K * n * R)).round(2), "cut", round(r["cut"], 2), "gain", (100 * r["gain"].mean()).round(2), "no race", (100 * o["gain"].mean()).round(2))
