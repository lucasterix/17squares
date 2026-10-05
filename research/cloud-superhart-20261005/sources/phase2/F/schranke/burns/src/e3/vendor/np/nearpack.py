"""Near-packing search inside a tied tbnb node (fa-nearpack, Vorschlag 17).

Semantics (tied classes, see code/tbnb.py): a class is a canonical piece (closed centre box at side T,
half-angle chain section [k0/6000, min(k1/6000, THI)], canonical tilt tau in [0, 45.0007 deg]); a square
belongs to it if SOME D4 image of the square (D4 acting on [0,T]^2: rotations about the centre keep the
angle mod 90, reflections negate it) lies in the piece.

We look for 17 unit squares in [0, L]^2 (a genuine packing: interiors disjoint, inside the container)
such that after scaling the centres by T/L (angles unchanged) exactly n_k squares are assigned to class k
with an explicit D4 image in the piece.  For L > T the scaled positions overlap (intended): L measures the
geometric gap of the node.  Every optimizer result is an UPPER bound for the minimal L of the node.

Parametrisation per slot i: canonical centre (u, v) in the box (L-BFGS-B bounds = the box, shrunk
inwards by 1e-12), t = tan(tau/2) in the chain section, discrete M_i in D4 (canonical -> actual) with
sign s_i = det M_i.  Actual centre (L/T) * (m + M_i (u - m, v - m)), m = T/2, angle theta_i = s_i * tau_i,
cos tau = (1-t^2)/(1+t^2), sin tau = 2t/(1+t^2) (exact rational for rational t).

Overlap: separating axes of the two squares; with delta = theta_j - theta_i all four edge normals give the
same half-width sum 1/2 + H(delta), H = (|cos delta| + |sin delta|)/2, so the penetration depth is
q = 1/2 + H - max_a |d . n_a|  (separated iff q <= 0).  Penalty sum max(0, q + mu)^2 + wall terms.
"""
import json, math, os, sys, time
from fractions import Fraction as Fr
import numpy as np
from numba import njit
from scipy.optimize import minimize, linear_sum_assignment

TQ = Fr(4675530093604551, 10**15)
T = float(TQ)
THIQ = Fr(20711, 50000)
NFULL = 2486
DQ = Fr(4, 5)

# D4 as integer matrices (a, b, c, d): (X - m, Y - m) = [[a, b], [c, d]] (u - m, v - m)
D4 = np.array([(1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0),
               (-1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, -1, -1, 0)], dtype=np.int64)
D4DET = np.array([1, 1, 1, 1, -1, -1, -1, -1], dtype=np.int64)
D4NAME = ['I', 'R90', 'R180', 'R270', 'Fx', 'Fy', 'Fd', 'Fa']


def chain_ab(k0, k1):
    """exact [a_k0, b_(k1-1)] of FULL = make_intervals(0, THI, 1/6000)"""
    return Fr(k0, 6000), min(Fr(k1, 6000), THIQ)


# ----------------------------------------------------------------------------------------- kernels
@njit(cache=True)
def _geom(z, L, M, sgn):
    n = M.shape[0]
    m = 0.5 * 4.675530093604551
    k = L / 4.675530093604551
    X = np.empty(n); Y = np.empty(n); ct = np.empty(n); st = np.empty(n); dthdt = np.empty(n)
    for i in range(n):
        u = z[i] - m; v = z[n + i] - m; t = z[2 * n + i]
        X[i] = k * (m + M[i, 0] * u + M[i, 1] * v)
        Y[i] = k * (m + M[i, 2] * u + M[i, 3] * v)
        den = 1.0 + t * t
        ct[i] = (1.0 - t * t) / den
        st[i] = sgn[i] * 2.0 * t / den
        dthdt[i] = sgn[i] * 2.0 / den
    return X, Y, ct, st, dthdt


@njit(cache=True)
def _sgn(a):
    return 1.0 if a > 0 else (-1.0 if a < 0 else 0.0)


