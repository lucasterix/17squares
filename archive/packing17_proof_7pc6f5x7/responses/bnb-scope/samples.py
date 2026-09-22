#!/usr/bin/env python
"""Sample configurations for the depth-D exclusion probe.

  hardcore : uniform on the residual relaxation R = {centres in [1/2,L-1/2]^2,
             pairwise centre distances >= 1}, angles uniform in tau.  R contains
             every admissible packing (Lemmas CONT and DIST).
  near     : locally overlap-minimal configurations at side L (heuristic local
             optimisation of the exact separation slacks).  These are the HARD
             configurations: the ones a lower-bound proof must actually exclude.
"""
import sys, math
import numpy as np
from scipy.optimize import minimize

def pair_slacks(X, n):
    """vectorised max-over-8 separation slack for every pair; X = (x,y,t) flat"""
    x = X[:n]; y = X[n:2*n]; t = X[2*n:]
    C = 1 - t*t; S = 2*t; D = 1 + t*t
    dx = x[None, :] - x[:, None]; dy = y[None, :] - y[:, None]
    P = 1 + t[:, None]*t[None, :]
    Q = np.abs(t[None, :] - t[:, None])
    rhs = P*(P+Q)
    f = []
    f.append((C[:, None]*dx + S[:, None]*dy) * D[None, :])
    f.append((-S[:, None]*dx + C[:, None]*dy) * D[None, :])
    f.append(-(C[None, :]*dx + S[None, :]*dy) * D[:, None])
    f.append(-(-S[None, :]*dx + C[None, :]*dy) * D[:, None])
    best = None
    for a in f:
        for e in (1.0, -1.0):
            v = e*a - rhs
            best = v if best is None else np.maximum(best, v)
    return best

def penalty(X, n, L):
    x = X[:n]; y = X[n:2*n]; t = X[2*n:]
    w = (1 + 2*t - t*t)/(1 + t*t)
    s = pair_slacks(X, n)
    iu = np.triu_indices(n, 1)
    ov = np.minimum(s[iu], 0.0)
    pen = (ov**2).sum()
    for a in (w/2 - x, x - (L - w/2), w/2 - y, y - (L - w/2)):
        pen += (np.maximum(a, 0.0)**2).sum()
    pen += (np.maximum(-t, 0)**2).sum() + (np.maximum(t-1, 0)**2).sum()
    return pen

def near_packings(n, L, ntries, seed=0):
    rng = np.random.default_rng(seed)
    out = []
    best = 1e18
    for k in range(ntries):
        X0 = np.concatenate([rng.uniform(0.5, L-0.5, n), rng.uniform(0.5, L-0.5, n),
                             rng.uniform(0, 1, n)])
        r = minimize(penalty, X0, args=(n, L), method="L-BFGS-B",
                     bounds=[(0, L)]*(2*n) + [(0, 1)]*n,
                     options=dict(maxiter=4000, maxfun=40000, ftol=1e-18, gtol=1e-14))
        X = r.x
        p = penalty(X, n, L)
        out.append((p, X.copy()))
        best = min(best, p)
    out.sort(key=lambda z: z[0])
    return out, best

def hardcore(n, L, m, seed=0):
    rng = np.random.default_rng(seed)
    side = L - 1.0
    got = []
    tries = 0
    while len(got) < m and tries < 40_000_000:
        b = 200000
        tries += b
        p = rng.random((b, n, 2))*side + 0.5
        d2 = ((p[:, :, None, :] - p[:, None, :, :])**2).sum(-1)
        iu = np.triu_indices(n, 1)
        ok = (d2[:, iu[0], iu[1]] >= 1.0).all(axis=1)
        for cfg in p[ok]:
            got.append(cfg)
            if len(got) >= m: break
    tau = rng.random((len(got), n))
    return got, tau, tries

