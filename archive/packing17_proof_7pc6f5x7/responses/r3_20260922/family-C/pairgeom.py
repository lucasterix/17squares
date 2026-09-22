"""Generic (float or Fraction) geometry for the structural pair relaxation.

Scale: L = 11689/2500, s = 3937/4000, d = L-4s, gamma = L-4.
Bands C_k = (k s + d, (k+1) s), gaps H_m = [m, m+gamma], B = union (m+gamma, m+1).

A square is (z, u) with centre z = (x, y) and unit edge direction u = (c, s);
v = (-s, c).  Vertices z + (a u + b v)/2, (a, b) in (1,1),(1,-1),(-1,-1),(-1,1)
in cyclic order.

Chord functions along a probe axis (0: vertical chords at fixed x; 1:
horizontal chords at fixed y) are piecewise affine with knots at the vertex
coordinates; on every open sub-interval between knots the chord endpoints are
affine, so one-sided limits at the ends of the sub-interval bound the sup over
that sub-interval exactly.  This is the generic-phase rule (R4): an axis-parallel
projection endpoint is a closed edge and is never counted as an interior chord.
"""
from fractions import Fraction as F

L = F(11689, 2500)
S = F(3937, 4000)
D = L - 4 * S           # 3693/5000
G = L - 4               # gamma = 1689/2500
assert D == F(3693, 5000) and G == F(1689, 2500)


def bands(s=S, d=D):
    return [(k * s + d, (k + 1) * s) for k in range(4)]


def vertices(z, u):
    c, sn = u
    x, y = z
    return [(x + (a * c - b * sn) / 2, y + (a * sn + b * c) / 2)
            for a, b in [(1, 1), (1, -1), (-1, -1), (-1, 1)]]


def edges(V):
    return list(zip(V, V[1:] + V[:1]))


def proj_range(V, axis):
    zs = [p[axis] for p in V]
    return min(zs), max(zs)


def chord_piece(V, axis, p, q):
    """Chord endpoints (along the other coordinate) at the ends of the open
    sub-interval (p, q) of the probe axis, using the affine pieces active at the
    midpoint.  Returns ((lo_p, hi_p), (lo_q, hi_q)) or None if the open
    projection does not contain the midpoint (then the sub-interval carries no
    interior chord for generic probes, as long as (p,q) is knot-free)."""
    other = 1 - axis
    mid = (p + q) / 2
    lo, hi = proj_range(V, axis)
    if not (lo < mid < hi):
        return None
    vals_p, vals_q = [], []
    for A, Bp in edges(V):
        a0, a1 = A[axis], Bp[axis]
        if a0 == a1:
            continue
        if min(a0, a1) < mid < max(a0, a1):
            slope = (Bp[other] - A[other]) / (a1 - a0)
            vals_p.append(A[other] + (p - a0) * slope)
            vals_q.append(A[other] + (q - a0) * slope)
    assert len(vals_p) == 2, (vals_p, p, q)
    return (min(vals_p), max(vals_p)), (min(vals_q), max(vals_q))


def sat_gap(V1, V2, axes):
    """Largest separation over the given axes (>= 0 means disjoint interiors)."""
    best = None
    best_axis = None
    for n in axes:
        p = [t[0] * n[0] + t[1] * n[1] for t in V1]
        q = [t[0] * n[0] + t[1] * n[1] for t in V2]
        g = max(min(q) - max(p), min(p) - max(q))
        if best is None or g > best:
            best, best_axis = g, n
    return best, best_axis


def split_points(lo, hi, knots):
    pts = sorted(set([lo, hi] + [k for k in knots if lo < k < hi]))
    return list(zip(pts, pts[1:]))


def gap_signed(lo_p, hi_p, lo_q, hi_q, gamma=G, nm=5):
    """Signed version: max over the four gap inequalities of (lhs - rhs), minimised over m.
    Negative = strictly inside a gap with that slack."""
    best = None
    for m in range(nm):
        v = max(m - lo_p, m - lo_q, hi_p - m - gamma, hi_q - m - gamma)
        if best is None or v < best:
            best = v
    return best


