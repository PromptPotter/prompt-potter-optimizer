import sys; sys.path.insert(0, 'scripts/mx2')  # run from the repository root
from lib import *
tot=defaultdict(float)
for e in ("p_ship","p_ds","p_K","p_old","d_ship","d_ds","d_glmf","d_glmw"):
    d=load(e); n=len({r["campaign"] for r in d["runs"]}); u=defaultdict(float); m=defaultdict(int)
    ds={r["cycle"]:base(r["dataset"]) for r in d["runs"]}; per=defaultdict(lambda:[0,0])
    for c in d["cells"]:
        if c["role"]=="bench": continue
        v=0 if c["cached"]=="1" else float(c["usd"] or 0); u[c["role"]]+=v; m[c["role"]]+=c["cached"]!="1"; per[ds[c["cycle"]]][0]+=v*(c["role"]=="overlap"); per[ds[c["cycle"]]][1]+=v
    for c in d["calls"]: per[ds[c["cycle"]]][1]+=float(c["usd"] or 0)
    s=[a/b for a,b in per.values()]; mm=ds_mean(s,range(len(s)))
    for h in (0, 1):
        x = [a / b for k, (a, b) in per.items() if half(k) == h]; print("  half", h, "share of the bill %.1f%% ±%.1f" % tuple(100 * z for z in ds_mean(x, range(len(x)))), end=";")
    print(e,"overlap cents/run %.3f, answers bought %.0f, share of the bill, mean over sets %.1f%% ±%.1f; total bill %.2f"%(100*u["overlap"]/n,m["overlap"]/n,100*mm[0],100*mm[1],100*sum(b for a,b in per.values())/n))
