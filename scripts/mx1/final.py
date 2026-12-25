"""Which prompt is handed over. Options: the start and every prompt ever crowned (all cycles). Evidence: every search cell on rows the judge does not hold.
Judge: public/small = the start's 20 rows each of them was asked (role overlap); rules = the 150 hidden rows each of them was asked."""
from multiprocessing import Pool
from fit import *
PAR={"public":(.30,.36,.08,-.02),"small":(.30,.36,.10,.04),"rules":(.33,.30,.17,-.01)}
def one(a):
    g,e=a; out=[]
    for R in prep(e):
        crowned=[]; 
        for i,r,ad,lead,end in R.rounds:
            if r and end in("crowned","reelected") and lead not in crowned: crowned.append(lead)
        org=R.rounds[0][3]; done=[l for i,r,ad,l,z in R.rounds if r and z in("crowned","reelected")]; last=done[-1] if done else org
        opts=[org]+[c for c in crowned if c in R.parent and c!=org]
        cells={}
        for (x,ro,i,r),c in R.ev.items():
            if ro=="verify": continue
            for q,s in c.items(): cells[x,q]=s
        if g=="rules": J={o:R.bench.get(o,{}) for o in opts}; opts=[o for o in opts if len(J[o])>=100]
        else:
            S=set.intersection(*[set(q for (x,ro,i,r),c in R.ev.items() if x==o and ro in("overlap","origin") for q in c) for o in opts])
            # overlap buys only the panel cells the walks lacked: complete each from any of its cells
            org_rows={q for (x,ro,i,r),c in R.ev.items() if x==org and ro=="origin" for q in c}
            S={q for q in org_rows if all((o,q) in cells for o in opts)}
            J={o:{q:cells[o,q] for q in S} for o in opts}
        if last==org or last not in opts or len(opts)<2: out.append((R.ds,None,len(opts))); continue
        rows=set.intersection(*[set(j) for j in J.values()])
        if len(rows)<8: out.append((R.ds,None,len(opts))); continue
        E=[(x,q,s) for (x,q),s in cells.items() if q not in rows and x in R.parent]
        jd={o:np.mean([J[o][q] for q in rows]) for o in opts}
        raw={o:np.mean([s for x,q,s in E if x==o] or [0]) for o in opts}
        # what the last crowns saw: panel lift chain is 'last'. paired against the start on shared rows
        ev={}; [ev.setdefault(x,{}).__setitem__(q,s) for x,q,s in E]
        sr,se,t,m=PAR[g]; P,V,_=post(E,R.parent,R.order,sr,se,t,m); ix={o:R.order.index(o) for o in opts}
        F,_,_=post(E,{},R.order,sr,se,t,0)
        pw=lambda a,b:(P[a]-P[b])/np.sqrt(max(1e-9,V[ix[a],ix[a]]+V[ix[b],ix[b]]-2*V[ix[a],ix[b]]))
        best=max(opts,key=P.get); pick={"start":org,"last crowned (today)":last,"best raw mean":max(opts,key=raw.get),"row-adjusted, no shrink":max(opts,key=F.get),
          "posterior mean":best,"posterior, only if z>0.5":best if pw(best,last)>.5 else last,"posterior, only if z>1":best if pw(best,last)>1 else last,
          "last, else start if below it":last if P[last]>=P[org] else org,
          "one before last":(opts[-2] if opts[-1]==last else opts[-1])}
        rng=np.random.default_rng(0); rr=sorted(rows); o_=[];
        for _ in range(60):
            rng.shuffle(rr); h=len(rr)//2; b=max(opts,key=lambda o:np.mean([J[o][q] for q in rr[:h]])); o_.append(np.mean([J[b][q] for q in rr[h:]])-np.mean([J[last][q] for q in rr[h:]]))
        out.append((R.ds,{k:(jd[v]-jd[last],v!=last) for k,v in pick.items()}|{"best on half the judge's rows":(np.mean(o_),True)}|{"_loss":(jd[last]<jd[org],False)},len(opts)))
    return out
if __name__=="__main__":
    J=[(g,e) for g,x in GROUPS.items() for e in x]
    with Pool(4) as p: Z=p.map(one,J)
    for g in GROUPS:
        W=[w for (gg,e),z in zip(J,Z) if gg==g for w in z]; ok=[w for w in W if w[1]]
        print(f"\n{g}: runs {len(W)}, with a choice {len(ok)}, options {np.mean([w[2] for w in ok]):.1f}, last reads below the start in {np.mean([w[1]['_loss'][0] for w in ok]):.2f}")
        for k in ok[0][1]:
            if k[0]=="_": continue
            r=[]
            for hf in (0,1,None):
                v={}; [v.setdefault(w[0],[]).append(100*w[1][k][0]) for w in ok if hf is None or half(w[0])==hf]; r.append(boot(v))
            print(f"  {k:32} first half {r[0][0]:+5.1f}±{r[0][1]:.1f}  second {r[1][0]:+5.1f}±{r[1][1]:.1f}  all {r[2][0]:+5.1f}±{r[2][1]:.1f}  changes {np.mean([w[1][k][1] for w in ok]):.2f}")