def gap_violation(lo_p, hi_p, lo_q, hi_q, gamma=G, nm=5):
    """Smallest excess needed for the open chords at both ends of a sub-interval
    to lie inside one closed gap H_m=[m, m+gamma]. 0 means: avoids B."""
    best = None
    for m in range(nm):
        v = max(0, m - lo_p, m - lo_q) + max(0, hi_p - m - gamma, hi_q - m - gamma)
        if best is None or v < best:
            best = v
    return best


def evaluate(sq1, sq2, r, breaks, s=S, d=D, gamma=G, L_=L, detail=False, signed=False):
    """Return a list of (name, violation) for all constraints of R(r, kappa).

    sq_j = (z, u).  breaks = (a1, a2, a3) with d <= a1 <= a2 <= a3 <= s; kappa=k on (a_k, a_{k+1}).
    All violations are >= 0; the configuration is a witness iff all are 0.
    """
    V1, V2 = vertices(*sq1), vertices(*sq2)
    out = []
    # (R0) container
    for j, V in ((1, V1), (2, V2)):
        for p in V:
            out.append((f"container Q{j}", max(*([-p[0], -p[1], p[0] - L_, p[1] - L_] + ([] if signed else [0])))))
    # (R0) disjoint interiors
    axes = [sq1[1], (-sq1[1][1], sq1[1][0]), sq2[1], (-sq2[1][1], sq2[1][0])]
    g, ax = sat_gap(V1, V2, axes)
    out.append(("disjoint (SAT gap %s on %s)" % (g, ax) if detail else "disjoint", -g if signed else max(0, -g)))
    # kappa breakpoints monotone
    a = [d] + list(breaks) + [s]
    for i in range(4):
        out.append((f"kappa order a{i}<=a{i+1}", a[i] - a[i + 1] if signed else max(0, a[i] - a[i + 1])))
    C = bands(s, d)
    knots = {0: sorted(set(p[0] for p in V1 + V2)), 1: sorted(set(p[1] for p in V1 + V2))}
    # columns (axis 0): pieces of each band, typed full/missing
    pieces = []
    for k, (lo, hi) in enumerate(C):
        m_lo, m_hi = k * s + a[k], k * s + a[k + 1]
        # full parts: (lo, m_lo) and (m_hi, hi); missing: (m_lo, m_hi)
        if lo < m_lo:
            pieces.append((0, k, lo, min(m_lo, hi), "full"))
        if m_lo < m_hi:
            pieces.append((0, k, max(lo, m_lo), min(m_hi, hi), "missing"))
        if m_hi < hi:
            pieces.append((0, k, max(m_hi, lo), hi, "full"))
    # rows (axis 1)
    for l, (lo, hi) in enumerate(C):
        pieces.append((1, l, lo, hi, "missing" if l == r else "full"))
    for axis, k, lo, hi, typ in pieces:
        if not lo < hi:
            continue
        for p, q in split_points(lo, hi, knots[axis]):
            ch = [chord_piece(V, axis, p, q) for V in (V1, V2)]
            lens_p = sum((c[0][1] - c[0][0]) for c in ch if c is not None)
            lens_q = sum((c[1][1] - c[1][0]) for c in ch if c is not None)
            budget = gamma + (1 if typ == "missing" else 0)
            if any(c is not None for c in ch):
                out.append((f"{'col' if axis == 0 else 'row'} C{k} {typ} sum on ({p},{q})",
                            max(lens_p - budget, lens_q - budget) if signed else max(0, lens_p - budget, lens_q - budget)))
            if typ == "full":
                for j, c in enumerate(ch, 1):
                    if c is None:
                        continue
                    (lp, hp), (lq, hq) = c
                    out.append((f"{'col' if axis == 0 else 'row'} C{k} gap Q{j} on ({p},{q})",
                                gap_signed(lp, hp, lq, hq, gamma) if signed else gap_violation(lp, hp, lq, hq, gamma)))
    return out


def total(out):
    return sum(v for _, v in out)


def worst(out, n=8):
    return sorted(out, key=lambda t: -t[1])[:n]
