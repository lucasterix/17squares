"""wall_core.py -- geometry of container-aware line rules (worker dtl-wall, round 20260922-01).

Stdlib only.  With fractions.Fraction inputs every function is exact (certificates); with float
inputs the same code is used for DISCOVERY ONLY.  Never run with python -O.

Conventions (WALL.tex, Section 1)
  square Q' = c + R_theta [-1/2,1/2]^2 stored as (cx, cy, C, S), C = cos theta, S = sin theta,
  C^2 + S^2 = 1 (rational for certificates).  Edge normals n1 = (C, S), n2 = (-S, C);
  int Q' = {v : |<v - c, n_k>| < 1/2, k = 1, 2}.  Fold data ca = max(|C|,|S|), sa = min(|C|,|S|).
  Probe coordinates use UNNORMALISED normals x:(1,0), y:(0,1), s:(1,1), d:(1,-1).
  Plateau half-widths in these units (WALL.tex Lemma 1, from COUPLED (W)):
     axis  pa = (ca - sa)/2,   diagonal  pd = sa.
  Container [0,L]^2: the square is contained iff c lies in Cont = [w/2, L-w/2]^2, w = ca + sa.
  Gaps: gL = cx - w/2, gR = L - w/2 - cx, gB = cy - w/2, gT = L - w/2 - cy.

Certified sets (WALL.tex Theorem 3 / Proposition 5): for a rule type with non-parallel directions
(u, v), with t = (t_u, t_v) in the box [-pu,pu] x [-pv,pv] and the plateau parallelogram
P'_t = {z : |<z,u> - t_u| <= pu, |<z,v> - t_v| <= pv} (relative to c), K_t = P'_t cap (Cont - c),
the certified set (relative to c) is  U_t Rect(K_t),  Rect(K) = {m : K subset of int(m + Q_theta)}
= {m : <m,n> + 1/2 > h_K(n) for n in {+-n1, +-n2}}.  h_K(n) is the minimum over basic dual
solutions (pairs of constraint normals whose cone contains n) of affine functions of t, so the
certified set is the finite union over one dual solution per n of projections of polyhedra in
(m, t) (Fourier-Motzkin).  Each projection is a subset, and the union is the whole set.
"""
from fractions import Fraction as F
from itertools import product

HALF = F(1, 2)


def _tol(x):
    """0 for exact numbers; a small tolerance for floats (DISCOVERY ONLY)."""
    return 1e-11 if isinstance(x, float) else 0


# ---------------------------------------------------------------- basic polygon tools

def area2(P):
    n = len(P)
    return sum(P[k][0] * P[(k + 1) % n][1] - P[(k + 1) % n][0] * P[k][1] for k in range(n))


def ccw(P):
    return P if area2(P) >= 0 else list(reversed(P))


def dedup(P):
    out = []
    for v in P:
        if not out or out[-1] != v:
            out.append(v)
    while len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out


def clip(P, a, b, c):
    """convex polygon P (ccw) cut by the closed half-plane a*x + b*y <= c."""
    out = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        da = a * A[0] + b * A[1] - c
        db = a * B[0] + b * B[1] - c
        if da <= 0:
            out.append(A)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
    return dedup(out)


