"""Fixed-level elastic band between two labelled packings A, B (FLOAT mountain-pass estimates).

At container side lam, images X_1..X_{K-1} (X_0 = A, X_K = B fixed) minimise
    Phi = mu * [ sum_k E(X_k; lam) + sum_k sum_{s=1/4,1/2,3/4} E((1-s) X_k + s X_{k+1}; lam) ] + sum_k |X_{k+1} - X_k|^2
(E = C's octagon penetration + wall energy, exact for unit squares).  Phi = springs only  <=>  every image and every
segment midpoint is a packing in [0, lam]^2.  Descending continuation in lam from a feasible band gives an upper
estimate of the mountain-pass level between A and B (for this labelling); the highest image is the saddle estimate.
"""
import math
import numpy as np
from numba import njit
from scipy.optimize import minimize
from c_core import efg, lbfgs

n = 17
N3 = 3 * n


@njit(cache=True)
def band_fg(Z, K, lam, mu, A, B, G):
    """Z = interior images flattened ((K-1)*3n).  Returns Phi and fills G."""
    for q in range(G.shape[0]):
        G[q] = 0.0
    g = np.empty(N3)
    Xk = np.empty(N3)
    Xn = np.empty(N3)
    M = np.empty(N3)
    f = 0.0
    for k in range(K):
        # segment k: X_k -> X_{k+1}
        for q in range(N3):
            Xk[q] = A[q] if k == 0 else Z[(k - 1) * N3 + q]
            Xn[q] = B[q] if k == K - 1 else Z[k * N3 + q]
        # spring
        for q in range(N3):
            d = Xn[q] - Xk[q]
            f += d * d
            if k > 0:
                G[(k - 1) * N3 + q] -= 2.0 * d
            if k < K - 1:
                G[k * N3 + q] += 2.0 * d
        # interior sample energies at s = 1/4, 1/2, 3/4 of the segment
        for si in range(1, 4):
            sa = si * 0.25
            for q in range(N3):
                M[q] = (1.0 - sa) * Xk[q] + sa * Xn[q]
            e = efg(M, n, lam, 0, 1.0, g)
            if e > 0.0:
                f += mu * e
                for q in range(N3):
                    if k > 0:
                        G[(k - 1) * N3 + q] += (1.0 - sa) * mu * g[q]
                    if k < K - 1:
                        G[k * N3 + q] += sa * mu * g[q]
        # image energy (interior images only)
        if k < K - 1:
            e = efg(Xn, n, lam, 0, 1.0, g)
            if e > 0.0:
                f += mu * e
                for q in range(N3):
                    G[k * N3 + q] += mu * g[q]
    return f


@njit(cache=True)
def band_E(Z, K, lam, A, B, nsub):
    """max over images and nsub interpolation points per segment of the overlap energy E; and max image side."""
    g = np.empty(N3)
    Xk = np.empty(N3)
    Xn = np.empty(N3)
    P = np.empty(N3)
    emax = 0.0
    for k in range(K):
        for q in range(N3):
            Xk[q] = A[q] if k == 0 else Z[(k - 1) * N3 + q]
            Xn[q] = B[q] if k == K - 1 else Z[k * N3 + q]
        for s in range(nsub + 1):
            a = s / nsub
            for q in range(N3):
                P[q] = (1 - a) * Xk[q] + a * Xn[q]
            e = efg(P, n, lam, 0, 1.0, g)
            if e > emax:
                emax = e
    return emax


def sides(Z, K, A, B):
    """bbox side of every image (0..K)."""
    ims = [A] + [Z[k * N3:(k + 1) * N3] for k in range(K - 1)] + [B]
    out = []
    for X in ims:
        t = X[2 * n:3 * n]
        h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
        x, y = X[:n], X[n:2 * n]
        out.append(max((x + h).max() - (x - h).min(), (y + h).max() - (y - h).min()))
    return np.array(out)


def relax(Z, K, lam, mu, A, B, maxiter=20000):
    G = np.empty_like(Z)

    def fg(z):
        f = band_fg(z, K, lam, mu, A, B, G)
        return f, G.copy()
    res = minimize(fg, Z, jac=True, method='L-BFGS-B', options={'maxiter': maxiter, 'maxcor': 20, 'ftol': 1e-16, 'gtol': 1e-12})
    return res.x, res.fun


def interp(A, B, K):
    return np.concatenate([A + (B - A) * (k / K) for k in range(1, K)])


def resample(Z, K, A, B, K2):
    """re-parametrise the polyline by arc length with K2 segments."""
    ims = np.array([A] + [Z[k * N3:(k + 1) * N3] for k in range(K - 1)] + [B])
    seg = np.linalg.norm(np.diff(ims, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    tgt = np.linspace(0, s[-1], K2 + 1)[1:-1]
    out = []
    for t in tgt:
        j = min(np.searchsorted(s, t) - 1, K - 1)
        j = max(j, 0)
        a = (t - s[j]) / max(seg[j], 1e-15)
        out.append(ims[j] + a * (ims[j + 1] - ims[j]))
    return np.concatenate(out)
