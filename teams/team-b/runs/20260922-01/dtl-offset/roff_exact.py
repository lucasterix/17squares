"""Exact geometry for the relaxation R_off (worker dtl-offset, round 20260922-01).

Python 3.12 standard library only; every certified quantity is a fractions.Fraction.
Do not run with python -O (assertions are part of the certificate).

Pieces of a unit square Q_i = c_i + R(theta_i)[-1/2,1/2]^2 with rational (cos, sin),
C = |cos|, S = |sin|, Cm = max(C,S), Sm = min(C,S):
  O_i = Q_i cap (c_i + R(-theta_i)[-1/2,1/2]^2)             octagon core (sign-blind rules)
  Z_i = Q_i cap (c_i + [-rho, rho]^2),  rho = (C+S)/2 - |C-S| C S          axis offset rules
  D_i = Q_i cap {|(x-c_x)+(y-c_y)| <= rd, |(x-c_x)-(y-c_y)| <= rd},
        rd = Cm - Sm (Cm^2 - Sm^2)                                     diagonal offset rules
(OFFSET.tex, Theorems 3 and 6 (axis and diagonal two-line rules): int Z_i and int D_i are exactly the sets of points certified
for Q_i by valid two-line rules in the axis resp. diagonal frame.)
"""
import json
import itertools
from fractions import Fraction as F

HALF = F(1, 2)
NORMALS = [(1, 0), (0, 1), (1, 1), (1, -1)]


# ---------------------------------------------------------------- polygons
def area2(P):
    a = F(0)
    m = len(P)
    for k in range(m):
        a += P[k][0] * P[(k + 1) % m][1] - P[(k + 1) % m][0] * P[k][1]
    return a


def ccw(P):
    return P if area2(P) > 0 else list(reversed(P))


def dedup(P):
    out = []
    for v in P:
        if not out or out[-1] != v:
            out.append(v)
    while len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out


def clip_half(P, n, off):
    """P cap {p : <p,n> <= off} (closed), Sutherland-Hodgman for one half-plane."""
    out = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        da = A[0] * n[0] + A[1] * n[1] - off
        db = B[0] * n[0] + B[1] * n[1] - off
        if da <= 0:
            out.append(A)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
    return dedup(out)


def clip_convex(P, K):
    """P cap K for convex K given ccw."""
    m = len(K)
    out = list(P)
    for k in range(m):
        A, B = K[k], K[(k + 1) % m]
        n = (B[1] - A[1], A[0] - B[0])          # outward normal of a ccw edge
        out = clip_half(out, n, n[0] * A[0] + n[1] * A[1])
        if len(out) < 3:
            return out
    return out


def edge_normals(P):
    m = len(P)
    return [(P[(k + 1) % m][1] - P[k][1], P[k][0] - P[(k + 1) % m][0]) for k in range(m)]


def proj(P, n):
    vals = [v[0] * n[0] + v[1] * n[1] for v in P]
    return min(vals), max(vals)


def weakly_separated(P, R):
    """True iff int P cap int R is empty (P, R convex with nonempty interior); returns witness axis."""
    for n in edge_normals(P) + edge_normals(R):
        a0, a1 = proj(P, n)
        b0, b1 = proj(R, n)
        if a1 <= b0 or b1 <= a0:
            return True, n
    return False, None


def strictly_inside_square(p, sq):
    x, y, c, s = sq
    dx, dy = p[0] - x, p[1] - y
    return abs(c * dx + s * dy) < HALF and abs(-s * dx + c * dy) < HALF


# ---------------------------------------------------------------- pieces
def square_vertices(x, y, c, s):
    return ccw([(x + c * u - s * v, y + s * u + c * v) for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF))])


def rho_axis(c, s):
    C, S = abs(c), abs(s)
    return (C + S) / 2 - abs(C - S) * C * S


def rho_diag(c, s):
    C, S = max(abs(c), abs(s)), min(abs(c), abs(s))
    return C - S * (C * C - S * S)


