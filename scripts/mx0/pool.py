"""All a run's answers at once: level of every prompt with row difficulty taken out, a child drawn towards its parent (BLUP)."""
import numpy as np
def pooled(Y, par, tau=.08, drop=.03, row=.08, noise=.14):
    """Y prompts x rows (nan = not asked), par[i] = index of the parent or -1. -> posterior mean level of every prompt.
    y = level + row effect N(0,row) + N(0,noise); level(child) = level(parent) - drop + N(0,tau^2)"""
    M = ~np.isnan(Y); Z = np.where(M, Y, 0.0) - np.where(M, .5, 0); M = M.astype(float); n = M.sum(0); rho = row / noise; w = rho / (1 + n * rho)
    Q = (np.diag(M.sum(1)) - (M * w) @ M.T) / noise; b = (Z.sum(1) - M @ (w * Z.sum(0))) / noise
    k = 1 / tau ** 2
    for i, p in enumerate(par):
        if p < 0: Q[i, i] += 1 / .25
        else:
            Q[i, i] += k; Q[p, p] += k; Q[i, p] -= k; Q[p, i] -= k; b[i] -= k * drop; b[p] += k * drop
    return .5 + np.linalg.solve(Q, b)
