"""Would a stricter crown have paid? True lift (fresh rows / hidden rows) of the crowns made, by how strong each looked."""

from base import *
from curse import pooled, mean_diff
from math import comb
def crowns(exps, S=("origin","overlap")):
    for e in exps:
        for R in runs(e):
            seen=set()
            for i,r,ad,lead,end in R.rounds:
                if end!="crowned" or r==0 or (ad,lead) in seen: continue
                seen.add((ad,lead)); w=R.ev.get((lead,"panel",i,r),{}); a=R.ev.get((ad,"adopted",i,r),{})
                k=[q for q in w if q in a]
                if len(k)<10: continue
                d=np.array([w[q]-a[q] for q in k]); f,nf=mean_diff(pooled(R,lead,S),pooled(R,ad,S),set(w))
                h,nh=mean_diff(R.bench.get(lead,{}),R.bench.get(ad,{}))
                past={}
                for (x,ro,ii,rr),c in R.ev.items():
                    if x==ad and (ii,rr)<(i,r): past.update(c)
                luck=np.mean([a[q] for q in k])-np.mean(list(past.values())) if past else 0
                wi,lo=(d>0).sum(),(d<0).sum(); n=wi+lo; p=sum(comb(int(n),j) for j in range(wi,n+1))/2**int(n) if n else 1
                yield dict(ds=R.ds,r=r,o=d.mean(),p=p,luck=luck,f=f if nf>=5 else np.nan,h=h if nh>=50 else np.nan,run=R)
if __name__=="__main__":
    for g,exps in GROUPS.items():
        C=list(crowns(exps)); t="h" if g=="rules" else "f"; C=[c for c in C if not np.isnan(c[t])]
        for name,key,cuts in (("seen lift","o",(0,.051,.101,.151,.251,2)),("sign p","p",(0,.02,.08,.15,.25,.36,.6))):
            for lo,hi in zip(cuts,cuts[1:]):
                s=[c for c in C if lo<c[key]<=hi]
                v={}; [v.setdefault(c["ds"],[]).append(100*c[t]) for c in s]
                if v: m,se=boot(v); print(f"{g:7}{name:16} {lo:5.2f}..{hi:4.2f}  n {len(s):3} sets {len(v):2}  seen {100*np.mean([c['o'] for c in s]):+5.1f} true {m:+5.1f}±{se:.1f}  (pooled {100*np.mean([c[t] for c in s]):+.1f})")
        x=np.array([c["o"] for c in C]);y=np.array([c[t] for c in C]); l=np.array([c["luck"] for c in C]); A=np.c_[np.ones(len(x)),x,l]
        print(g,"true = %.3f + %.2f*seen + %.2f*luck"%tuple(np.linalg.lstsq(A,y,rcond=None)[0]))
