"""Team A xaudit-b-lp: own exact helpers (Fraction only). Written independently;
does not import any Team B code."""
from fractions import Fraction as F

V = F(11689, 2500)
HALF = F(1, 2)

def rot(t):
    """exact (cos, sin) of theta = 2 atan t, t rational."""
    t = F(t)
    d = 1 + t * t
    return ((1 - t * t) / d, 2 * t / d)

def w_cs(c, s):
    return abs(c) + abs(s)

def square_vertices(a, cs):
    """closed unit square a + R_theta Q, vertices in CCW order."""
    c, s = cs
    e1 = (c, s); e2 = (-s, c)
    out = []
    for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
        out.append((a[0] + u * e1[0] + v * e2[0], a[1] + u * e1[1] + v * e2[1]))
    return out

def clip(poly, p, q):
    """keep the part of convex poly left of directed line p->q (closed half-plane)."""
    def side(z):
        return (q[0] - p[0]) * (z[1] - p[1]) - (q[1] - p[1]) * (z[0] - p[0])
    out = []
    n = len(poly)
    for k in range(n):
        A = poly[k]; B = poly[(k + 1) % n]
        sa, sb = side(A), side(B)
        if sa >= 0:
            out.append(A)
        if (sa > 0 and sb < 0) or (sa < 0 and sb > 0):
            r = sa / (sa - sb)
            out.append((A[0] + r * (B[0] - A[0]), A[1] + r * (B[1] - A[1])))
    return out

def area(poly):
    n = len(poly)
    if n < 3:
        return F(0)
    s = F(0)
    for k in range(n):
        s += poly[k][0] * poly[(k + 1) % n][1] - poly[(k + 1) % n][0] * poly[k][1]
    return abs(s) / 2

def overlap_area(P, Q):
    R = list(P)
    n = len(Q)
    for k in range(n):
        R = clip(R, Q[k], Q[(k + 1) % n])
        if not R:
            return F(0)
    return area(R)

def branches(ai, csi, aj, csj):
    """the 8 signed branch values sigma<n,d> - tau (>=0 means branch holds)."""
    ci, si = csi; cj, sj = csj
    cD = ci * cj + si * sj
    sD = ci * sj - si * cj
    tau = (1 + abs(cD) + abs(sD)) / 2
    d = (aj[0] - ai[0], aj[1] - ai[1])
    normals = [(ci, si), (-si, ci), (cj, sj), (-sj, cj)]
    vals = []
    for n in normals:
        ip = n[0] * d[0] + n[1] * d[1]
        vals.append(ip - tau)
        vals.append(-ip - tau)
    return vals, tau
