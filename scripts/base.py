"""One row a run: hidden-row curve, search-row readings, cents. MECH points at briefs/mech of brief/wave-5."""
import hashlib, os, sys
from collections import defaultdict
sys.path.insert(0, os.environ.get("MECH", "../mech"))
import numpy as np, pandas as pd
from cells import load, labels, PUBLIC, HOUSE, HIDDEN

half = lambda n: int(hashlib.sha1(n.encode()).hexdigest(), 16) % 2
LAB = labels()
PRICE = {}

def build(exps):
    runs, rowlevel = [], {}
    for e in exps:
        H = load(e)
        R = pd.DataFrame(H["runs"]); C = pd.DataFrame(H["cells"]); Q = pd.DataFrame(H["calls"]); RD = pd.DataFrame(H["rounds"])
        C["score"] = pd.to_numeric(C.score.replace("err", None)); C["usd"] = pd.to_numeric(C.usd).fillna(0)
        C["round"] = pd.to_numeric(C["round"]).fillna(-1).astype(int); C["seq"] = C.seq.astype(int); C["cached"] = C.cached.astype(int)
        for c in ("usd", "tok_in", "tok_out", "round"): Q[c] = pd.to_numeric(Q[c])
        RD["round"] = RD["round"].astype(int)
        # a replayed call files no price: its tokens at this experiment's fitted price
        Q["tok_in"] = Q.tok_in.fillna(0); Q["tok_out"] = Q.tok_out.fillna(0)
        ok = Q.usd.notna() & (Q.tok_in > 0)
        if (~ok).any():
            for n, g in Q[ok].groupby("node"):
                b = np.linalg.lstsq(g[["tok_in", "tok_out"]].to_numpy(float), g.usd.to_numpy(float), rcond=None)[0]
                PRICE[n] = b
            for i in Q.index[~ok]:
                n = Q.node[i]
                if n in PRICE: Q.loc[i, "usd"] = float(np.dot(PRICE[n], [Q.tok_in[i], Q.tok_out[i]]))
        camp = R.groupby("campaign", sort=False)
        for k, G in camp:
            cyc = G.cycle.tolist(); r0 = G.iloc[0]
            c = C[C.cycle.isin(cyc)]; q = Q[Q.cycle.isin(cyc)]; rd = RD[RD.cycle.isin(cyc)]
            lab = LAB.get((e, k)); var = lab["variant"] if lab else e.split("_")[1]
            b = {a: dict(zip(g.row, g.score)) for a, g in c[(c.role == "bench") & c.score.notna()].groupby("arm")}
            # the line: rounds of the last cycle override the earlier cycle's from its fork on
            line = {}
            for y in cyc:
                g = rd[rd.cycle == y].sort_values("round")
                if len(g): line = {t: v for t, v in line.items() if t < g["round"].min()}
                for t in g.itertuples(): line[t.round] = (t.adopted_before, t.leading, t.ending)
            ds = r0.dataset
            d = dict(exp=e, fam=e[0:3] if e[0] == "g" else e[0], campaign=k, dataset=ds, ds=ds.replace("unwritten-rules/", "").replace("/ds", ""), seed=r0.seed, var=var, half=half(ds), ncyc=len(cyc), n_rounds=max(line))
            start = line[0][1]; d["start"] = start
            stand = [line[t][1] if t in line else None for t in range(max(line) + 1)]
            # a 'moved' round leaves the standing prompt where the next round's adopted_before says
            for t in range(1, len(stand)):
                if t + 1 in line: stand[t] = line[t + 1][0]
                elif stand[t] is not None and stand[t] not in b and line[t][2] != "crowned": stand[t] = line[t][0]
            d["stand"] = stand
            s = c[c.role != "bench"]
            d["c_ans"] = 100 * s.usd.sum(); d["c_bench"] = 100 * c[c.role == "bench"].usd.sum(); d["c_opt"] = 100 * q.usd.sum()
            d["c_start"] = 100 * c[c.role == "origin"].usd.sum()
            d["c_bench0"] = 100 * c[(c.role == "bench") & (c.arm == start)].usd.sum()
            for t in range(1, 6): d[f"c_r{t}"] = 100 * (s[s["round"] == t].usd.sum() + q[q["round"] == t].usd.sum())
            runs.append(d); rowlevel[e, k] = dict(bench=b, cells=s[["round", "arm", "role", "row", "score", "seq", "usd", "tok_out"]], line=line)
    return pd.DataFrame(runs), rowlevel

if __name__ == "__main__":
    D, X = build(HIDDEN + HOUSE + PUBLIC)
    pd.to_pickle((D, X), os.environ.get("OUT", "base.pkl"))
    print(D.groupby(["fam", "var"])[["n_rounds", "c_ans", "c_opt", "c_bench", "c_bench0", "c_start"]].mean().round(3))
    miss = 0
    for r in D.itertuples():
        b = X[r.exp, r.campaign]["bench"]
        lv = [np.mean(list(b[a].values())) if a in b else np.nan for a in r.stand]
        if r.exp[0] == "g":
            lab = LAB[r.exp, r.campaign]; bad = any(np.isnan(lv)); area = np.mean([x - lv[0] for x in lv[1:4]]); end = lv[-1] - lv[0]
            if bad or abs(area - float(lab["area_gain"])) > 1e-6 or abs(end - float(lab["end_gain"])) > 1e-6: miss += 1; print(r.exp, r.ds, r.var, r.seed, np.round(lv, 3), lab["area_gain"], lab["end_gain"], X[r.exp, r.campaign]["line"])
    print("runs", len(D), "label mismatch", miss)
    # rows disjoint over rounds, shared over versions?
    for r in D[(D.fam == "g_c") | (D.exp == "d_ds")].groupby("fam").head(1).itertuples():
        c = X[r.exp, r.campaign]["cells"]; S = {t: set(g.row) for t, g in c.groupby("round")}; print(r.exp, {(a, b): len(S[a] & S[b]) for a in S for b in S if a < b}, {t: len(v) for t, v in S.items()})
