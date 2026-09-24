"""xa_geom.py -- auditor's own exact geometry (Fractions only; nothing imported from the producer).
Square: (C, c, s) with centre C = (cx, cy), rational rotation (c, s), c^2 + s^2 = 1 (asserted).
Closed square Q = C + R_theta [-1/2,1/2]^2; open interior int Q = { P : |(P-C).u| < 1/2, |(P-C).v| < 1/2 },
u = (c, s), v = (-s, c).  45-degree square with centre g: int = { |x-gx| + |y-gy| < 1/sqrt2 } (open L1 ball)."""
from fractions import Fraction as Fr

HALF = Fr(1, 2)


def rot_tan_half(m):
    m = Fr(m)
    c, s = (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)
    assert c * c + s * s == 1
    return c, s


def sq(cx, cy, m):
    c, s = rot_tan_half(m)
    return (Fr(cx), Fr(cy)), c, s


def frame(Q, P):
    (cx, cy), c, s = Q
    dx, dy = P[0] - cx, P[1] - cy
    return dx * c + dy * s, -dx * s + dy * c


def inside_open(Q, P):
    a, b = frame(Q, P)
    return abs(a) < HALF and abs(b) < HALF


def width(Q):
    _, c, s = Q
    return abs(c) + abs(s)


def in_box(Q, L):
    (cx, cy), c, s = Q
    h = width(Q) / 2
    return cx - h >= 0 and cy - h >= 0 and cx + h <= L and cy + h <= L


def rect_corners(R):
    (x0, x1), (y0, y1) = R
    return [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]


def rect_in_open(Q, R):
    """closed rectangle R inside int Q (convexity: all four corners strictly inside)."""
    return all(inside_open(Q, P) for P in rect_corners(R))


def rect_int_disjoint(Q, R):
    """int Q and the closed rectangle R are disjoint (equivalently the interiors are disjoint, R having
    nonempty interior): separating-axis test over the four edge normals, non-strict separation."""
    (cx, cy), c, s = Q
    axes = [(Fr(1), Fr(0)), (Fr(0), Fr(1)), (c, s), (-s, c)]
    cor = rect_corners(R)
    for ax, ay in axes:
        ctr = cx * ax + cy * ay
        rad = (abs(ax * c + ay * s) + abs(-ax * s + ay * c)) / 2   # support of the unit square along (ax, ay)
        pr = [x * ax + y * ay for x, y in cor]
        if max(pr) <= ctr - rad or min(pr) >= ctr + rad:
            return True
    return False


def chord_h(Q, y0):
    """length of the open chord of int Q on the horizontal line y = y0."""
    (cx, cy), c, s = Q
    lo, hi = None, None
    # constraints |A x + B| < 1/2 for the two frame coordinates, x the abscissa
    for A, B in ((c, -cx * c + (y0 - cy) * s), (-s, cx * s + (y0 - cy) * c)):
        if A == 0:
            if not abs(B) < HALF:
                return Fr(0)
            continue
        e1, e2 = (-HALF - B) / A, (HALF - B) / A
        a, b = min(e1, e2), max(e1, e2)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    return max(Fr(0), hi - lo)


def in_diamond(g, P):
    m = abs(P[0] - g[0]) + abs(P[1] - g[1])
    return 2 * m * m < 1


def rect_l1(g, R):
    (x0, x1), (y0, y1) = R
    dx = max(x0 - g[0], Fr(0), g[0] - x1)
    dy = max(y0 - g[1], Fr(0), g[1] - y1)
    return dx + dy


def diamond_misses_rect(g, R):
    m = rect_l1(g, R)
    return 2 * m * m >= 1


def diamond_in_box(g, L):
    return all(v > 0 and 2 * v * v >= 1 for v in (g[0], g[1], L - g[0], L - g[1]))
