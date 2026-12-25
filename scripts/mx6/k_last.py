"""Input against output in the bill and in use; the overlap pass and the answer ceiling by half of the sets."""
from common import *
from d_elect import PRICE
c=table("cells"); r=table("runs"); c=c.merge(r[["cycle","campaign","dataset","solver_model"]],on="cycle"); c["ds"]=c.dataset.map(base); c["kind"]=c.exp.map(kind); c["H"]=c.ds.map(half)
s4=c.solver_model.str[:4]; c["ci"]=c.tok_in*s4.map(lambda k:PRICE[k][0]); c["co"]=c.tok_out*s4.map(lambda k:PRICE[k][1])
w=c[(c.cached==0)&(c.role!="bench")]
print("input share of the solver's cents",(w.groupby("kind").ci.sum()/(w.groupby("kind").ci.sum()+w.groupby("kind").co.sum())).round(2).to_dict())
print("answer tokens a paid row",w[w.exp.isin(C.PUBLIC)].groupby("exp").tok_out.mean().round(0).to_dict())
f=pd.read_pickle("ends.pkl"); f["ds"]=f.dataset.map(base); sm=c.drop_duplicates(["exp","campaign"]).set_index(["exp","campaign"]).solver_model.str[:4]; f["k"]=[sm[(e,q)] for e,q in zip(f.exp,f.campaign)]
f["dci"]=(f.i1-f.i0)*f.k.map(lambda k:PRICE[k][0])/10; f["dco"]=(f.o1-f.o0)*f.k.map(lambda k:PRICE[k][1])/10
for kd,g in f.groupby("kind"): print(kd,"cents per 1000 uses: start %.2f end %.2f; growth from the longer prompt %+.2f, from longer answers %+.2f"%(1e5*boot(g.u0,g.ds)[0],1e5*boot(g.u1,g.ds)[0],boot(g.dci,g.ds)[0],boot(g.dco,g.ds)[0]))
k=table("calls").merge(r[["cycle","campaign","dataset"]],on="cycle"); k["ds"]=k.dataset.map(base)
def ratio(n,d,g):
    t=pd.DataFrame(dict(n=n,d=d,g=g)).groupby("g")[["n","d"]].sum(); I=np.random.default_rng(0).integers(0,len(t),(4000,len(t))); return "%.1f%%+-%.1f"%(100*t.n.sum()/t.d.sum(),100*(t.n.values[I].sum(1)/t.d.values[I].sum(1)).std())
for h in (0,1):
    for nm,ex in (("public",("p_ship","p_ds","p_K")),("own d_*",C.HOUSE)):
        q=w[w.exp.isin(ex)&(w.H==h)]; kk=k[k.exp.isin(ex)&(k.ds.map(half)==h)]
        a=pd.concat([pd.DataFrame(dict(n=q.usd*(q.role=="overlap"),d=q.usd,g=q.ds)),pd.DataFrame(dict(n=0.0,d=kk.usd,g=kk.ds))]); print("overlap share of the whole bill, half",h,nm,ratio(a.n,a.d,a.g))
    for kd in ("public","own"):
        q=c[(c.kind==kd)&(c.role!="bench")&(c.H==h)]; x=768; p=q.usd.where(q.cached==0,0); sv=((q.tok_out-x).clip(lower=0)*q.solver_model.str[:4].map(lambda m:PRICE[m][1])*(q.cached==0))/1e6
        l=100*q.score*(q.tok_out>x); print("ceiling 768, half",h,kd,"saves",ratio(sv,p,q.ds),"of the solver's cents; loses at most %.2f+-%.2f points"%boot(l,q.ds))
