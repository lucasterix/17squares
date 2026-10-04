"""adv_core.py -- independent exact certification test for container-aware <= 2-line threshold rules
(adversary dtl-wall-adv, round 20260922-01).  Stdlib only; never run with -O.  Does NOT import any
producer code (dtl-wall/*.py).

Conventions (as in WALL.tex Sec. 1, re-derived here): Q = [-1/2,1/2]^2, Q_theta = R_theta Q given by
rational (C, S), C^2 + S^2 = 1; edge normals n1 = (C, S), n2 = (-S, C); int Q_theta = {|<v,n_k>| < 1/2}.
Fold data c = max(|C|,|S|), s = min(|C|,|S|), w = c + s.  Probe coordinates (unnormalised)
xi_x = v_x, xi_y = v_y, xi_s = v_x + v_y, xi_d = v_x - v_y.

INDEPENDENT TEST (different from the producer's dual-enumeration / Fourier-Motzkin):
Relative to the centre c, the minimal hypothesis sets for a non-parallel pair {u,v} are the translates
z0 + P0 with z0 in P0 (P0 = {|xi_u| <= p_u, |xi_v| <= p_v}, symmetric, so 0 in z0 + P0 iff z0 in P0), and
the rule certifies m (relative point) iff K(z0) = (z0 + P0) cap Box is inside m + int Q, Box = Cont - c =
[-gL, gR] x [-gB, gT].  The complement of m + int Q is the union of the four closed half-planes
H_n = {z : <z - m, n> >= 1/2}, n in {+-n1, +-n2}.  Hence K(z0) fails iff (z0 + P0) meets E_n := Box cap H_n
for some n iff z0 in M_n := E_n + (-P0) = E_n + P0.  So m is certified by the pair type iff
        F(m) = P0 minus (M_1 u M_2 u M_3 u M_4)  is non-empty,
and F(m) is relatively open in the 2-dimensional convex polygon P0, so it is non-empty iff it has positive
area.  The area is computed by exact convex-polygon subtraction.  Parallel pairs: the minimal set is the
segment Lambda_u(0) cap Box; m is certified iff both endpoints lie in m + int Q.
"""
from fractions import Fraction as F

HALF = F(1, 2)
DIR = {'x': (1, 0), 'y': (0, 1), 's': (1, 1), 'd': (1, -1)}
PAIRS = [('x', 'y'), ('s', 'd'), ('x', 's'), ('x', 'd'), ('y', 's'), ('y', 'd')]
PARS = ['x', 'y', 's', 'd']


