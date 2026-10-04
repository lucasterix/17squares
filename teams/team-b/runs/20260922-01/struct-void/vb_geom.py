"""Exact (fractions.Fraction) geometry kernel for the void-budget checks of VOID_BUDGET.tex.

No floats are used in any decision.  Squares are closed unit squares given by an exact centre
(cx, cy) and an exact unit direction (c, s) with c^2 + s^2 = 1 (Pythagorean rotations).
"""
from fractions import Fraction as F
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
V = F(11689, 2500)


# ----------------------------------------------------------------------------- data
def pyth(r):
    r = F(r)
    return (1 - r * r) / (1 + r * r), 2 * r / (1 + r * r)


def load_e1v():
    """E1V: exact rational packing at L = V (struct-extremal/e1v_certificate.json)."""
    D = json.load(open(os.path.join(RUN, 'struct-extremal', 'e1v_certificate.json')))
    assert F(D['V']) == V
    out = []
    for q in D['squares_E1V']:
        c, s = pyth(F(q['half_angle_tangent']))
        out.append(dict(i=q['i'], cx=F(q['cx']), cy=F(q['cy']), c=c, s=s))
    return out


def load_e1r():
    """E1R: exact rational packing at L = V (lp-branch/e1_rational_at_V.json)."""
    D = json.load(open(os.path.join(RUN, 'lp-branch', 'e1_rational_at_V.json')))
    assert F(D['L']) == V
    out = []
    for k, q in enumerate(D['squares']):
        out.append(dict(i=k, cx=F(q['x']), cy=F(q['y']), c=F(q['cos']), s=F(q['sin'])))
    return out


# ----------------------------------------------------------------------------- squares
def verts(q):
    cx, cy, c, s = q['cx'], q['cy'], q['c'], q['s']
    ux, uy = c / 2, s / 2
    vx, vy = -s / 2, c / 2
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def SC(q):
    """(sin tilt, cos tilt) exactly: S = min(|c|,|s|), C = max(|c|,|s|)."""
    a, b = abs(q['c']), abs(q['s'])
    return (min(a, b), max(a, b))


def tan_tilt(q):
    S, C = SC(q)
    return S / C


def check_unit(q):
    assert q['c'] * q['c'] + q['s'] * q['s'] == 1


def proj(P, n):
    vals = [n[0] * p[0] + n[1] * p[1] for p in P]
    return min(vals), max(vals)


def edge_normals(P):
    out = []
    for k in range(len(P)):
        a, b = P[k], P[(k + 1) % len(P)]
        out.append((b[1] - a[1], a[0] - b[0]))
    return out


def interiors_disjoint(P, Q):
    """Convex polygons: interiors disjoint iff weakly separated along an edge normal of P or Q."""
    for n in edge_normals(P) + edge_normals(Q):
        a0, a1 = proj(P, n)
        b0, b1 = proj(Q, n)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def admissible(sq, L):
    Ps = [verts(q) for q in sq]
    for q in sq:
        check_unit(q)
    for P in Ps:
        for (x, y) in P:
            if not (0 <= x <= L and 0 <= y <= L):
                return False
    for i in range(len(Ps)):
        for j in range(i + 1, len(Ps)):
            if not interiors_disjoint(Ps[i], Ps[j]):
                return False
    return True


# ----------------------------------------------------------------------------- polygons
def area_signed(P):
    s = F(0)
    for k in range(len(P)):
        x1, y1 = P[k]
        x2, y2 = P[(k + 1) % len(P)]
        s += x1 * y2 - x2 * y1
    return s / 2


def area(P):
    if len(P) < 3:
        return F(0)
    return abs(area_signed(P))


def ccw(P):
    return P if area_signed(P) > 0 else P[::-1]