@njit(cache=True)
def energy_grad(z, L, M, sgn, mu, scale):
    n = M.shape[0]
    X, Y, ct, st, dthdt = _geom(z, L, M, sgn)
    gX = np.zeros(n); gY = np.zeros(n); gth = np.zeros(n)
    E = 0.0
    for i in range(n):
        c = ct[i]; s = st[i]
        h = 0.5 * (abs(c) + abs(s))
        dh = 0.5 * (-_sgn(c) * s + _sgn(s) * c)
        q = h - X[i] + mu
        if q > 0:
            E += q * q; gX[i] -= 2 * q; gth[i] += 2 * q * dh
        q = X[i] + h - L + mu
        if q > 0:
            E += q * q; gX[i] += 2 * q; gth[i] += 2 * q * dh
        q = h - Y[i] + mu
        if q > 0:
            E += q * q; gY[i] -= 2 * q; gth[i] += 2 * q * dh
        q = Y[i] + h - L + mu
        if q > 0:
            E += q * q; gY[i] += 2 * q; gth[i] += 2 * q * dh
    lim = (1.4142135623730951 + mu) ** 2
    for i in range(n):
        for j in range(i + 1, n):
            dx = X[j] - X[i]; dy = Y[j] - Y[i]
            if dx * dx + dy * dy >= lim:
                continue
            cd = ct[j] * ct[i] + st[j] * st[i]
            sd = st[j] * ct[i] - ct[j] * st[i]
            H = 0.5 * (abs(cd) + abs(sd))
            dH = 0.5 * (-_sgn(cd) * sd + _sgn(sd) * cd)
            p1 = dx * ct[i] + dy * st[i]
            p2 = -dx * st[i] + dy * ct[i]
            p3 = dx * ct[j] + dy * st[j]
            p4 = -dx * st[j] + dy * ct[j]
            a = 1; P = abs(p1)
            if abs(p2) > P:
                a = 2; P = abs(p2)
            if abs(p3) > P:
                a = 3; P = abs(p3)
            if abs(p4) > P:
                a = 4; P = abs(p4)
            q = 0.5 + H + mu - P
            if q <= 0:
                continue
            E += q * q
            f = 2 * q
            # dq/dtheta_j += dH, dq/dtheta_i -= dH
            gth[j] += f * dH; gth[i] -= f * dH
            if a == 1:
                sp = _sgn(p1); nx = ct[i]; ny = st[i]; gth[i] += f * (-sp * p2)
            elif a == 2:
                sp = _sgn(p2); nx = -st[i]; ny = ct[i]; gth[i] += f * (sp * p1)
            elif a == 3:
                sp = _sgn(p3); nx = ct[j]; ny = st[j]; gth[j] += f * (-sp * p4)
            else:
                sp = _sgn(p4); nx = -st[j]; ny = ct[j]; gth[j] += f * (sp * p3)
            # dq/dd = -sp * n ; d = c_j - c_i
            gX[j] += f * (-sp * nx); gY[j] += f * (-sp * ny)
            gX[i] -= f * (-sp * nx); gY[i] -= f * (-sp * ny)
    g = np.zeros(3 * n)
    k = L / 4.675530093604551
    for i in range(n):
        g[i] = k * (M[i, 0] * gX[i] + M[i, 2] * gY[i])
        g[n + i] = k * (M[i, 1] * gX[i] + M[i, 3] * gY[i])
        g[2 * n + i] = gth[i] * dthdt[i]
    return E * scale, g * scale


