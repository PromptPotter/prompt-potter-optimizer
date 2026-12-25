"""Does the ladder of shrunken lifts agree with the adopted prompt's own level on the next rounds' fresh rows, and with the hidden rows?"""
from check import *
g = sys.argv[1]; T = table(GROUPS[g]); p, F, mu, v = fit(T); H = hidden(GROUPS[g])
by = defaultdict(list)
for x in T: by[x["ds"]].append(x)
print(g, "dataset | start level, adopted level by round | lift of crowned arm: raw, shrunken, change of the adopted's own reading next round | mean candidate lift r1, later | all arms raw r1")
A = []
for d, rs in by.items():
    l0 = np.mean([x["level"] for x in rs if x["t"] == 1]); lv = [np.mean([x["level"] for x in rs if x["t"] == t]) for t in range(1, 6) if any(x["t"] == t for x in rs)]
    nxt = defaultdict(list); [nxt[x["exp"], x["camp"], x["adopted"]].append(x) for x in rs]; raw, shr, ch, lat = [], [], [], []
    for x in rs:
        if x["ending"] == "crowned" and x["crowned"] in x["arms"]:
            i = x["arms"].index(x["crowned"]); f = [y for y in nxt[x["exp"], x["camp"], x["crowned"]] if y["t"] > x["t"]]
            if f: raw.append(x["d"][i]); shr.append(x["post"][i]); ch.append(np.mean([y["level"] for y in f]) - x["level"])
    c = [x["d"][x["depth"] == x["nrow"]] for x in rs if x["t"] == 1]
    A.append((np.mean(raw), np.mean(shr), np.mean(ch))) if raw else None
    print(f"  {d[-20:]:20} {100*l0:.0f}", [f"{100*z:.0f}" for z in lv], f"| {100*np.mean(raw):.0f} {100*np.mean(shr):.0f} {100*np.mean(ch):.0f} (n {len(raw)}) | {100*np.mean([x['post'].mean() for x in rs if x['t']==1]):.0f} {100*np.mean([x['post'].mean() for x in rs if x['t']>1]):.0f} | s2 {np.mean([x['s2'] for x in rs]):.3f} hidden {100*np.mean(H[d]['end']):.0f}")
print("  means over datasets: crowned lift raw, shrunken, next-round change", (100 * np.mean(A, 0)).round(1), "+-", (100 * np.std(A, 0) / np.sqrt(len(A))).round(1))
