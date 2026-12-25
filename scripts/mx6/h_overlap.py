"""What the overlap pass costs, how many of its answers a later round uses again, and the answer-length ceiling."""
from common import *
c=table("cells"); r=table("runs"); c=c.merge(r[["cycle","campaign","dataset"]],on="cycle"); c["ds"]=c.dataset.map(base); c["kind"]=c.exp.map(kind)
o=c[(c.role=="overlap")&(c.cached==0)]; key=["exp","campaign","arm","row"]
first=o.groupby(key).seq.min().rename("oseq").reset_index()
z=c[(c.cached==1)].merge(first,on=key); z=z[(z.role!="overlap")]   # answered from the bank, that arm x row having been bought by an overlap pass
print("overlap answers paid",len(o),"asked again from the bank later, by role",z.groupby("role").size().to_dict())
w=c[(c.cached==0)&(c.role!="bench")]; calls=table("calls").groupby("exp").usd.sum()
for e in ("p_ship","p_ds","p_K","p_old","d_ship","d_ds","d_glmf","d_glmw"):
    n=r[r.exp==e].campaign.nunique(); ov=o[o.exp==e].usd.sum(); used=z[(z.exp==e)&z.role.isin(["panel","adopted"])].usd.sum(); t=w[w.exp==e].usd.sum()
    print(e,"cents a run: overlap %.3f, of it reused %.3f; share of solver %.1f%%, of the whole bill %.1f%%"%(100*ov/n,100*used/n,100*ov/t,100*ov/(t+calls[e])))
print("== a ceiling on the answer: points it could cost at most (every longer answer counted wrong) and share of the solver's cents it saves")
P=dict(p=.0813,o=.1)
c["pay"]=c.usd.where(c.cached==0,0)
for kd,g in c[c.role!="bench"].groupby("kind"):
    for x in (384,512,768,1024,1280):
        h=g.tok_out>x; per=(100*(g.score*h)).groupby(g.ds).mean(); rate=np.where(kd=="public",.0813,.1)
        sv=((g.tok_out-x)*h*(g.cached==0)*rate/1e6).sum()/g.pay.sum(); hit=(g.tok_out>=1536)
        print(kd,x,"loses at most %.2f points (worst set %.1f %s), saves %.1f%%; at the ceiling 1536 now: %.2f%% of rows scoring %.3f"%(per.mean(),per.max(),per.idxmax(),100*sv,100*hit.mean(),g.score[hit].mean()))
hit=c[c.tok_out>=1536]; print(hit.groupby(["kind","ds"]).size().sort_values().tail(8))
print("== reply ceiling cost now"); print((hit[hit.cached==0].usd.sum()/c[c.cached==0].usd.sum()).round(3))
k=table("calls").merge(r[["cycle","optimizer_model"]],on="cycle"); m=k[k.optimizer_model.str.startswith("mini")&(k.usd>0)]; imp=(m.usd*1e6-m.tok_out*.55)/m.tok_in
print("minimax implied input price",imp.quantile([.02,.1,.25,.5,.75,.9]).round(3).to_dict())
