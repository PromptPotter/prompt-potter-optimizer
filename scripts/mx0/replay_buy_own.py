"""replay_buy with the own sets apart: the d_ runs ran today's crown, the g_ runs a stricter one (about z >= 1.9)."""
from replay_buy import *
print("sets in the hunt / confirm half:", {g: [len({R.set for e in GROUPS[g] for R in RUNS[e] if half(R.set) == h}) for h in (0, 1)] for g in ("own small (d)", "own rule (g)")})
for m in (20, 40):
    for g in ("own small (d)", "own rule (g)"):
        rs = [R for e in GROUPS[g] for R in RUNS[e]]
        print(f"  3 best x {m} new rows, re-reads dropped, {g:14}" + " ".join(fmt(by_set([R for R in rs if h is None or half(R.set) == h], lambda R: buy(R, 3, m, False))) for h in (0, 1, None)), flush=True)
