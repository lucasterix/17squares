"""c1-blind-search engine: E1-blind basin hopping for n unit squares in a square.

Local solver: fixed-L octagon/SAT penetration energy minimised by numba L-BFGS (core.lbfgs).
squeeze(): penalty continuation F = L + mu*E (L variable) followed by a fixed-L feasibility check.
Chain = random / structured start -> squeeze -> monotonic basin hopping where a hop is accepted iff the
perturbed configuration reaches E <= FEAS at L_try = L_best - dL (i.e. it is feasible strictly below the
current best), followed by squeeze.  No E1 coordinates or E1 angles are used anywhere.
"""
import numpy as np
import math
from c_core import efg, lbfgs, sep_min, normalize, bbox_side, pair_gaps

FEAS = 1e-20
MU_SEQ = (1e2, 1e3, 1e4, 1e5, 1e6)


RELWIN = 0.0  # plateau abort disabled (1e-5 tested 23:00: faster but 0/12 vs 2/12 E1 hits on the same seeds)


def minimize_E(X, n, L, maxiter=4000, relwin=None):
    f, it = lbfgs(X, n, L, 0, 1.0, maxiter, FEAS, 8, RELWIN if relwin is None else relwin)
    return f


def squeeze(X, n, L, mus=MU_SEQ):
    """X feasible (E<=FEAS) at L.  Returns (X', L') with E(X',L')<=FEAS, L' <= L."""
    Z = np.empty(3 * n + 1)
    Z[:3 * n] = X
    Z[3 * n] = L
    for mu in mus:
        lbfgs(Z, n, 0.0, 1, mu, 6000, -1e300, 8)
    Lp = Z[3 * n]
    for inc in (2e-7, 2e-6, 2e-5, 2e-4, 2e-3):
        Lv = Lp + inc
        if Lv >= L:
            break
        Xv = Z[:3 * n].copy()
        if minimize_E(Xv, n, Lv) <= FEAS:
            return Xv, Lv
    return X, L


def scale_to(X, n, L_from, L_to):
    Y = X.copy()
    r = L_to / L_from
    Y[:2 * n] *= r
    return Y


# ---------------------------------------------------------------- starts (E1-agnostic)
START_MODES = ('uniform', 'axis', 'bimodal', 'block')


