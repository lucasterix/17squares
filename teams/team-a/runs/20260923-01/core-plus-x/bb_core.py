"""Branch-and-bound exclusion engine for R_core^0 / R_core over boxes of square parameters (family A-CORE).

EXACT: every kill decision is a Fraction comparison on an INNER approximation K_in of all squares of a box
(K_in subset Q for every Q in the box, proof in CORE_PLUS.md sec. 4); float values are used only to choose splits.

Square parameters: normal angle a = 2 atan(t), t in [0, 1)  (a in [0, pi/2): the first-quadrant outward normal
n = ((1-t^2)/(1+t^2), 2t/(1+t^2))), centre (x, y).  A box is (t0, t1, x0, x1, y0, y1).

Inner square: centre = box centre, frame = n(t_m) at t_m = (t0+t1)/2, half side 1/2 - m with
m >= (sqrt2/2) |n(t) - n(t_m)| + |c - c_m|; we use |n(t) - n(t_m)| <= 2 |atan t - atan t_m| <= 2 |t - t_m| and
|c - c_m| <= sqrt(hx^2 + hy^2) (rational upper bounds).
"""
import math
from fractions import Fraction as Fr

from cpx_exact import V, GAMMA, S, DD, C, B, Sq, band_shadow, sup_chord_sum

DBIG = S + DD
FMIN_ALL = None          # sqrt2 - gamma, lower bound of every f (rational lower bound below)
SQRT2_LO = Fr(14142135, 10000000)
SQRT2_UP = Fr(14142136, 10000000)
assert SQRT2_LO ** 2 < 2 < SQRT2_UP ** 2
F_LOWER = SQRT2_LO - GAMMA          # every unit square has f >= sqrt2 - gamma > F_LOWER


def frame(t):
    t = Fr(t)
    q = 1 + t * t
    return ((1 - t * t) / q, 2 * t / q)


def sqrt_up(z):
    z = Fr(z)
    if z <= 0:
        return Fr(0)
    r = Fr(math.sqrt(float(z))).limit_denominator(10 ** 9) * Fr(1000001, 1000000)
    while r * r < z:
        r *= Fr(1001, 1000)
    return r


class InnerSq:
    """Axis data of a (possibly shrunk/enlarged) square: centre, frame n = (c, g), half side hs."""

    def __init__(self, z, n, hs):
        self.z = z
        c, g = n
        self.u = (c, g)
        self.v = (-g, c)
        x, y = z
        self.P = [(x + hs * (a * c - b * g), y + hs * (a * g + b * c)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def box_inner(box):
    t0, t1, x0, x1, y0, y1 = box
    tm = (t0 + t1) / 2
    n = frame(tm)
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    m = SQRT2_UP / 2 * 2 * max(t1 - tm, tm - t0) + sqrt_up(hx * hx + hy * hy)
    zc = ((x0 + x1) / 2, (y0 + y1) / 2)
    if m >= Fr(1, 2):
        return None, m
    return InnerSq(zc, n, Fr(1, 2) - m), m


def w_range(t0, t1):
    """range of w = cos a + sin a over t in [t0, t1] (a = 2 atan t in [0, pi/2)); w(t) = (1 - t^2 + 2t)/(1 + t^2)."""
    wf = lambda t: (1 - t * t + 2 * t) / (1 + t * t)
    lo = min(wf(t0), wf(t1))
    hi = max(wf(t0), wf(t1))
    # interior maximum sqrt2 at t = sqrt2 - 1
    if t0 <= SQRT2_UP - 1 and t1 >= SQRT2_LO - 1:
        hi = SQRT2_UP
    return lo, hi


def f_of_w(w):
    return w - GAMMA * (w * w - 1)


def f_range(t0, t1):
    """f is decreasing in w on [1, sqrt2] (f'(w) = 1 - 2 gamma w < 0); returns (f_min, f_max) bounds."""
    wlo, whi = w_range(t0, t1)
    return f_of_w(whi), f_of_w(wlo)


def poly_gap(P, Q, normals):
    best = None
    for n in normals:
        a = [p[0] * n[0] + p[1] * n[1] for p in P]
        b = [q[0] * n[0] + q[1] * n[1] for q in Q]
        g = max(min(b) - max(a), min(a) - max(b))
        if best is None or g > best:
            best = g
    return best


AX = [(Fr(1), Fr(0)), (Fr(0), Fr(1))]


def meets_rect(K, xi, yi):
    """True iff int K meets the open rectangle xi x yi (exact)."""
    R = [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]
    return poly_gap(K.P, R, [K.u, K.v] + AX) < 0


def shadow(K, axis, band):
    return band_shadow(K, axis, band)


def phi_set(K, r):
    """Forbidden open x-set for row-r core intervals: G_x(K) u (F_x(K) cap J) (run-01 Lemma 3)."""
    out = []
    g = shadow(K, 0, C[r])
    if g:
        out.append(g)
    for i in range(4):
        fx = shadow(K, 0, B[i])
        if fx is None:
            continue
        for k in range(4):
            a, b = max(fx[0], C[k][0]), min(fx[1], C[k][1])
            if a < b:
                out.append((a, b))
    return out


def capacity(forb):
    """max number of pairwise disjoint open s-intervals inside [0, V] minus the union of the open intervals forb."""
    iv = sorted(forb)
    cur = Fr(0)
    tot = 0
    for a, b in iv:
        if a > cur:
            tot += ((a - cur) / S).__floor__()
        cur = max(cur, b)
    if V > cur:
        tot += ((V - cur) / S).__floor__()
    return tot


def contained(K):
    return all(0 <= p[0] <= V and 0 <= p[1] <= V for p in K.P)
