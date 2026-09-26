"""G3 class-constrained minimisation of the container side (FLOAT), built on the S6 engine (engine_s6.py)
with the general class terms of core_g3.py.  Container frame is kept throughout (class conditions refer to the
container walls); results are re-checked with the float SAT gap in the container frame.
"""
import numpy as np
import math
import time
from core_g3 import efg3, lbfgs3
from core_s6 import sep_min, pair_gaps

FEAS = 1e-20
MU_SEQ = (1e2, 1e3, 1e4, 1e5, 1e6)
HP = math.pi / 2
N = 17


class Ctx:
    def __init__(self, n=N):
        self.n = n
        self.tle = np.full(n, 10.0)
        self.tge = np.zeros(n)
        self.dj = np.zeros(n, np.int64)
        self.djtau = np.zeros(n)
        self.djdel = np.zeros(n)
        self.djw = np.zeros((n, 4), np.int64)
        self.djmode = np.zeros(n, np.int64)
        self.cemp = np.zeros(4, np.int64)
        self.crad = 0.0
        self.cen = np.zeros(n, np.int64)
        self.crho = 0.0
        self.cp = np.zeros(n, np.int64)
        self.cptau = 0.0
        self.cpr = 0.0
        self.nearw = np.zeros((n, 4), np.int64)
        self.neardel = 0.0

    def args(self):
        return (self.tle, self.tge, self.dj, self.djtau, self.djdel, self.djw, self.djmode, self.cemp, self.crad,
                self.cen, self.crho, self.cp, self.cptau, self.cpr, self.nearw, self.neardel)


def energy(X, ctx, L):
    G = np.empty(X.shape[0])
    return efg3(X, ctx.n, L, 0, 1.0, G, *ctx.args())


def minimize_E(X, ctx, L, maxiter=4000):
    f, it = lbfgs3(X, ctx.n, L, 0, 1.0, maxiter, FEAS, 8, *ctx.args())
    return f


def squeeze(X, ctx, L, mus=MU_SEQ):
    n = ctx.n
    Z = np.empty(3 * n + 1)
    Z[:3 * n] = X
    Z[3 * n] = L
    for mu in mus:
        lbfgs3(Z, n, 0.0, 1, mu, 6000, -1e300, 8, *ctx.args())
    Lp = Z[3 * n]
    for inc in (2e-7, 2e-6, 2e-5, 2e-4, 2e-3):
        Lv = Lp + inc
        if Lv >= L:
            break
        Xv = Z[:3 * n].copy()
        if minimize_E(Xv, ctx, Lv) <= FEAS:
            return Xv, Lv
    return X, L


def scale_to(X, n, L_from, L_to):
    Y = X.copy()
    Y[:2 * n] *= L_to / L_from
    return Y


def fold(t):
    return t - HP * np.floor(t / HP + 0.5)


def clamp_class(X, ctx):
    """project tilts into [tge, tle] (keeping the branch/sign)."""
    n = ctx.n
    Y = X.copy()
    t = Y[2 * n:]
    for i in range(n):
        lo, hi = ctx.tge[i], min(ctx.tle[i], math.pi / 4)
        if lo <= 0.0 and hi >= math.pi / 4:
            continue
        c = HP * math.floor(t[i] / HP + 0.5)
        tf = t[i] - c
        sg = 1.0 if tf >= 0 else -1.0
        a = min(max(abs(tf), lo), hi)
        t[i] = c + sg * a
    Y[2 * n:] = t
    return Y


def feasible_start(X, ctx, L0, grow=1.02, tries=40):
    L = L0
    for _ in range(tries):
        Y = scale_to(X, ctx.n, L0, L)
        if minimize_E(Y, ctx, L) <= FEAS:
            return squeeze(Y, ctx, L)
        L *= grow
    return None, None


def neighbours(X, n, i, r):
    d = np.hypot(X[:n] - X[i], X[n:2 * n] - X[n + i])
    return np.where(d < r)[0]


