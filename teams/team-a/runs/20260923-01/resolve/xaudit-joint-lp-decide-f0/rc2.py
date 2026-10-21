"""rc2.py -- resolver's own exact evaluator of family C's relaxation R(r, kappa) for
two explicit squares (fractions.Fraction only; imports nothing from the producer
joint-lp-decide/ nor from the auditor xaudit-joint-lp-decide/).

Definitions re-derived from archive/packing17_proof_7pc6f5x7/responses/r3_20260922/
family-C/REPORT.md sec. 1 (atoms R0-R4, canonical generic-phase partition):
  V = 11689/2500, s = 3937/4000, d = V - 4s, g = V - 4, C_k = (ks+d, (k+1)s),
  H_m = [m, m+g] (m = 0..4); kappa = k on (a_k, a_{k+1}), a_0 = d, a_4 = s.
  Each band piece (full / missing, per axis) is cut at every vertex coordinate
  of both squares and at every kappa breakpoint; on each open knot-free
  sub-interval (p, q) the chord endpoints of a convex polygon are affine, so the
  sup of any atom is attained at the one-sided limits, which equal the CLOSED
  sections at p and q (the section map of a convex polygon is continuous on its
  closed projection).  A sub-interval outside the projection has no chord.
  One gap H_m serves a whole sub-interval: chords move continuously and the H_m
  are pairwise at distance 1 - g > 0.

Excess conventions (both computed, the report uses the LARGER one when it
bounds a total from above):
  E_max(gap) = min_m max(0, m - lo_p, m - lo_q, hi_p - m - g, hi_q - m - g)
  E_sum(gap) = min_m [max(0, m-lo_p, m-lo_q) + max(0, hi_p-m-g, hi_q-m-g)]
  sum atom   = max(0, max(len_p, len_q) - budget), budget g (full) / g+1 (missing)
  container  = max(0, -coord, coord - V) per vertex
  disjoint   = max(0, -max_n gap_n) over the 4 edge normals (SAT).
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
G = V - 4
assert D == Fr(3693, 5000) and G == Fr(1689, 2500)
SQRT2_LO = Fr(141421356, 10 ** 8)
SQRT2_HI = Fr(141421357, 10 ** 8)
assert SQRT2_LO ** 2 < 2 < SQRT2_HI ** 2


def frame(m, sigma):
    """half-angle parametrisation: c = (1-m^2)/(1+m^2), a = 2m/(1+m^2)."""
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sigma * a)


def verts(z, u):
    c, sn = u
    assert c * c + sn * sn == 1
    x, y = z
    # u = (c, sn), v = (-sn, c); cyclic order
    return [(x + (e1 * c - e2 * sn) / 2, y + (e1 * sn + e2 * c) / 2)
            for e1, e2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


def section(P, axis, t):
    """closed section of convex polygon P by the line {coord[axis] = t}:
    (lo, hi) of the other coordinate, or None if empty."""
    o = 1 - axis
    vals = []
    n = len(P)
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]
        a0, a1 = A[axis], B[axis]
        if a0 == a1:
            if a0 == t:
                vals += [A[o], B[o]]
            continue
        if min(a0, a1) <= t <= max(a0, a1):
            vals.append(A[o] + (t - a0) * (B[o] - A[o]) / (a1 - a0))
    if not vals:
        return None
    return (min(vals), max(vals))


def width_f(m):
    c, a = frame(m, 1)
    w = c + a
    return w, w - G * (w * w - 1)


def evaluate(sq1, sq2, r, breaks):
    """sq = (z, u).  breaks = (a1, a2, a3).  Returns list of atoms
    (name, E_max, E_sum)."""
    P1, P2 = verts(*sq1), verts(*sq2)
    out = []
    for j, P in ((1, P1), (2, P2)):
        for i, (px, py) in enumerate(P):
            e = max(Fr(0), -px, -py, px - V, py - V)
            out.append((f"container Q{j} v{i}", e, e))
    best = None
    for (c, sn) in (sq1[1], sq2[1]):
        for n in ((c, sn), (-sn, c)):
            p1 = [q[0] * n[0] + q[1] * n[1] for q in P1]
            p2 = [q[0] * n[0] + q[1] * n[1] for q in P2]
            gap = max(min(p2) - max(p1), min(p1) - max(p2))
            best = gap if best is None or gap > best else best
    e = max(Fr(0), -best)
    out.append(("disjoint", e, e))
    a = [D] + list(breaks) + [S]
    for i in range(4):
        e = max(Fr(0), a[i] - a[i + 1])
        out.append((f"kappa order {i}", e, e))
    pieces = []
    for k in range(4):
        lo, hi = k * S + D, (k + 1) * S
        mlo, mhi = max(k * S + a[k], lo), min(k * S + a[k + 1], hi)
        if lo < mlo:
            pieces.append((0, k, lo, mlo, "full"))
        if mlo < mhi:
            pieces.append((0, k, mlo, mhi, "missing"))
        if mhi < hi:
            pieces.append((0, k, mhi, hi, "full"))
    for l in range(4):
        pieces.append((1, l, l * S + D, (l + 1) * S, "missing" if l == r else "full"))
    for axis, k, lo, hi, kind in pieces:
        knots = {q[axis] for q in P1 + P2}
        cuts = sorted({lo, hi} | {t for t in knots if lo < t < hi})
        for p, q in zip(cuts, cuts[1:]):
            mid = (p + q) / 2
            chs = []
            for P in (P1, P2):
                if section(P, axis, mid) is None or min(v[axis] for v in P) >= q \
                        or max(v[axis] for v in P) <= p:
                    chs.append(None)
                else:
                    chs.append((section(P, axis, p), section(P, axis, q)))
            if all(c is None for c in chs):
                continue
            lp = sum(c[0][1] - c[0][0] for c in chs if c)
            lq = sum(c[1][1] - c[1][0] for c in chs if c)
            bud = G + (1 if kind == "missing" else 0)
            tag = f"{'col' if axis == 0 else 'row'} C{k} {kind} ({float(p):.6f},{float(q):.6f})"
            e = max(Fr(0), max(lp, lq) - bud)
            out.append((tag + " sum", e, e))
            if kind == "full":
                for j, c in enumerate(chs, 1):
                    if c is None:
                        continue
                    (l0, h0), (l1, h1) = c
                    emax = min(max(Fr(0), m - l0, m - l1, h0 - m - G, h1 - m - G)
                               for m in range(5))
                    esum = min(max(Fr(0), m - l0, m - l1) + max(Fr(0), h0 - m - G, h1 - m - G)
                               for m in range(5))
                    out.append((tag + f" gap Q{j}", emax, esum))
    return out


def summary(atoms):
    tmax = sum(a[1] for a in atoms)
    tsum = sum(a[2] for a in atoms)
    big = max(max(a[1], a[2]) for a in atoms)
    return tmax, tsum, big, [a for a in atoms if a[1] > 0 or a[2] > 0]