@njit(cache=True)
def max_pen(z, L, M, sgn):
    """largest penetration (walls and pairs, no margin); <= 0 means a genuine packing (float)"""
    n = M.shape[0]
    X, Y, ct, st, dthdt = _geom(z, L, M, sgn)
    worst = -1e9
    for i in range(n):
        h = 0.5 * (abs(ct[i]) + abs(st[i]))
        for q in (h - X[i], X[i] + h - L, h - Y[i], Y[i] + h - L):
            if q > worst:
                worst = q
    for i in range(n):
        for j in range(i + 1, n):
            dx = X[j] - X[i]; dy = Y[j] - Y[i]
            if dx * dx + dy * dy >= 2.0000001:
                continue
            cd = ct[j] * ct[i] + st[j] * st[i]
            sd = st[j] * ct[i] - ct[j] * st[i]
            H = 0.5 * (abs(cd) + abs(sd))
            P = max(abs(dx * ct[i] + dy * st[i]), abs(-dx * st[i] + dy * ct[i]),
                    abs(dx * ct[j] + dy * st[j]), abs(-dx * st[j] + dy * ct[j]))
            q = 0.5 + H - P
            if q > worst:
                worst = q
    return worst


@njit(cache=True)
def pen_per_square(z, L, M, sgn):
    n = M.shape[0]
    X, Y, ct, st, dthdt = _geom(z, L, M, sgn)
    out = np.zeros(n)
    for i in range(n):
        h = 0.5 * (abs(ct[i]) + abs(st[i]))
        for q in (h - X[i], X[i] + h - L, h - Y[i], Y[i] + h - L):
            if q > 0:
                out[i] += q
    for i in range(n):
        for j in range(i + 1, n):
            dx = X[j] - X[i]; dy = Y[j] - Y[i]
            if dx * dx + dy * dy >= 2.0000001:
                continue
            cd = ct[j] * ct[i] + st[j] * st[i]
            sd = st[j] * ct[i] - ct[j] * st[i]
            H = 0.5 * (abs(cd) + abs(sd))
            P = max(abs(dx * ct[i] + dy * st[i]), abs(-dx * st[i] + dy * ct[i]),
                    abs(dx * ct[j] + dy * st[j]), abs(-dx * st[j] + dy * ct[j]))
            q = 0.5 + H - P
            if q > 0:
                out[i] += q; out[j] += q
    return out


# ----------------------------------------------------------------------------------------- node
class Node:
    def __init__(self, classes, label=''):
        self.label = label
        self.classes = classes
        self.slot_class = []
        for ci, c in enumerate(classes):
            self.slot_class += [ci] * int(c['n'])
        self.n = len(self.slot_class)
        assert self.n == 17, (label, self.n)
        self.exact = []
        lo = []; hi = []
        for ci, c in enumerate(classes):
            x0, x1, y0, y1 = (Fr(v) for v in c['box'])
            ta, tb = chain_ab(c['k0'], c['k1'])
            self.exact.append((x0, x1, y0, y1, ta, tb))
        self.lb = np.zeros(3 * self.n); self.ub = np.zeros(3 * self.n)
        for i, ci in enumerate(self.slot_class):
            x0, x1, y0, y1, ta, tb = self.exact[ci]
            for off, (a, b) in ((0, (x0, x1)), (self.n, (y0, y1)), (2 * self.n, (ta, tb))):
                fa, fb = _inner(a, b)
                self.lb[off + i] = fa; self.ub[off + i] = fb
        self.bounds = list(zip(self.lb, self.ub))

    def cname(self, i):
        return self.classes[self.slot_class[i]]['name']


def _inner(a, b):
    """float interval strictly inside [a, b] (exact rationals), shrunk by ~1e-12"""
    fa = float(a); fb = float(b)
    eps = 1e-12
    if b - a > Fr(4, 10**12):
        fa = fa + eps; fb = fb - eps
        while Fr(fa) < a:
            fa = np.nextafter(fa, np.inf)
        while Fr(fb) > b:
            fb = np.nextafter(fb, -np.inf)
    else:
        mid = float((a + b) / 2)
        fa = fb = mid
    return fa, fb


# ----------------------------------------------------------------------------------------- optimizer
MU = 1e-7
SCALE = 1e6


