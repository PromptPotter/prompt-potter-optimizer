"""How far input could be shared between the calls of one run, and what else drives it."""
from common import *
k=table("calls"); r=table("runs"); k=k.merge(r[["cycle","campaign","dataset"]],on="cycle"); k["ds"]=k.dataset.map(base)
k=k[k.node.isin(["l1_critique","l1_generate"])&(k.tok_in>0)]
for e in ("p_ship","p_ds","d_ship","g_sa","g_ca"):
    for n in ("l1_critique","l1_generate"):
        g=k[(k.exp==e)&(k.node==n)]; print(e,n,"calls a run %.2f"%(len(g)/g.campaign.nunique()),"mean in %.0f"%g.tok_in.mean(),"min in %.0f"%g.tok_in.min())
