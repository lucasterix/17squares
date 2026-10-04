"""Exact certificate for Proposition R2 of H16_v2.tex (a first robust Lemma AX, w <= 1029/1000). VERSION 2.

Version 2 (2026-09-23) of r2_certificate.py at producer commit 370fcae (Team A note N1):
identical logic, except that every `assert` is replaced by an explicit check
`if not (...): raise CertificateError(...)`, so that `python -O` cannot skip a check.  The
PASS line carries "(v2)"; a failed check prints "R2 CERTIFICATE FAIL (v2): ..." and the
exit status is 1.  Mechanical equivalence with v1: tests/check_v2_equivalence.py.

SUPERSEDED by r3_certificate_v2.py (Theorem R3, w <= 5479/5000); kept as an independent,
weaker cross-check that uses only Lemma C (grid covering) and the corner points of the
T-gaps (no structure lemma, no tilted boxes).  An earlier draft also asserted a
localisation statement "LOC" at w = 53/50 and w = 27/25; this script showed that the
corner-point method does NOT certify it (junction (1,2) fails at w = 53/50), so LOC was
withdrawn (R3 makes it unnecessary).

Exact rational arithmetic only (fractions.Fraction); no floating point is used in any
decision (floats appear only in printed summaries).

Setting (see H16_v2.tex, Section 3; lemma letters A-F as in the PDF).  Container [0,V]^2, V = 11689/2500.  For a rational
width bound w (every square has width in [1, w]) put
    A = w - (w^2-1)/2,   l = 1 + w - w^2,
    T_k  = (V - A - (4-k) l, A + (k-1) l),   A0_k = (V - 5 + k, k),   k = 1..4.
Lemma C of H16.tex: every point of (T x A0) u (A0 x T) is interior to one of the sixteen
squares.  A free disk (open, radius 1/2, centre p in [1/2, V-1/2]^2) must then have
    p_x, p_y not in A0   (needs every gap of T to be shorter than 1),
so p lies in a junction G_i x G_j of the closed gaps G_0 = [0, V-4], G_k = [k, V-4+k]
(k = 1,2,3), G_4 = [4, V]; and p avoids the open disks of radius 1/2 around the
"corner points" of Proposition R2 (H16_v2.tex).  This script checks, for every junction in a
requested list, that the junction rectangle (clipped to [1/2, V-1/2]^2) is covered by
those open disks, by an adaptive subdivision into closed rectangles each of whose four
corners lies in one common open disk (convexity of the disk).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16/r2_certificate_v2.py
Expected last line: R2 CERTIFICATE PASS (v2)
"""
import sys
from fractions import Fraction as F


class CertificateError(Exception):
    """raised by every explicit check (v2: replaces assert; python -O cannot skip it)"""

V = F(11689, 2500)
HALF = F(1, 2)
Q = F(1, 4)


def constants(w, L=V):
    A = w - (w * w - 1) / 2
    l = 1 + w - w * w
    T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in range(1, 5)]
    A0 = [(L - 5 + k, F(k)) for k in range(1, 5)]
    return A, l, T, A0


def gaps(ints, L):
    g = [(F(0), ints[0][0])]
    for i in range(3):
        g.append((ints[i][1], ints[i + 1][0]))
    g.append((ints[3][1], L))
    return g


def corner_points(i, j, Tg, Ag, L):
    """corner points of Proposition R2 for the junction G_i x G_j"""
    ax, bx = Ag[i]
    ay, by = Ag[j]
    t1x, t2x = Tg[i]
    t1y, t2y = Tg[j]
    pts = []
    for z in (ay, by):                 # A0-edges in y that are not walls
        if 0 < z < L:
            if t1x > 0:
                pts.append((t1x, z))
            if t2x < L:
                pts.append((t2x, z))
    for z in (ax, bx):                 # A0-edges in x that are not walls
        if 0 < z < L:
            if t1y > 0:
                pts.append((z, t1y))
            if t2y < L:
                pts.append((z, t2y))
    return pts


def inside(pt, c):
    return (pt[0] - c[0]) ** 2 + (pt[1] - c[1]) ** 2 < Q


def cover(rect, pts, depth, maxdepth, stats):
    x0, x1, y0, y1 = rect
    corners = ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
    for c in pts:
        if all(inside(p, c) for p in corners):
            stats['cells'] += 1
            return True
    if depth >= maxdepth:
        stats['fail'] = rect
        return False
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for r in ((x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1)):
        if not cover(r, pts, depth + 1, maxdepth, stats):
            return False
    return True