def local_min(z, L, M, sgn, node, maxiter=3000):
    r = minimize(energy_grad, z, args=(L, M, sgn, MU, SCALE), jac=True, method='L-BFGS-B',
                 bounds=node.bounds, options=dict(maxiter=maxiter, ftol=1e-16, gtol=1e-12, maxcor=20))
    zz = np.clip(r.x, node.lb, node.ub)
    return zz, max_pen(zz, L, M, sgn)


def feasible_at(z, L, M, sgn, node, tries=2):
    """minimise the penalty at fixed L; returns (z, ok)"""
    for _ in range(tries):
        z, mp = local_min(z, L, M, sgn, node)
        if mp <= 0:
            return z, True
    return z, False


def descend(z, M, sgn, node, L0, Lmax=7.0, Lfloor=4.4, step0=0.04, step_min=1e-5, deadline=None):
    """find a feasible start at L0 (raising L if needed), then lower L by adaptive steps.
    returns (L_best, z_best) or (None, None)."""
    L = L0
    z, ok = feasible_at(z, L, M, sgn, node)
    while not ok:
        L = L * 1.06
        if L > Lmax:
            return None, None
        z, ok = feasible_at(z, L, M, sgn, node)
    Lf, zf = L, z
    step = min(step0, 0.02 * Lf)
    while step >= step_min and Lf - step > Lfloor:
        if deadline is not None and time.time() > deadline:
            break
        Lt = Lf - step
        zt, ok = feasible_at(zf, Lt, M, sgn, node, tries=1)
        if ok:
            Lf, zf = Lt, zt
            step = min(step * 1.5, step0)
        else:
            step *= 0.35
    return Lf, zf


def random_start(node, rng, p_axis=0.5):
    n = node.n
    z = rng.uniform(node.lb, node.ub)
    for i in range(n):
        if rng.random() < p_axis:
            z[2 * n + i] = node.lb[2 * n + i]
    imgs = rng.integers(0, 8, size=n)
    return z, imgs


def mats(imgs):
    return D4[imgs].copy(), D4DET[imgs].astype(np.float64)


# ----------------------------------------------------------------------------------------- atlas seeds
def canon_images(x, y, th):
    """for a square at side T (centre x,y, angle th rad), the 8 canonical candidates: for each g in D4
    (canonical -> actual matrix M_g), the canonical centre M_g^{-1}(c - m) + m and canonical signed
    angle det(M_g) * th reduced mod 90 deg to (-45, 45]."""
    m = T / 2
    out = []
    for gi in range(8):
        a, b, c, d = D4[gi]
        # inverse of an orthogonal integer matrix = transpose
        px, py = x - m, y - m
        u = m + a * px + c * py
        v = m + b * px + d * py
        tau = D4DET[gi] * th
        tau = (tau + math.pi / 4) % (math.pi / 2) - math.pi / 4
        out.append((u, v, tau))
    return out


def seed_from_config(node, sq_T, wang=1.0):
    """assign the 17 squares (side-T canonical coordinates, list of (x,y,theta)) to the node slots with
    images (Hungarian on the distance to the pieces); returns (z, imgs, cost)."""
    n = node.n
    cost = np.zeros((n, n)); arg = np.zeros((n, n), dtype=np.int64); proj = {}
    for si, (x, y, th) in enumerate(sq_T):
        cands = canon_images(x, y, th)
        for j in range(n):
            ci = node.slot_class[j]
            x0, x1, y0, y1 = node.lb[j], node.ub[j], node.lb[n + j], node.ub[n + j]
            ta, tb = node.lb[2 * n + j], node.ub[2 * n + j]
            taua, taub = 2 * math.atan(ta), 2 * math.atan(tb)
            best = None
            for gi, (u, v, tau) in enumerate(cands):
                du = max(x0 - u, 0, u - x1); dv = max(y0 - v, 0, v - y1)
                dt = max(taua - tau, 0, tau - taub)
                cst = du * du + dv * dv + wang * dt * dt
                if best is None or cst < best[0]:
                    best = (cst, gi, min(max(u, x0), x1), min(max(v, y0), y1), math.tan(min(max(tau, taua), taub) / 2))
            cost[si, j] = best[0]; arg[si, j] = best[1]; proj[(si, j)] = best[2:]
    rows, cols = linear_sum_assignment(cost)
    z = np.zeros(3 * n); imgs = np.zeros(n, dtype=np.int64); tot = 0.0
    for si, j in zip(rows, cols):
        u, v, t = proj[(si, j)]
        z[j] = u; z[n + j] = v; z[2 * n + j] = t; imgs[j] = arg[si, j]; tot += cost[si, j]
    z = np.clip(z, node.lb, node.ub)
    return z, imgs, tot


