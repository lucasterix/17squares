"""Exact kernel for the cm9-evade study (stdlib only, fractions.Fraction).

Nothing in this file uses floating point.  A square is given by a rational
half-angle tangent tau (cos = (1-tau^2)/(1+tau^2), sin = 2 tau/(1+tau^2)) and a
rational centre, so all vertices, widths, box sides and chords are rational.

Two independent chord evaluations are provided:
  * profile_chord: the closed-form trapezoid (CM9 Lemma chord-profile);
  * polygon_chord: direct intersection of the line with the four edges.
The checkers use polygon_chord as ground truth and assert agreement.

CM9 constants are recomputed here from their definitions (no import of the
master's files).  CM9 itself is audit-pending; every use is conditional.
"""
from fractions import Fraction as F

# ---------------------------------------------------------------- CM9 constants
V = F(11689, 2500)
W = F(2289, 2000)
bW = 1/W
E = (W - 1)**2/2
EPS = F(1, 10**6)
Q = 1 - E - EPS
GG = V - 2 - 2*bW
W0 = 1/GG
DD = max(V - 1 - F(5, 2)*bW - Q, GG/2)
TT = W*W - 1
BB = (6*W - 2*V + 4*Q)/TT
SIGMA = BB - (4*V - 14)            # CM9 surplus B - (4V - 14)
G_OUT = V - 1 - 2*bW - Q           # CM9 bound on the outer probe gaps
G_MID = (V - 2 - bW)/2             # CM9 bound on the middle probe gap

# rational enclosure of sqrt(2): SQ2_LO < sqrt(2) < SQ2_HI (checked by squaring)
SQ2_LO = F(14142135623, 10**10)
SQ2_HI = F(14142135624, 10**10)
assert SQ2_LO**2 < 2 < SQ2_HI**2


def cm9_constants_check():
    """Recompute the CM9 values printed in NINE_DEGREE_THEOREM.tex."""
    assert bW == F(2000, 2289)
    assert E == F(83521, 8000000)
    assert Q == F(7916471, 8000000)
    assert GG == F(5311121, 5722500)
    assert W0 == F(5722500, 5311121)
    assert DD == F(9186785081, 18312000000)
    assert TT == F(1239521, 4000000)
    assert BB == F(5896142, 1239521)
    assert SIGMA == F(42136531, 774700625)
    return True


