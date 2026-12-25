"""The ceilings, by the fitted model given every cell of the run, hidden rows included: draws of the true levels -> what a perfect crown among the
round's candidates, and a perfect pick at the end, would add over what the run did. (Model's claim, not a count.)"""
from common2 import *
def work(a):
    g,e=a; sr,se,t,m=PAR[g]; out=[]; rng=np.random.default_rng(0)
    for R in prep(e):
        c=allcells(R); [c.update({(x,q):s for q,s in b.items()}) for x,b in R.bench.items() if x in R.parent]
        E=[(x,q,s) for (x,q),s in c.items()]; P,V,_=post(E,R.parent,R.order,sr,se,t,m); ix={x:n for n,x in enumerate(R.order)}
        T=rng.multivariate_normal([P[x] for x in R.order],V,size=600); cr=crownlist(R); org=R.rounds[0][3]; last=cr[-1] if cr else org
        d={"end: perfect pick among start + crowned":np.mean(T[:,[ix[x] for x in dict.fromkeys([org]+cr) if x in ix]].max(1)-T[:,ix[last]]),
           "end: perfect pick among every prompt tried":np.mean(T.max(1)-T[:,ix[last]]),
           "end: last below start, chance":np.mean(T[:,ix[last]]<T[:,ix[org]]-1e-9) if last!=org else 0.,
           "end: last 3+ points below start, chance":np.mean(T[:,ix[last]]<T[:,ix[org]]-.03) if last!=org else 0.,
           "end: perfect guard (better of start, last)":np.mean(np.maximum(T[:,ix[last]],T[:,ix[org]])-T[:,ix[last]])}
        rr=[]
        for i,r,ad,l,z in R.rounds:
            if not r or ad not in ix: continue
            arms=[x for (x,ro,ii,rd) in R.ev if ro=="panel" and (ii,rd)==(i,r) and x in ix]
            if not arms: continue
            st=ix[l] if z in("crowned","reelected") and l in ix else ix[ad]
            rr.append((np.mean(np.maximum(T[:,[ix[x] for x in arms]].max(1),T[:,ix[ad]])-T[:,st]),np.mean(T[:,st]-T[:,ix[ad]]),np.mean(np.maximum(T[:,ix[ad]]-T[:,st],0))))
        if rr: d|={"a round: perfect crown over today's":np.mean([x[0] for x in rr]),"a round: today's crown over the standing one":np.mean([x[1] for x in rr]),"a round: lost by crowning a worse one":np.mean([x[2] for x in rr])}
        out.append((R.ds,d))
    return out
if __name__=="__main__":
    for g,w in par(work).items(): table(g,w)