def hardcore_mcmc(n, L, m, seed=0, burn=200000, gap=2000, step=0.25):
    """uniform sampling of R by hard-core Metropolis (the rejection rate of naive
       sampling is ~1e-40, so MCMC is required)."""
    rng = np.random.default_rng(seed)
    side = L - 1.0
    # start: maximise the min pairwise distance from a random start
    from scipy.optimize import minimize as mz
    def negmin(z):
        p = z.reshape(n, 2)
        d2 = ((p[:, None, :] - p[None, :, :])**2).sum(-1)
        iu = np.triu_indices(n, 1)
        return -np.sqrt(d2[iu].min())
    best = None
    for _ in range(40):
        z0 = rng.random(2*n)*side
        r = mz(negmin, z0, method="Nelder-Mead", options=dict(maxiter=20000, maxfev=40000, fatol=1e-12, xatol=1e-10))
        if best is None or r.fun < best.fun: best = r
    p = best.x.reshape(n, 2).copy()
    dmin = -best.fun
    if dmin < 1.0:
        return None, dmin, 0
    out = []
    acc = 0; tot = 0
    it = 0
    while len(out) < m:
        it += 1
        i = rng.integers(n)
        old = p[i].copy()
        p[i] = old + rng.normal(0, step, 2)
        ok = (p[i] >= 0).all() and (p[i] <= side).all()
        if ok:
            d2 = ((p[i] - p)**2).sum(-1); d2[i] = 9
            ok = (d2 >= 1.0).all()
        tot += 1
        if ok: acc += 1
        else: p[i] = old
        if it > burn and it % gap == 0:
            out.append(p.copy() + 0.5)
    return out, dmin, acc/tot

if __name__ == "__main__":
    what = sys.argv[1]
    n = int(sys.argv[2]); L = float(sys.argv[3])
    if what == "mcmc":
        m = int(sys.argv[4]); out = sys.argv[5]
        got, dmin, ar = hardcore_mcmc(n, L, m, seed=int(sys.argv[6]) if len(sys.argv)>6 else 0)
        print("max-min centre distance found for %d points in the reduced box: %.6f" % (n, dmin))
        if got is None:
            print("*** R is EMPTY by this heuristic: no %d points at pairwise distance >=1 ***" % n); sys.exit()
        rng2 = np.random.default_rng(99)
        tau = rng2.random((len(got), n))
        with open(out,"w") as f:
            for cfg, tt in zip(got, tau):
                f.write(" ".join("%.17g"%float(v) for v in cfg[:,0])+" "+" ".join("%.17g"%float(v) for v in cfg[:,1])+" "+
                        " ".join("%.17g"%float(v) for v in tt)+"\n")
        print("mcmc hardcore samples: %d, acceptance %.3f" % (len(got), ar))
    elif what == "hardcore":
        m = int(sys.argv[4]); out = sys.argv[5]
        got, tau, tries = hardcore(n, L, m, seed=int(sys.argv[6]) if len(sys.argv) > 6 else 0)
        with open(out, "w") as f:
            for cfg, tt in zip(got, tau):
                f.write(" ".join("%.17g"%float(v) for v in cfg[:, 0]) + " " +
                        " ".join("%.17g"%float(v) for v in cfg[:, 1]) + " " +
                        " ".join("%.17g"%float(v) for v in tt) + "\n")
        print("hardcore samples: %d, rejection tries %d, acceptance %.3e"
              % (len(got), tries, len(got)/tries))
    elif what == "near":
        ntries = int(sys.argv[4]); out = sys.argv[5]
        res, best = near_packings(n, L, ntries, seed=int(sys.argv[6]) if len(sys.argv) > 6 else 0)
        print("best total squared overlap penalty at L=%.9f : %.6e" % (L, best))
        print("penalties (sorted, first 10):", ["%.3e" % p for p, _ in res[:10]])
        with open(out, "w") as f:
            for p, X in res:
                f.write(" ".join("%.17g"%float(v) for v in X) + "\n")
        if best < 1e-20:
            print("*** WARNING: a numerically exact packing was found at L = %.9f ***" % L)

