"""Exact geometry for the relaxation R_core (family A-CORE, Team A round 20260922-01).

Everything here is fractions.Fraction arithmetic. No floats enter any decision.
Conventions (see CORE_ROW.md):
  * a unit square is given by its centre z=(x,y) and a rational frame u=(c,sg), v=(-sg,c),
    c^2+sg^2=1 (Pythagorean); vertices z +- u/2 +- v/2; the square is the CLOSED set, int Q its interior.
  * int Q and an OPEN axis rectangle (a,b)x(c,d) are disjoint  <=>  SAT gap >= 0 on some axis in {e1,e2,u,v}
    (separating-axis theorem for two convex polygons; boundary contact allowed).
  * chords are OPEN interior chords; the chord length of a square along a probe line is piecewise affine
    in the probe coordinate with knots at the vertex coordinates; sups over open pieces are taken as the
    affine extrapolation to the piece endpoints from two interior points (never as point values at knots).
  * G_x(Q) = proj_x( int Q  cap  (R x C_r) ): computed as the open interval (min x, max x) of the clipped
    polygon Q cap (R x closure(C_r)) whenever proj_y(int Q) meets the open band C_r; empty otherwise.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
GAMMA = Fr(1689, 2500)
S_OFFICIAL = Fr(3937, 4000)
assert GAMMA == V - 4


class Scale:
    """Core side s (official 3937/4000 or an alternative such as 12303/12500) and derived quantities."""

    def __init__(self, s=S_OFFICIAL):
        self.s = Fr(s)
        self.d = V - 4 * self.s
        assert 0 < self.d < self.s <= 1, "need 0<d<s<=1"
        self.D = self.s + self.d
        self.h = self.s - self.d
        self.C = [(k * self.s + self.d, (k + 1) * self.s) for k in range(4)]   # open column/row bands
        self.B = [(Fr(i) + GAMMA, Fr(i + 1)) for i in range(4)]                  # open pinned windows
        self.I = (self.d, self.s)                                                 # open phase interval

    def cell_gap_bands(self):
        """The closed gaps [ks, ks+d] between consecutive column bands (k=0..3) and [4s, V] (=[4s,4s+d])."""
        return [(k * self.s, k * self.s + self.d) for k in range(5)]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


class Square:
    def __init__(self, z, u):
        self.z = (Fr(z[0]), Fr(z[1]))
        c, sg = Fr(u[0]), Fr(u[1])
        assert c * c + sg * sg == 1, "frame must be an exact unit vector"
        self.u = (c, sg)
        self.v = (-sg, c)
        z, u, v = self.z, self.u, self.v
        self.verts = [(z[0] + a * u[0] / 2 + b * v[0] / 2, z[1] + a * u[1] / 2 + b * v[1] / 2)
                      for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        # unsigned tilt data: w = |c|+|sg|, f = w - gamma (w^2-1) = length of the open fat interval of chords > gamma
        self.w = abs(c) + abs(sg)
        self.f = self.w - GAMMA * (self.w * self.w - 1)
        self.axes = [(Fr(1), Fr(0)), (Fr(0), Fr(1)), self.u, self.v]

    def proj(self, n):
        vals = [dot(p, n) for p in self.verts]
        return min(vals), max(vals)

    def bbox(self):
        xs = [p[0] for p in self.verts]
        ys = [p[1] for p in self.verts]
        return (min(xs), max(xs)), (min(ys), max(ys))

    def chord(self, axis, level):
        """Closed chord of the square on the line {coordinate[1-axis] = level}, as (lo,hi) along `axis`,
        or None if the line misses the closed square. Exact edge-line intersection."""
        other = 1 - axis
        out = []
        P = self.verts
        for a, b in zip(P, P[1:] + P[:1]):
            if a[other] == b[other]:
                if a[other] == level:
                    out.extend((a[axis], b[axis]))
            else:
                t = (level - a[other]) / (b[other] - a[other])
                if 0 <= t <= 1:
                    out.append(a[axis] + t * (b[axis] - a[axis]))
        if not out:
            return None
        return min(out), max(out)

    def chord_len(self, axis, level):
        c = self.chord(axis, level)
        return Fr(0) if c is None else c[1] - c[0]

    def band_projection(self, axis, band):
        """proj_axis( int Q cap {band on the other coordinate} ) as an open interval (lo,hi), or None.
        `band` is an OPEN interval (lo,hi) of the other coordinate."""
        other = 1 - axis
        lo, hi = band
        pr = self.proj((Fr(1), Fr(0)) if other == 0 else (Fr(0), Fr(1)))
        # proj_other(int Q) is the open interval (pr[0],pr[1]); it must meet the open band
        if not (pr[0] < hi and pr[1] > lo):
            return None
        pts = [p for p in self.verts if lo <= p[other] <= hi]
        P = self.verts
        for a, b in zip(P, P[1:] + P[:1]):
            if a[other] == b[other]:
                continue
            for lev in (lo, hi):
                t = (lev - a[other]) / (b[other] - a[other])
                if 0 <= t <= 1:
                    pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        assert pts
        vals = [p[axis] for p in pts]
        return min(vals), max(vals)

    def fat_interval(self, axis):
        """Open interval of probe coordinates (along `axis`) whose chords (in the other direction) exceed gamma.
        Centred at the centre coordinate, length f (lem:chord / TOKEN_STRUCTURE.tex)."""
        c = self.z[axis]
        return c - self.f / 2, c + self.f / 2


def rect_verts(xint, yint):
    (a, b), (c, d) = xint, yint
    return [(a, c), (b, c), (b, d), (a, d)]


def sat_gap(P, Q, axes):
    """max over axes of the separation gap between vertex sets P and Q; >=0 iff interiors disjoint
    (for convex polygons when `axes` contains all edge normals of both). Returns (gap, axis)."""
    best = None
    for n in axes:
        p = [dot(t, n) for t in P]
        q = [dot(t, n) for t in Q]
        g = max(min(q) - max(p), min(p) - max(q))
        if best is None or g > best[0]:
            best = (g, n)
    return best


def square_rect_gap(sq, xint, yint):
    """SAT gap between the square and the axis rectangle xint x yint (interiors disjoint iff gap >= 0)."""
    return sat_gap(sq.verts, rect_verts(xint, yint), sq.axes)


def squares_gap(s1, s2):
    return sat_gap(s1.verts, s2.verts, s1.axes + s2.axes)


def containment_excess(sq):
    """max over vertices of the amount by which the square leaves [0,V]^2 (<=0 iff contained)."""
    return max(max(-p[0], -p[1], p[0] - V, p[1] - V) for p in sq.verts)


def refine(knots, lo, hi):
    """Sorted distinct knots strictly inside (lo,hi), with lo and hi appended."""
    ks = sorted(set([lo, hi] + [k for k in knots if lo < k < hi]))
    return ks


def sup_affine_sum(funcs, lo, hi, knots):
    """sup over the OPEN interval (lo,hi) of sum_f f(t), where each f is affine on every knot-free open piece.
    On each piece the affine function is reconstructed from two interior sample points and extrapolated to the
    piece endpoints (one-sided limits), so point values at knots are never used. Returns (sup, location)."""
    ks = refine(knots, lo, hi)
    best = None
    for a, b in zip(ks, ks[1:]):
        m1 = a + (b - a) / 3
        m2 = a + 2 * (b - a) / 3
        v1 = sum(f(m1) for f in funcs)
        v2 = sum(f(m2) for f in funcs)
        slope = (v2 - v1) / (m2 - m1)
        va = v1 + slope * (a - m1)
        vb = v1 + slope * (b - m1)
        for val, where in ((va, a), (vb, b)):
            if best is None or val > best[0]:
                best = (val, where)
    return best


def open_interval_sub(lo, hi, opens):
    """Closed components of [lo,hi] minus a list of open intervals."""
    segs = [(lo, hi)]
    for a, b in opens:
        new = []
        for c, d in segs:
            if b <= c or a >= d:
                new.append((c, d))
            else:
                if c < a:
                    new.append((c, a))
                if b < d:
                    new.append((b, d))
        segs = new
    return [(c, d) for c, d in segs if d >= c]


def floor_div(x, s):
    return (x.numerator * s.denominator) // (x.denominator * s.numerator)
