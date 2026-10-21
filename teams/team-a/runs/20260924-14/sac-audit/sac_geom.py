"""Independent exact geometry for the sac-audit (Team A, run 20260924-14).

Written by the non-author auditor. It does NOT import or copy the master's
shared_sine.py / replay.py. All certificate arithmetic is fractions.Fraction.

Conventions: a square is (cx, cy, c, s, side) with c*c + s*s == 1 exactly;
its frame is e1 = (c, s), e2 = J e1 = (-s, c); the square is
{centre + side/2 * (x e1 + y e2) : |x|, |y| <= 1} (closed).
Interior-disjointness allows boundary contact.
"""
from fractions import Fraction as F
from itertools import product

EPS = F(1, 64)
CSTAR = 1 - EPS * EPS / 2          # 8191/8192


def J(v):
    return (-v[1], v[0])


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]


def sub(u, v):
    return (u[0] - v[0], u[1] - v[1])


def sq(cx, cy, c, s, side=F(1)):
    q = (F(cx), F(cy), F(c), F(s), F(side))
    if q[2] * q[2] + q[3] * q[3] != 1:
        raise ValueError('frame is not a unit rotation frame')
    if q[4] <= 0:
        raise ValueError('side must be positive')
    return q


def centre(q):
    return (q[0], q[1])


def frame(q):
    e1 = (q[2], q[3])
    return e1, J(e1)


def verts(q):
    e1, e2 = frame(q)
    h = q[4] / 2
    return [(q[0] + h * (x * e1[0] + y * e2[0]), q[1] + h * (x * e1[1] + y * e2[1]))
            for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]   # counter-clockwise


def support(q, n):
    """Centred support function h_q(n) = side/2 (|<n,e1>| + |<n,e2>|)."""
    e1, e2 = frame(q)
    return q[4] / 2 * (abs(dot(n, e1)) + abs(dot(n, e2)))


def margin(qa, qb, n):
    """min_{y in qb} <n,y> - max_{x in qa} <n,x>  (n need not be unit)."""
    return dot(n, sub(centre(qb), centre(qa))) - support(qa, n) - support(qb, n)


def sat_best(qa, qb):
    """Largest directed margin over the 8 SAT normals (edge normals of both)."""
    best = None
    for q in (qa, qb):
        for e in frame(q):
            for sg in (1, -1):
                n = (sg * e[0], sg * e[1])
                m = margin(qa, qb, n)
                if best is None or m > best[0]:
                    best = (m, n)
    return best


def sat_disjoint(qa, qb):
    return sat_best(qa, qb)[0] >= 0


# ---- independent second decision method: exact convex clipping -------------

def clip(poly, n, t):
    """Clip polygon (list of points) to the closed half-plane <n,x> <= t."""
    out = []
    k = len(poly)
    for i in range(k):
        p, q = poly[i], poly[(i + 1) % k]
        fp, fq = dot(n, p) - t, dot(n, q) - t
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    return out


def area2(poly):
    k = len(poly)
    return sum(poly[i][0] * poly[(i + 1) % k][1] - poly[(i + 1) % k][0] * poly[i][1]
               for i in range(k))


def strictly_inside(q, x):
    e1, e2 = frame(q)
    d = sub(x, centre(q))
    return abs(dot(d, e1)) < q[4] / 2 and abs(dot(d, e2)) < q[4] / 2


def overlap_witness(qa, qb):
    """Return an exact point interior to both squares, or None if interiors are
    disjoint. Intersection of two convex polygons has positive area iff their
    interiors meet; the vertex average of a positive-area convex polygon is
    interior to it."""
    poly = verts(qa)
    e1, e2 = frame(qb)
    h = qb[4] / 2
    c = centre(qb)
    for e in (e1, e2):
        for sg in (1, -1):
            n = (sg * e[0], sg * e[1])
            poly = clip(poly, n, dot(n, c) + h)
            if not poly:
                return None
    if len(poly) < 3 or area2(poly) == 0:
        return None
    k = len(poly)
    x = (sum(p[0] for p in poly) / k, sum(p[1] for p in poly) / k)
    if not (strictly_inside(qa, x) and strictly_inside(qb, x)):
        raise AssertionError('vertex average not interior: clipping bug')
    return x


