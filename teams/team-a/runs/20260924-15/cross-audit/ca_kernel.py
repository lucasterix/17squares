"""ca_kernel.py -- own implementation of the fixed-pose eight-branch common-sine test of SHARED_ANGLE.tex
Section 3 (necessary conditions only), with optional container walls.  Exact Fractions.  Own code.

A moving unit square A = a + R_alpha [-1/2,1/2]^2, |alpha| <= eps, is tested against fixed closed convex
obstacles (unit squares, given as ca_geom.Rect with hu = hv = 1/2).  Every branch is a list of rows
    a0*cos(alpha) + b0*sin(alpha) + d0 >= 0.
Relaxation with c <= cos <= 1 and t = sin in [-T, T]:  d0 + a0*(1 if a0 >= 0 else c) + b0*t >= 0.
The cosine contraction c <- max(c, 1 - T^2/(1+c)) is applied between passes; at most max_passes passes are
run (default 4) because exact denominators square at each contraction.  An empty set after any finite
number of passes is a sound certificate; a nonempty set proves nothing (no convergence claim).
"""
from fractions import Fraction as Fr
from ca_geom import J, dot, neg, HALF

EPS = Fr(1, 64)
CSTAR = 1 - EPS * EPS / 2
CORNERS = [(HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)]


def rows_obstacle_owned(a, P, n):
    # min_{z in P} <n,z> = <n,p> - h_P(n); for a unit square and its own edge normal h_P(n) = 1/2
    hp = P.hu * abs(dot(n, P.u)) + P.hv * abs(dot(n, J(P.u)))
    d = dot(n, (P.p[0] - a[0], P.p[1] - a[1])) - hp
    return [(-dot(n, v), -dot(n, J(v)), d) for v in CORNERS]


def rows_moving_owned(a, P, n0):
    out = []
    for z in P.verts():
        zz = (z[0] - a[0], z[1] - a[1])
        out.append((dot(n0, zz), dot(J(n0), zz), -HALF))
    return out


def rows_walls(a, L):
    """A inside [0,L]^2: for each corner v of the reference square, each coordinate of a + R v in [0,L]."""
    out = []
    for v in CORNERS:
        Rv_cos, Rv_sin = v, J(v)          # R_alpha v = cos*v + sin*Jv
        for k in (0, 1):
            out.append((Rv_cos[k], Rv_sin[k], a[k]))           # a_k + (Rv)_k >= 0
            out.append((-Rv_cos[k], -Rv_sin[k], L - a[k]))     # L - a_k - (Rv)_k >= 0
    return out


def interval(rows, c, T):
    lo, hi = -T, T
    for (a0, b0, d0) in rows:
        k = d0 + (a0 if a0 >= 0 else a0 * c)
        if b0 > 0:
            lo = max(lo, -k / b0)
        elif b0 < 0:
            hi = min(hi, k / (-b0))
        elif k < 0:
            return None
        if lo > hi:
            return None
    return (lo, hi)


def branches(a, P):
    out = []
    for n in (P.u, neg(P.u), J(P.u), neg(J(P.u))):
        out.append(("O", n, rows_obstacle_owned(a, P, n)))
    for n0 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out.append(("M", n0, rows_moving_owned(a, P, n0)))
    return out


def union(ivs):
    ivs = sorted(iv for iv in ivs if iv is not None)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def meet(A, B):
    out = []
    for a0, a1 in A:
        for b0, b1 in B:
            lo, hi = max(a0, b0), min(a1, b1)
            if lo <= hi:
                out.append((lo, hi))
    return union(out)


def common_sine(a, obstacles, L=None, max_passes=4):
    """returns list of (S, c) per pass; S is a union of closed intervals (possibly empty)."""
    c, T = CSTAR, EPS
    S = [(-EPS, EPS)]
    hist = []
    for _ in range(max_passes):
        cur = list(S)
        if L is not None:
            iv = interval(rows_walls(a, L), c, T)
            cur = meet(cur, [iv] if iv else [])
        for P in obstacles:
            if not cur:
                break
            U = union(interval(r, c, T) for (_, _, r) in branches(a, P))
            cur = meet(cur, U)
        hist.append((cur, c))
        if not cur:
            break
        T2 = max(max(abs(lo), abs(hi)) for lo, hi in cur)
        c2 = max(c, 1 - T2 * T2 / (1 + c))
        if c2 == c and cur == S:
            break
        c, T, S = c2, T2, cur
    return hist