def pieces(sq, keys=('O', 'Z', 'D')):
    x, y, c, s = sq
    assert c * c + s * s == 1
    Q = square_vertices(x, y, c, s)
    out = {'Q': Q}
    if c == 0 or s == 0:
        for k in keys:
            out[k] = Q
        return out
    if 'O' in keys:
        out['O'] = ccw(clip_convex(Q, square_vertices(x, y, c, -s)))
    if 'Z' in keys:
        r = rho_axis(c, s)
        Z = Q
        for n, off in (((1, 0), x + r), ((-1, 0), -x + r), ((0, 1), y + r), ((0, -1), -y + r)):
            Z = clip_half(Z, n, off)
        out['Z'] = ccw(Z)
    if 'D' in keys:
        r = rho_diag(c, s)
        D = Q
        for n in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            D = clip_half(D, n, n[0] * x + n[1] * y + r)
        out['D'] = ccw(D)
    for k in keys:
        assert len(out[k]) >= 3 and area2(out[k]) > 0
    return out


# ---------------------------------------------------------------- input
def load(path):
    W = json.load(open(path, encoding='utf-8'))
    L = F(W['L'])
    sq = []
    for q in W['squares']:
        if 'cos' in q:
            x, y, c, s = F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])
        else:  # E1V format: half-angle tangent
            t = F(q['half_angle_tangent'])
            x, y = F(q['cx']), F(q['cy'])
            c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        assert c * c + s * s == 1, 'cos^2+sin^2 != 1'
        sq.append((x, y, c, s))
    return L, sq


# ---------------------------------------------------------------- R1
def check_R1(L, sq):
    worst = None
    for q in sq:
        for (vx, vy) in square_vertices(*q):
            m = min(vx, vy, L - vx, L - vy)
            worst = m if worst is None or m < worst else worst
    return worst >= 0, worst


# ---------------------------------------------------------------- R2 (continuum)
def closed_chord(P, n, t):
    """(umin, umax) of {p in P : <p,n> = t}, u = <p,d>, d = (-n2, n1); None if empty."""
    d = (-n[1], n[0])
    us = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        ga = A[0] * n[0] + A[1] * n[1]
        gb = B[0] * n[0] + B[1] * n[1]
        ua = A[0] * d[0] + A[1] * d[1]
        ub = B[0] * d[0] + B[1] * d[1]
        if ga == t:
            us.append(ua)
        if (ga - t) * (gb - t) < 0:
            us.append(ua + (t - ga) / (gb - ga) * (ub - ua))
    if not us:
        return None
    return min(us), max(us)


def check_R2(L, sq):
    """sup over all lines with normal in NORMALS of (sum of interior chords - interior section),
    in units of the parameter u (true length = u / |n|).  Proof of the one-sided-limit reduction:
    OFFSET.tex, Lemma (continuum line budgets)."""
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    SQ = [square_vertices(*q) for q in sq]
    worst, where = None, None
    for n in NORMALS:
        sup = [proj(P, n) for P in SQ]
        b0, b1 = proj(B, n)
        bps = sorted(set([v[0] * n[0] + v[1] * n[1] for P in SQ + [B] for v in P]))
        for a, b in zip(bps, bps[1:]):
            act = [i for i in range(len(SQ)) if sup[i][0] <= a and b <= sup[i][1]]
            if not (b0 <= a and b <= b1):
                assert not act
                continue
            if not act:          # no square meets the open strip: sum chi - S = -S <= 0 there
                continue
            for t in (a, b):
                tot = F(0)
                for i in act:
                    u0, u1 = closed_chord(SQ[i], n, t)
                    tot += u1 - u0
                c0, c1 = closed_chord(B, n, t)
                g = tot - (c1 - c0)
                if worst is None or g > worst:
                    worst, where = g, (n, t)
    return worst <= 0, worst, where


# ---------------------------------------------------------------- R3 / R5
def check_pieces(sq, keys):
    """all pairs i<j, all piece pairs (P in keys of i, R in keys of j): int P cap int R empty."""
    PC = [pieces(q, keys) for q in sq]
    bad = []
    npairs = 0
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            # quick reject: bounding boxes of the whole squares
            bi = (proj(PC[i]['Q'], (1, 0)), proj(PC[i]['Q'], (0, 1)))
            bj = (proj(PC[j]['Q'], (1, 0)), proj(PC[j]['Q'], (0, 1)))
            if bi[0][1] <= bj[0][0] or bj[0][1] <= bi[0][0] or bi[1][1] <= bj[1][0] or bj[1][1] <= bi[1][0]:
                continue
            for ki in keys:
                for kj in keys:
                    npairs += 1
                    ok, _ = weakly_separated(PC[i][ki], PC[j][kj])
                    if not ok:
                        I = clip_convex(PC[i][ki], PC[j][kj])
                        assert len(I) >= 3 and area2(I) > 0
                        bad.append((i, j, ki, kj, area2(I) / 2))
    return not bad, bad, npairs


