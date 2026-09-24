"""as_geom.py -- exact rational geometry helpers for area-scope (own code).
A square is (c, cs, sn): centre c=(cx,cy) Fractions, rotation (cs,sn) rational with cs^2+sn^2=1 (checked).
int Q = { P : |(P-c).(cs,sn)| < 1/2 and |(P-c).(-sn,cs)| < 1/2 }."""
from fractions import Fraction as Fr

def rot_from_u(u):
    """rational rotation with tan(t/2) = u: cos = (1-u^2)/(1+u^2), sin = 2u/(1+u^2)."""
    u = Fr(u); den = 1 + u * u
    cs, sn = (1 - u * u) / den, 2 * u / den
    assert cs * cs + sn * sn == 1
    return cs, sn

def width(cs, sn):
    return abs(cs) + abs(sn)

def in_int(P, Q):
    (cx, cy), cs, sn = Q
    dx, dy = P[0] - cx, P[1] - cy
    a = dx * cs + dy * sn; b = -dx * sn + dy * cs
    half = Fr(1, 2)
    return -half < a < half and -half < b < half

def rect_inside_int(R, Q):
    (x0, x1), (y0, y1) = R
    return all(in_int((x, y), Q) for x in (x0, x1) for y in (y0, y1))

def rect_disjoint_int(R, Q):
    """sufficient test (separating axis) that int Q and the closed rectangle R are disjoint."""
    (x0, x1), (y0, y1) = R
    (cx, cy), cs, sn = Q
    corners = [(x, y) for x in (x0, x1) for y in (y0, y1)]
    axes = [((cs, sn), Fr(1, 2)), ((-sn, cs), Fr(1, 2)),
            ((Fr(1), Fr(0)), (abs(cs) + abs(sn)) / 2), ((Fr(0), Fr(1)), (abs(cs) + abs(sn)) / 2)]
    for (ux, uy), r in axes:
        cq = cx * ux + cy * uy
        pr = [x * ux + y * uy for x, y in corners]
        if max(pr) <= cq - r or cq + r <= min(pr):
            return True
    return False

def inside_container(Q, L):
    (cx, cy), cs, sn = Q
    hw = (abs(cs) + abs(sn)) / 2
    return cx - hw >= 0 and cx + hw <= L and cy - hw >= 0 and cy + hw <= L

# 45-degree square (diamond) with centre g: int = { |x-gx|+|y-gy| < 1/sqrt2 }  (exact via squares)
def in_diamond(P, g):
    m = abs(P[0] - g[0]) + abs(P[1] - g[1])
    return m * m < Fr(1, 2)

def rect_l1_dist(R, g):
    (x0, x1), (y0, y1) = R
    dx = max(x0 - g[0], Fr(0), g[0] - x1); dy = max(y0 - g[1], Fr(0), g[1] - y1)
    return dx + dy

def rect_disjoint_diamond(R, g):
    """int(diamond) and closed R disjoint iff L1 distance from g to R >= 1/sqrt2."""
    m = rect_l1_dist(R, g)
    return m >= 0 and m * m >= Fr(1, 2)

def diamond_inside_container(g, L):
    ok = True
    for v in (g[0], g[1], L - g[0], L - g[1]):
        ok = ok and v > 0 and v * v >= Fr(1, 2)
    return ok