def box(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def halfplanes_of(P):
    """(a, b, c) with P = {a x + b y <= c} for a ccw convex polygon with >= 3 vertices."""
    H = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        a, b = B[1] - A[1], -(B[0] - A[0])
        H.append((a, b, a * A[0] + b * A[1]))
    return H


def intersect(P, R):
    out = P
    for (a, b, c) in halfplanes_of(R):
        out = clip(out, a, b, c)
        if len(out) < 3:
            return []
    return out


def inter_area2(P, R):
    """2 x area of the intersection of two convex polygons (0 iff interiors disjoint)."""
    if len(P) < 3 or len(R) < 3:
        return 0
    I = intersect(P, R)
    return area2(I) if len(I) >= 3 else 0


def inside_strict(p, P):
    return all(a * p[0] + b * p[1] < c for (a, b, c) in halfplanes_of(P))


def centroid_vertices(P):
    k = len(P)
    return (sum(v[0] for v in P) / k, sum(v[1] for v in P) / k)


# ---------------------------------------------------------------- squares

class Sq:
    """closed unit square c + R_theta Q with rational (C, S)."""

    def __init__(self, cx, cy, C, S):
        self.cx, self.cy, self.C, self.S = cx, cy, C, S
        self.ca, self.sa = max(abs(C), abs(S)), min(abs(C), abs(S))
        self.w = self.ca + self.sa
        self.n1 = (C, S)
        self.n2 = (-S, C)

    def axis(self):
        return self.sa == 0

    def vertices(self):
        C, S = self.C, self.S
        return ccw([(self.cx + C * u - S * v, self.cy + S * u + C * v)
                    for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF))])

    def rel_vertices(self):
        C, S = self.C, self.S
        return ccw([(C * u - S * v, S * u + C * v)
                    for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF))])

    def gaps(self, L):
        h = self.w / 2
        return dict(L=self.cx - h, R=L - h - self.cx, B=self.cy - h, T=L - h - self.cy)

    def contains_strict(self, p):
        dx, dy = p[0] - self.cx, p[1] - self.cy
        return all(abs(dx * n[0] + dy * n[1]) < HALF for n in (self.n1, self.n2))

    def pa(self):
        return (self.ca - self.sa) / 2

    def pd(self):
        return self.sa


def shift(P, c):
    return [(v[0] + c[0], v[1] + c[1]) for v in P]


# ---------------------------------------------------------------- R_off pieces (relative to centre)

def piece_Z(sq):
    r = sq.w / 2 - (sq.ca - sq.sa) * sq.ca * sq.sa
    P = sq.rel_vertices()
    for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P = clip(P, a, b, r)
    return P


def piece_D(sq):
    r = sq.ca - sq.sa * (sq.ca * sq.ca - sq.sa * sq.sa)
    P = sq.rel_vertices()
    for (a, b) in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        P = clip(P, a, b, r)
    return P


def piece_O(sq):
    P = sq.rel_vertices()
    C, S = sq.C, sq.S
    for m in ((C, -S), (S, C)):
        for sgn in (1, -1):
            P = clip(P, sgn * m[0], sgn * m[1], HALF)
    return P


# ---------------------------------------------------------------- rule types

# non-parallel pairs: (name, u, kind_u, v, kind_v); kind 'a' = axis plateau, 'd' = diagonal plateau
PAIR_TYPES = [
    ('AX', (1, 0), 'a', (0, 1), 'a'),
    ('DG', (1, 1), 'd', (1, -1), 'd'),
    ('OXs', (1, 0), 'a', (1, 1), 'd'),
    ('OXd', (1, 0), 'a', (1, -1), 'd'),
    ('OYs', (0, 1), 'a', (1, 1), 'd'),
    ('OYd', (0, 1), 'a', (1, -1), 'd'),
]
# parallel pairs (two lines of one direction; minimal hypothesis set = the line through c)
PAR_TYPES = [('Px', (1, 0)), ('Py', (0, 1)), ('Ps', (1, 1)), ('Pd', (1, -1))]