# ---------------------------------------------------------------- overlaps of the squares
def overlap_point(sq, i, j):
    I = clip_convex(square_vertices(*sq[i]), square_vertices(*sq[j]))
    if len(I) < 3 or area2(I) == 0:
        return None
    p = (sum(v[0] for v in I) / len(I), sum(v[1] for v in I) / len(I))
    assert strictly_inside_square(p, sq[i]) and strictly_inside_square(p, sq[j])
    return p


def overlapping_pairs(sq):
    res = []
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            p = overlap_point(sq, i, j)
            if p is not None:
                res.append((i, j, p))
    return res


# ---------------------------------------------------------------- R4' (anchoring, optional)
def greedy_slack(items, s0, s1):
    """items sorted by anchor: (alpha, beta, ell) with anchor [alpha,beta] inside the chord of length ell.
    Returns the minimal slack of the leftmost greedy placement (>= 0 iff feasible): the minimum of
    al - (end of the previous placed chord or s0), s1 - (end of the last chord), and the violated
    chord-versus-anchor lengths ell - (be - al) if any."""
    slack = None
    cur = s0
    for (al, be, ell) in items:
        v = ell - (be - al)          # chord at least as long as its anchor (always 0 for axis squares:
        if v < 0:                    # anchor = whole chord), so it enters the reported slack only if violated
            slack = v if slack is None or v < slack else slack
        # leftmost feasible left end is x = max(cur, be - ell); feasibility needs x <= al, i.e.
        # al - cur >= 0 and ell - (be - al) >= 0 (the latter handled above); report al - cur
        v = al - cur
        slack = v if slack is None or v < slack else slack
        x = max(cur, be - ell)
        cur = x + ell
    v = s1 - cur
    return v if slack is None or v < slack else slack


def check_R4(L, sq, keys):
    """On every line of the four directions, the squares whose anchor set (union of the pieces in `keys`)
    has interior meeting the line admit closed chord intervals with pairwise disjoint interiors inside
    the closed section, each containing the convex hull of its closed piece chords."""
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    PC = [pieces(q, keys) for q in sq]
    worst, where = None, None
    for n in NORMALS:
        bps = set(v[0] * n[0] + v[1] * n[1] for v in B)
        for P in PC:
            for k in ['Q'] + list(keys):
                bps.update(v[0] * n[0] + v[1] * n[1] for v in P[k])
        bps = sorted(bps)
        supp = [[proj(P[k], n) for k in keys] for P in PC]
        for a, b in zip(bps, bps[1:]):
            act = [i for i in range(len(sq)) if any(s0 <= a and b <= s1 for (s0, s1) in supp[i])]
            if not act:
                continue
            mid = (a + b) / 2

            def anchor(i, t):
                lo, hi = None, None
                for k, (s0, s1) in zip(keys, supp[i]):
                    if s0 <= a and b <= s1:
                        u0, u1 = closed_chord(PC[i][k], n, t)
                        lo = u0 if lo is None or u0 < lo else lo
                        hi = u1 if hi is None or u1 > hi else hi
                return lo, hi
            order = sorted(act, key=lambda i: anchor(i, mid)[0])
            for i, j in zip(order, order[1:]):
                if not anchor(i, mid)[1] <= anchor(j, mid)[0]:
                    return False, None, ('anchors overlap', n, mid, i, j)
            for t in (a, b):
                items = []
                for i in order:
                    al, be = anchor(i, t)
                    u0, u1 = closed_chord(PC[i]['Q'], n, t)
                    items.append((al, be, u1 - u0))
                c0, c1 = closed_chord(B, n, t)
                sl = greedy_slack(items, c0, c1)
                if worst is None or sl < worst:
                    worst, where = sl, (n, t)
    return worst >= 0, worst, where