def wall_margin(q, L):
    return min(min(x, y, L - x, L - y) for x, y in verts(q))


def half_angle_frame(m):
    m = F(m)
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def corner_wb(n):
    """w(n), b(n) with sgn(0) := +1 (the paper allows either sign)."""
    sg = lambda x: 1 if x >= 0 else -1
    return abs(n[0]) + abs(n[1]), n[1] * sg(n[0]) - n[0] * sg(n[1])


# ---- independent eight-branch common-sine kernel ----------------------------

def _branch_interval(rows, eps=EPS):
    """rows: list of (const, coef) meaning const + coef*t >= 0. Returns closed
    interval (lo, hi) intersected with [-eps, eps], or None."""
    lo, hi = -eps, eps
    for k0, k1 in rows:
        if k1 == 0:
            if k0 < 0:
                return None
        elif k1 > 0:
            lo = max(lo, -k0 / k1)
        else:
            hi = min(hi, -k0 / k1)
    return (lo, hi) if lo <= hi else None


def _relax(a0, clow):
    # max of a0*cos over cos in [clow, 1]
    return a0 if a0 >= 0 else a0 * clow


def branch_intervals(a, obst, clow):
    """All eight directed SAT branches for a unit square with centre a and angle
    alpha (|alpha| <= EPS, cos alpha >= clow) against a fixed obstacle, each
    relaxed to a closed t = sin(alpha) interval. Returns a list (possibly with
    None for infeasible branches) of length 8."""
    res = []
    p = centre(obst)
    l = obst[4]
    # obstacle-owned directed normals n: <n,p-a> - l/2 - <n,v>cos - <n,Jv>sin >= 0
    for e in frame(obst):
        for sg in (1, -1):
            n = (sg * e[0], sg * e[1])
            base = dot(n, sub(p, a)) - l / 2
            rows = []
            for v in product((F(-1, 2), F(1, 2)), repeat=2):
                a0 = -dot(n, v)
                b0 = -dot(n, J(v))
                rows.append((base + _relax(a0, clow), b0))
            res.append(_branch_interval(rows))
    # moving-owned directed normals R_alpha n0:
    #   <n0,z-a> cos + <J n0, z-a> sin - 1/2 >= 0 for every obstacle vertex z
    for n0 in ((F(1), F(0)), (F(-1), F(0)), (F(0), F(1)), (F(0), F(-1))):
        rows = []
        for z in verts(obst):
            dz = sub(z, a)
            rows.append((_relax(dot(n0, dz), clow) - F(1, 2), dot(J(n0), dz)))
        res.append(_branch_interval(rows))
    return res


def _union(ivs):
    ivs = sorted(iv for iv in ivs if iv is not None)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def _intersect(A, B):
    out = []
    for lo1, hi1 in A:
        for lo2, hi2 in B:
            lo, hi = max(lo1, lo2), min(hi1, hi2)
            if lo <= hi:
                out.append((lo, hi))
    return _union(out)


def common_sine_set(a, obstacles, clow):
    S = [(-EPS, EPS)]
    for o in obstacles:
        S = _intersect(S, _union(branch_intervals(a, o, clow)))
        if not S:
            return []
    return S


def contract(a, obstacles, max_rounds=10):
    clow = CSTAR
    hist = []
    for _ in range(max_rounds):
        S = common_sine_set(a, obstacles, clow)
        hist.append((clow, S))
        if not S:
            break
        T = max(max(abs(lo), abs(hi)) for lo, hi in S)
        new = max(clow, 1 - T * T / (1 + clow))
        if new == clow:
            break
        clow = new
    return hist
