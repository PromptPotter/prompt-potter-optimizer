from common import *
c=table("cells"); r=table("runs"); a=table("arms")
c=c.merge(r[["cycle","campaign","dataset","seed","forked","solver_model"]],on="cycle"); c["kind"]=c.exp.map(kind)
paid=c[c.cached==0]
print("== paid solver cents per run by role")
n=r.groupby("exp").campaign.nunique()
t=(paid.groupby(["exp","role"]).usd.sum()*100).unstack().div(n,axis=0).round(3); print(t)
print("== fail/err rows, score nan", c.score.isna().sum())
print("== answer tokens tail: share of all output tokens in answers above x times the dataset x solver median, and their score vs the rest")
c["med"]=c.groupby(["dataset","solver_model"]).tok_out.transform("median").clip(lower=1)
for kd,g in c.groupby("kind"):
    for x in (3,5,10,20):
        h=g.tok_out>x*g.med; print(kd,x,"rows %.3f tokens %.3f score in/out %.3f %.3f"%(h.mean(),g.tok_out[h].sum()/g.tok_out.sum(),g.score[h].mean(),g.score[~h].mean()))
print("== absolute caps"); 
for kd,g in c.groupby("kind"):
    print(kd, g.tok_out.quantile([.5,.9,.95,.99,.995,.999,1]).to_dict())
    for x in (256,512,1024,2048):
        h=g.tok_out>x; print("  cap",x,"rows %.4f tokens over cap %.3f score of those %.3f"%(h.mean(),(g.tok_out[h]-x).sum()/g.tok_out.sum(),g.score[h].mean()))
print("== hidden rows: tokens of the first and last graded prompt, per dataset (public)")
b=c[c.role=="bench"].sort_values("seq")
f=[]
for (e,camp),g in b.groupby(["exp","campaign"]):
    o=[k for k in dict.fromkeys(zip(g.cycle,g.arm))]; arms=[k[1] for k in o]
    F=g[g.arm==arms[0]]; L=g[g.arm==arms[-1]]
    f.append(dict(exp=e,campaign=camp,dataset=g.dataset.iloc[0],changed=arms[0]!=arms[-1],n=len(set(arms)),s0=F.score.mean(),s1=L.score.mean(),o0=F.tok_out.mean(),o1=L.tok_out.mean(),i0=F.tok_in.mean(),i1=L.tok_in.mean(),u0=F.usd.mean(),u1=L.usd.mean()))
f=pd.DataFrame(f); f["kind"]=f.exp.map(kind); f.to_pickle("ends.pkl")
print(f.groupby("exp")[["changed","n","s0","s1","o0","o1","i0","i1","u0","u1"]].mean().round(6))
print(f[f.kind=="public"].groupby("dataset")[["s0","s1","o0","o1","i0","i1"]].mean().round(2))
