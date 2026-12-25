"""When does another round no longer pay? Stop rules on the real paths. A rule sees only readings of rounds already closed; its cost is read on
answers it did not see (hidden rows on the `g_*` sets; the origin's rows asked again elsewhere). python run_stop.py [half]"""
import sys
import numpy as np
from common import HIDDEN, HOUSE, boot, half
from runs import paths

h = int(sys.argv[1]) if len(sys.argv) > 1 else None


def holds(S, r):
    n = 0
    while r - n >= 1 and S[r - n]["ending"] != "crowned":
        n += 1
    return n


RULES = {f"after round {k}": (lambda S, r, k=k: r >= k) for k in (1, 2, 3, 4)}
RULES |= {f"{k} round(s) in a row without a crown": (lambda S, r, k=k: holds(S, r) >= k) for k in (1, 2)}
RULES |= {f"adopted read >= {x}": (lambda S, r, x=x: S[r]["adopted"] >= x) for x in (0.8, 0.9, 0.95, 1.0)}
RULES |= {f"crown read (adopted + lift) >= {x}": (lambda S, r, x=x: S[r]["adopted"] + S[r]["lift"] >= x) for x in (0.85, 0.9, 0.95, 1.0)}
RULES |= {f"last lift < {x}": (lambda S, r, x=x: S[r]["lift"] < x) for x in (0.06, 0.11)}
RULES |= {f"no crown, or crown read >= {x}": (lambda S, r, x=x: holds(S, r) >= 1 or S[r]["adopted"] + S[r]["lift"] >= x) for x in (0.9, 0.95)}
RULES |= {f"2 without a crown, or crown read >= {x}": (lambda S, r, x=x: holds(S, r) >= 2 or S[r]["adopted"] + S[r]["lift"] >= x) for x in (0.9, 0.95)}
RULES |= {"no arm beat it on >= 0.95 adopted": (lambda S, r: S[r]["adopted"] >= 0.95 and S[r]["ending"] != "crowned")}


def table(name, exps, key):
    P = [p for e in exps for p in paths(e)]
    P = [p for p in P if len(p["steps"]) > 1 and (h is None or half(p["dataset"]) == h)]
    val = lambda p, r: 100 * (p["steps"][r]["hidden"] - p["origin"]) if key == "hidden" else 100 * p["steps"][r]["over"]
    P = [p for p in P if all(np.isfinite(val(p, r)) for r in range(len(p["steps"])))]
    ds = np.array([p["dataset"] for p in P])
    end = np.array([val(p, len(p["steps"]) - 1) for p in P])
    tot = np.array([sum(s["cents"] for s in p["steps"]) for p in P])
    print(f"\n{name} half {h}: runs {len(P)}, sets {len(set(ds))}, end {boot(end, ds)[0]:+.1f}, cents {tot.mean():.2f}")
    print(f"  {'stop':42} points lost        cents saved%  runs stopped early  points lost per cent saved")
    for rule, f in RULES.items():
        lost, saved, early = [], [], []
        for p, e in zip(P, end):
            S = p["steps"]
            at = next((r for r in range(1, len(S)) if f(S, r)), len(S) - 1)
            lost.append(e - val(p, at)); early.append(at < len(S) - 1)
            saved.append(sum(s["cents"] for s in S[at + 1:]))
        m, e = boot(lost, ds)
        sv = np.mean(saved)
        print(f"  {rule:42} {m:+5.1f} +- {e:.1f}     {100 * sv / tot.mean():5.1f}        {np.mean(early):.2f}      {m / sv if sv > 1e-6 else float('nan'):8.1f}")


table("hidden (unwritten rules)", HIDDEN, "hidden")
table("house", HOUSE, "over") if h != 1 else None  # one set on that half
table("public ds+K", ("p_ds", "p_K"), "over")
