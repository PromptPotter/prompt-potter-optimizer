"""What each round added, and what it cost: by round, group, worth read on answers no choice saw."""
import numpy as np
from common import HIDDEN, HOUSE, boot
from runs import paths
for name, exps in {"public ds+K": ("p_ds", "p_K"), "public ship, unrestarted": ("p_ship",), "old": ("p_old",), "house": HOUSE, "hidden": HIDDEN}.items():
    P = [p for e in exps for p in paths(e)]
    key = "hidden" if name == "hidden" else "over"
    print(f"\n{name}: runs {len(P)}, sets {len({p['dataset'] for p in P})}, worth = {'hidden rows' if key == 'hidden' else 'origin rows asked again'}")
    last = [(p["steps"][-1], p) for p in P]
    b = [(100 * (s["hidden"] - p["origin"]), 100 * s["over"], p["dataset"]) for s, p in last if s["hidden"] is not None and p["origin"] is not None]
    print("  end of run, hidden rows %+.1f +- %.1f" % boot([x[0] for x in b], [x[2] for x in b]), "| origin rows %+.1f +- %.1f" % boot([x[1] for x in b], [x[2] for x in b]))
    for r in range(0, 6):
        S = [(p["steps"][r], p["steps"][r - 1] if r else None, p["dataset"], p) for p in P if len(p["steps"]) > r]
        if not S:
            continue
        val = lambda s, p: 100 * (s["hidden"] - p["origin"]) if key == "hidden" and s["hidden"] is not None and p["origin"] is not None else 100 * s["over"] if key == "over" else np.nan
        v = [val(s, p) for s, _, _, p in S]
        gain = [val(s, p) - val(q, p) if q else 0.0 for s, q, _, p in S]
        ok = np.isfinite(gain)
        ds = np.array([d for _, _, d, _ in S])
        m, e = boot(np.array(gain)[ok], ds[ok])
        c = [s["cents"] for s, *_ in S]
        print(f"  round {r}: runs {len(S):3} (read {ok.sum()}) worth so far {boot(np.array(v)[ok], ds[ok])[0]:+5.1f}  added {m:+5.1f} +- {e:.1f}  cents {np.mean(c):.3f} (overlap {np.mean([s['overlap_cents'] for s, *_ in S]):.3f})  crowned {np.mean([s['ending'] == 'crowned' for s, *_ in S]):.2f}")
