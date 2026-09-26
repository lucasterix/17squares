# feas_float.py -- g8: FLOAT exploration of tile-set feasibility.
# A tile set S (cells (a,b) of the unit grid, tile = [a,a+1]x[b,b+1] in units of h) is feasible at
# threshold rho = 1/h iff there are points p_c in the closed tiles with |p_c - p_d| >= rho for c != d.
# We maximise t = min pairwise distance (SLSQP, multistart).  FLOAT only: used to pick candidates.
import numpy as np, itertools, math
from scipy.optimize import minimize

def maxmin(cells, starts=20, seed=0):
    cells = list(cells)
    k = len(cells)
    if k <= 1:
        return 1e9, None
    rng = np.random.default_rng(seed)
    lo = np.array([[a, b] for a, b in cells], float).ravel()
    hi = lo + 1.0
    pairs = [(i, j) for i in range(k) for j in range(i + 1, k)]
    I = np.array([p[0] for p in pairs]); J = np.array([p[1] for p in pairs])
    def cons(z):
        P = z[:-1].reshape(k, 2); t = z[-1]
        d = P[I] - P[J]
        return (d * d).sum(1) - t * t
    def jac(z):
        P = z[:-1].reshape(k, 2); t = z[-1]
        d = P[I] - P[J]
        Jm = np.zeros((len(pairs), 2 * k + 1))
        for r, (i, j) in enumerate(pairs):
            Jm[r, 2 * i:2 * i + 2] = 2 * d[r]
            Jm[r, 2 * j:2 * j + 2] = -2 * d[r]
        Jm[:, -1] = -2 * t
        return Jm
    best, bestP = -1, None
    bounds = [(l, h) for l, h in zip(lo, hi)] + [(0, 10)]
    for s in range(starts):
        # corner-biased starts
        x0 = lo + rng.choice([0.0, 0.5, 1.0], size=lo.shape) * (1 if s % 2 == 0 else 0) + (rng.random(lo.shape) if s % 2 else 0)
        x0 = np.clip(x0, lo, hi)
        P0 = x0.reshape(k, 2)
        d0 = P0[I] - P0[J]
        t0 = math.sqrt(max(1e-9, (d0 * d0).sum(1).min()))
        z0 = np.concatenate([x0, [t0]])
        try:
            r = minimize(lambda z: -z[-1], z0, jac=lambda z: np.concatenate([np.zeros(2 * k), [-1.0]]),
                         bounds=bounds, constraints=[dict(type='ineq', fun=cons, jac=jac)],
                         method='SLSQP', options=dict(maxiter=300, ftol=1e-12))
            z = np.clip(r.x, [b[0] for b in bounds], [b[1] for b in bounds])
        except Exception:
            continue
        P = z[:-1].reshape(k, 2)
        d = P[I] - P[J]
        t = math.sqrt((d * d).sum(1).min())
        if t > best:
            best, bestP = t, P.copy()
    return best, bestP
