from common import *
c=table("cells"); r=table("runs"); a=table("arms"); k=table("calls")
c=c.merge(r[["cycle","campaign","dataset","seed","forked","optimizer_model","solver_model"]],on="cycle")
c["kind"]=c.exp.map(kind)
b=c[c.role=="bench"].dropna(subset=["score"])
for e in ("p_ship","p_old","p_ds"):
    ho=C.held_out(e); ds={x["campaign"]:x["dataset"] for x in C.load(e)["runs"]}
    for i in (0,-1):
        print(e,i,round(100*boot([np.mean(list(v[i][1].values())) for v in ho.values()],[ds[q] for q in ho])[0],1),end="  ")
    print()
print("prices ($/M in,out) by solver, fitted; and cached share, usd recorded on cached")
for s,g in c[(c.usd>0)].groupby("solver_model"):
    X=g[["tok_in","tok_out"]].values.astype(float); w=np.linalg.lstsq(X,g.usd.values,rcond=None)[0]*1e6
    print(s,w.round(4),"resid",np.std(g.usd-X@w/1e6)/g.usd.mean(), "n",len(g))
print(c.groupby("cached")[["tok_in","tok_out","usd"]].mean())
print(c.score.isna().groupby(c.exp).mean().round(3).to_dict())
print("per answer by exp"); 
s=c[c.role!="bench"].groupby("exp").agg(n=("row","size"),tin=("tok_in","mean"),tout=("tok_out","mean"),usd=("usd","mean"),inusd=("cached","mean"))
print(s.round(6))
for e in EXPS:
    q=k[k.exp==e]; n=r[r.exp==e].campaign.nunique(); g=c[(c.exp==e)&(c.role!="bench")]
    print(e,"runs",n,"solver c/run %.3f"%(100*g[g.cached==0].usd.sum()/n),"calls c/run %.3f"%(100*q.usd.sum()/n), q.groupby("node").agg(n=("usd","size"),i=("tok_in","mean"),o=("tok_out","mean"),rs=("reasoning","mean"),u=("usd","mean")).round(5).to_dict("index"))
print("price of calls by model")
q=k.merge(r[["cycle","optimizer_model"]],on="cycle")
for s,g in q.groupby("optimizer_model"):
    g=g[g.usd>0]; X=g[["tok_in","tok_out"]].values.astype(float); w=np.linalg.lstsq(X,g.usd.values,rcond=None)[0]*1e6; print(s,w.round(3),"rel resid",round(np.std(g.usd-X@w/1e6)/g.usd.mean(),3))