def plateau(sq, kind):
    return sq.pa() if kind == 'a' else sq.pd()


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def generators(sq, L, u, pu, v, pv, walls='near'):
    """constraint normals g with affine right-hand sides b(t) = (alpha, gamma_u, gamma_v):
    {z : <z, g> <= alpha + gamma_u t_u + gamma_v t_v}.  Walls are included when they can cut
    some plateau window containing 0 (gap < 2 h_{P'_0}(e)); otherwise they are redundant."""
    G = [(u, (pu, 1, 0)), ((-u[0], -u[1]), (pu, -1, 0)),
         (v, (pv, 0, 1)), ((-v[0], -v[1]), (pv, 0, -1))]
    g = sq.gaps(L)
    # vertices of P'_0 (solve <z,u> = +-pu, <z,v> = +-pv)
    det = _cross(u, v)
    verts = []
    for a in (pu, -pu):
        for b in (pv, -pv):
            verts.append(((a * v[1] - b * u[1]) / det, (u[0] * b - v[0] * a) / det))
    for (e, key) in (((1, 0), 'R'), ((-1, 0), 'L'), ((0, 1), 'T'), ((0, -1), 'B')):
        h = max(_dot(z, e) for z in verts)
        if walls == 'all' or g[key] < 2 * h:
            G.append((e, (g[key], 0, 0)))
    return G


def dual_values(n, G):
    """all basic dual solutions of max <z,n> over {z : <z,g> <= b_g}: affine values (alpha, gu, gv)."""
    vals = set()
    for (g, b) in G:
        if _cross(g, n) == 0 and _dot(g, n) > 0:
            lam = _dot(g, n) / _dot(g, g)
            vals.add(tuple(lam * x for x in b))
    tl = _tol(n[0])
    m = len(G)
    for i in range(m):
        g1, b1 = G[i]
        for j in range(i + 1, m):
            g2, b2 = G[j]
            det = _cross(g1, g2)
            if det == 0:
                continue
            l1 = _cross(n, g2) / det
            l2 = _cross(g1, n) / det
            if l1 >= -tl and l2 >= -tl:
                l1, l2 = max(l1, 0 * l1), max(l2, 0 * l2)
                vals.add(tuple(l1 * x + l2 * y for x, y in zip(b1, b2)))
    return list(vals)


def prune_dominated(vals, pu, pv):
    """drop val2 if some other val1 <= val2 on the whole box |t_u| <= pu, |t_v| <= pv (its combos are subsets)."""
    vals = sorted(set(vals))
    keep = []
    for i, v2 in enumerate(vals):
        dom = False
        for j, v1 in enumerate(vals):
            if i == j:
                continue
            d = (v2[0] - v1[0]) - abs(v2[1] - v1[1]) * pu - abs(v2[2] - v1[2]) * pv
            tl = _tol(d)
            if d > tl or (abs(d) <= tl and j < i):
                dom = True
                break
        if not dom:
            keep.append(v2)
    return keep


def _div(x, y):
    if isinstance(x, int) and isinstance(y, int):
        return F(x, y)
    return x / y


def _normalize(cons):
    """cons: list of (coef tuple, rhs, strict) meaning sum coef*x < rhs (strict) or <= rhs.
    Returns None if a trivial constraint (all coefficients 0) is violated: 0 < b needs b > 0,
    0 <= b needs b >= 0.  Duplicate directions keep the tightest (strict wins ties)."""
    best = {}
    for (a, b, st) in cons:
        mx = max(abs(x) for x in a)
        tl = _tol(b) + _tol(mx)
        if mx <= tl:
            if b < -tl or (st and b <= tl):
                return None
            continue
        a2 = tuple(_div(x, mx) for x in a)
        b2 = _div(b, mx)
        if a2 not in best or b2 < best[a2][0] or (b2 == best[a2][0] and st):
            best[a2] = (b2, st)
    return [(a, b, st) for a, (b, st) in best.items()]


def fm_eliminate(cons, k):
    """Fourier-Motzkin elimination of variable k for a mixed strict/non-strict system (exact:
    the result describes precisely the projection)."""
    pos, neg, out = [], [], []
    for c in cons:
        if c[0][k] > 0:
            pos.append(c)
        elif c[0][k] < 0:
            neg.append(c)
        else:
            out.append(c)
    for (a1, b1, s1) in pos:
        for (a2, b2, s2) in neg:
            l1, l2 = -a2[k], a1[k]
            out.append((tuple(l1 * x + l2 * y for x, y in zip(a1, a2)), l1 * b1 + l2 * b2, s1 or s2))
    return _normalize(out)


