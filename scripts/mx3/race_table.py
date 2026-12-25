"""Prints the race replays: true lift a round, error over datasets of the difference to the shipped race, cells and cents."""
import pickle
import sys
import numpy as np
from common import boot, half

ONLY = ("no race", "today", "catch up 0.", "failures first 0.0", "failures first 0.1", "PERFECT", "halving {8: 2}")


def show(groups, h=None, only=None):
    P = [pickle.load(open(f"/tmp/mx3_race_{g}.pkl", "rb")) for g in groups]
    ds = np.array([m[2] for p in P for m in p["meta"]])
    keep = np.ones(len(ds), bool) if h is None else np.array([half(d) == h for d in ds])
    names = [n for n in P[0]["res"] if all(n in p["res"] for p in P)]
    only = ONLY if h is not None else only
    col = lambda n, k: np.concatenate([p["res"][n][k] for p in P])[keep]
    full = np.concatenate([p["full"] for p in P])[keep]
    s = "today p_best 0.05 (shipped)"
    ref, best, cref = col(s, "lift"), col("no race", "crown"), col(s, "cents")
    print(f"\n== {'+'.join(groups)} half {h}: worlds {keep.sum()}, sets {len(set(ds[keep]))}")
    print(f"{'rule':34} lift/round  diff to shipped     cells%  cents% of shipped  crowned  same crown as unraced")
    for n in names:
        if only and not any(o in n for o in only):
            continue
        l = col(n, "lift")
        m, _ = boot(l * 100, ds[keep]); d, e = boot((l - ref) * 100, ds[keep])
        c = np.array([col(n, "cents")[ds[keep] == x].sum() / cref[ds[keep] == x].sum() for x in np.unique(ds[keep])]).mean()
        print(f"{n:34} {m:6.2f}   {d:+.2f} +- {e:.2f}   {100 * col(n, 'cells').sum() / full.sum():6.1f}  {100 * c:6.1f}   {100 * (col(n, 'crown') > 0).mean():6.1f}  {100 * (col(n, 'crown') == best).mean():6.1f}")

if __name__ == "__main__":
    h = None if sys.argv[1] == "all" else int(sys.argv[1])
    for g in sys.argv[2:]:
        show(g.split("+"), h)
