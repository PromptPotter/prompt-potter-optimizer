from common import *
k=table("calls"); r=table("runs"); k=k.merge(r[["cycle","campaign","dataset","optimizer_model"]],on="cycle"); 
PI={"mini":(.12,.55),"deep":(.02,.1),"z-ai":(.017,.184)}
k["ci"]=k.tok_in*k.optimizer_model.str[:4].map(lambda m:PI[m][0]); k["co"]=k.tok_out*k.optimizer_model.str[:4].map(lambda m:PI[m][1])
k=k[k.node.isin(["l1_critique","l1_generate","l2_context"])]
g=k.groupby(["exp","node"])[["tok_in","tok_out","ci","co","usd"]].agg("sum"); g["tokens in share"]=g.tok_in/(g.tok_in+g.tok_out); g["cost in share"]=g.ci/(g.ci+g.co); print(g[["tokens in share","cost in share"]].round(2).unstack())
print(k.groupby("node").tok_in.quantile([0,.05,.5,.95]).unstack())
# the smallest input over datasets = the most the fixed text can be
print(k.groupby(["exp","node"]).tok_in.min().unstack())
print("input growth by round"); print(k[k.exp.isin(["p_ship","p_ds"])].groupby(["exp","node","round"]).tok_in.mean().unstack().round(0))