def project_combo(nvals, normals, pu, pv, bound=F(1)):
    """U = U_{t in box} {m : <m,n> + 1/2 > val_n(t) for the four (n, val_n)} (strict), computed by
    Fourier-Motzkin with strictness flags in the variables (mx, my, tu, tv).  Returns the closure of U
    as a convex polygon, or [] if U is empty.  (If the final trivial constraints hold, U is open and
    nonempty iff the relaxed polygon has positive area, and then cl U is that polygon.)"""
    cons = []
    for n, (al, gu, gv) in zip(normals, nvals):
        cons.append(((-n[0], -n[1], gu, gv), HALF - al, True))
    cons += [((0, 0, 1, 0), pu, False), ((0, 0, -1, 0), pu, False),
             ((0, 0, 0, 1), pv, False), ((0, 0, 0, -1), pv, False)]
    cons = _normalize(cons)
    if cons is None:
        return []
    for k in (3, 2):
        cons = fm_eliminate(cons, k)
        if cons is None:
            return []
    P = box(-bound, bound, -bound, bound)
    for (a, b, st) in cons:
        P = clip(P, a[0], a[1], b)
        if len(P) < 3:
            return []
    return P if area2(P) > _tol(P[0][0]) else []


def cert_pair_type(sq, L, name, u, ku, v, kv, walls='near'):
    """list of (combo, polygon) relative to the centre, for one non-parallel rule type."""
    pu, pv = plateau(sq, ku), plateau(sq, kv)
    G = generators(sq, L, u, pu, v, pv, walls)
    normals = [sq.n1, (-sq.n1[0], -sq.n1[1]), sq.n2, (-sq.n2[0], -sq.n2[1])]
    lists = [prune_dominated(dual_values(n, G), pu, pv) for n in normals]
    out = []
    for combo in product(*lists):
        P = project_combo(combo, normals, pu, pv)
        if P:
            out.append(((name, combo), P))
    return out


def segment_in_cont(sq, L, u):
    """the line {<z,u> = 0} (relative to c) cut by Cont - c: endpoints (or None)."""
    g = sq.gaps(L)
    d = (-u[1], u[0])
    lo, hi = None, None
    for (dc, a, b) in ((d[0], -g['L'], g['R']), (d[1], -g['B'], g['T'])):
        if dc == 0:
            if not (a <= 0 <= b):
                return None
            continue
        l1, l2 = a / dc, b / dc
        if l1 > l2:
            l1, l2 = l2, l1
        lo = l1 if lo is None else max(lo, l1)
        hi = l2 if hi is None else min(hi, l2)
    if lo is None or lo > hi:
        return None
    return (lo * d[0], lo * d[1]), (hi * d[0], hi * d[1])


def rect_of_points(sq, pts, bound=1):
    """closure of Rect(conv pts) = {m : |<m - z, n_k>| <= 1/2 for all z in pts}."""
    P = box(-bound, bound, -bound, bound)
    for n in (sq.n1, sq.n2):
        hi = max(_dot(z, n) for z in pts)
        lo = min(_dot(z, n) for z in pts)
        # <m,n> >= hi - 1/2 and <m,n> <= lo + 1/2
        P = clip(P, -n[0], -n[1], HALF - hi)
        if len(P) >= 3:
            P = clip(P, n[0], n[1], lo + HALF)
        if len(P) < 3:
            return []
    return P if area2(P) > 0 else []


def cert_par_type(sq, L, name, u):
    seg = segment_in_cont(sq, L, u)
    if seg is None:
        return []
    P = rect_of_points(sq, list(seg))
    return [((name, seg), P)] if P else []


def is_inside(P, R):
    """convex polygon P contained in convex polygon R (closed)."""
    H = halfplanes_of(R)
    tl = _tol(P[0][0])
    return all(a * v[0] + b * v[1] <= c + tl for v in P for (a, b, c) in H)


