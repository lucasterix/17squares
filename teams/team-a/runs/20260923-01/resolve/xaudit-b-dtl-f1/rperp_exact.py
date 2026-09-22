"""Exact (fractions.Fraction) kernel for the relaxation R_perp and its weakening R_box.

Written by the resolver xaudit-b-dtl-f1 (Team A, run 20260923-01).  It imports nothing
from Team B or from other Team A workers.  Floats appear only in printed labels.

Configuration: container [0,L]^2 and closed unit squares Q_i = c_i + R_{theta_i}[-1/2,1/2]^2
given by rational centre (x, y) and rational (cos theta, sin theta) with cos^2+sin^2 = 1.

R1  : Q_i subset [0,L]^2.
R2  : for every line with normal n in DIRS = {(1,0),(0,1),(1,1),(1,-1)} and every offset t,
      sum_i (length of the OPEN interior chord of Q_i) <= length of the closed section of the
      container.  Checked as a continuum statement (see check_R2 for the argument).
R2ax: the same, only for n in {(1,0),(0,1)}.
R3  : the octagons O_i = Q_i cap sigma_i(Q_i) (sigma_i = mirror in the horizontal line through
      c_i, i.e. the square of angle -theta_i with the same centre) have pairwise disjoint interiors.
Rbox: the centred axis-parallel boxes of side 1/(|cos|+|sin|) have pairwise disjoint interiors.
"""
from fractions import Fraction as F

HALF = F(1, 2)
DIRS = [(1, 0), (0, 1), (1, 1), (1, -1)]


def dot(p, n):
    return p[0] * n[0] + p[1] * n[1]


def square_poly(x, y, c, s, side=1):
    """Vertices (CCW) of (x,y) + R_theta [-side/2, side/2]^2 (side = 1: the unit square;
    side = 1 + kappa: the inflated square of the neighbourhood certificate)."""
    h = F(side) / 2
    out = []
    for (u, v) in [(-h, -h), (h, -h), (h, h), (-h, h)]:
        out.append((x + c * u - s * v, y + s * u + c * v))
    return out


def clip(poly, n, lo, hi):
    """Sutherland-Hodgman clip of a convex CCW polygon by lo <= <p,n> <= hi (exact)."""
    for (sign, bound) in [(1, hi), (-1, -lo)]:
        m = (sign * n[0], sign * n[1])
        res = []
        k = len(poly)
        for j in range(k):
            p, q = poly[j], poly[(j + 1) % k]
            fp, fq = dot(p, m) - bound, dot(q, m) - bound
            if fp <= 0:
                res.append(p)
            if (fp < 0 < fq) or (fq < 0 < fp):
                lam = fp / (fp - fq)
                res.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
        # remove consecutive duplicates
        ded = []
        for p in res:
            if not ded or ded[-1] != p:
                ded.append(p)
        if len(ded) > 1 and ded[0] == ded[-1]:
            ded.pop()
        poly = ded
    return poly


def octagon_poly(x, y, c, s, side=1):
    """O = Q(theta) cap Q(-theta), both centred at (x,y) and of the given side."""
    h = F(side) / 2
    P = square_poly(x, y, c, s, side)
    # edge normals of R_{-theta}Q: R_{-theta}(1,0) = (c,-s), R_{-theta}(0,1) = (s,c)
    for n in [(c, -s), (s, c)]:
        m = dot((x, y), n)
        P = clip(P, n, m - h, m + h)
    return P


def edge_normals(poly):
    k = len(poly)
    out = []
    for j in range(k):
        p, q = poly[j], poly[(j + 1) % k]
        out.append((q[1] - p[1], p[0] - q[0]))
    return out


def interiors_disjoint(P, Q):
    """Exact: convex polygons P, Q (full-dimensional) have disjoint interiors iff some edge
    normal nu of P or Q satisfies max_P <.,nu> <= min_Q <.,nu> (or with P, Q swapped).
    Returns (bool, best_margin_label) where the label is a float of the best normalised gap."""
    best = None
    sep = False
    for nu in edge_normals(P) + edge_normals(Q):
        a = max(dot(p, nu) for p in P)
        b = min(dot(q, nu) for q in Q)
        a2 = max(dot(q, nu) for q in Q)
        b2 = min(dot(p, nu) for p in P)
        g = max(b - a, b2 - a2)
        nrm = float(nu[0] * nu[0] + nu[1] * nu[1]) ** 0.5
        lab = float(g) / nrm
        if best is None or lab > best:
            best = lab
        if g >= 0:
            sep = True
    return sep, best


