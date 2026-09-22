"""Auditor B's own exact geometry kernel (fractions.Fraction only).
A square is (cx, cy, c, s) with c*c+s*s == 1 exactly: Q = centre + R Q0, R=[[c,-s],[s,c]].
"""
from fractions import Fraction as F

def mk(cx, cy, c, s):
    cx, cy, c, s = F(cx), F(cy), F(c), F(s)
    assert c*c + s*s == 1, "not an exact rotation"
    return (cx, cy, c, s)

def normals(Q):
    _, _, c, s = Q
    return [(c, s), (-s, c)]

def halfwidth(Q, n):
    """support half-width of unit square Q in unit direction n."""
    _, _, c, s = Q
    return (abs(n[0]*c + n[1]*s) + abs(-n[0]*s + n[1]*c)) / 2

def disjoint_interiors(Q1, Q2):
    """Separating-axis test: returns (True, axis) if some edge normal separates
    (projections overlap at most in a point), else (False, min overlap)."""
    dx, dy = Q2[0]-Q1[0], Q2[1]-Q1[1]
    best = None
    for n in normals(Q1) + normals(Q2):
        gap = abs(n[0]*dx + n[1]*dy) - halfwidth(Q1, n) - halfwidth(Q2, n)
        if gap >= 0:
            return True, n
        best = gap if best is None else max(best, gap)
    return False, best

def in_container(Q, L):
    cx, cy, c, s = Q
    w = abs(c) + abs(s)
    return cx - w/2 >= 0 and cx + w/2 <= L and cy - w/2 >= 0 and cy + w/2 <= L

def w_of(Q):
    return abs(Q[2]) + abs(Q[3])

def fat_len(Q, g):
    w = w_of(Q)
    return w - g*(w*w - 1)

def p12(Q1, Q2):
    c1, s1, c2, s2 = Q1[2], Q1[3], Q2[2], Q2[3]
    cosD = c1*c2 + s1*s2
    sinD = s1*c2 - c1*s2
    return (1 + abs(cosD) + abs(sinD)) / (2*max(w_of(Q1), w_of(Q2)))

def contains_open_point(Q, x, y, strict=True):
    """(x,y) in int Q  (strict) or in closed Q."""
    cx, cy, c, s = Q
    dx, dy = F(x)-cx, F(y)-cy
    u = dx*c + dy*s; v = -dx*s + dy*c
    if strict:
        return abs(u) < F(1,2) and abs(v) < F(1,2)
    return abs(u) <= F(1,2) and abs(v) <= F(1,2)

def meets_open_rect(Q, x0, x1, y0, y1):
    """True iff int Q meets the open axis-parallel rectangle (x0,x1)x(y0,y1). Exact SAT on
    the 4 candidate axes (two of the rectangle, two of Q)."""
    x0, x1, y0, y1 = F(x0), F(x1), F(y0), F(y1)
    if x1 <= x0 or y1 <= y0:
        return False
    rc = ((x0+x1)/2, (y0+y1)/2); rh = ((x1-x0)/2, (y1-y0)/2)
    dx, dy = rc[0]-Q[0], rc[1]-Q[1]
    for n in [(F(1),F(0)), (F(0),F(1))] + normals(Q):
        hr = abs(n[0])*rh[0] + abs(n[1])*rh[1]
        if abs(n[0]*dx + n[1]*dy) - halfwidth(Q, n) - hr >= 0:
            return False
    return True

def pyth_rotations(maxm=40):
    """All primitive rational rotations (c,s) = ((m^2-n^2)/(m^2+n^2), 2mn/(m^2+n^2)), 0<n<m, plus signs/swaps."""
    from math import gcd
    out = set()
    for m in range(2, maxm+1):
        for n in range(1, m):
            if gcd(m, n) != 1 or (m-n) % 2 == 0:
                continue
            c = F(m*m - n*n, m*m + n*n); s = F(2*m*n, m*m + n*n)
            for (a, b) in [(c, s), (s, c)]:
                for sa in (1, -1):
                    for sb in (1, -1):
                        out.add((sa*a, sb*b))
    return sorted(out, key=lambda t: (t[0], t[1]))