def perturb(X, ctx, L, rng, movable=None):
    """phase-1 move set (engine.py / engine_s6.py), then clamp to the tilt classes."""
    n = ctx.n
    Y = X.copy()
    mv = np.arange(n) if movable is None else np.asarray(movable)
    kind = int(rng.integers(0, 7))
    if kind == 0:
        s = rng.uniform(0.02, 0.2)
        Y[mv] += rng.normal(0, s, len(mv))
        Y[n + mv] += rng.normal(0, s, len(mv))
        Y[2 * n + mv] += rng.normal(0, s, len(mv))
    elif kind == 1:
        for i in rng.choice(mv, min(len(mv), int(rng.integers(1, 4))), replace=False):
            Y[i] = rng.uniform(0.5, L - 0.5)
            Y[n + i] = rng.uniform(0.5, L - 0.5)
            Y[2 * n + i] = rng.uniform(0, np.pi / 2)
    elif kind == 2:
        i = int(rng.choice(mv))
        idx = np.intersect1d(neighbours(Y, n, i, rng.uniform(1.0, 2.2)), mv)
        phi = rng.normal(0, 0.35)
        cx, cy = Y[idx].mean(), Y[n + idx].mean()
        c, s = math.cos(phi), math.sin(phi)
        dx, dy = Y[idx] - cx, Y[n + idx] - cy
        Y[idx] = cx + c * dx - s * dy
        Y[n + idx] = cy + s * dx + c * dy
        Y[2 * n + idx] += phi
        Y[mv] += rng.normal(0, 0.01, len(mv))
        Y[n + mv] += rng.normal(0, 0.01, len(mv))
    elif kind == 3:
        for _ in range(int(rng.integers(1, 4))):
            i = int(rng.choice(mv))
            nb = neighbours(Y, n, i, 1.6)
            if rng.random() < 0.3 or len(nb) < 2:
                Y[2 * n + i] = 0.0
            else:
                Y[2 * n + i] = Y[2 * n + int(rng.choice(nb))]
        Y[mv] += rng.normal(0, 0.03, len(mv))
        Y[n + mv] += rng.normal(0, 0.03, len(mv))
    elif kind == 4:
        i = int(rng.choice(mv))
        nb = np.intersect1d(neighbours(Y, n, i, 2.0), mv)
        j = int(rng.choice(nb))
        Y[2 * n + i], Y[2 * n + j] = Y[2 * n + j], Y[2 * n + i]
        Y[mv] += rng.normal(0, 0.03, len(mv))
        Y[n + mv] += rng.normal(0, 0.03, len(mv))
    elif kind == 5:
        i = int(rng.choice(mv))
        best, bp = -1, None
        for _ in range(40):
            p = rng.uniform(0.5, L - 0.5, 2)
            dmin = np.min(np.hypot(Y[:n] - p[0], Y[n:2 * n] - p[1]) + (np.arange(n) == i) * 1e9)
            if dmin > best:
                best, bp = dmin, p
        Y[i], Y[n + i] = bp
        Y[2 * n + i] = rng.uniform(0, np.pi / 2)
    else:
        i = int(rng.choice(mv))
        idx = np.intersect1d(neighbours(Y, n, i, rng.uniform(1.2, 2.5)), mv)
        s = rng.uniform(0.05, 0.3)
        Y[idx] += rng.normal(0, s, len(idx))
        Y[n + idx] += rng.normal(0, s, len(idx))
        Y[2 * n + idx] += rng.normal(0, s, len(idx))
    return clamp_class(Y, ctx), kind


def mbh(X, L, ctx, rng, max_hops, max_fail, dL=1e-5, movable=None, deadline=None):
    n = ctx.n
    fails = 0
    acc = 0
    for h in range(max_hops):
        if deadline is not None and time.time() > deadline:
            break
        Lt = L - dL
        Y, kind = perturb(scale_to(X, n, L, Lt), ctx, Lt, rng, movable)
        if minimize_E(Y, ctx, Lt) <= FEAS:
            X, L = squeeze(Y, ctx, Lt)
            fails = 0
            acc += 1
        else:
            fails += 1
            if fails >= max_fail:
                break
    return X, L, acc


def emb_at(X, ctx, Lt, rng, max_hops, max_fail, movable=None, maxiter=1500):
    f = minimize_E(X, ctx, Lt, maxiter)
    fails = 0
    for h in range(max_hops):
        if f <= FEAS:
            break
        Y, kind = perturb(X, ctx, Lt, rng, movable)
        fy = minimize_E(Y, ctx, Lt, maxiter)
        if fy < f * (1.0 - 1e-9):
            X, f = Y, fy
            fails = 0
        else:
            fails += 1
            if fails >= max_fail:
                break
    return X, f


def compress(X, L, ctx, rng, r0=0.02, rmin=0.0025, stage_fail=150, stage_hops=600, movable=None, deadline=None):
    n = ctx.n
    r = r0
    while r >= rmin:
        if deadline is not None and time.time() > deadline:
            break
        Lt = L * (1.0 - r)
        Y, f = emb_at(scale_to(X, n, L, Lt), ctx, Lt, rng, stage_hops, stage_fail, movable)
        if f <= FEAS:
            X, L = squeeze(Y, ctx, Lt)
        else:
            r *= 0.5
    return X, L


def tilts_deg(X, n=N):
    d = np.degrees(X[2 * n:3 * n]) % 90.0
    sg = np.where(d > 45.0, d - 90.0, d)
    return np.abs(sg)


def container_feasible(X, L, n=N, tol=1e-11):
    """float SAT check in the container frame [0,L]^2."""
    return sep_min(X, n, L) >= -tol


def wall_gaps(X, L, n=N):
    t = X[2 * n:3 * n]
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    x, y = X[:n], X[n:2 * n]
    return np.stack([x - h, L - x - h, y - h, L - y - h], 0)   # (4, n): W, E, S, N
