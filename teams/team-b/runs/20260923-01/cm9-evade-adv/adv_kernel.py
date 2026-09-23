"""Independent exact kernel for the cm9-evade-adv audit (Team B, run 20260923-01).

Written from scratch by the adversary; does NOT import the producer's code.
All arithmetic is exact (fractions.Fraction).  No floats are used in any
certified comparison; floats appear only in printed summaries.

Square model.  A square is given by a rational half-angle tangent tau, a
rational centre C and an orientation convention sgn in {+1,-1}:
    cos = (1-tau^2)/(1+tau^2),  sin = sgn*2*tau/(1+tau^2),
    edge unit vectors u = (cos, sin), v = (-sin, cos),
    closed square  = { z : |(z-C).u| <= 1/2 and |(z-C).v| <= 1/2 },
    open interior  = { z : |(z-C).u| <  1/2 and |(z-C).v| <  1/2 }.
sgn = +1 is the counter-clockwise convention (vertex = C + R(theta)(+-1/2,+-1/2)).

Interior chord.  For a line z(t) = P0 + t*d the set of t with z(t) in the open
interior is the intersection of the two open slabs; its length (in t units) is
computed directly from the slab inequalities.  A slab parallel to the line
(d.g = 0) contributes all t if |(P0-C).g| < 1/2 and nothing otherwise, so a
line containing an edge gets chord 0 (STATUS correction 9).

Line families (f = linear functional, lines f = s, parameter t):
  'V' : x = s,      P0 = (s,0),  d = (0,1),  chord measured in y   (true length)
  'H' : y = s,      P0 = (0,s),  d = (1,0),  chord measured in x   (true length)
  'D+': x + y = s,  P0 = (0,s),  d = (1,-1), chord measured in x   (true = sqrt2 * t-length)
  'D-': x - y = s,  P0 = (0,-s), d = (1,1),  chord measured in x   (true = sqrt2 * t-length)
Container section in the same t units (closed container [0,L]^2):
  V,H : L for 0 <= s <= L;  D+ : max(0, min(L,s) - max(0,s-L));  D- : max(0, min(L,L+s) - max(0,s)).

Supremum argument (proved in AUDIT.md, Section 1).  For fixed square Q and
family f, the t-interval of the open interior is (max(a_u,a_v), min(b_u,b_v))
with a_g, b_g affine in s (or constant slabs); the length max(0, hi-lo) can only
change its affine formula where two of these affine functions cross or where a
constant slab switches, and each such event is a line through a vertex of Q.
Hence on every open interval between consecutive values f(vertex) the chord is
affine; the container section is affine between its own breakpoints.  So the
slack  section - sum of chords  is affine on each open interval between
consecutive points of the union of these breakpoints; its infimum over the
open interval is the smaller of its two one-sided limits, obtained exactly by
linear extrapolation from the interior points a+(b-a)/3 and a+2(b-a)/3 (the
midpoint is used as an affinity sanity check).  Values AT breakpoints are also
evaluated directly.  The infimum over all s is the minimum of all these numbers.
"""
import json
import subprocess
from fractions import Fraction as F

PRODUCER_COMMIT = '49883be'
WPATH = 'teams/team-b/runs/20260923-01/cm9-evade/witness_{}.json'


def load_witness(name):
    """Witness JSON exactly as committed by the producer (git show, local repository only)."""
    raw = subprocess.run(['git', 'show', PRODUCER_COMMIT + ':' + WPATH.format(name)],
                         capture_output=True, check=True).stdout
    return json.loads(raw.decode('utf-8'))


HALF = F(1, 2)
W = F(2289, 2000)
V = F(11689, 2500)
B_CM9 = None  # filled below


def cm9_constants():
    b = 1 / W
    E = (W - 1) ** 2 / 2
    q = 1 - E - F(1, 10 ** 6)
    T = W * W - 1
    G = V - 2 - 2 * b
    w0 = 1 / G
    D = max(V - 1 - F(5, 2) * b - q, G / 2)
    B = (6 * W - 2 * V + 4 * q) / T
    sigma = B - (4 * V - 14)
    return dict(b=b, E=E, q=q, T=T, G=G, w0=w0, D=D, B=B, sigma=sigma)


K = cm9_constants()