# ---------------------------------------------------------------- squares
class Sq:
    __slots__ = ('tau', 'cx', 'cy', 'c', 's', 'cc', 'ss', 'w', 'box')

    def __init__(self, tau, cx, cy):
        tau, cx, cy = F(tau), F(cx), F(cy)
        assert -1 < tau < 1                # signed rotation angle in (-pi/2, pi/2)
        self.tau, self.cx, self.cy = tau, cx, cy
        d = 1 + tau*tau
        self.c = (1 - tau*tau)/d
        self.s = 2*tau/d                   # may be negative (signed rotation)
        assert self.c*self.c + self.s*self.s == 1
        assert self.c > 0
        a = abs(self.s)
        self.cc = max(self.c, a)           # cos of the folded tilt
        self.ss = min(self.c, a)           # sin of the folded tilt
        self.w = self.c + a                # width in both coordinate directions
        self.box = 1/self.w                # side of the centred inscribed box

    def vertices(self):
        c, s = self.c, self.s
        return [(self.cx + (x*c - y*s)/2, self.cy + (x*s + y*c)/2)
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def centre(self, axis):
        return self.cx if axis == 0 else self.cy

    def breakpoints(self, axis):
        p = self.centre(axis)
        a1 = (self.cc - self.ss)/2
        a2 = (self.cc + self.ss)/2
        return [p - a2, p - a1, p + a1, p + a2]


def profile_chord(sq, axis, x):
    """Closed-form interior chord of the line {coordinate_axis = x}."""
    d = abs(F(x) - sq.centre(axis))
    cc, ss = sq.cc, sq.ss
    if ss == 0:
        return F(1) if d < F(1, 2) else F(0)
    if d <= (cc - ss)/2:
        return 1/cc
    if d < (cc + ss)/2:
        return ((cc + ss)/2 - d)/(cc*ss)
    return F(0)


def polygon_chord(sq, axis, x):
    """Length of (line) cap int(square), by intersecting the boundary edges."""
    x = F(x)
    P = sq.vertices()
    if axis == 1:
        P = [(v[1], v[0]) for v in P]
    lo = min(v[0] for v in P); hi = max(v[0] for v in P)
    if not (lo < x < hi):
        return F(0)
    ys = []
    for a, b in zip(P, P[1:] + P[:1]):
        if a[0] == b[0]:
            continue
        r = (x - a[0])/(b[0] - a[0])
        if 0 <= r <= 1:
            ys.append(a[1] + r*(b[1] - a[1]))
    return max(ys) - min(ys)


def line_sum(sqs, axis, x, chord=polygon_chord):
    return sum((chord(s, axis, x) for s in sqs), F(0))


def sup_line_sum(sqs, axis, L):
    """Exact supremum over x in [0,L] of sum_i chord_i(x).

    Requires every square to have positive folded tilt, so every chord function is
    continuous and affine between its four breakpoints (CM9 Lemma chord-profile;
    re-verified pointwise below by polygon_chord).  Then the sum is continuous and
    affine between consecutive breakpoints of the union, and its maximum over [0,L]
    is attained at a breakpoint or at 0 or L.  Returns (max, argmax, n_points).
    """
    assert all(s.ss > 0 for s in sqs), 'axis-parallel squares need one-sided limits'
    pts = {F(0), F(L)}
    for s in sqs:
        for t in s.breakpoints(axis):
            if 0 <= t <= L:
                pts.add(t)
    pts = sorted(pts)
    best = None; arg = None
    for x in pts:
        v = line_sum(sqs, axis, x, polygon_chord)
        assert v == line_sum(sqs, axis, x, profile_chord)
        if best is None or v > best:
            best, arg = v, x
    # affine-between-breakpoints spot check at interval midpoints (both kernels agree)
    for a, b in zip(pts, pts[1:]):
        m = (a + b)/2
        va = line_sum(sqs, axis, a, profile_chord); vb = line_sum(sqs, axis, b, profile_chord)
        vm = line_sum(sqs, axis, m, polygon_chord)
        assert vm == line_sum(sqs, axis, m, profile_chord)
        assert vm == (va + vb)/2, 'sum not affine on a breakpoint interval'
    return best, arg, len(pts)


def diag_sup_excess(sqs, sign, L):
    """Exact supremum over s of  sum_i dx_i(s) - dx_box(s)  for the lines
    x + sign*y = s (sign = +1 or -1), where dx is the x-extent of the interior chord.
    Chord lengths on these lines are sqrt(2)*dx, so 'excess <= 0' is exactly the
    capacity condition  sum of interior chords <= chord of the container.
    Continuous piecewise linear in s (no edge is parallel to the lines because a
    rational half-angle tangent never gives a rotation of exactly 45 degrees), so
    the supremum is attained at a breakpoint.  Returns (max, argmax, n_points)."""
    L = F(L)
    def val(v):
        return v[0] + sign*v[1]
    polys = [s_.vertices() for s_ in sqs]
    for P in polys:
        for a, b in zip(P, P[1:] + P[:1]):
            assert val(a) != val(b), 'edge parallel to the line family'
    lo, hi = (F(0), 2*L) if sign == 1 else (-L, L)
    pts = {lo, hi, (lo + hi)/2}
    for P in polys:
        for v in P:
            if lo <= val(v) <= hi:
                pts.add(val(v))
    def dx_sq(P, s):
        vs = [val(v) for v in P]
        if not (min(vs) < s < max(vs)):
            return F(0)
        xs = []
        for a, b in zip(P, P[1:] + P[:1]):
            va, vb = val(a), val(b)
            if min(va, vb) <= s <= max(va, vb):
                r = (s - va)/(vb - va)
                xs.append(a[0] + r*(b[0] - a[0]))
        return max(xs) - min(xs)
    def dx_box(s):
        if sign == 1:
            return max(F(0), min(L, s) - max(F(0), s - L))
        return max(F(0), min(L, L + s) - max(F(0), s))
    best = None; arg = None
    for s_ in sorted(pts):
        e = sum((dx_sq(P, s_) for P in polys), F(0)) - dx_box(s_)
        if best is None or e > best:
            best, arg = e, s_
    return best, arg, len(pts)


def boxes_disjoint(a, b):
    h = (a.box + b.box)/2
    return abs(a.cx - b.cx) >= h or abs(a.cy - b.cy) >= h


def contained(sq, L):
    h = sq.w/2
    return h <= sq.cx <= L - h and h <= sq.cy <= L - h


def interiors_overlap(a, b):
    """Separating-axis test with the four edge normals (exact).  Returns True iff
    the open squares intersect."""
    axes = [(a.c, a.s), (-a.s, a.c), (b.c, b.s), (-b.s, b.c)]
    Pa, Pb = a.vertices(), b.vertices()
    for nx, ny in axes:
        pa = [nx*x + ny*y for x, y in Pa]; pb = [nx*x + ny*y for x, y in Pb]
        if max(pa) <= min(pb) or max(pb) <= min(pa):
            return False
    return True


def chain_ok(sqs, idx, L, axis=0):
    """idx: five indices; boxes' open projections on `axis` pairwise disjoint.
    Returns the ordered list of indices."""
    order = sorted(idx, key=lambda i: sqs[i].centre(axis))
    for i, j in zip(order, order[1:]):
        if sqs[j].centre(axis) - sqs[i].centre(axis) < (sqs[i].box + sqs[j].box)/2:
            return None
    for i in order:
        if not contained(sqs[i], L):
            return None
    return order


def cm9_probes(u1, u2, u3):
    return [Q, (u1 + u2)/2, (u2 + u3)/2, V - Q]


def four_line_mass(sq, probes, axis=0):
    return sum((polygon_chord(sq, axis, x) for x in probes), F(0))


def phi(w, G):
    """Exact infimum formula Phi_w(G) = 2(w-G)/(w^2-1) (valid regime in the tex)."""
    return 2*(w - G)/(w*w - 1)


def fstr(x):
    return str(x)
