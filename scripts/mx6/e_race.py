"""Stop a dear candidate that is not ahead. At the checkpoint (share f of the round's rows, never under 4) an arm whose price is
r times the adopted prompt's (same rows) and whose lift is <= m is stopped. Saved: what its further rows really cost. Lost: the
crown is taken again without it, elected on 3/4 of the rows and judged on the other 1/4. usage: e_race.py 0|1|all"""
import sys, pickle, os
from common import *
from d_elect import PRICE
def build():
    p=panel(); p["pr"]=(p.tok_in*p.solver_model.str[:4].map(lambda k:PRICE[k][0])+p.tok_out*p.solver_model.str[:4].map(lambda k:PRICE[k][1]))/10
    out=[]
    for (cy,rn),g in p.groupby(["cycle","round"],sort=False):
        ad=g.adopted_before.iloc[0]; arms=[ad]+[a for a in dict.fromkeys(g.arm) if a!=ad]
        W=lambda v:g.pivot(index="arm",columns="row",values=v).loc[arms]
        S=W("score"); o=W("seq").median().argsort().values
        g=g.assign(real=g.usd.where(g.cached==0,0.0)*100)
        out.append(dict(kind=g.kind.iloc[0],ds=g.ds.iloc[0],exp=g.exp.iloc[0],campaign=g.campaign.iloc[0],round=rn,S=S.values[:,o],P=W("pr").values[:,o],O=W("tok_out").values[:,o].astype(float),U=np.nan_to_num(W("real").values[:,o])))
    return out
def stops(S,P,f,r,m,abs_n=4):
    """which arms (over the adopted, arm 0) are stopped and after how many rows of their own."""
    K=S.shape[1]; n=max(abs_n,int(np.ceil(f*K))); st=np.zeros(len(S),bool)
    for a in range(1,len(S)):
        ix=np.where(~np.isnan(S[a])&~np.isnan(S[0]))[0][:n]
        if len(ix)<n: continue
        st[a]=P[a,ix].mean()>=r*P[0,ix].mean() and S[a,ix].mean()-S[0,ix].mean()<=m+1e-9
    return st,n
def crown(S,alive):
    ok=~np.isnan(S).any(1)&alive; ok[0]=True
    D=S-S[0]; l=D.mean(1); can=ok&(np.nan_to_num(l)>1e-9)&((D>0).sum(1)>(D<0).sum(1)); can[0]=False
    return int(np.argmax(np.where(can,np.nan_to_num(l),-9))) if can.any() else 0
RULES=[(f,r,m) for f in (.25,.5) for r in (1.0,1.25,1.5,2,3) for m in (0,-.05)]+[(.25,0,0),(.5,0,0),(.25,1.25,.05),(.5,1.25,.05)]
def run(R,rules=RULES,splits=24):
    out=np.zeros((len(R),len(rules),4)); rng=np.random.default_rng(3)
    for i,x in enumerate(R):
        S,P,U=x["S"],x["P"],x["U"]; K=S.shape[1]; pan=U[1:].sum()
        for t,(f,r,m) in enumerate(rules):
            st,n=stops(S,P,f,r,m); sv=0
            for a in np.where(st)[0]: sv+=U[a,np.where(~np.isnan(S[a]))[0][n:]].sum()
            out[i,t,1]=sv; out[i,t,2]=U.sum(); out[i,t,3]=st.sum()/(len(S)-1)
        if np.isnan(S[0]).any(): continue
        for _ in range(splits):
            j=rng.permutation(K)[:max(1,K//4)]; e=np.setdiff1d(np.arange(K),j); Se,Pe=S[:,e],P[:,e]; w=crown(Se,np.ones(len(S),bool)); 
            if not w: continue
            for t,(f,r,m) in enumerate(rules):
                st,_=stops(Se,Pe,f,r,m)
                if st[w]: out[i,t,0]+=100*(S[crown(Se,~st)][j].mean()-S[w][j].mean())/splits
    return out
if __name__=="__main__":
    R=build(); w=sys.argv[1]; R=[r for r in R if w=="all" or half(r["ds"])==int(w)]
    A=run(R); kd=np.array([r["kind"] for r in R]); ds=np.array([r["ds"] for r in R])
    print("share, price ratio, lift | points a round +-, share of the round's solver cents saved, share of candidates stopped")
    for t,ru in enumerate(RULES):
        s="%-20s"%str(ru)
        for g in ("public","own"):
            h=kd==g; a,ea=boot(A[h,t,0],ds[h]); s+=" | %s %+5.2f+-%.2f  %4.1f%% stop %.2f"%(g[:3],a,ea,100*A[h,t,1].sum()/A[h,t,2].sum(),A[h,t,3].mean())
        print(s)
