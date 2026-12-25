"""The same rows every round, or fresh ones? The start's rows were read by the first critique, and every crowned prompt
was asked them again (`overlap`): its gain there against its gain on the hidden rows is what a seen row flatters."""
from lib import *
out = defaultdict(list); byrow = defaultdict(list)
for e in ALL:
    d = load(e); ds = {r["campaign"]: base(r["dataset"]) for r in d["runs"]}; camp = {r["cycle"]: r["campaign"] for r in d["runs"]}
    S = defaultdict(lambda: defaultdict(dict)); last = {}
    for c in d["cells"]:
        if c["score"] in ("", "err"):
            continue
        k = camp[c["cycle"]]
        S[k, "origin" if c["role"] == "origin" else c["role"]][c["arm"]][c["row"]] = float(c["score"])
    for k, h in held_out(e).items():
        og = S[k, "origin"]
        if not og or len(h) < 2:
            continue
        o = next(iter(og)); fin, hf = h[-1]
        start = S[k, "overlap"].get(fin, {}) if fin in S[k, "overlap"] else {}
        rows = [q for q in start if q in og[o]]
        if len(rows) < 10:
            continue
        seen = np.mean([start[q] - og[o][q] for q in rows])
        h0 = h[0][1]; hid = np.mean([hf[q] - h0[q] for q in hf if q in h0])
        out[group(e)].append((ds[k], seen, hid, len(rows)))
for g, v in out.items():
    D = [x[0] for x in v]
    print(g, "runs", len(v), "gain on the start's rows %.1f ±%.1f" % tuple(100 * z for z in ds_mean([x[1] for x in v], D)),
          "on hidden rows %.1f ±%.1f" % tuple(100 * z for z in ds_mean([x[2] for x in v], D)),
          "seen minus hidden %+.1f ±%.1f" % tuple(100 * z for z in ds_mean([x[1] - x[2] for x in v], D)))
v = [x for g in out.values() for x in g]
for h in (0, 1, None):
    x = [y for y in v if h is None or half(y[0]) == h]
    print("half", h, "seen minus hidden %+.1f ±%.1f" % tuple(100 * z for z in ds_mean([y[1] - y[2] for y in x], [y[0] for y in x])), len(x))
