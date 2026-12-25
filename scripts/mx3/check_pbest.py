"""The fast p_best of race.py against the repository's own, on simulated blocks."""
import numpy as np
from promptpotter.application.intelligence.rasch import p_best_shares
from race import p_best, worlds
W = worlds("public", 1)
bad = []
for k in (4, 8, 12, 16):
    Y, M = W["Y"][:120, :, :k], W["M"][:120]
    mine = p_best(Y, M)
    for i in range(len(Y)):
        real = p_best_shares({f"a{a}": {str(j): float(Y[i, a, j]) for j in range(k)} for a in range(Y.shape[1]) if M[i, a]}, k, binary=True)[0]
        for key, v in real.items():
            bad.append((k, mine[i, int(key[1:])], v))
b = np.array(bad)
for k in (4, 8, 12, 16):
    x = b[b[:, 0] == k]
    print(k, "max diff %.3f, mean diff %.4f, cut the same at 0.05: %.4f, cuts %d" % (abs(x[:, 1] - x[:, 2]).max(), abs(x[:, 1] - x[:, 2]).mean(), ((x[:, 1] < .05) == (x[:, 2] < .05)).mean(), (x[:, 2] < .05).sum()))