class Sq:
    __slots__ = ('tau', 'C', 'c', 's', 'u', 'v', 'verts', 'w', 'box', 'idx')

    def __init__(self, tau, cx, cy, sgn=1, idx=None):
        tau = F(tau)
        d = 1 + tau * tau
        c = (1 - tau * tau) / d
        s = sgn * 2 * tau / d
        assert c * c + s * s == 1
        self.tau, self.c, self.s, self.idx = tau, c, s, idx
        self.C = (F(cx), F(cy))
        self.u = (c, s)
        self.v = (-s, c)
        cx, cy = self.C
        self.verts = [(cx + (a * c - b * s) / 2, cy + (a * s + b * c) / 2)
                      for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        xs = [p[0] for p in self.verts]
        ys = [p[1] for p in self.verts]
        wx, wy = max(xs) - min(xs), max(ys) - min(ys)
        assert wx == wy == abs(c) + abs(s)
        self.w = wx
        self.box = 1 / wx

    def rel(self, z, g):
        return (z[0] - self.C[0]) * g[0] + (z[1] - self.C[1]) * g[1]

    def strictly_inside(self, z):
        return abs(self.rel(z, self.u)) < HALF and abs(self.rel(z, self.v)) < HALF

    def closed_inside(self, z):
        return abs(self.rel(z, self.u)) <= HALF and abs(self.rel(z, self.v)) <= HALF


def ichord(sq, P0, d):
    """Length in t-units of {t : P0 + t d in open interior of sq}."""
    lo = hi = None
    for g in (sq.u, sq.v):
        al = d[0] * g[0] + d[1] * g[1]
        be = sq.rel(P0, g)
        if al == 0:
            if abs(be) < HALF:
                continue
            return F(0)
        a = (-HALF - be) / al
        b = (HALF - be) / al
        if a > b:
            a, b = b, a
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    assert lo is not None
    return max(F(0), hi - lo)


FAM = {
    'V': (lambda z: z[0], lambda s: (s, F(0)), (F(0), F(1))),
    'H': (lambda z: z[1], lambda s: (F(0), s), (F(1), F(0))),
    'D+': (lambda z: z[0] + z[1], lambda s: (F(0), s), (F(1), F(-1))),
    'D-': (lambda z: z[0] - z[1], lambda s: (F(0), -s), (F(1), F(1))),
}


def section(fam, s, L):
    if fam in ('V', 'H'):
        return L if 0 <= s <= L else F(0)
    if fam == 'D+':
        return max(F(0), min(L, s) - max(F(0), s - L))
    return max(F(0), min(L, L + s) - max(F(0), s))


def section_bps(fam, L):
    return {'V': [F(0), L], 'H': [F(0), L], 'D+': [F(0), L, 2 * L], 'D-': [-L, F(0), L]}[fam]


def line_total(sqs, fam, s):
    f, P0f, d = FAM[fam]
    P0 = P0f(s)
    return sum((ichord(q, P0, d) for q in sqs), F(0))


def family_check(sqs, fam, L):
    """Return (min_slack, where, sup_sum) with min_slack = inf_s [section(s) - sum chords(s)]
    (exact, including one-sided limits) and sup_sum = sup_s sum chords(s)."""
    f, P0f, d = FAM[fam]
    L = F(L)
    bps = set(section_bps(fam, L))
    for q in sqs:
        for z in q.verts:
            bps.add(f(z))
    bps = sorted(bps)
    best = None
    where = None
    sup_sum = F(0)
    for b in bps:
        tot = line_total(sqs, fam, b)
        sl = section(fam, b, L) - tot
        sup_sum = max(sup_sum, tot)
        if best is None or sl < best:
            best, where = sl, ('at', b)
    for a, b in zip(bps, bps[1:]):
        t1, t2, tm = a + (b - a) / 3, a + 2 * (b - a) / 3, (a + b) / 2
        S1, S2, Sm = (line_total(sqs, fam, t) for t in (t1, t2, tm))
        assert 2 * Sm == S1 + S2, ('non-affine chord sum', fam, a, b)
        C1, C2, Cm = (section(fam, t, L) for t in (t1, t2, tm))
        assert 2 * Cm == C1 + C2, ('non-affine section', fam, a, b)
        for lim_S, lim_C, tag in ((2 * S1 - S2, 2 * C1 - C2, (a, '+')),
                                  (2 * S2 - S1, 2 * C2 - C1, (b, '-'))):
            sup_sum = max(sup_sum, lim_S)
            sl = lim_C - lim_S
            if sl < best:
                best, where = sl, ('limit', tag)
    return best, where, sup_sum


def contained(q, L):
    return all(0 <= z[0] <= L and 0 <= z[1] <= L for z in q.verts)


def open_proj(q, axis):
    c = q.C[axis]
    return (c - q.box / 2, c + q.box / 2)


def proj_disjoint(a, b, axis):
    return abs(a.C[axis] - b.C[axis]) >= (a.box + b.box) / 2


def boxes_disjoint(a, b):
    return proj_disjoint(a, b, 0) or proj_disjoint(a, b, 1)


def max_disjoint(sqs, axis):
    """Maximum number of squares with pairwise disjoint open box projections (greedy)."""
    iv = sorted((open_proj(q, axis) for q in sqs), key=lambda p: p[1])
    n, last = 0, None
    for lo, hi in iv:
        if last is None or lo >= last:
            n, last = n + 1, hi
    return n


def sat_overlap(a, b):
    """True iff the open interiors intersect (separating-axis test over the 4 normals)."""
    for g in (a.u, a.v, b.u, b.v):
        ca = a.C[0] * g[0] + a.C[1] * g[1]
        cb = b.C[0] * g[0] + b.C[1] * g[1]
        ra = (abs(a.u[0] * g[0] + a.u[1] * g[1]) + abs(a.v[0] * g[0] + a.v[1] * g[1])) / 2
        rb = (abs(b.u[0] * g[0] + b.u[1] * g[1]) + abs(b.v[0] * g[0] + b.v[1] * g[1])) / 2
        if ca + ra <= cb - rb or cb + rb <= ca - ra:
            return False
    return True


def sat_depth(a, b):
    """Minimum over the 4 normals of the projected overlap length (penetration depth)."""
    best = None
    for g in (a.u, a.v, b.u, b.v):
        ca = a.C[0] * g[0] + a.C[1] * g[1]
        cb = b.C[0] * g[0] + b.C[1] * g[1]
        ra = (abs(a.u[0] * g[0] + a.u[1] * g[1]) + abs(a.v[0] * g[0] + a.v[1] * g[1])) / 2
        rb = (abs(b.u[0] * g[0] + b.u[1] * g[1]) + abs(b.v[0] * g[0] + b.v[1] * g[1])) / 2
        ov = min(ca + ra, cb + rb) - max(ca - ra, cb - rb)
        best = ov if best is None else min(best, ov)
    return best


def clip(poly, sq):
    """Sutherland-Hodgman: poly intersected with the closed square sq (exact)."""
    for g in (sq.u, sq.v):
        for sgn in (1, -1):
            # keep sgn*(z-C).g <= 1/2
            def val(z):
                return HALF - sgn * sq.rel(z, g)
            out = []
            n = len(poly)
            for i in range(n):
                P, Q = poly[i], poly[(i + 1) % n]
                vp, vq = val(P), val(Q)
                if vp >= 0:
                    out.append(P)
                if (vp > 0 and vq < 0) or (vp < 0 and vq > 0):
                    r = vp / (vp - vq)
                    out.append((P[0] + r * (Q[0] - P[0]), P[1] + r * (Q[1] - P[1])))
            poly = out
            if not poly:
                return []
    return poly


def area(poly):
    n = len(poly)
    return abs(sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1]
                   for i in range(n))) / 2


def overlap_point(a, b):
    """Exact point in both open interiors, or None if interiors are disjoint."""
    P = clip(list(a.verts), b)
    if len(P) < 3 or area(P) == 0:
        return None
    z = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    assert a.strictly_inside(z) and b.strictly_inside(z)
    return z


def chord_axis(q, axis, x):
    """Interior chord of the line {coordinate axis = x} (true length)."""
    return line_total([q], 'V' if axis == 0 else 'H', F(x))


def four_probe_mass(q, probes, axis=0):
    return sum((chord_axis(q, axis, p) for p in probes), F(0))


def cm9_probes(u1, u2, u3, Vc=V):
    q = K['q']
    return [q, (u1 + u2) / 2, (u2 + u3) / 2, Vc - q]


def phi(w, G):
    return 2 * (w - G) / (w * w - 1)


def ffmt(x, n=6):
    return f"{float(x):.{n}f}"