def wall_pieces(sq, L, types=None, walls='near', prune=True):
    """container-aware certified set of a square: list of (label, polygon) in ABSOLUTE coordinates
    whose union is the closure of the set of points certified by valid container-aware rules with
    at most two probe lines from {0,45,90,135} deg (threshold hypotheses).  Axis-parallel or diagonal
    squares (fold 0 or pi/4): the whole square (already certified container-free)."""
    c = (sq.cx, sq.cy)
    if sq.sa == 0 or sq.ca == sq.sa:
        return [(('ALL', None), sq.vertices())]
    out = []
    for (name, u, ku, v, kv) in PAIR_TYPES:
        if types is not None and name not in types:
            continue
        out += cert_pair_type(sq, L, name, u, ku, v, kv, walls)
    for (name, u) in PAR_TYPES:
        if types is not None and name not in types:
            continue
        out += cert_par_type(sq, L, name, u)
    if prune:
        keep = []
        for i, (lab, P) in enumerate(out):
            dom = False
            for j, (lab2, R) in enumerate(out):
                if i != j and is_inside(P, R) and (not is_inside(R, P) or j < i):
                    dom = True
                    break
            if not dom:
                keep.append((lab, P))
        out = keep
    return [(lab, shift(P, c)) for (lab, P) in out]


# ---------------------------------------------------------------- line budgets (R2), exact continuum

DIRS4 = [(1, 0), (0, 1), (1, 1), (1, -1)]


def chord_extent(P, n, t):
    """closed chord of convex polygon P on the line <v,n> = t, measured by phi = <v,(-n_y,n_x)>."""
    d = (-n[1], n[0])
    vals = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        fa = _dot(A, n) - t
        fb = _dot(B, n) - t
        if fa == 0:
            vals.append(_dot(A, d))
        if (fa < 0 < fb) or (fb < 0 < fa):
            s = fa / (fa - fb)
            vals.append(_dot(A, d) + s * (_dot(B, d) - _dot(A, d)))
    if not vals:
        return 0
    return max(vals) - min(vals)


def check_R2(L, squares):
    """sup over all lines with normal in DIRS4 of (sum of interior chords - section of int B).
    Returns (ok, worst value, where).  Continuum argument: WALL.tex Section 6 (as in COUPLED / OFFSET)."""
    Bp = box(0, L, 0, L)
    polys = [s.vertices() for s in squares]
    worst, where = None, None
    for n in DIRS4:
        sup = [(min(_dot(v, n) for v in P), max(_dot(v, n) for v in P)) for P in polys]
        bsup = (min(_dot(v, n) for v in Bp), max(_dot(v, n) for v in Bp))
        T = sorted(set([x for s in sup for x in s] + list(bsup)))
        T = [t for t in T if bsup[0] <= t <= bsup[1]]
        for k in range(len(T) - 1):
            t0, t1 = T[k], T[k + 1]
            act = [i for i, (a, b) in enumerate(sup) if a <= t0 and b >= t1]
            if not act:
                continue                      # no chord: sum chi - S = -S <= 0
            for te in (t0, t1):
                G = sum(chord_extent(polys[i], n, te) for i in act) - chord_extent(Bp, n, te)
                if worst is None or G > worst:
                    worst, where = G, (n, te, tuple(act))
    return worst <= 0, worst, where


def check_R1(L, squares):
    m = None
    for s in squares:
        for v in s.vertices():
            for z in (v[0], v[1], L - v[0], L - v[1]):
                m = z if m is None or z < m else m
    return m >= 0, m


def overlapping_pairs(squares):
    out = []
    for i in range(len(squares)):
        Pi = squares[i].vertices()
        for j in range(i + 1, len(squares)):
            I = intersect(Pi, squares[j].vertices())
            if len(I) >= 3 and area2(I) > 0:
                p = centroid_vertices(I)
                assert squares[i].contains_strict(p) and squares[j].contains_strict(p)
                out.append((i, j, p))
    return out
