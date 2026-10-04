"""Exact kernel for the dtl-audit worker (independent of the draft's dtl_lib.py).

Everything here is exact rational arithmetic (fractions.Fraction / int).
Angles that must be exact are PYTHAGOREAN: an angle a is given by the rational
tau = tan(a/2), so that cos a = (1-tau^2)/(1+tau^2), sin a = 2 tau/(1+tau^2)
are rational.  No float enters any decision.

Conventions (see DTL_REPAIRED.tex):
  * lines ell_c = { x : <x,u> = c }, u a unit NORMAL; the square Q_i meets ell_c
    in the OPEN segment ell_c /\\ int Q_i ("interior chord");
  * folded angle a in [0, pi/4]; w(a) = cos a + sin a; t = normal offset of the
    line above the lowest supporting line of the body;
  * a square with folded angle a (cos a = c >= s = sin a >= 0) has interior chord
        f(t) = min(t/(s c), 1/c, (w-t)/(s c))  for 0 < t < w  (s > 0),
        f(t) = 1                                for 0 < t < 1  (s = 0),
        f(t) = 0                                otherwise.
"""
from fractions import Fraction as Fr
from math import floor, ceil, isqrt


def pyth(tau):
    """(cos a, sin a) for a = 2 arctan(tau), tau rational."""
    tau = Fr(tau)
    d = 1 + tau * tau
    return ((1 - tau * tau) / d, 2 * tau / d)


def fold_cs(c, s):
    """Folded (cos, sin) with cos >= sin >= 0 of an angle given by exact (c, s)
    on the unit circle: fold is invariant under t -> -t, t -> t + pi/2."""
    c, s = abs(Fr(c)), abs(Fr(s))
    return (c, s) if c >= s else (s, c)


def rel_cs(c1, s1, c2, s2):
    """(cos, sin) of angle1 - angle2."""
    return (c1 * c2 + s1 * s2, s1 * c2 - c1 * s2)


def unit_chord(t, c, s):
    """Interior chord of the unit square with folded (cos, sin) = (c, s), c >= s >= 0,
    at normal offset t above its lowest supporting line (exact)."""
    t = Fr(t)
    w = c + s
    if s == 0:
        return Fr(1) if 0 < t < 1 else Fr(0)
    if t <= 0 or t >= w:
        return Fr(0)
    return min(t / (s * c), 1 / c, (w - t) / (s * c))


def container_S(L, t, cb, sb):
    """Interior chord of [0,L]^2 (folded direction (cb, sb)) at normal offset t
    from its lowest supporting line: L * unit_chord(t/L)."""
    L = Fr(L)
    return L * unit_chord(Fr(t) / L, cb, sb)


def lattice_ks(c0, rho, lo, hi):
    """All integers k with lo < c0 + k rho < hi (exact, open interval)."""
    c0, rho, lo, hi = Fr(c0), Fr(rho), Fr(lo), Fr(hi)
    k1 = floor((lo - c0) / rho) + 1          # smallest k with c0 + k rho > lo
    k2 = ceil((hi - c0) / rho) - 1           # largest k with c0 + k rho < hi
    return range(k1, k2 + 1)


def dtl_count(L, cb, sb, h, rho, c0, detail=False):
    """N = sum_k floor(S(c0 + k rho)/h), lines measured from the container's lowest
    supporting line, all lines meeting int B enumerated exactly (no truncation)."""
    L, h, rho, c0 = Fr(L), Fr(h), Fr(rho), Fr(c0)
    assert h > 0 and rho > 0
    E = L * (cb + sb) if sb > 0 else L
    tot, rows = 0, []
    for k in lattice_ks(c0, rho, 0, E):
        t = c0 + k * rho
        S = container_S(L, t, cb, sb)
        m = floor(S / h)
        tot += m
        rows.append((k, t, S, m))
    return (tot, rows) if detail else tot


def window(c, s, h):
    """Window {t : f(t) >= h} of the unit square with folded (c, s), 0 < h <= 1/c.
    Returns (lo, hi, closed_flag)."""
    h = Fr(h)
    assert 0 < h and h * c <= 1
    if s == 0:
        return (Fr(0), Fr(1), False)
    return (h * s * c, c + s - h * s * c, True)


def lam(c, s, h):
    """lambda(a, h) = cos a + sin a - h sin 2a (window length), exact."""
    return c + s - 2 * Fr(h) * s * c


# ---------- sqrt(2) enclosure (exact integers) ----------
def sqrt2_bounds(q=10 ** 30):
    r = isqrt(2 * q * q)
    assert r * r <= 2 * q * q < (r + 1) * (r + 1)
    return (Fr(r, q), Fr(r + 1, q))


# ---------- brute-force exact chord of a convex polygon (independent check) ----------
def polygon_chord_horizontal(verts, y):
    """Length of { (x, y) } /\\ int(P) for a convex polygon P (vertex list, exact
    rationals) and the horizontal line at height y.  Uses the closed-polygon
    intersection and then removes supporting lines (where int P misses the line)."""
    y = Fr(y)
    ys = [v[1] for v in verts]
    if y <= min(ys) or y >= max(ys):
        return Fr(0)                         # line misses the open interior
    xs = []
    n = len(verts)
    for i in range(n):
        (x1, y1), (x2, y2) = verts[i], verts[(i + 1) % n]
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return max(xs) - min(xs)


def square_vertices(c, s, side=1):
    """Square with lowest vertex at the origin, edges (c, s) and (-s, c) scaled by side."""
    side = Fr(side)
    e1 = (side * c, side * s)
    e2 = (-side * s, side * c)
    return [(Fr(0), Fr(0)), e1, (e1[0] + e2[0], e1[1] + e2[1]), e2]