def load_atlas(path):
    d = json.load(open(path))
    out = []
    for bi, b in enumerate(d):
        s = T / b['L']
        out.append((bi, b['L'], [(x * s, y * s, th) for x, y, th in b['sq']]))
    return out


# ----------------------------------------------------------------------------------------- exact check
def exact_verify(node, z, imgs, L):
    """exact rational check: class membership of the canonical data, containment in [0,L]^2 and
    pairwise disjoint interiors (separating-axis criterion, exact since the edge normals are exact unit
    vectors for rational t).  Returns (ok, min_sep_float, info)."""
    n = node.n
    LQ = Fr(L)
    m = TQ / 2
    k = LQ / TQ
    X = []; Y = []; C = []; S = []
    for i in range(n):
        x0, x1, y0, y1, ta, tb = node.exact[node.slot_class[i]]
        u = Fr(float(z[i])); v = Fr(float(z[n + i])); t = Fr(float(z[2 * n + i]))
        if not (x0 <= u <= x1 and y0 <= v <= y1 and ta <= t <= tb):
            return False, None, 'class membership fails for slot %d' % i
        a, b, c, d = (int(q) for q in D4[imgs[i]]); s = int(D4DET[imgs[i]])
        X.append(k * (m + a * (u - m) + b * (v - m)))
        Y.append(k * (m + c * (u - m) + d * (v - m)))
        den = 1 + t * t
        C.append((1 - t * t) / den); S.append(s * 2 * t / den)
    minsep = None
    for i in range(n):
        h = (abs(C[i]) + abs(S[i])) / 2
        for q in (X[i] - h, LQ - X[i] - h, Y[i] - h, LQ - Y[i] - h):
            if q < 0:
                return False, float(q), 'wall violation slot %d' % i
            minsep = float(q) if minsep is None else min(minsep, float(q))
    for i in range(n):
        for j in range(i + 1, n):
            dx = X[j] - X[i]; dy = Y[j] - Y[i]
            if float(dx) ** 2 + float(dy) ** 2 > 2.01:
                continue
            cd = C[j] * C[i] + S[j] * S[i]
            sd = S[j] * C[i] - C[j] * S[i]
            H = (abs(cd) + abs(sd)) / 2
            P = max(abs(dx * C[i] + dy * S[i]), abs(-dx * S[i] + dy * C[i]),
                    abs(dx * C[j] + dy * S[j]), abs(-dx * S[j] + dy * C[j]))
            q = P - Fr(1, 2) - H
            if q < 0:
                return False, float(q), 'overlap slots %d %d' % (i, j)
            minsep = float(q) if minsep is None else min(minsep, float(q))
    return True, minsep, 'ok'


# ----------------------------------------------------------------------------------------- reporting
def actual_config(node, z, imgs, L):
    n = node.n
    M, sgn = mats(imgs)
    X, Y, ct, st, _ = _geom(z, L, M, sgn)
    out = []
    for i in range(n):
        th = math.atan2(st[i], ct[i])
        out.append(dict(slot=i, cls=node.cname(i), img=D4NAME[imgs[i]], x=float(X[i]), y=float(Y[i]),
                        theta_deg=math.degrees(th), u=float(z[i]), v=float(z[n + i]), t=float(z[2 * n + i])))
    return out


