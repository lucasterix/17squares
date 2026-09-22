"""Exact rational planar geometry for the Family-B (forced-cell capacity) computation.

Conventions (R6): rectangles C_i x B_j are OPEN; the packing square is CLOSED; "square avoids
open rectangle R" <=> int(square) cap R = empty <=> centre not in the OPEN Minkowski sum R (+) Q_theta.
The allowed centre region A_theta = W \ union(open octagons), W = [w/2, L-w/2]^2 CLOSED.
All arithmetic: fractions.Fraction.  Half-angle parametrisation: cos = (1-u^2)/(1+u^2), sin = 2u/(1+u^2).
"""
from fractions import Fraction as Fr

# ---- scale constants (exact) ----
V = Fr(11689, 2500)           # L
s = Fr(3937, 4000)
d = V - 4*s                   # 3693/5000
gamma = V - 4                 # 1689/2500
D = s + d
C = [(k*s + d, (k+1)*s) for k in range(4)]
B = [(j + gamma, Fr(j+1)) for j in range(4)]
assert d == Fr(3693, 5000) and gamma == Fr(1689, 2500) and D == Fr(34457, 20000)

def cs_from_u(u):
    u = Fr(u)
    den = 1 + u*u
    return (1 - u*u)/den, 2*u/den

def square_vertices(c, sn, half=Fr(1,2)):
    """Vertices of R_theta [-half,half]^2 (centred at origin)."""
    out = []
    for a in (-half, half):
        for b in (-half, half):
            out.append((a*c - b*sn, a*sn + b*c))
    return out

def cross(o, a, b):
    return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])

def convex_hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]   # CCW

def isqrt_exact(fr):
    """exact rational sqrt or None"""
    from math import isqrt
    n, m = fr.numerator, fr.denominator
    rn, rm = isqrt(n), isqrt(m)
    if rn*rn == n and rm*rm == m:
        return Fr(rn, rm)
    return None

def halfplanes_from_hull(hull):
    """Open convex polygon {x : n.x < b} with UNIT outward normals (exact; requires rational edge lengths)."""
    hp = []
    m = len(hull)
    for i in range(m):
        p, q = hull[i], hull[(i+1) % m]
        ex, ey = q[0]-p[0], q[1]-p[1]
        ln = isqrt_exact(ex*ex + ey*ey)
        assert ln is not None, "non-rational edge length"
        n = (ey/ln, -ex/ln)          # outward normal for CCW polygon
        b = n[0]*p[0] + n[1]*p[1]
        hp.append((n, b))
    return hp

def minkowski_rect_square(rect, c, sn, half=Fr(1,2)):
    (x1, x2, y1, y2) = rect
    sq = square_vertices(c, sn, half)
    pts = [(rx+qx, ry+qy) for rx in (x1, x2) for ry in (y1, y2) for (qx, qy) in sq]
    return convex_hull(pts)

def erode(hp, delta):
    return [(n, b - delta) for (n, b) in hp]

def in_open(hp, p):
    for (n, b) in hp:
        if n[0]*p[0] + n[1]*p[1] >= b:
            return False
    return True

def in_closed(hp, p):
    for (n, b) in hp:
        if n[0]*p[0] + n[1]*p[1] > b:
            return False
    return True

def line_intersection(l1, l2):
    """lines given as (n, b): n.x = b. Returns point or None if parallel."""
    (a1, b1), c1 = l1
    (a2, b2), c2 = l2
    det = a1*b2 - a2*b1
    if det == 0:
        return None
    x = (c1*b2 - c2*b1)/det
    y = (a1*c2 - a2*c1)/det
    return (x, y)

def class_rects(k, r):
    """The 24 open rectangles of class (k,r): C_i x B_j (i != k), B_i x C_j (j != r). Returns (x1,x2,y1,y2)."""
    rects = []
    for i in range(4):
        if i == k: continue
        for j in range(4):
            rects.append((C[i][0], C[i][1], B[j][0], B[j][1]))
    for i in range(4):
        for j in range(4):
            if j == r: continue
            rects.append((B[i][0], B[i][1], C[j][0], C[j][1]))
    assert len(rects) == 24
    return rects

def wall_hp(c, sn, delta=Fr(0)):
    """Closed W = [w/2 - delta, L - w/2 + delta]^2 as closed half-planes (n.x <= b)."""
    w = c + sn
    lo, hi = w/2 - delta, V - w/2 + delta
    return [((Fr(1), Fr(0)), hi), ((Fr(-1), Fr(0)), -lo), ((Fr(0), Fr(1)), hi), ((Fr(0), Fr(-1)), -lo)]

def square_hp_at(P, c, sn, delta=Fr(0)):
    """Open square centred at P, orientation (c,sn), eroded by delta: {x: |n_i.(x-P)| < 1/2 - delta}."""
    n1 = (c, sn); n2 = (-sn, c)
    h = Fr(1,2) - delta
    out = []
    for n in (n1, n2):
        nP = n[0]*P[0] + n[1]*P[1]
        out.append((n, nP + h))
        out.append(((-n[0], -n[1]), -nP + h))
    return out

def arrangement_vertices(lines):
    """All pairwise intersections of the given lines (dedup by value)."""
    pts = set()
    m = len(lines)
    for i in range(m):
        for j in range(i+1, m):
            p = line_intersection(lines[i], lines[j])
            if p is not None:
                pts.add(p)
    return pts

def uncovered_vertices(Whp, open_polys, extra_open=None):
    """Return the set of arrangement vertices lying in closed W (and outside extra_open if given)
    that are covered by NO open polygon.  By the cell argument, W \ (union open_polys u extra_open) is
    empty iff this set is empty; and its convex hull equals conv of the uncovered closed set."""
    lines = list(Whp)
    for hp in open_polys:
        lines.extend(hp)
    if extra_open is not None:
        lines.extend(extra_open)
    verts = arrangement_vertices(lines)
    unc = []
    for p in verts:
        if not in_closed(Whp, p):
            continue
        if extra_open is not None and in_open(extra_open, p):
            continue
        if any(in_open(hp, p) for hp in open_polys):
            continue
        unc.append(p)
    return unc, len(verts)