def certify(w, junctions, L=V, maxdepth=16, verbose=True):
    A, l, T, A0 = constants(w, L)
    out = {'w': w}
    # (C1) T_k nonempty
    if not (all(a < b for a, b in T)):
        raise CertificateError('T_k empty')
    if not (L < 2 * A + 3 * l):
        raise CertificateError('check failed: L < 2 * A + 3 * l')
    # T subset of A0 intervalwise (used in the text: G_k inside the T-gap)
    for (a, b), (c, d) in zip(T, A0):
        if not (c <= a and b <= d):
            raise CertificateError('check failed: c <= a and b <= d')
    Tg, Ag = gaps(T, L), gaps(A0, L)
    # (C2) every gap of T shorter than 1 (and every gap of A0 shorter than 1)
    if not (all(b - a < 1 for a, b in Tg)):
        raise CertificateError('a T-gap has length >= 1')
    if not (all(b - a < 1 for a, b in Ag)):
        raise CertificateError('check failed: all(b - a < 1 for a, b in Ag)')
    for (a, b), (c, d) in zip(Ag, Tg):
        if not (c <= a and b <= d):  # G_i inside its T-gap
            raise CertificateError('check failed: c <= a and b <= d')
    total = 0
    for (i, j) in junctions:
        ax, bx = max(Ag[i][0], HALF), min(Ag[i][1], L - HALF)
        ay, by = max(Ag[j][0], HALF), min(Ag[j][1], L - HALF)
        if ax > bx or ay > by:
            continue
        pts = corner_points(i, j, Tg, Ag, L)
        stats = {'cells': 0}
        ok = cover((ax, bx, ay, by), pts, 0, maxdepth, stats)
        if not ok:
            if verbose:
                print('  junction', (i, j), 'NOT covered near', [float(v) for v in stats['fail']])
            out[(i, j)] = False
            return False, out
        out[(i, j)] = stats['cells']
        total += stats['cells']
    out['cells'] = total
    return True, out


ALL = [(i, j) for i in range(5) for j in range(5)]
NOT_MIDDLE = [k for k in ALL if k != (2, 2)]
WALL_STRIPS = [(i, j) for (i, j) in ALL if i in (0, 4) or j in (0, 4)]


def analytic_middle(w, L=V):
    """Closed-form check for the middle junction (H16.tex, text after Proposition R2):
    with tau = 2 - A - l = (3w-1)(w-1)/2 and g = L - 4, (g/2 + tau)^2 + g^2/4 < 1/4."""
    A, l, T, A0 = constants(w, L)
    tau = 2 - A - l
    if not (tau == (3 * w - 1) * (w - 1) / 2):
        raise CertificateError('check failed: tau == (3 * w - 1) * (w - 1) / 2')
    g = L - 4
    return (g / 2 + tau) ** 2 + g * g / 4 < Q


def main():
    ok_all = True
    # ---------------- Theorem R2: all 25 junctions at w = 1029/1000
    w1 = F(1029, 1000)
    ok, out = certify(w1, ALL)
    print('R2  w = 1029/1000: all junctions covered:', ok, '; cells:', out.get('cells'))
    if not (ok and analytic_middle(w1)):
        raise CertificateError('R2 covering at w = 1029/1000 failed')
    # sharpness of the method at the middle junction: fails at w = 103/100
    w_bad = F(103, 100)
    if not (not analytic_middle(w_bad)):
        raise CertificateError('check failed: not analytic_middle(w_bad)')
    ok_bad, _ = certify(w_bad, [(2, 2)], verbose=False)
    if not (not ok_bad):
        raise CertificateError('method-limit control: w = 103/100 unexpectedly certified')
    print('    method limit: middle junction NOT excluded at w = 103/100 (as expected)')
    # ---------------- the earlier LOC claims are NOT certified by this method (recorded)
    ok_loc, _ = certify(F(53, 50), NOT_MIDDLE, verbose=False)
    if not (not ok_loc):
        raise CertificateError('LOC control: w = 53/50 unexpectedly certified')
    print('    LOC (w = 53/50, all junctions but the middle) NOT certified by the corner-point method: withdrawn')
    # ---------------- negative control: tilt 0 at the cross side L = 4 + 985/1393 (> 4 + 1/sqrt2)
    Lc = 4 + F(985, 1393)
    A, l, T, A0 = constants(F(1), Lc)
    Tg, Ag = gaps(T, Lc), gaps(A0, Lc)
    # every junction of the cross must admit the disk centre (the constraints are necessary conditions)
    for (i, j) in [(1, 1), (2, 2), (1, 3)]:
        p = ((Ag[i][0] + Ag[i][1]) / 2, (Ag[j][0] + Ag[j][1]) / 2)
        pts = corner_points(i, j, Tg, Ag, Lc)
        if not (all((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 >= Q for c in pts)):
            raise CertificateError((i, j))
    print('control: at L = 4 + 985/1393 with w = 1 the junction centres satisfy every corner constraint')
    print('R2 CERTIFICATE PASS (v2)')
    return 0


if __name__ == '__main__':
    try:
        rc = main()
    except CertificateError as exc:
        print('R2 CERTIFICATE FAIL (v2): %s' % (exc,))
        sys.exit(1)
    sys.exit(rc)