def random_start(n, rng, mode, L0):
    x = rng.uniform(0.5, L0 - 0.5, n)
    y = rng.uniform(0.5, L0 - 0.5, n)
    if mode == 'uniform':
        t = rng.uniform(0, np.pi / 2, n)
    elif mode == 'axis':
        t = rng.normal(0, 0.03, n)
    elif mode == 'bimodal':
        k = int(rng.integers(2, max(3, (2 * n) // 3)))
        t = rng.normal(0, 0.02, n)
        idx = rng.choice(n, k, replace=False)
        a = rng.uniform(0.0, np.pi / 4)
        t[idx] = a * rng.choice([-1.0, 1.0]) + rng.normal(0, 0.03, k)
    else:  # 'block': generic tilted lattice block of random shape and angle, remaining squares axis
        mmax = max(2, (2 * n) // 3)
        while True:
            r = int(rng.integers(1, 5))
            c = int(rng.integers(1, 5))
            if 2 <= r * c <= mmax:
                break
        a = rng.uniform(np.radians(5), np.pi / 4) * rng.choice([-1.0, 1.0])
        ca, sa = math.cos(a), math.sin(a)
        cx = rng.uniform(1.0, L0 - 1.0)
        cy = rng.uniform(1.0, L0 - 1.0)
        pts = []
        for i in range(r):
            for j in range(c):
                u = i - (r - 1) / 2.0
                v = j - (c - 1) / 2.0
                pts.append((cx + u * ca - v * sa, cy + u * sa + v * ca))
        t = rng.normal(0, 0.02, n)
        idx = rng.choice(n, r * c, replace=False)
        for kk, i in enumerate(idx):
            x[i], y[i] = pts[kk]
            t[i] = a
        x = np.clip(x, 0.5, L0 - 0.5)
        y = np.clip(y, 0.5, L0 - 0.5)
    return np.concatenate([x, y, t])


def start_config(n, rng, mode, L0):
    """random start, relaxed until feasible (enlarging L0 if needed), then squeezed."""
    L = L0
    for _ in range(20):
        X = random_start(n, rng, mode, L)
        if minimize_E(X, n, L) <= FEAS:
            return squeeze(X, n, L)
        L *= 1.03
    raise RuntimeError('no feasible start')


# ---------------------------------------------------------------- perturbations (E1-agnostic)
def neighbours(X, n, i, r):
    d = np.hypot(X[:n] - X[i], X[n:2 * n] - X[n + i])
    return np.where(d < r)[0]


def perturb(X, n, L, rng, kind=None):
    Y = X.copy()
    if kind is None:
        kind = int(rng.integers(0, 7))
    if kind == 0:  # global jiggle
        s = rng.uniform(0.02, 0.2)
        Y[:2 * n] += rng.normal(0, s, 2 * n)
        Y[2 * n:] += rng.normal(0, s, n)
    elif kind == 1:  # relocate 1-3 squares uniformly
        for i in rng.choice(n, int(rng.integers(1, 4)), replace=False):
            Y[i] = rng.uniform(0.5, L - 0.5)
            Y[n + i] = rng.uniform(0.5, L - 0.5)
            Y[2 * n + i] = rng.uniform(0, np.pi / 2)
    elif kind == 2:  # rigid rotation of a local cluster about its centroid
        i = int(rng.integers(n))
        idx = neighbours(Y, n, i, rng.uniform(1.0, 2.2))
        phi = rng.normal(0, 0.35)
        cx, cy = Y[idx].mean(), Y[n + idx].mean()
        c, s = math.cos(phi), math.sin(phi)
        dx, dy = Y[idx] - cx, Y[n + idx] - cy
        Y[idx] = cx + c * dx - s * dy
        Y[n + idx] = cy + s * dx + c * dy
        Y[2 * n + idx] += phi
        Y[:2 * n] += rng.normal(0, 0.01, 2 * n)
    elif kind == 3:  # copy orientation from a neighbour (or axis)
        for _ in range(int(rng.integers(1, 4))):
            i = int(rng.integers(n))
            nb = neighbours(Y, n, i, 1.6)
            if rng.random() < 0.3 or len(nb) < 2:
                Y[2 * n + i] = 0.0
            else:
                Y[2 * n + i] = Y[2 * n + int(rng.choice(nb))]
        Y[:2 * n] += rng.normal(0, 0.03, 2 * n)
    elif kind == 4:  # exchange orientations of two nearby squares
        i = int(rng.integers(n))
        nb = neighbours(Y, n, i, 2.0)
        j = int(rng.choice(nb))
        Y[2 * n + i], Y[2 * n + j] = Y[2 * n + j], Y[2 * n + i]
        Y[:2 * n] += rng.normal(0, 0.03, 2 * n)
    elif kind == 5:  # move one square to the emptiest spot sampled
        i = int(rng.integers(n))
        best, bp = -1, None
        for _ in range(40):
            p = rng.uniform(0.5, L - 0.5, 2)
            dmin = np.min(np.hypot(Y[:n] - p[0], Y[n:2 * n] - p[1]) + (np.arange(n) == i) * 1e9)
            if dmin > best:
                best, bp = dmin, p
        Y[i], Y[n + i] = bp
        Y[2 * n + i] = rng.uniform(0, np.pi / 2)
    else:  # local jiggle: squares near a random point
        i = int(rng.integers(n))
        idx = neighbours(Y, n, i, rng.uniform(1.2, 2.5))
        s = rng.uniform(0.05, 0.3)
        Y[idx] += rng.normal(0, s, len(idx))
        Y[n + idx] += rng.normal(0, s, len(idx))
        Y[2 * n + idx] += rng.normal(0, s, len(idx))
    return Y, kind


def mbh_chain(n, rng, mode, L0, max_hops, max_fail, dL=1e-5, record=None, Lrec=None, stop_below=None):
    """monotonic basin hopping. returns dict with best (X,L) and statistics."""
    X, L = start_config(n, rng, mode, L0)
    Lstart = L
    fails = 0
    acc = 0
    hops = 0
    path = [L]
    for h in range(max_hops):
        hops += 1
        Lt = L - dL
        Y, kind = perturb(scale_to(X, n, L, Lt), n, Lt, rng)
        if minimize_E(Y, n, Lt) <= FEAS:
            Y, Ly = squeeze(Y, n, Lt)
            X, L = Y, Ly
            fails = 0
            acc += 1
            path.append(L)
            if record is not None and Lrec is not None and L < Lrec:
                record(X, L)
            if stop_below is not None and L < stop_below:
                break
        else:
            fails += 1
            if fails >= max_fail:
                break
    return dict(X=X, L=L, Lstart=Lstart, hops=hops, acc=acc, path=path)


def target_chain(n, rng, mode, Lt, max_hops, max_fail, descend_after=True, max_fail_desc=800, dL=1e-5):
    """fixed-side energy MBH: minimise overlap energy E at side Lt, accept a hop iff E decreases.
    If E <= FEAS is reached the configuration is feasible at Lt; it is then squeezed and (optionally)
    descended with the standard monotonic L-hopping.  Returns dict(fmin, feasible, X, L, hops)."""
    X = random_start(n, rng, mode, Lt)
    f = minimize_E(X, n, Lt)
    fails = 0
    hops = 0
    for h in range(max_hops):
        if f <= FEAS:
            break
        hops += 1
        Y, kind = perturb(X, n, Lt, rng)
        fy = minimize_E(Y, n, Lt)
        if fy < f * (1.0 - 1e-9):
            X, f = Y, fy
            fails = 0
        else:
            fails += 1
            if fails >= max_fail:
                break
    out = dict(fmin=float(f), feasible=bool(f <= FEAS), X=X, L=None, hops=hops)
    if f <= FEAS:
        Xs, Ls = squeeze(X, n, Lt)
        if descend_after:
            fails = 0
            for h in range(40000):
                Lt2 = Ls - dL
                Y, kind = perturb(scale_to(Xs, n, Ls, Lt2), n, Lt2, rng)
                if minimize_E(Y, n, Lt2) <= FEAS:
                    Xs, Ls = squeeze(Y, n, Lt2)
                    fails = 0
                else:
                    fails += 1
                    if fails >= max_fail_desc:
                        break
        out.update(X=Xs, L=Ls)
    return out


def emb_at(X, n, Lt, rng, max_hops, max_fail, maxiter=1500):
    """energy MBH at fixed side Lt starting from X (already scaled to Lt). returns (X, f)."""
    f = minimize_E(X, n, Lt, maxiter)
    fails = 0
    for h in range(max_hops):
        if f <= FEAS:
            break
        Y, kind = perturb(X, n, Lt, rng)
        fy = minimize_E(Y, n, Lt, maxiter)
        if fy < f * (1.0 - 1e-9):
            X, f = Y, fy
            fails = 0
        else:
            fails += 1
            if fails >= max_fail:
                break
    return X, f


def compress_chain(n, rng, mode, L0, max_hops, max_fail, dL=1e-5, r0=0.02, rmin=0.0025,
                   stage_fail=150, stage_hops=600, stop_below=None, record=None, Lrec=None):
    """v2: shaken compression (energy MBH at L*(1-r), r halved on failure) then v1 monotonic L-hopping.
    Uses no problem-specific side information."""
    X, L = start_config(n, rng, mode, L0)
    Lstart = L
    r = r0
    stages = 0
    while r >= rmin:
        Lt = L * (1.0 - r)
        Y, f = emb_at(scale_to(X, n, L, Lt), n, Lt, rng, stage_hops, stage_fail)
        stages += 1
        if f <= FEAS:
            X, L = squeeze(Y, n, Lt)
            if record is not None and Lrec is not None and L < Lrec:
                record(X, L)
            if stop_below is not None and L < stop_below:
                return dict(X=X, L=L, Lstart=Lstart, hops=0, acc=0, stages=stages, Lcomp=L, path=[L])
        else:
            r *= 0.5
    Lcomp = L
    fails = 0
    acc = 0
    hops = 0
    for h in range(max_hops):
        hops += 1
        Lt = L - dL
        Y, kind = perturb(scale_to(X, n, L, Lt), n, Lt, rng)
        if minimize_E(Y, n, Lt) <= FEAS:
            X, L = squeeze(Y, n, Lt)
            fails = 0
            acc += 1
            if record is not None and Lrec is not None and L < Lrec:
                record(X, L)
            if stop_below is not None and L < stop_below:
                break
        else:
            fails += 1
            if fails >= max_fail:
                break
    return dict(X=X, L=L, Lstart=Lstart, hops=hops, acc=acc, stages=stages, Lcomp=Lcomp, path=[L])