def frame_pattern(conf, L, D=0.8):
    """geometric frame pattern of the configuration after scaling to side T (d < D): occupied corners and
    side squares per wall (B, R, T, L), interior count"""
    s = T / L
    corners = []; sides = dict(B=0, R=0, T=0, L=0); nin = 0
    for q in conf:
        X, Y = q['x'] * s, q['y'] * s
        near = [w for w, dd in (('B', Y), ('T', T - Y), ('L', X), ('R', T - X)) if dd < D]
        if not near:
            nin += 1
        elif len(near) >= 2:
            corners.append(''.join(sorted(near)))
        else:
            sides[near[0]] += 1
    return dict(f=17 - nin, c=len(corners), corners=sorted(corners), sides=sides, interior=nin)


def pattern_str(fp):
    cn = {'BL': 'BL', 'BR': 'BR', 'LT': 'TL', 'RT': 'TR'}
    cs = ','.join(cn.get(c, c) for c in fp['corners'])
    return 'f=%d c=%d [%s] B%d R%d T%d L%d' % (fp['f'], fp['c'], cs, fp['sides']['B'], fp['sides']['R'],
                                                fp['sides']['T'], fp['sides']['L'])


# ----------------------------------------------------------------------------------------- structured images
# corner index of g(BL) and wall index of g(bottom wall); corners 0=BL 1=BR 2=TR 3=TL, walls 0=B 1=R 2=T 3=L
G_CORNER_BL = [0, 1, 2, 3, 1, 3, 0, 2]
G_CORNER_BR = [1, 2, 3, 0, 0, 2, 3, 1]
G_WALL_B = [0, 1, 2, 3, 0, 2, 3, 1]
CORNER_WALLS = {0: (0, 3), 1: (0, 1), 2: (1, 2), 3: (2, 3)}


def ctype(name):
    return name.split('.')[0]


def _eff_rect(node, i, g):
    """image under g of the slot's canonical box intersected with [1/2, T-1/2]^2 (float), or None"""
    n = node.n
    x0 = max(node.lb[i], 0.5); x1 = min(node.ub[i], T - 0.5)
    y0 = max(node.lb[n + i], 0.5); y1 = min(node.ub[n + i], T - 0.5)
    if x0 > x1 or y0 > y1:
        x0, x1, y0, y1 = node.lb[i], node.ub[i], node.lb[n + i], node.ub[n + i]
    m = T / 2
    a, b, c, d = D4[g]
    xs = []; ys = []
    for (u, v) in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        xs.append(m + a * (u - m) + b * (v - m)); ys.append(m + c * (u - m) + d * (v - m))
    return min(xs), max(xs), min(ys), max(ys)


def _conflict(r1, r2):
    dx = max(abs(r2[1] - r1[0]), abs(r1[1] - r2[0]))
    dy = max(abs(r2[3] - r1[2]), abs(r1[3] - r2[2]))
    return dx * dx + dy * dy < 1.0


def structured_images(node, rng, tries=200):
    """random D4 images respecting: distinct corners for corner squares, hug squares at distinct
    unoccupied corners, <= 4 frame squares per wall, no pair of slots whose effective regions force an
    overlap (all centre distances < 1)."""
    n = node.n
    best = None
    for _ in range(tries):
        order = rng.permutation(n)
        imgs = -np.ones(n, dtype=np.int64)
        rects = {}
        occ_corner = set(); hug_corner = set(); wall_cnt = [0, 0, 0, 0]
        bad = 0
        for i in order:
            t = ctype(node.cname(i))
            opts = []
            for g in rng.permutation(8):
                if t == 'corner':
                    cq = G_CORNER_BL[g]
                    if cq in occ_corner or cq in hug_corner or any(wall_cnt[w] >= 4 for w in CORNER_WALLS[cq]):
                        continue
                elif t in ('hugL', 'hugR', 'mid'):
                    w = G_WALL_B[g]
                    if wall_cnt[w] >= 4:
                        continue
                    if t != 'mid':
                        cq = (G_CORNER_BL if t == 'hugL' else G_CORNER_BR)[g]
                        if cq in occ_corner or cq in hug_corner:
                            continue
                r = _eff_rect(node, i, g)
                if any(_conflict(r, rects[j]) for j in rects):
                    continue
                opts.append(g)
            if opts:
                g = opts[0]
            else:
                g = rng.integers(8); bad += 1
            imgs[i] = g; rects[i] = _eff_rect(node, i, g)
            if t == 'corner':
                cq = G_CORNER_BL[g]; occ_corner.add(cq)
                for w in CORNER_WALLS[cq]:
                    wall_cnt[w] += 1
            elif t in ('hugL', 'hugR', 'mid'):
                wall_cnt[G_WALL_B[g]] += 1
                if t != 'mid':
                    hug_corner.add((G_CORNER_BL if t == 'hugL' else G_CORNER_BR)[g])
        if bad == 0:
            return imgs, 0
        if best is None or bad < best[1]:
            best = (imgs, bad)
    return best


