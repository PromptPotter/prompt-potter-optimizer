"""The crown, replayed: decide on K of a round's rows (random), judge on the round's other rows; score = true-ish lift of the prompt that stands
after the round over the one that stood before (0 where nothing is crowned). A prompt the race cut may lead only where a rule says so."""
import sys
from final import *
KS={"public":(10,15),"small":(10,15),"rules":(20,40,60)}
from math import comb, erf
Phi=lambda z:.5*(1+erf(z/2**.5))
def work(a):
    g,e=a; sr,se,t,m=PAR[g]; out=[]; rng=np.random.default_rng(3)
    for R in prep(e):
        flat=[]  # cells in time
        for (x,ro,i,r),c in R.ev.items():
            if ro!="verify": flat+=[((i,r,0 if ro!="overlap" else 1),x,q,s) for q,s in c.items()]
        seen=set()
        for i,r,ad,lead,end in R.rounds:
            if r==0 or (r,ad,lead) in seen: continue
            seen.add((r,ad,lead))
            by={x:c for (x,ro,ii,rr),c in R.ev.items() if ro=="panel" and (ii,rr)==(i,r) and x in R.parent and x!=ad}
            A=R.ev.get((ad,"adopted",i,r),{}); N=len(A)
            if N<(18 if g!="rules" else 75) or ad not in R.parent: continue
            full=[x for x in by if len(set(by[x])&set(A))>=N-1]
            if not full: continue
            comp=len(full)==len(by); past=[(x,q,s) for (ii,rr,o),x,q,s in flat if (ii,rr)<(i,r) and x in R.parent]
            if i>0: past=[(x,q,s) for (ii,rr,o),x,q,s in flat if (ii,rr)<(i,r) and rr<r and x in R.parent]
            rows=sorted(A)
            for K in KS[g]:
                acc=defaultdict(list)
                for _ in range(10 if g!="rules" else 5):
                    rng.shuffle(rows); k=set(rows[:K]); j=rows[K:]
                    D={x:np.array([by[x][q]-A[q] for q in k if q in by[x]]) for x in full}
                    top=max(D,key=lambda x:D[x].mean()); d=D[top]; w,l=int((d>0).sum()),int((d<0).sum())
                    J=lambda x:0. if x is None else np.mean([by[x][q]-A[q] for q in j if q in by[x]])
                    ok=d.mean()>0 and w>l; p=sum(comb(w+l,u) for u in range(w,w+l+1))/2**(w+l)
                    now=[(ad,q,A[q]) for q in k]+[(x,q,s) for x in by for q,s in by[x].items() if q in k]
                    old=[c for c in past if c[1] not in set(j)]
                    res={"never":None,"today":top if ok else None,"always the round's leader":top,"margin: 2 net wins":top if ok and w-l>=2 else None,"margin: 3 net wins":top if ok and w-l>=3 else None,
                         "sign test p<.15":top if p<.15 else None,"sign test p<.075 (the L4 sets' crown)":top if p<.075 else None}
                    ords=[x for x in R.order if x in by or x==ad or any(x==c[0] for c in old)]
                    # keep ancestors so that the tree stays whole
                    keep=set(ords)
                    for x in list(keep):
                        while R.parent.get(x): x=R.parent[x]; keep.add(x)
                    ords=[x for x in R.order if x in keep]
                    for nm,E in (("round's rows",now),("all rows so far",now+old)):
                        P,V,_=post(E,R.parent,ords,sr,se,t,m); ix={x:n for n,x in enumerate(ords)}
                        b=max(full,key=P.get); z=(P[b]-P[ad])/np.sqrt(V[ix[b],ix[b]]+V[ix[ad],ix[ad]]-2*V[ix[b],ix[ad]])
                        res[f"shrunk ({nm}), mean above"]=b if z>0 else None
                        res[f"shrunk ({nm}), P>.7"]=b if Phi(z)>.7 else None
                        res[f"shrunk ({nm}), P>.85"]=b if Phi(z)>.85 else None
                    for n,x in res.items(): acc[n].append((J(x),x is not None))
                    s=rows[K:]; h=len(s)//2; b=max(full,key=lambda x:np.mean([by[x].get(q,0) for q in s[:h]]+[by[x].get(q,0) for q in k])); 
                    jj=lambda x:np.mean([by[x][q]-A[q] for q in s[h:] if q in by[x]] or [0]); acc["(today's rule, half the judge's rows more)"].append((jj(b) if np.mean([by[b].get(q,0)-A[q] for q in s[:h]+list(k)])>0 else 0,True))
                out.append((R.ds,K,comp,r,{n:np.mean(v,0) for n,v in acc.items()}))
    return out
if __name__=="__main__":
    J=[(g,e) for g,x in GROUPS.items() for e in x]
    J.sort(key=lambda j:j[0]!="public")
    with Pool(4) as p: Z=p.map(work,J,chunksize=1)
    import pickle; pickle.dump((J,Z),open("/tmp/crown.pkl","wb"))
