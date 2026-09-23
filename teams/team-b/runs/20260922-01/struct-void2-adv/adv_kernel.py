"""Exact geometry kernel of the adversary struct-void2-adv (own code; nothing imported from the
producer struct-void2 or from struct-void).  Fractions only; floats only in printed summaries.

Squares: dict(i, cx, cy, c, s) with exact rational centre and exact rational unit direction (c, s).
Vertex convention (a naming convention only, chosen to match the producer's pocket labels):
v0 = centre - u - w, v1 = centre + u - w, v2 = centre + u + w, v3 = centre - u + w,
u = (c, s)/2, w = (-s, c)/2; edge k runs from v_k to v_{k+1}; polygons are counter-clockwise.
"""
from fractions import Fraction as F
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
V = F(11689, 2500)


# ----------------------------------------------------------------------------- inputs
def load_e1v():
    D = json.load(open(os.path.join(RUN, 'struct-extremal', 'e1v_certificate.json'), encoding='utf-8'))
    assert F(D['V']) == V
    out = []
    for q in D['squares_E1V']:
        t = F(q['half_angle_tangent'])
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        out.append(dict(i=int(q['i']), cx=F(q['cx']), cy=F(q['cy']), c=c, s=s))
    return out


def load_e1r():
    D = json.load(open(os.path.join(RUN, 'lp-branch', 'e1_rational_at_V.json'), encoding='utf-8'))
    assert F(D['L']) == V
    return [dict(i=k, cx=F(q['x']), cy=F(q['y']), c=F(q['cos']), s=F(q['sin']))
            for k, q in enumerate(D['squares'])]


def verts(q):
    cx, cy, c, s = q['cx'], q['cy'], q['c'], q['s']
    ux, uy, wx, wy = c / 2, s / 2, -s / 2, c / 2
    return [(cx - ux - wx, cy - uy - wy), (cx + ux - wx, cy + uy - wy),
            (cx + ux + wx, cy + uy + wy), (cx - ux + wx, cy - uy + wy)]


def square_from(center, c, s, i=-1):
    return dict(i=i, cx=F(center[0]), cy=F(center[1]), c=F(c), s=F(s))


def SC(q):
    """(sin t, cos t) of the tilt t in [0, pi/4]."""
    a, b = abs(q['c']), abs(q['s'])
    return min(a, b), max(a, b)


def tan_tilt(q):
    S, C = SC(q)
    return S / C


# ----------------------------------------------------------------------------- polygons
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def sarea(P):
    n = len(P)
    if n < 3:
        return F(0)
    s = F(0)
    for k in range(n):
        x0, y0 = P[k]
        x1, y1 = P[(k + 1) % n]
        s += x0 * y1 - x1 * y0
    return s / 2


def area(P):
    return abs(sarea(P))


def ccw(P):
    return list(P) if sarea(P) >= 0 else list(reversed(P))


def clip_hp(P, a, b, c):
    """P (convex, ccw) intersected with the closed half-plane a x + b y <= c."""
    out = []
    n = len(P)
    for k in range(n):
        p, q = P[k], P[(k + 1) % n]
        fp = a * p[0] + b * p[1] - c
        fq = a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    # remove consecutive duplicates
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def edge_halfplanes(Q):
    """closed half-planes (a, b, c): a x + b y <= c whose intersection is the convex ccw polygon Q."""
    Q = ccw(Q)
    hs = []
    n = len(Q)
    for k in range(n):
        p, q = Q[k], Q[(k + 1) % n]
        # inside: cross(p, q, z) >= 0  <=>  -(q_y-p_y) z_x + (q_x-p_x) z_y >= ...
        a = q[1] - p[1]
        b = -(q[0] - p[0])
        c = a * p[0] + b * p[1]
        hs.append((a, b, c))
    return hs


def inter(P, Q):
    R = ccw(P)
    for (a, b, c) in edge_halfplanes(Q):
        R = clip_hp(R, a, b, c)
        if len(R) < 3:
            return []
    return R


def inter_area(P, Q):
    R = inter(P, Q)
    return area(R) if len(R) >= 3 else F(0)


def diff(P, Q):
    """convex pieces (pairwise interior-disjoint) whose union is the closure of P minus Q."""
    P = ccw(P)
    if inter_area(P, Q) == 0:
        return [P]
    pieces = []
    rest = P
    for (a, b, c) in edge_halfplanes(Q):
        out = clip_hp(rest, -a, -b, -c)          # outside this edge
        if len(out) >= 3 and area(out) > 0:
            pieces.append(out)
        rest = clip_hp(rest, a, b, c)
        if len(rest) < 3 or area(rest) == 0:
            break
    return pieces


def diff_many(P, Qs):
    pieces = [ccw(P)]
    for Q in Qs:
        new = []
        for p in pieces:
            new.extend(diff(p, Q))
        pieces = new
    return pieces


def inside_convex(z, P):
    P = ccw(P)
    n = len(P)
    return all(cross(P[k], P[(k + 1) % n], z) >= 0 for k in range(n))


def proj(P, n):
    vals = [p[0] * n[0] + p[1] * n[1] for p in P]
    return min(vals), max(vals)


def interiors_disjoint(P, Q):
    """exact separating-axis test for convex polygons with non-empty interior"""
    for R in (P, Q):
        m = len(R)
        for k in range(m):
            e = (R[(k + 1) % m][0] - R[k][0], R[(k + 1) % m][1] - R[k][1])
            n = (-e[1], e[0])
            a0, a1 = proj(P, n)
            b0, b1 = proj(Q, n)
            if a1 <= b0 or b1 <= a0:
                return True
    return False


def admissible(sq, L):
    for q in sq:
        assert q['c'] * q['c'] + q['s'] * q['s'] == 1
        for p in verts(q):
            if not (0 <= p[0] <= L and 0 <= p[1] <= L):
                return False
    for a in range(len(sq)):
        for b in range(a + 1, len(sq)):
            if not interiors_disjoint(verts(sq[a]), verts(sq[b])):
                return False
    return True


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def fl(x, d=5):
    return f'{float(x):.{d}f}'
