"""Two prompts carried on: the round's two best are both asked further rows before one of them (or the standing one) stands."""
from common2 import *
def work(a):
    g,e=a; out=[]; rng=np.random.default_rng(2)
    K,X=(20,20) if g=="rules" else (10,5)
    for R in prep(e):
        for i,r,ad,l,z in R.rounds:
            A=R.ev.get((ad,"adopted",i,r),{})
            if not r or len(A)<(75 if g=="rules" else 18): continue
            by={x:c for (x,ro,ii,rr),c in R.ev.items() if ro=="panel" and (ii,rr)==(i,r) and x!=ad and len(set(c)&set(A))>=len(A)-1}
            if len(by)<2: continue
            q=sorted(A); acc=defaultdict(list)
            for _ in range(12):
                rng.shuffle(q); M=lambda x,rows:np.mean([by[x][y]-A[y] for y in rows if y in by[x]]); k,x_,j=q[:K],q[K:K+X],q[K+X:]
                top=sorted(by,key=lambda x:-M(x,k)); now=M(top[0],j) if M(top[0],k)>0 else 0
                b=max(top[:2],key=lambda x:M(x,k+x_)); acc["two carried on, one more look"].append((M(b,j) if M(b,k+x_)>0 else 0)-now)
                acc["one carried on, one more look"].append((M(top[0],j) if M(top[0],k+x_)>0 else 0)-now)
                b=max(by,key=lambda x:M(x,k+x_)); acc["all asked the further rows"].append((M(b,j) if M(b,k+x_)>0 else 0)-now)
            out.append((R.ds,{k:np.mean(v) for k,v in acc.items()}))
    return out
if __name__=="__main__":
    for g,w in par(work).items(): table(f"{g}, points a round against today",w)
