from common import GROUPS, base, half, load
for g, es in GROUPS.items():
    n = sorted({(base(r["dataset"])) for e in es for r in load(e)["runs"]})
    print(g, len(n), [(x, half(x)) for x in n])
