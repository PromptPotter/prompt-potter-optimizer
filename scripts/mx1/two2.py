"""A further look at the best two (and the standing one) by its size, on the g_ sets from 20 rows, the public round's size; answers counted."""
from common2 import *
def work(a):
    g,e=a; out=[]; rng=np.random.default_rng(2); K=20
    for R in prep(e):
        for i,r,ad,l,z in R.rounds:
            A=R.ev.get((ad,"adopted",i,r),{})
            if not r or len(A)<75: continue
            by={x:c for (x,ro,ii,rr),c in R.ev.items() if ro=="panel" and (ii,rr)==(i,r) and x!=ad and len(set(c)&set(A))>=len(A)-1}
            if len(by)<2: continue
            q=sorted(A); acc=defaultdict(list)
            for _ in range(20):
                rng.shuffle(q); M=lambda x,rows:np.mean([by[x][y]-A[y] for y in rows if y in by[x]]); k,j=q[:K],q[K+20:]
                top=sorted(by,key=lambda x:-M(x,k)); now=M(top[0],j) if M(top[0],k)>0 else 0
                gap=M(top[0],k)-M(top[1],k)
                for X in (5,10,20):
                    s=k+q[K:K+X]; b=max(top[:2],key=lambda x:M(x,s)); v=(M(b,j) if M(b,s)>0 else 0)-now
                    acc[f"best two + standing, {X} rows ({3*X} answers)"].append(v)
                    acc[f"the same, only where the two are within 2 rows"].append(v if gap<=.1 and X==10 else 0) if X==10 else None
                    acc[f"every survivor + standing, {X} rows"].append((lambda b:(M(b,j) if M(b,s)>0 else 0)-now)(max(by,key=lambda x:M(x,s))))
            out.append((R.ds,{k:np.mean(v) for k,v in acc.items()}))
    return out
if __name__=="__main__":
    for g,w in par(work,("rules",)).items(): table(f"{g}, points a round against today",w)