def tilt_t(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


# ------------------------------------------------------------------ polygons (own implementation)

def area2(P):
    n = len(P)
    if n < 3:
        return 0
    return sum(P[k][0] * P[(k + 1) % n][1] - P[(k + 1) % n][0] * P[k][1] for k in range(n))


def hull(pts):
    """convex hull (ccw, no collinear points); may return 1 or 2 points for degenerate input."""
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and cross((h[-1][0] - h[-2][0], h[-1][1] - h[-2][1]),
                                        (p[0] - h[-2][0], p[1] - h[-2][1])) <= 0:
                h.pop()
            h.append(p)
        return h
    lo = half(pts)
    up = half(reversed(pts))
    return lo[:-1] + up[:-1]


def clip(P, a, b, c):
    """convex polygon / segment / point P (vertex list, ccw) cut by the CLOSED half-plane a x + b y <= c.
    Returns the vertex list of the result (possibly 0, 1 or 2 points)."""
    m = len(P)
    if m == 0:
        return []
    if m == 1:
        return list(P) if a * P[0][0] + b * P[0][1] <= c else []
    out = []
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        da = a * A[0] + b * A[1] - c
        db = a * B[0] + b * B[1] - c
        if da <= 0:
            out.append(A)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
    # remove consecutive duplicates
    res = []
    for v in out:
        if not res or res[-1] != v:
            res.append(v)
    while len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def halfplanes(P):
    """(a, b, c) with P = {a x + b y <= c}; P ccw with positive area."""
    H = []
    m = len(P)
    for k in range(m):
        A, B = P[k], P[(k + 1) % m]
        a, b = B[1] - A[1], A[0] - B[0]
        H.append((a, b, a * A[0] + b * A[1]))
    return H


def subtract(regions, M):
    """list of convex polygons (positive area) minus the closed convex polygon M (positive area):
    returns convex polygons of positive area whose union equals the closure of the difference up to a
    null set (exact)."""
    H = halfplanes(M)
    out = []
    for R in regions:
        rest = R
        for (a, b, c) in H:
            if len(rest) < 3 or area2(rest) <= 0:
                break
            outside = clip(rest, -a, -b, -c)
            if len(outside) >= 3 and area2(outside) > 0:
                out.append(outside)
            rest = clip(rest, a, b, c)
    return out


def minkowski(A, B):
    return hull([(p[0] + q[0], p[1] + q[1]) for p in A for q in B])


def in_poly_open(p, P):
    return all(a * p[0] + b * p[1] < c for (a, b, c) in halfplanes(P))


def in_poly_closed(p, P):
    return all(a * p[0] + b * p[1] <= c for (a, b, c) in halfplanes(P))


def centroid(P):
    k = len(P)
    return (sum(v[0] for v in P) / k, sum(v[1] for v in P) / k)


# ------------------------------------------------------------------ tilt data

class Tilt:
    def __init__(self, C, S):
        C, S = F(C), F(S)
        assert C * C + S * S == 1
        self.C, self.S = C, S
        self.n1, self.n2 = (C, S), (-S, C)
        self.N4 = [self.n1, (-C, -S), self.n2, (S, -C)]
        self.c, self.s = max(abs(C), abs(S)), min(abs(C), abs(S))
        self.w = self.c + self.s
        pa = (self.c - self.s) / 2
        self.pl = {'x': pa, 'y': pa, 's': self.s, 'd': self.s}
        self.qs = {'x': self.w / 2, 'y': self.w / 2, 's': self.c, 'd': self.c}

    def inQ(self, v):
        """v in int Q_theta (open)."""
        return abs(dot(v, self.n1)) < HALF and abs(dot(v, self.n2)) < HALF

    def inQc(self, v):
        return abs(dot(v, self.n1)) <= HALF and abs(dot(v, self.n2)) <= HALF

    def verts(self):
        C, S = self.C, self.S
        return hull([(C * u - S * v, S * u + C * v) for u in (HALF, -HALF) for v in (HALF, -HALF)])

    def P0(self, u, v):
        """plateau parallelogram {|xi_u| <= p_u, |xi_v| <= p_v} (vertex list, ccw)."""
        U, Vv = DIR[u], DIR[v]
        det = cross(U, Vv)
        pts = []
        for a in (self.pl[u], -self.pl[u]):
            for b in (self.pl[v], -self.pl[v]):
                # solve <z,U> = a, <z,V> = b
                pts.append(((a * Vv[1] - b * U[1]) / det, (U[0] * b - Vv[0] * a) / det))
        return hull(pts)


def box(gL, gR, gB, gT):
    return [(-gL, -gB), (gR, -gB), (gR, gT), (-gL, gT)]


# ------------------------------------------------------------------ the certification test

def cert_pair(T, gaps, m, u, v, want_witness=False):
    """exact: is the relative point m certified by a container-aware rule on one u-line and one v-line?
    gaps = (gL, gR, gB, gT).  Returns (bool, z0-witness or None)."""
    P0 = T.P0(u, v)
    Bx = box(*gaps)
    Ms = []
    for n in T.N4:
        # E_n = Box cap {<z,n> >= 1/2 + <m,n>}  i.e.  -n.z <= -(1/2 + <m,n>)
        E = clip(Bx, -n[0], -n[1], -(HALF + dot(m, n)))
        if not E:
            continue
        Ms.append(minkowski(E, P0))
    regions = [P0]
    for M in Ms:
        regions = subtract(regions, M)
        if not regions:
            return (False, None)
    if not want_witness:
        return (True, None)
    R = max(regions, key=area2)
    return (True, centroid(R))


def lam_segment(gaps, u):
    """Lambda_u(0) cap Box: endpoints (relative)."""
    gL, gR, gB, gT = gaps
    U = DIR[u]
    d = (-U[1], U[0])
    lo, hi = None, None
    for (dc, a, b) in ((d[0], -gL, gR), (d[1], -gB, gT)):
        if dc == 0:
            assert a <= 0 <= b
            continue
        l1, l2 = sorted((F(a) / dc, F(b) / dc))
        lo = l1 if lo is None else max(lo, l1)
        hi = l2 if hi is None else min(hi, l2)
    return (lo * d[0], lo * d[1]), (hi * d[0], hi * d[1])


def cert_par(T, gaps, m, u):
    e1, e2 = lam_segment(gaps, u)
    return T.inQ((e1[0] - m[0], e1[1] - m[1])) and T.inQ((e2[0] - m[0], e2[1] - m[1]))


def certified(T, gaps, m, types=None):
    """exact: container-aware <= 2-line certified (WALL.tex Thm 3 characterisation) at relative m?
    Returns the list of rule types that certify m (empty list = not certified)."""
    out = []
    if not T.inQ(m):
        return out                      # necessary (0 in K); also every certified point is interior
    for (u, v) in PAIRS:
        if types is not None and u + v not in types:
            continue
        if cert_pair(T, gaps, m, u, v)[0]:
            out.append(u + v)
    for u in PARS:
        if types is not None and 'P' + u not in types:
            continue
        if cert_par(T, gaps, m, u):
            out.append('P' + u)
    return out


# ------------------------------------------------------------------ first-principles rule verification

def chord_ext(Pv, U, t):
    """extent (in the unnormalised parameter <v,(-U_y,U_x)>) of the INTERIOR chord of the convex polygon
    Pv on the line <v,U> = t (0 on supporting lines)."""
    d = (-U[1], U[0])
    vals = []
    m = len(Pv)
    for k in range(m):
        A, B = Pv[k], Pv[(k + 1) % m]
        fa, fb = dot(A, U) - t, dot(B, U) - t
        if fa == 0:
            vals.append(dot(A, d))
        if (fa < 0 < fb) or (fb < 0 < fa):
            s = fa / (fa - fb)
            vals.append(dot(A, d) + s * (dot(B, d) - dot(A, d)))
    if len(vals) < 2:
        return 0
    lo, hi = min(vals), max(vals)
    # supporting line: all vertices on one side -> no interior chord
    sides = [dot(A, U) - t for A in Pv]
    if all(x >= 0 for x in sides) or all(x <= 0 for x in sides):
        return 0
    return hi - lo


def verify_window_lemma(T):
    """exact check, at this tilt, that the interior chord on u-lines as a function of the offset
    r = xi_u(c') - t is the trapezoid: maximal exactly for |r| <= p_u, strictly smaller for |r| > p_u,
    0 for |r| >= q_u (piecewise linear with breakpoints only at vertex projections +-p_u, +-q_u)."""
    V = T.verts()
    for u in 'xysd':
        U = DIR[u]
        proj = sorted(set(dot(v, U) for v in V))
        pu, qu = T.pl[u], T.qs[u]
        assert proj == sorted({-qu, -pu, pu, qu}), (u, proj)
        top = chord_ext(V, U, 0)
        assert chord_ext(V, U, pu) == top and chord_ext(V, U, -pu) == top and top > 0
        assert chord_ext(V, U, qu) == 0 and chord_ext(V, U, -qu) == 0
        mid = (pu + qu) / 2
        assert 0 < chord_ext(V, U, mid) < top
    return True


def hyp_polygon(T, L, c_abs, lines):
    """hypothesis set within Cont for a rule with closed windows: lines = [(u, t, X)] meaning
    |xi_u(c') - t| <= X (X = window half-width of the threshold, X >= p_u).  Returns the polygon
    (vertex list, possibly degenerate) of {c' in Cont : all windows}."""
    lo, hi = T.w / 2, L - T.w / 2
    H = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)]
    for (u, t, X) in lines:
        U = DIR[u]
        H = clip(H, U[0], U[1], t + X)
        H = clip(H, -U[0], -U[1], -(t - X))
    return H


def rule_valid_and_certifies(T, L, c_abs, lines, p):
    """first principles: validity = every vertex h of the hypothesis polygon (in Cont) has p in
    int(h + Q_theta); certification = the square at c_abs satisfies all hypotheses (direct chords vs the
    threshold chord of the window, computed from the tilt's own vertices)."""
    H = hyp_polygon(T, L, c_abs, lines)
    if not H:
        return False, 'empty hypothesis set'
    for h in H:
        if not T.inQ((p[0] - h[0], p[1] - h[1])):
            return False, 'invalid at hypothesis vertex %s' % (h,)
    V = T.verts()
    Vc = [(v[0] + c_abs[0], v[1] + c_abs[1]) for v in V]
    for (u, t, X) in lines:
        U = DIR[u]
        thr = chord_ext(V, U, X)                       # chord at window edge = threshold h
        if chord_ext(Vc, U, t) < thr:
            return False, 'square fails hypothesis on %s-line' % u
    return True, H
