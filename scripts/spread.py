"""How much one run differs from the next of the same set, by shape: what a comparison of two optimizers has to see through."""
from search import *
from collections import Counter
g = "rules"; w = make(g, "all", 150)
for s in ([(3, 80)] * 3, [(5, 20)] * 3, [(5, 30)] * 3, [(5, 20)] * 4, [(3, 20)] * 3):
    r = run(w, s, trace=True); v = r["raw"].reshape(w.D, w.n); print(s[0], len(s), f"end {100*v.mean():.1f}, sd between runs of one set {100*v.std(1).mean():.1f}")
for e in PUB[:3]: print(e, sorted(Counter((x["dataset"], x["solver_model"].split("/")[-1]) for x in C.load(e)["runs"] if "llama" not in x["solver_model"]).items()))