@njit(cache=True)
def energy_only(z, L, M, sgn, mu):
    e, g = energy_grad(z, L, M, sgn, mu, 1.0)
    return e


def discrete_move(z, imgs, L, node, rng, topk=4, npos=4):
    """move one of the most penetrating squares to the best (image, canonical position) among all 8
    images x (current + npos random positions in its box), judged by the penalty after the move."""
    n = node.n
    M, sgn = mats(imgs)
    pens = pen_per_square(z, L, M, sgn)
    cand = np.argsort(-pens)[:topk]
    best = None
    for i in cand:
        if pens[i] <= 0:
            continue
        poss = [(z[i], z[n + i], z[2 * n + i])]
        for _ in range(npos):
            poss.append((rng.uniform(node.lb[i], node.ub[i]), rng.uniform(node.lb[n + i], node.ub[n + i]),
                         node.lb[2 * n + i] if rng.random() < 0.5 else rng.uniform(node.lb[2 * n + i], node.ub[2 * n + i])))
        for g in range(8):
            for pi, (u, v, t) in enumerate(poss):
                if g == imgs[i] and pi == 0:
                    continue
                z2 = z.copy(); z2[i] = u; z2[n + i] = v; z2[2 * n + i] = t
                im2 = imgs.copy(); im2[i] = g
                M2, s2 = mats(im2)
                e = energy_only(z2, L, M2, s2, MU)
                if best is None or e < best[0]:
                    best = (e, z2, im2)
    if best is None:
        return z, imgs
    return best[1], best[2]


def solve_at(z, imgs, L, node, rng, rounds=3, maxiter=3000):
    M, sgn = mats(imgs)
    z, mp = local_min(z, L, M, sgn, node, maxiter)
    if mp <= 0:
        return z, imgs, True
    for _ in range(rounds):
        z, imgs = discrete_move(z, imgs, L, node, rng)
        M, sgn = mats(imgs)
        z, mp = local_min(z, L, M, sgn, node, maxiter)
        if mp <= 0:
            return z, imgs, True
    return z, imgs, False


def descend2(z, imgs, node, rng, L0, Lmax=7.0, Lfloor=4.4, step0=0.04, step_min=1e-5, rounds_start=8,
             rounds_step=2, deadline=None):
    """start at L0 (raise if needed, with discrete repairs), then lower L adaptively.
    returns (L, z, imgs, nsolves) or (None, ...)."""
    L = L0; ns = 0
    z, imgs, ok = solve_at(z, imgs, L, node, rng, rounds_start); ns += 1
    while not ok:
        L *= 1.05
        if L > Lmax:
            return None, z, imgs, ns
        z, imgs, ok = solve_at(z, imgs, L, node, rng, rounds_start); ns += 1
    Lf, zf, imf = L, z, imgs
    step = min(step0, 0.02 * Lf)
    while step >= step_min and Lf - step > Lfloor:
        if deadline is not None and time.time() > deadline:
            break
        Lt = Lf - step
        zt, imt, ok = solve_at(zf, imf, Lt, node, rng, rounds_step if step > 1e-3 else 0); ns += 1
        if ok:
            Lf, zf, imf = Lt, zt, imt
            step = min(step * 1.5, step0)
        else:
            step *= 0.35
    return Lf, zf, imf, ns


