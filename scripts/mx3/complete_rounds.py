"""The stop rules on the complete rounds alone: no model, the rows' order drawn afresh. Lift is read on the round's own rows, so it is the
loss against the unraced crown that counts. These are rounds where nothing looked lost: the hardest case for a race."""
import sys
import numpy as np
from common import base, boot, round_table
from race import rules
for gs in sys.argv[1:]:
    names, L, C, F, ds = None, {}, {}, 0, []
    for g in gs.split("+"):
        n = 80 if g == "hidden" else 20
        rs = [r for r in round_table(g) if len(r.rows) == n and np.isfinite(r.score).all()]
        A = max(len(r.arms) for r in rs)
        rng = np.random.default_rng(0)
        Y, M, T = [], [], []
        for r in rs:
            s = np.vstack([r.score[-1:], r.score[:-1]])
            for _ in range(12):
                y = np.zeros((A, n), np.int8); y[: len(s)] = s[:, rng.permutation(n)]
                Y.append(y); M.append(np.arange(A) < len(s)); T.append(np.r_[s.mean(1), np.zeros(A - len(s))]); ds.append(base(r.dataset))
        W = dict(Y=np.array(Y), M=np.array(M), n=n, A=A)
        T, i = np.array(T), np.arange(len(Y))
        for name, rule in rules(n, A).items():
            if name.startswith(("halving", "e-value", "catch up the")):
                continue
            c, asked = rule(W)
            L.setdefault(name, []).append(T[i, c] - T[:, 0]); C.setdefault(name, []).append(asked[:, 1:].sum(1) / (W["M"][:, 1:].sum(1) * n))
    ds = np.array(ds)
    print(f"\n{gs}: complete rounds {len(ds) // 12}, sets {len(set(ds))}")
    ref = np.concatenate(L["no race"])
    for name in L:
        d, e = boot(100 * (np.concatenate(L[name]) - ref), ds)
        print(f"  {name:32} loss to unraced {d:+.2f} +- {e:.2f}  cells {100 * np.concatenate(C[name]).mean():.0f}%")
