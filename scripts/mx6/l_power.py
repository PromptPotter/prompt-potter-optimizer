"""Spread of the end price and end points between two runs of one set and variant: sizes the paid test."""
import pandas as pd, numpy as np
f=pd.read_pickle("ends.pkl"); f["l"]=np.log(f.u1)
for e in (["g_la","g_lb","g_lc","g_ld","g_ca","g_cb","g_cc","g_cd"],["p_ship","p_ds","p_K"]):
    g=f[f.exp.isin(e)].copy(); g["b"]=g.dataset.str.replace(r"-s\d+$","",regex=True); k=g.groupby(["exp","b"]); n=k.l.transform("size")
    sd=lambda c:np.sqrt(((g[c]-k[c].transform("mean"))**2).sum()/(len(g)-k.ngroups))
    s=sd("l"); print(e[0][0],"sd of log end price %.2f, of end points %.1f"%(s,100*sd("s1")),"runs an arm to see x%% at 2 errors:",{x:int(np.ceil(2*(2*s/np.log(1/(1-x/100)))**2)) for x in (12,17,25)})
