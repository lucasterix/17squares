"""Exact (fractions.Fraction) geometry kernel for VOID2.tex (TEAM-B-R01-VOID2, worker struct-void2).

Self-contained re-implementation (no import of struct-void code).  No float enters any decision;
floats appear only in printed summaries.  Squares: closed unit squares, exact rational centre and
exact rational unit direction (c, s), c^2 + s^2 = 1.
"""
from fractions import Fraction as F
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
V = F(11689, 2500)


# ----------------------------------------------------------------------------- inputs
def pyth(r):
    r = F(r)
    return (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)


def load_e1v():
    D = json.load(open(os.path.join(RUN, 'struct-extremal', 'e1v_certificate.json'), encoding='utf-8'))
    assert F(D['V']) == V
    out = []
    for q in D['squares_E1V']:
        c, s = pyth(q['half_angle_tangent'])
        out.append(dict(i=q['i'], cx=F(q['cx']), cy=F(q['cy']), c=c, s=s))
    return out


def load_e1r():
    D = json.load(open(os.path.join(RUN, 'lp-branch', 'e1_rational_at_V.json'), encoding='utf-8'))
    assert F(D['L']) == V
    return [dict(i=k, cx=F(q['x']), cy=F(q['y']), c=F(q['cos']), s=F(q['sin']))
            for k, q in enumerate(D['squares'])]


# ----------------------------------------------------------------------------- squares
def verts(q):
    """counter-clockwise vertices: centre -u-v, +u-v, +u+v, -u+v (u=(c,s)/2, v=(-s,c)/2)."""
    cx, cy, c, s = q['cx'], q['cy'], q['c'], q['s']
    ux, uy, vx, vy = c / 2, s / 2, -s / 2, c / 2
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def SC(q):
    a, b = abs(q['c']), abs(q['s'])
    return min(a, b), max(a, b)


def tan_tilt(q):
    S, C = SC(q)
    return S / C


def is_unit(q):
    return q['c'] * q['c'] + q['s'] * q['s'] == 1


# ----------------------------------------------------------------------------- polygons
def sarea(P):
    s = F(0)
    n = len(P)
    for k in range(n):
        x1, y1 = P[k]
        x2, y2 = P[(k + 1) % n]
        s += x1 * y2 - x2 * y1
    return s / 2


def area(P):
    return abs(sarea(P)) if len(P) >= 3 else F(0)


def ccw(P):
    return P if sarea(P) > 0 else P[::-1]


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def clip(subj, clipper):
    """Sutherland-Hodgman: convex polygon subj intersected with convex polygon clipper (exact).
    A degenerate clipper (fewer than 3 vertices or zero area) gives the empty polygon."""
    if len(clipper) < 3 or sarea(clipper) == 0 or len(subj) < 3:
        return []
    C = ccw(clipper)
    out = list(subj)
    for k in range(len(C)):
        A, B = C[k], C[(k + 1) % len(C)]
        inp, out = out, []
        if not inp:
            break
        for j in range(len(inp)):
            p, r = inp[j], inp[(j + 1) % len(inp)]
            fp, fr = cross(A, B, p), cross(A, B, r)
            if fp >= 0:
                out.append(p)
            if (fp < 0 < fr) or (fr < 0 < fp):
                t = fp / (fp - fr)
                out.append((p[0] + t * (r[0] - p[0]), p[1] + t * (r[1] - p[1])))
    return out


def inter_area(P, Q):
    return area(clip(P, Q))


def halfplane_clip(P, a, b, c):
    """P intersected with {a x + b y <= c} (convex P), exact."""
    out = []
    n = len(P)
    for j in range(n):
        p, r = P[j], P[(j + 1) % n]
        fp, fr = a * p[0] + b * p[1] - c, a * r[0] + b * r[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fr) or (fr < 0 < fp):
            t = fp / (fp - fr)
            out.append((p[0] + t * (r[0] - p[0]), p[1] + t * (r[1] - p[1])))
    return out


def inside_convex(p, P):
    """closed containment of a point in a convex polygon."""
    C = ccw(P)
    return all(cross(C[k], C[(k + 1) % len(C)], p) >= 0 for k in range(len(C)))


def edge_normals(P):
    return [(P[(k + 1) % len(P)][1] - P[k][1], P[k][0] - P[(k + 1) % len(P)][0]) for k in range(len(P))]


def proj(P, n):
    vals = [n[0] * p[0] + n[1] * p[1] for p in P]
    return min(vals), max(vals)


def interiors_disjoint(P, Q):
    for n in edge_normals(P) + edge_normals(Q):
        a0, a1 = proj(P, n)
        b0, b1 = proj(Q, n)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def admissible(sq, L):
    Ps = [verts(q) for q in sq]
    if not all(is_unit(q) for q in sq):
        return False
    if any(not (0 <= x <= L and 0 <= y <= L) for P in Ps for (x, y) in P):
        return False
    return all(interiors_disjoint(Ps[i], Ps[j]) for i in range(len(Ps)) for j in range(i + 1, len(Ps)))


def minus_union_area(P, Qs):
    """|P minus (Q_1 u ... u Q_m)| for convex P, Q_i, by exact inclusion-exclusion (DFS on positive-area
    intersections).  Returns (area, depth)."""
    Qs = [Q for Q in Qs if inter_area(P, Q) > 0]
    depth = [0]

    def rec(poly, start, k):
        tot = F(0)
        for c in range(start, len(Qs)):
            pc = clip(poly, Qs[c])
            a = area(pc)
            if a > 0:
                depth[0] = max(depth[0], k)
                tot += (-1) ** (k + 1) * a + rec(pc, c + 1, k + 1)
        return tot
    covered_by_union = rec(P, 0, 1)   # |P cap U Q|
    return area(P) - covered_by_union, depth[0]


