"""Question 2: at the same true level, do critiques that by luck read more misses bring better proposals?
Outcome D of a round: its proposals minus the standing prompt on the SAME fresh rows, points; a stopped candidate enters with
the rows it has, weight 1/(tau2+sig2/n) (the race read only those rows, so the likelihood needs nothing else); also the first
block alone (before any cut), the complete candidates alone, and the best of the round (largest shrunk estimate).
Level L: the parent's rate on rows neither the critique nor this round used (>=20), its known noise taken out (errors in
variables). Effect: points per DOUBLING of misses. Set and experiment effects removed; errors over whole sets."""
from lib import *
import warnings; warnings.filterwarnings("ignore")
evs,cb,bench,runs_of,orders,calls=build()
TAU2=.065**2
def outcome(e):
    ks=[c for c in e.prop if len(set(e.prop[c])&set(e.adop))>=3]
    if len(ks)<2 or len(e.adop)<8: return None
    ds={c:np.array([e.prop[c][r]-e.adop[r] for r in e.prop[c] if r in e.adop]) for c in ks}
    pooled=np.concatenate(list(ds.values())); sig2=max(.05,pooled.var())
    n=np.array([len(ds[c]) for c in ks]); m=np.array([ds[c].mean() for c in ks])
    w=1/(TAU2+sig2/n); mu=(w*m).sum()/w.sum()
    sh=mu+TAU2/(TAU2+sig2/n)*(m-mu)
    com=[r for r in e.adop if all(r in e.prop[c] for c in ks)]
    fb=np.mean([[e.prop[c][r]-e.adop[r] for r in com] for c in ks]) if com else np.nan
    full=[m[i] for i in range(len(ks)) if n[i]>=.95*len(e.adop)]
    # share of its rows that are the parent's noise: one parent for all, so its rows count once
    v=1/w.sum()+.5*sig2/n.max()
    return dict(mean=100*mu,best=100*sh.max(),first=100*fb,full=100*np.mean(full) if full else np.nan,v=v*1e4)
data=[]
for e in evs:
    if e.parent!=e.adopted: continue
    o=outcome(e)
    if o is None: continue
    x=np.array(list(others(cb,e,skip_rows=e.adop).values()))
    if len(x)<20: continue
    L=x.mean(); p=(x.sum()+1)/(len(x)+2)
    o.update(L=100*L,vL=1e4*p*(1-p)/len(x),M=e.M,n=e.n,ds=e.ds,exp=e.exp,g=e.group,rnd=e.rnd,stood=e.stood,ev=e,nx=len(x))
    data.append(o)
def design(z,y,f):
    y_=np.array([d[y] for d in z]); ok=~np.isnan(y_); z=[d for d,k in zip(z,ok) if k]; y_=y_[ok]
    X=np.array([[d["L"],f(d),float(d["rnd"]>1),float(d["stood"]>1)] for d in z],float)
    w=np.array([1/(49+d["v"]) for d in z]); vL=np.array([d["vL"] for d in z])
    return z,y_,X,w,vL
def demean(a,w,keys):
    a=a.astype(float).copy()
    idx=[np.unique(k,return_inverse=True)[1] for k in keys]
    for _ in range(12):
        for i in idx:
            s=np.bincount(i,w); 
            for j in range(a.shape[1]): a[:,j]-=(np.bincount(i,w*a[:,j])/s)[i]
    return a
def fit(z,y="mean",f=lambda d:np.log2(d["M"]+1),eiv=True,tag=None):
    z,y_,X,w,vL=design(z,y,f)
    ds=np.array([d.get("_c",d["ds"]) for d in z]); ex=np.array([d["exp"] for d in z])
    A=demean(np.c_[X,y_],w,[ds,ex]); X,y_=A[:,:4],A[:,4]
    keep=(X**2*w[:,None]).sum(0)>1e-6
    G=(X*w[:,None]).T@X
    if eiv: G[0,0]-=(w*vL).sum()*(1-len(set(ds))/len(z))
    G=G[np.ix_(keep,keep)]
    b=np.zeros(4); b[keep]=np.linalg.lstsq(G+1e-9*np.eye(keep.sum()),((X*w[:,None]).T@y_)[keep],rcond=1e-8)[0]
    return b
def report(name,z,**k):
    sets=sorted({d["ds"] for d in z}); by={s:[d for d in z if d["ds"]==s] for s in sets}
    def one(ss): 
        zz=[dict(d,_c=i) for i,s in enumerate(ss) for d in by[s]]
        return fit(zz,**k)[:2]
    if len(sets)<4 or len(z)<20: print(f"{name:34} too few ({len(z)}, {len(sets)} sets)"); return
    e,s=boot(sets,one,300); print(f"{name:34} n {len(z):4} sets {len(sets):2} | per level point {e[0]:+.2f} +-{s[0]:.2f} | per doubling of misses {e[1]:+.1f} +-{s[1]:.1f}")
if __name__=="__main__":
    print("critiques usable",len(data),Counter(d["g"] for d in data),"median rows the level is read on",np.median([d["nx"] for d in data]))
    h0=lambda z:[d for d in z if half(d["ds"])==0]; h1=lambda z:[d for d in z if half(d["ds"])==1]
    for y in ("mean","best","first","full"):
        print("==",y); report("all, half 0",h0(data),y=y); report("all, half 1",h1(data),y=y); report("all",data,y=y)
    print("== mean, no correction for noise in the level"); report("all",data,eiv=False)
    print("== mean by group")
    for g in GROUPS: report(g,[d for d in data if d["g"]==g])
    print("== only where all misses still fit the panel (M<=25)")
    z=[d for d in data if d["M"]<=25]
    for y in ("mean","best"): report("M<=25 "+y,z,y=y); report("  half 0",h0(z),y=y); report("  half 1",h1(z),y=y)
    print("== by level (true level by rows outside)")
    for lo,hi in ((0,50),(50,65),(65,80),(80,101),(65,101)):
        for y in ("mean","best"): report(f"{lo}-{hi} {y}",[d for d in data if lo<=d["L"]<hi],y=y)
    print("== plain table: mean lift by level x misses above/below what the level predicts")
    for i in range(5):
        z=[d for d in data if band(d["L"]/100)==i]
        for nm,sg in (("fewer",-1),("more",1)):
            q=[d for d in z if sg*(d["M"]-d["n"]*(1-d["L"]/100))>0]
            if q: print(bname(i),nm,len(q),"misses",round(np.mean([d["M"] for d in q]),1),"mean lift",round(np.mean([d["mean"] for d in q]),1),"best",round(np.mean([d["best"] for d in q]),1))
