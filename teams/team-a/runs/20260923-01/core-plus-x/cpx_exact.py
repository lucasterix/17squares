"""Exact kernel for family A-CORE (worker core-plus-x, run 20260923-01).  Own implementation.

All decisions use fractions.Fraction.  Never run with python -O.
Conventions (CORE_PLUS.md sec. 0): squares are CLOSED, "disjoint" means disjoint interiors, rectangles given as
open intervals xi x yi; chords are OPEN interior chords (a supporting line has an empty chord).

A unit square is given by its centre z and a rational unit frame u = (c, g), c^2 + g^2 = 1; edges are parallel to
u and v = (-g, c).  Vertices z + (+-u +- v)/2.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
GAMMA = V - 4                   # 1689/2500
S = Fr(3937, 4000)
DD = V - 4 * S                  # d = 3693/5000
DBIG = S + DD                   # D
IOTA = (1 - S) / 2              # 63/8000
C = [(k * S + DD, (k + 1) * S) for k in range(4)]          # open bands C_k
B = [(Fr(i) + GAMMA, Fr(i + 1)) for i in range(4)]         # open pinned windows B_i

assert GAMMA == Fr(1689, 2500) and DD == Fr(3693, 5000) and IOTA == Fr(63, 8000)
assert (GAMMA + DD) ** 2 < 2          # (7071/5000)^2 = 49999041/25000000 < 2


class Sq:
    def __init__(self, z, u):
        self.z = (Fr(z[0]), Fr(z[1]))
        c, g = Fr(u[0]), Fr(u[1])
        assert c * c + g * g == 1, "frame must be an exact unit vector"
        self.u = (c, g)
        self.v = (-g, c)
        x, y = self.z
        # counter-clockwise order
        self.P = [(x + (a * c - b * g) / 2, y + (a * g + b * c) / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.normals = [self.u, self.v, (-c, -g), (g, -c)]
        self.w = abs(c) + abs(g)
        self.f = self.w - GAMMA * (self.w * self.w - 1)

    def reflect_x(self):
        """Image under x -> V - x (a unit square again)."""
        return Sq((V - self.z[0], self.z[1]), (self.u[0], -self.u[1]))

    def reflect_y(self):
        return Sq((self.z[0], V - self.z[1]), (self.u[0], -self.u[1]))

    def transpose(self):
        return Sq((self.z[1], self.z[0]), (self.u[1], self.u[0]))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def rect_poly(xi, yi):
    return [(xi[0], yi[0]), (xi[1], yi[0]), (xi[1], yi[1]), (xi[0], yi[1])]


def sep_gap(P, Q, normals):
    """max over the given unit normals of the separation of the projections; for convex polygons whose edge
    normals are all among `normals`, interiors are disjoint iff the result is >= 0."""
    best = None
    for n in normals:
        a = [dot(p, n) for p in P]
        b = [dot(q, n) for q in Q]
        g = max(min(b) - max(a), min(a) - max(b))
        if best is None or g > best:
            best = g
    return best


AXES = [(Fr(1), Fr(0)), (Fr(0), Fr(1))]


def gap_sq_rect(q, xi, yi):
    return sep_gap(q.P, rect_poly(xi, yi), [q.u, q.v] + AXES)


def gap_sq_sq(q1, q2):
    return sep_gap(q1.P, q2.P, [q1.u, q1.v, q2.u, q2.v])


def clip_area(P, Q):
    """Area of the intersection of two convex CCW polygons (Sutherland-Hodgman, exact).  Independent cross-check of
    the separating-axis test: interiors meet iff the area is > 0."""
    out = list(P)
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        inp, out = out, []
        if not inp:
            break
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]
            sp, sq_ = side(p), side(q)
            if sp >= 0:
                out.append(p)
            if (sp >= 0) != (sq_ >= 0):
                t = sp / (sp - sq_)
                out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    if len(out) < 3:
        return Fr(0)
    ar = Fr(0)
    for j in range(len(out)):
        p, q = out[j], out[(j + 1) % len(out)]
        ar += p[0] * q[1] - p[1] * q[0]
    return ar / 2


def containment_excess(q):
    return max(max(-p[0], -p[1], p[0] - V, p[1] - V) for p in q.P)


def line_chord(q, axis, level):
    """OPEN interior chord of square q on the line {coord[1-axis] = level}, as (lo, hi) along `axis`, or None if the
    line misses int q.  (If the line meets the interior, the open chord is the open segment between the extreme
    points of the closed chord.)"""
    o = 1 - axis
    lo_o = min(p[o] for p in q.P)
    hi_o = max(p[o] for p in q.P)
    if not (lo_o < level < hi_o):
        return None
    pts = []
    P = q.P
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a[o] == b[o]:
            continue
        t = (level - a[o]) / (b[o] - a[o])
        if 0 <= t <= 1:
            pts.append(a[axis] + t * (b[axis] - a[axis]))
    return (min(pts), max(pts))


def chord_len(q, axis, level):
    c = line_chord(q, axis, level)
    return Fr(0) if c is None else c[1] - c[0]


def band_shadow(q, axis, band):
    """proj_axis(int q cap {coord[1-axis] in band}) for an OPEN band, as an open interval, or None.
    For a convex body K with nonempty interior and an open slab W meeting int K: int(K cap cl W) = int K cap W, and the
    projection of the interior of a convex body is the interior of its projection; so the answer is the open interval
    spanned by the closed polygon clipped to the closed slab."""
    o = 1 - axis
    lo, hi = band
    lo_o = min(p[o] for p in q.P)
    hi_o = max(p[o] for p in q.P)
    if not (lo_o < hi and hi_o > lo):
        return None
    a, b = max(lo, lo_o), min(hi, hi_o)
    pts = [p[axis] for p in q.P if a <= p[o] <= b]
    for lev in (a, b):
        c = closed_chord(q, axis, lev)
        if c:
            pts += [c[0], c[1]]
    return (min(pts), max(pts))


def closed_chord(q, axis, level):
    o = 1 - axis
    pts = []
    P = q.P
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a[o] == b[o]:
            if a[o] == level:
                pts += [a[axis], b[axis]]
            continue
        t = (level - a[o]) / (b[o] - a[o])
        if 0 <= t <= 1:
            pts.append(a[axis] + t * (b[axis] - a[axis]))
    return (min(pts), max(pts)) if pts else None


def sup_chord_sum(qs, axis, lo, hi):
    """sup over the OPEN interval (lo, hi) of the sum of open chord lengths of the squares qs on lines
    {coord[1-axis] = t}.  Each chord length is continuous and affine between consecutive vertex levels on the open
    projection of its square and 0 outside, so on every open piece between consecutive knots the sum is affine; the
    sup is the max of the one-sided limits at the piece ends, computed from the closed-chord formula of every square
    whose OPEN projection contains the piece."""
    o = 1 - axis
    knots = sorted(set([lo, hi] + [p[o] for q in qs for p in q.P if lo < p[o] < hi]))
    best = None
    for a, b in zip(knots, knots[1:]):
        mid = (a + b) / 2
        tot_a = Fr(0)
        tot_b = Fr(0)
        for q in qs:
            lo_o = min(p[o] for p in q.P)
            hi_o = max(p[o] for p in q.P)
            if not (lo_o < mid < hi_o):
                continue
            tot_a += closed_chord_len(q, axis, a)
            tot_b += closed_chord_len(q, axis, b)
        for val, at in ((tot_a, a), (tot_b, b)):
            if best is None or val > best[0]:
                best = (val, at)
    return best


def closed_chord_len(q, axis, level):
    """Length of the CLOSED chord (0 if the line misses q); continuous on the closed projection of q."""
    o = 1 - axis
    pts = []
    P = q.P
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        if a[o] == b[o]:
            if a[o] == level:
                pts += [a[axis], b[axis]]
            continue
        t = (level - a[o]) / (b[o] - a[o])
        if 0 <= t <= 1:
            pts.append(a[axis] + t * (b[axis] - a[axis]))
    return (max(pts) - min(pts)) if pts else Fr(0)


def first_quadrant_normal(q):
    """The outward edge normal n = (nx, ny) of q with nx > 0 and ny >= 0 (exactly one exists)."""
    for n in q.normals:
        if n[0] > 0 and n[1] >= 0:
            return n
    raise AssertionError("no first-quadrant normal")


def edge_with_normal(q, n):
    """The two vertices of the edge of q with outward normal n."""
    vals = [dot(p, n) for p in q.P]
    m = max(vals)
    e = [p for p, t in zip(q.P, vals) if t == m]
    assert len(e) == 2
    return e


def corner_lemma_left(q, X=None, Y=None, ylo=Fr(2), xhi=Fr(2) + GAMMA):
    """Hypotheses of the corner lemma (CORE_PLUS.md, Lemma 6) for the pair of lines x = X (default 2s), y = Y
    (default 2s+d) and windows y >= ylo (default 2), x <= xhi (default 2+gamma).  Returns (applies, data): applies
    is True iff (H0) n = (cos a, sin a) with cos a > 0, sin a > 0; (H1) x = X meets the closed edge e_- (outward normal
    -n) and int q; (H2) y = Y meets the closed edge e_+ and int q; (H3) the open chord at x = X has upper end > ylo;
    (H4) the open chord at y = Y has left end < xhi.  If it applies, the lemma asserts that int q meets
    {X} x (ylo - (1 - gamma), ylo) or (xhi, xhi + 1 - gamma) x {Y}; `data` records the exact witness."""
    if X is None:
        X = 2 * S
    if Y is None:
        Y = 2 * S + DD
    n = first_quadrant_normal(q)
    if not (n[0] > 0 and n[1] > 0):
        return False, {"why": "normal on an axis"}
    em = edge_with_normal(q, (-n[0], -n[1]))
    ep = edge_with_normal(q, n)
    cx = line_chord(q, 1, X)       # vertical chord at x = X  -> (ylow, yhigh)
    cy = line_chord(q, 0, Y)       # horizontal chord at y = Y -> (xleft, xright)
    h1 = cx is not None and min(p[0] for p in em) <= X <= max(p[0] for p in em)
    h2 = cy is not None and min(p[1] for p in ep) <= Y <= max(p[1] for p in ep)
    if not (h1 and h2):
        return False, {"why": "line misses the edge or the interior"}
    h3 = cx[1] > ylo
    h4 = cy[0] < xhi
    if not (h3 and h4):
        return False, {"why": "chord window condition fails"}
    # the lemma's conclusion, verified directly (cross-check): lower chord end < ylo or right chord end > xhi
    concl = (cx[0] < ylo) or (cy[1] > xhi)
    width_bound = n[0] * (xhi - X) + n[1] * (Y - ylo)
    assert width_bound < 1, "the width inequality of the lemma must hold"
    assert concl, "lemma conclusion must hold (else the kernel or the lemma is wrong)"
    return True, {"n": n, "chord_x": cx, "chord_y": cy, "width_bound": width_bound,
                  "violates": "vertical" if cx[0] < ylo else "horizontal"}


def fmt(x):
    return str(x)