# ----------------------------------------------------------------------------------------- v3: restarts + MBH
def local_min2(z, L, M, sgn, node, maxiter=2000, restarts=3):
    e_prev = None
    for _ in range(restarts):
        r = minimize(energy_grad, z, args=(L, M, sgn, MU, SCALE), jac=True, method='L-BFGS-B',
                     bounds=node.bounds, options=dict(maxiter=maxiter, ftol=1e-16, gtol=1e-12, maxcor=20))
        z = np.clip(r.x, node.lb, node.ub)
        mp = max_pen(z, L, M, sgn)
        if mp <= 0:
            return z, mp
        if e_prev is not None and r.fun > 0.9 * e_prev:
            break
        e_prev = r.fun
    return z, mp


def solve_at2(z, imgs, L, node, rng, rounds=3):
    M, sgn = mats(imgs)
    z, mp = local_min2(z, L, M, sgn, node)
    if mp <= 0:
        return z, imgs, True
    for _ in range(rounds):
        z, imgs = discrete_move(z, imgs, L, node, rng)
        M, sgn = mats(imgs)
        z, mp = local_min2(z, L, M, sgn, node)
        if mp <= 0:
            return z, imgs, True
    return z, imgs, False


def perturb(z, imgs, node, rng, k=None):
    n = node.n
    z = z.copy(); imgs = imgs.copy()
    k = k or int(rng.integers(1, 4))
    for i in rng.choice(n, size=k, replace=False):
        if rng.random() < 0.5:
            imgs[i] = rng.integers(8)
        z[i] = rng.uniform(node.lb[i], node.ub[i]); z[n + i] = rng.uniform(node.lb[n + i], node.ub[n + i])
        z[2 * n + i] = node.lb[2 * n + i] if rng.random() < 0.5 else rng.uniform(node.lb[2 * n + i], node.ub[2 * n + i])
    # small jitter of everything
    span = node.ub - node.lb
    z = np.clip(z + rng.normal(0, 0.02, size=z.shape) * (span > 0), node.lb, node.ub)
    return z, imgs


def descend3(z, imgs, node, rng, L0=4.75, Lmax=7.0, Lfloor=4.4, step0=0.02, step_min=2e-5,
             rounds_start=10, rounds_step=2, mbh=20, deadline=None):
    L = L0; ns = 0
    z, imgs, ok = solve_at2(z, imgs, L, node, rng, rounds_start); ns += 1
    while not ok:
        L *= 1.01
        if L > Lmax:
            return None, z, imgs, ns
        z, imgs, ok = solve_at2(z, imgs, L, node, rng, 2); ns += 1
    Lf, zf, imf = L, z, imgs

    def down(Lf, zf, imf, ns):
        step = min(step0, 0.01 * Lf)
        while step >= step_min and Lf - step > Lfloor:
            if deadline is not None and time.time() > deadline:
                break
            Lt = Lf - step
            zt, imt, ok = solve_at2(zf, imf, Lt, node, rng, rounds_step if step > 1e-3 else 0); ns += 1
            if ok:
                Lf, zf, imf = Lt, zt, imt
                step = min(step * 1.5, step0)
            else:
                step *= 0.35
        return Lf, zf, imf, ns

    Lf, zf, imf, ns = down(Lf, zf, imf, ns)
    fails = 0
    while fails < mbh:
        if deadline is not None and time.time() > deadline:
            break
        zp, ip = perturb(zf, imf, node, rng)
        Lt = Lf - 0.002
        zt, it, ok = solve_at2(zp, ip, Lt, node, rng, 3); ns += 1
        if ok:
            Lf, zf, imf, ns = down(Lt, zt, it, ns)
            fails = 0
        else:
            fails += 1
    return Lf, zf, imf, ns