def piece_cover(P, earlier, sq):
    """area of (P minus union(earlier)) covered by the squares sq (exact; squares have disjoint interiors)."""
    tot = F(0)
    for q in sq:
        XP = clip(verts(q), P)
        if area(XP) > 0:
            a, _ = minus_union_area(XP, earlier)
            tot += a
    return tot


# ----------------------------------------------------------------------------- walls / trapezoids
def to_bottom(p, wall, L):
    x, y = p
    return {'bottom': (x, y), 'top': (L - x, L - y), 'left': (L - y, x), 'right': (y, L - x)}[wall]


def from_bottom(p, wall, L):
    x, y = p
    return {'bottom': (x, y), 'top': (L - x, L - y), 'left': (y, L - x), 'right': (L - y, x)}[wall]


def trapezoid(wall, L, h):
    base = [(F(0), F(0)), (L, F(0)), (L - h, h), (h, h)]
    T = [from_bottom(p, wall, L) for p in base]
    assert all(to_bottom(p, wall, L) == b for p, b in zip(T, base))
    return T


def section(P, y):
    xs = []
    n = len(P)
    for k in range(n):
        (x1, y1), (x2, y2) = P[k], P[(k + 1) % n]
        if y1 == y:
            xs.append(x1)
        if (y1 - y) * (y2 - y) < 0:
            xs.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
    return (min(xs), max(xs)) if xs else None


def union_measure(ints, lo, hi):
    segs = sorted((max(a, lo), min(b, hi)) for a, b in ints if min(b, hi) > max(a, lo))
    tot, cur = F(0), None
    for a, b in segs:
        if cur is None or a > cur[1]:
            if cur is not None:
                tot += cur[1] - cur[0]
            cur = [a, b]
        else:
            cur[1] = max(cur[1], b)
    if cur is not None:
        tot += cur[1] - cur[0]
    return tot


def mw_bound(sq, wall, L, h):
    """VOIDBUDGET Lemma 3 (MW), re-implemented from the statement:
    void(T_w(h)) >= h g + sum_D d_i - 2 sum_i kappa_i e_i (h - e_i/2).  Hypotheses asserted exactly."""
    assert 0 < h <= L / 2 and h < 1
    W0, W1 = h, L - h
    ints, dsum, err = [], F(0), F(0)
    strip = [(F(-1), F(-1)), (L + 1, F(-1)), (L + 1, h), (F(-1), h)]
    for q in sq:
        P = [to_bottom(p, wall, L) for p in verts(q)]
        b = min(p[1] for p in P)
        if b >= h:
            continue
        S, C = SC(q)
        assert h <= b + C, 'MW hypothesis h <= b_i + cos t_i fails'
        # no horizontal edge on {y = h} (keeps the chords at height h interior-disjoint)
        assert not any(P[k][1] == h and P[(k + 1) % 4][1] == h for k in range(4))
        I = section(P, h)
        assert I is not None and I[1] > I[0]
        ints.append(I)
        d = h * (I[1] - I[0]) - area(clip(P, strip))
        if I[0] >= W0 and I[1] <= W1 and d > 0:
            dsum += d
        e = h - b - S
        if e > 0 and S > 0:
            err += 2 * (S / C) * e * (h - e / 2)
    g = (W1 - W0) - union_measure(ints, W0, W1)
    return h * g + dsum - err


# ----------------------------------------------------------------------------- corner triangles (VOIDBUDGET Lemma 2)
def rot_toward(d, target, r):
    cr = d[0] * target[1] - d[1] * target[0]
    if cr > 0:
        return (d[0] - r * d[1], r * d[0] + d[1])
    assert cr < 0
    return (d[0] + r * d[1], -r * d[0] + d[1])


def line_meet(P, d, Q, e):
    det = d[0] * (-e[1]) - d[1] * (-e[0])
    assert det != 0
    rx, ry = Q[0] - P[0], Q[1] - P[1]
    lam = (rx * (-e[1]) - ry * (-e[0])) / det
    return (P[0] + lam * d[0], P[1] + lam * d[1])


def corner_triangles(q):
    P = verts(q)
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    assert len(set(xs)) == 4 and len(set(ys)) == 4
    lo, hi = P[ys.index(min(ys))], P[ys.index(max(ys))]
    le, ri = P[xs.index(min(xs))], P[xs.index(max(xs))]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return {'BL': ((x0, y0), lo, le), 'BR': ((x1, y0), ri, lo), 'TR': ((x1, y1), hi, ri), 'TL': ((x0, y1), le, hi)}


def shrunk(O, A, B, r):
    dA = rot_toward((O[0] - A[0], O[1] - A[1]), (B[0] - A[0], B[1] - A[1]), r)
    dB = rot_toward((O[0] - B[0], O[1] - B[1]), (A[0] - B[0], A[1] - B[1]), r)
    return [A, B, line_meet(A, dA, B, dB)]


def beta_bound(q, r):
    S, C = SC(q)
    s2t, c2t = 2 * S * C, C * C - S * S
    s2u, c2u = 2 * r / (1 + r * r), (1 - r * r) / (1 + r * r)
    if c2t * c2u - s2t * s2u <= 0:
        return F(1, 8)
    return (s2t * c2u + c2t * s2u) / 8


def uniqueness_ok(q, r):
    S, C = SC(q)
    gap = 1 - C
    return gap > 0 and 16 * r * r / (1 + r * r) < gap * gap