def chord_extent(poly, n, t):
    """Extent along d = (-n2, n1) of the CLOSED section {p in poly: <p,n> = t} (0 if empty).
    Euclidean length = extent/|d|; the factor is common to every chord on the line."""
    d = (-n[1], n[0])
    vals = []
    k = len(poly)
    for j in range(k):
        p, q = poly[j], poly[(j + 1) % k]
        ap, aq = dot(p, n), dot(q, n)
        if ap == aq:
            if ap == t:
                vals.append(dot(p, d))
                vals.append(dot(q, d))
            continue
        lo, hi = (ap, aq) if ap < aq else (aq, ap)
        if lo <= t <= hi:
            lam = (t - ap) / (aq - ap)
            vals.append(dot(p, d) + lam * (dot(q, d) - dot(p, d)))
    if not vals:
        return F(0)
    return max(vals) - min(vals)


def support(poly, n):
    vals = [dot(p, n) for p in poly]
    return min(vals), max(vals)


def check_R1(L, squares):
    worst = None
    for q in squares:
        for (px, py) in square_poly(*q):
            m = min(px, py, L - px, L - py)
            worst = m if worst is None or m < worst else worst
    return worst >= 0, worst


def check_R2(L, squares, dirs=DIRS):
    """Continuum check of R2 on every line with normal in dirs.

    Argument: the closed chord f_i of a convex polygon is continuous
    on its support [a_i, b_i] and affine between consecutive vertex projections; the closed
    container section S likewise.  Let T be all vertex projections (squares and container).
    On an open interval between consecutive points of T each square is either active on the
    whole interval (interior chord = closed chord) or has chord 0, so G = sum chi_i - S is
    affine there and G <= 0 on it iff its two one-sided limits are <= 0; those limits are the
    values of the continuous closed chords of the active squares at the interval endpoints.
    At a point t of T with a_B <= t < b_B: chi_i(t) <= f_i(t+) for every i (equality if t is
    interior to the support, 0 at a support endpoint) and S is continuous, so G(t) <= G(t+).
    At t = b_B all interior chords vanish.  Hence the finite set of limits decides R2.
    Returns (ok, max over limits with S>0 of G/|d| as a float label, count of limits)."""
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    polys = [square_poly(*q) for q in squares]
    ok = True
    worst = None
    count = 0
    for n in dirs:
        nd = (n[0] * n[0] + n[1] * n[1]) ** 0.5
        aB, bB = support(B, n)
        sup = [support(P, n) for P in polys]
        T = set([aB, bB])
        for P in polys:
            for p in P:
                T.add(dot(p, n))
        T = sorted(t for t in T if aB <= t <= bB)
        for k in range(len(T) - 1):
            t0, t1 = T[k], T[k + 1]
            active = [i for i in range(len(polys)) if sup[i][0] <= t0 and t1 <= sup[i][1]]
            for t in (t0, t1):
                Sv = chord_extent(B, n, t)
                G = sum((chord_extent(polys[i], n, t) for i in active), F(0)) - Sv
                count += 1
                if G > 0:
                    ok = False
                if Sv > 0:
                    lab = float(G) / nd
                    if worst is None or lab > worst:
                        worst = lab
    return ok, worst, count


def check_R3(squares):
    octs = [octagon_poly(*q) for q in squares]
    ok = True
    worst = None
    bad = []
    for i in range(len(octs)):
        for j in range(i + 1, len(octs)):
            d, lab = interiors_disjoint(octs[i], octs[j])
            if not d:
                ok = False
                bad.append((i, j))
            if worst is None or lab < worst:
                worst = lab
    return ok, worst, bad


def box_side(c, s):
    return 1 / (abs(c) + abs(s))


def check_Rbox(squares):
    ok = True
    worst = None
    for i in range(len(squares)):
        xi, yi, ci, si = squares[i]
        for j in range(i + 1, len(squares)):
            xj, yj, cj, sj = squares[j]
            need = (box_side(ci, si) + box_side(cj, sj)) / 2
            g = max(abs(xi - xj) - need, abs(yi - yj) - need)
            if g < 0:
                ok = False
            worst = g if worst is None or g < worst else worst
    return ok, worst


def check_packing(squares):
    """Exact test whether the closed squares have pairwise disjoint interiors."""
    polys = [square_poly(*q) for q in squares]
    bad = []
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            d, _ = interiors_disjoint(polys[i], polys[j])
            if not d:
                bad.append((i, j))
    return len(bad) == 0, bad


def sin_fold(c, s):
    """sin of fold(theta) = dist(theta, (pi/2)Z) in [0, pi/4]; monotone in the fold."""
    return min(abs(c), abs(s))


def load(path):
    import json
    with open(path) as fh:
        d = json.load(fh)
    L = F(d['L'])
    sq = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
    return L, sq