def clip(subj, clipper):
    """Exact Sutherland-Hodgman: subj (convex) intersected with convex clipper."""
    C = ccw(clipper)
    out = list(subj)
    for k in range(len(C)):
        A, B = C[k], C[(k + 1) % len(C)]
        inp, out = out, []
        if not inp:
            break

        def side(p):
            return (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        for j in range(len(inp)):
            p, r = inp[j], inp[(j + 1) % len(inp)]
            fp, fr = side(p), side(r)
            if fp >= 0:
                out.append(p)
            if (fp < 0 < fr) or (fr < 0 < fp):
                t = fp / (fp - fr)
                out.append((p[0] + t * (r[0] - p[0]), p[1] + t * (r[1] - p[1])))
    return out


def inter_area(P, Q):
    return area(clip(P, Q))


# ----------------------------------------------------------------------------- corner triangles
def rot_toward(d, target, tan_tau):
    """rotate direction d by the angle tau (tan tau = tan_tau) towards direction target (unnormalised)."""
    cr = d[0] * target[1] - d[1] * target[0]
    r = tan_tau
    if cr > 0:   # counter-clockwise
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
    """the four closed corner triangles of the axis bounding box of a tilted square:
    dict name -> (O, A, B) with right angle at O, hypotenuse AB an edge of q."""
    P = verts(q)
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    assert len(set(xs)) == 4 and len(set(ys)) == 4, 'square must be tilted'
    lo = P[ys.index(min(ys))]
    hi = P[ys.index(max(ys))]
    le = P[xs.index(min(xs))]
    ri = P[xs.index(max(xs))]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return {'BL': ((x0, y0), lo, le), 'BR': ((x1, y0), ri, lo),
            'TR': ((x1, y1), hi, ri), 'TL': ((x0, y1), le, hi)}


def shrunk(O, A, B, tan_tau):
    """Delta^-: triangle on base AB whose base angles are those of (O,A,B) reduced by tau."""
    dA = rot_toward((O[0] - A[0], O[1] - A[1]), (B[0] - A[0], B[1] - A[1]), tan_tau)
    dB = rot_toward((O[0] - B[0], O[1] - B[1]), (A[0] - B[0], A[1] - B[1]), tan_tau)
    Om = line_meet(A, dA, B, dB)
    return [A, B, Om]


def beta_bound(q, tan_tau):
    """exact rational beta = sin(min(2t+2tau, pi/2))/8 for the owner tilt t and tan tau."""
    S, C = SC(q)
    s2t, c2t = 2 * S * C, C * C - S * S
    r = tan_tau
    s2u, c2u = 2 * r / (1 + r * r), (1 - r * r) / (1 + r * r)
    cos_sum = c2t * c2u - s2t * s2u
    if cos_sum <= 0:
        return F(1, 8)
    return (s2t * c2u + c2t * s2u) / 8


def uniqueness_ok(q, tan_tau):
    """cos t + 4 sin tau < 1, with sin tau = tan_tau/sqrt(1+tan_tau^2): exact test."""
    S, C = SC(q)
    gap = 1 - C
    if gap <= 0:
        return False
    # 4 sin tau < gap  <=>  16 tan^2/(1+tan^2) < gap^2
    return 16 * tan_tau * tan_tau / (1 + tan_tau * tan_tau) < gap * gap


# ----------------------------------------------------------------------------- walls
def to_bottom(p, wall, L):
    x, y = p
    if wall == 'bottom':
        return (x, y)
    if wall == 'top':
        return (L - x, L - y)
    if wall == 'left':
        return (L - y, x)
    if wall == 'right':
        return (y, L - x)
    raise ValueError(wall)


def trapezoid(wall, L, h):
    """T_w(h) in original coordinates (image of {0<=y<=h, y<=x<=L-y} under the wall symmetry)."""
    base = [(F(0), F(0)), (L, F(0)), (L - h, h), (h, h)]
    inv = {'bottom': lambda p: p, 'top': lambda p: (L - p[0], L - p[1]),
           'left': lambda p: (p[1], L - p[0]), 'right': lambda p: (L - p[1], p[0])}[wall]
    T = [inv(p) for p in base]
    for p in T:  # sanity: maps back
        assert to_bottom(p, wall, L) in base
    return T


def section(P, y):
    """x-interval of the closed convex polygon P on the line {y}, or None."""
    xs = []
    n = len(P)
    for k in range(n):
        (x1, y1), (x2, y2) = P[k], P[(k + 1) % n]
        if y1 == y:
            xs.append(x1)
        if (y1 - y) * (y2 - y) < 0:
            t = (y - y1) / (y2 - y1)
            xs.append(x1 + t * (x2 - x1))
    return (min(xs), max(xs)) if xs else None


def union_measure(ints, lo, hi):
    segs = sorted((max(a, lo), min(b, hi)) for a, b in ints if min(b, hi) > max(a, lo))
    tot = F(0)
    cur = None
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
    """Lemma MW lower bound for void(T_w(h)):  h*g + sum_{D} d_i - 2 sum_j kappa_j e_j (h - e_j/2).
    Returns (bound, details).  Asserts the lemma's hypotheses exactly."""
    assert 0 < h <= L / 2 and h < 1
    W0, W1 = h, L - h
    ints = []
    dsum = F(0)
    err = F(0)
    members = []
    strip = [(F(-1), F(-1)), (L + 1, F(-1)), (L + 1, h), (F(-1), h)]
    for q in sq:
        P = [to_bottom(p, wall, L) for p in verts(q)]
        b = min(p[1] for p in P)
        if b >= h:
            continue                      # does not meet the open strip
        S, C = SC(q)
        assert h <= b + C, 'MW hypothesis h <= b_i + cos t_i fails'
        I = section(P, h)
        assert I is not None and I[1] > I[0]
        ints.append(I)
        a = area(clip(P, strip))          # |Q_i cap strip|
        d = h * (I[1] - I[0]) - a
        horiz_edge = (S == 0) and (b == h or b + 1 == h)
        if I[0] >= W0 and I[1] <= W1 and d > 0 and not horiz_edge:
            dsum += d
        e = h - b - S
        if e > 0 and S > 0:
            kap = S / C
            err += 2 * kap * e * (h - e / 2)
        members.append((q['i'], b, S, I, d))
    g = (W1 - W0) - union_measure(ints, W0, W1)
    return h * g + dsum - err, dict(g=g, dsum=dsum, err=err, members=members)


def actual_void(sq, poly):
    return area(poly) - sum(inter_area(verts(q), poly) for q in sq)
