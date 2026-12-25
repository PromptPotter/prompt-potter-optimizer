"""Do overlap answers (the crowned prompt on the start's rows) reach the critique? Within a set and experiment, does the request's
length follow the parent's misses on its own rows, or also those among the overlap rows? And how many misses lie there unread."""
from lib import *
evs,cb,bench,runs_of,orders,calls=build()
ov=defaultdict(dict)
for p,arms in cb.items():
    for a,cs in arms.items():
        for row,s,e,camp,cyc,r,ro,u in cs:
            if ro=="overlap": ov[e,camp,a][row]=(r,s)
rows=[]
for e in evs:
    if e.rnd<2 or e.group=="own": continue
    x=[s for q,(r,s) in ov[e.exp,e.camp,e.parent].items() if r<e.rnd and q not in e.read]; m=sum(s<.5 for s in x)
    o=list(others(cb,e).values()); L=(sum(o)+sum(e.read.values())+.5)/(len(o)+e.n+1)
    rows.append((e.pool+e.exp,e.M,m,calls[e.exp,e.cyc,e.rnd,"l1_critique"][0],e.n,len(x),band(min(L,.999)),e.group))
z=[r for r in rows if r[1]<=10 and r[3]]
K=np.array([r[0] for r in z]); X=np.array([[r[1],r[2]] for r in z],float); y=np.array([r[3] for r in z],float)
for k in set(K):
    i=K==k; X[i]-=X[i].mean(0); y[i]-=y[i].mean()
b=np.linalg.lstsq(X,y,rcond=None)[0]; s2=((y-X@b)**2).sum()/(len(z)-len(set(K))-2); se=np.sqrt(np.diag(np.linalg.inv(X.T@X))*s2)
print(len(z),"critiques; tokens a miss: own rows %.0f+-%.0f, overlap rows %.0f+-%.0f"%(b[0],se[0],b[1],se[1]))
for i in range(5):
    q=[r for r in rows if r[6]==i]
    if q: print(bname(i),len(q),"own rows, misses read",np.mean([r[4] for r in q]).round(1),np.mean([r[1] for r in q]).round(1),"| paid overlap rows, misses there unread",np.mean([r[5] for r in q]).round(1),np.mean([r[2] for r in q]).round(1))
