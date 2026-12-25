"""A paid last look: the two or three most likely prompts get n more fresh rows each, then the posterior decides. Public and small sets;
the extra rows are half of the judge's rows (10), judged on the other half, averaged over draws. And what the start's guard needs."""
from final import *
def work(a):
    g,e=a; out=[]; sr,se,t,m=PAR[g]
    for R in prep(e):
        done=[l for i,r,ad,l,z in R.rounds if r and z in("crowned","reelected")]
        if not done: continue
        org=R.rounds[0][3]; last=done[-1]; opts=[org]+[c for c in dict.fromkeys(done) if c!=org and c in R.parent]
        cells={(x,q):s for (x,ro,i,r),c in R.ev.items() if ro!="verify" for q,s in c.items()}
        S=sorted({q for (x,ro,i,r),c in R.ev.items() if x==org and ro=="origin" for q in c if all((o,q) in cells for o in opts)})
        if last==org or len(S)<14: continue
        rng=np.random.default_rng(1); acc=defaultdict(list)
        for _ in range(12):
            rng.shuffle(S); X,Jd=set(S[:len(S)//2]),S[len(S)//2:]
            E=[(x,q,s) for (x,q),s in cells.items() if q not in S and x in R.parent]
            P,_,_=post(E,R.parent,R.order,sr,se,t,m); top=sorted(opts,key=P.get)[::-1]
            jd=lambda o:np.mean([cells[o,q] for q in Jd])-np.mean([cells[last,q] for q in Jd])
            acc["no extra"].append((jd(top[0]),0))
            for k in (2,3,9):
                T=top[:k]; P2,_,_=post(E+[(o,q,cells[o,q]) for o in T for q in X],R.parent,R.order,sr,se,t,m); b=max(T,key=P2.get)
                acc[f"top {k if k<9 else 'all'}, {len(X)} rows more"].append((jd(b),len(T)*len(X)))
        out.append((R.ds,{(k.split(",")[0]):np.mean(v,0) for k,v in acc.items()}))
    return out
if __name__=="__main__":
    J=[(g,e) for g in("public","small") for e in GROUPS[g]]
    with Pool(4) as p: Z=p.map(work,J)
    for g in("public","small"):
        W=[w for (gg,e),z in zip(J,Z) if gg==g for w in z]
        for k in W[0][1]:
            r=[]
            for hf in (0,1,None):
                v={}; [v.setdefault(w[0],[]).append(100*w[1][k][0]) for w in W if hf is None or half(w[0])==hf]; r.append("%+.1f±%.1f"%boot(v))
            print(g,k,"halves/all",r,"answers %.0f"%np.mean([w[1][k][1] for w in W]))
