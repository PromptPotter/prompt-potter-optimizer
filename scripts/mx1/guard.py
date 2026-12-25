"""The guard on the final check's own rows: the start and the last crown are both graded there anyway. Decide on half of them, judge on the other half."""
from common2 import *
def work(a):
    g,e=a; out=[]
    for R in runs(e):
        cr=crownlist(R); org=R.rounds[0][3]
        if not cr or cr[-1]==org or cr[-1] not in R.bench or org not in R.bench: continue
        A,B=R.bench[org],R.bench[cr[-1]]; q=sorted(set(A)&set(B)); d=np.array([B[x]-A[x] for x in q]); rng=np.random.default_rng(0); acc=defaultdict(list)
        for _ in range(100):
            rng.shuffle(d); h=len(d)//2; u,v=d[:h],d[h:]; z=u.mean()/(u.std()/h**.5+1e-9)
            for n,c in (("start back if below on hidden rows",u.mean()<0),("start back if 1 error below",z<-1),("start back if 2 errors below",z<-2)): acc[n].append(-v.mean() if c else 0)
        x={k:np.mean(v) for k,v in acc.items()}; x["(gain start -> last)"]=d.mean(); x["(share reading below the start)"]=float(d.mean()<0); out.append((R.ds,x))
    return out
if __name__=="__main__":
    for g,w in par(work).items(): table(g,w)
