"""Exact counterexample to the broad reading of the scope claim
"R_perp implies every H/V (k,l)-cell Hall/flow bound".

A NON-concurrent (offset) two-line rule, valid for the signed tilt theta_B of the witness,
certifies a point p for witness square 0, while the axis square 14 is certified at the same
p by the ordinary concurrent (cross) rule.  In every admissible packing at most one square is
certified at p; the witness (which satisfies R_perp, and R4 for the anchored one) has two.
Exact rational arithmetic; python offset_rule.py
"""
from fractions import Fraction as F
import adv_check as A

HALF = F(1, 2)


def strictly_in(p, x, y, c, s):
    dx, dy = p[0] - x, p[1] - y
    return abs(c * dx + s * dy) < HALF and abs(-s * dx + c * dy) < HALF


def hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for P in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], P) <= 0:
            lo.pop()
        lo.append(P)
    for P in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], P) <= 0:
            up.pop()
        up.append(P)
    return lo[:-1] + up[:-1]


def run(path, i_t=0, j_a=14):
    L, sq = A.load(path)
    x0, y0, c, s = sq[i_t]
    xa, ya, ca, sa = sq[j_a]
    assert (ca, sa) == (1, 0) and c > 0 and s > 0
    # relative fold of theta_B w.r.t. the axis lines: {cos a, sin a} = {max(c,s), min(c,s)}
    C, S = max(c, s), min(c, s)
    X = (C - S) / 2              # plateau half-width, exact
    h = 1 / C                    # plateau chord length, exact
    # rule A (type: signed tilt theta_B = atan2(s,c)); probe lines x = qx, y = qy chosen below.
    # Box B = [-X,X]^2.  Need m with m+B inside int Q_i (m in the erosion Ero) and p in (m+B) cap int Q_j;
    # then q := p - m + c_i gives c_i - q = m - p in B (square i satisfies the hypotheses) and
    # p - q = m - c_i with m + B in int Q_i (validity, re-checked below at the 4 corners of q + B).
    e = HALF - X * (C + S)       # |<v - c_i, n>| < e  <=>  v + B inside int Q_i (both edge normals n)
    ero = A.ccw([(x0 + c * u - s * v, y0 + s * u + c * v) for (u, v) in [(e, e), (-e, e), (-e, -e), (e, -e)]])
    boxc = [(X, X), (-X, X), (-X, -X), (X, -X)]
    dil = hull([(a[0] + b[0], a[1] + b[1]) for a in ero for b in boxc])
    Qa = A.ccw(A.square_vertices(xa, ya, ca, sa))
    I = A.clip(Qa, dil)
    assert len(I) >= 3 and A.area2(I) > 0, "no overlap with the opening"
    p = (sum(v[0] for v in I) / len(I), sum(v[1] for v in I) / len(I))
    pb = A.ccw([(p[0] + b[0], p[1] + b[1]) for b in boxc])
    J = A.clip(ero, pb)
    assert len(J) >= 3 and A.area2(J) > 0
    m = (sum(v[0] for v in J) / len(J), sum(v[1] for v in J) / len(J))
    qx, qy = p[0] - m[0] + x0, p[1] - m[1] + y0
    assert abs(x0 - qx) <= X and abs(y0 - qy) <= X
    # (1) validity of rule A for EVERY centre c' of a square with signed tilt theta_B:
    #     chi_V(x=qx) >= h and chi_H(y=qy) >= h  <=>  |c'x-qx| <= X and |c'y-qy| <= X  (plateau, closed windows)
    #     and then p in int Q'  <=>  p - c' in int R_theta Q for all c' in the box: check the 4 box corners.
    for dx in (-X, X):
        for dy in (-X, X):
            assert strictly_in(p, qx + dx, qy + dy, c, s)
    # (1b) the window claim itself, independently: chord on the vertical line x = qx of a square with centre
    #      offset r = qx - c'x equals h iff |r| <= X (checked exactly at the window edges and just outside)
    def vchord(r):
        P = A.ccw(A.square_vertices(F(0), F(0), c, s))
        lo, hi = A.support(P, (1, 0))
        if not (lo < r < hi):
            return F(0)
        a, b = A.closed_chord(P, (1, 0), r)
        return b - a
    def hchord(r):
        P = A.ccw(A.square_vertices(F(0), F(0), c, s))
        lo, hi = A.support(P, (0, 1))
        if not (lo < r < hi):
            return F(0)
        a, b = A.closed_chord(P, (0, 1), r)
        return b - a
    for f in (vchord, hchord):
        assert f(X) == h and f(-X) == h and f(F(0)) == h
        assert f(X + F(1, 10**9)) < h and f(-X - F(1, 10**9)) < h
    # (2) square i_t satisfies rule A's hypotheses
    assert vchord(qx - x0) >= h and hchord(qy - y0) >= h
    # (3) p lies outside the octagon of square i_t (so Theorem 9 cannot apply to rule A)
    octo = A.ccw(A.clip(A.ccw(A.square_vertices(x0, y0, c, s)), A.ccw(A.square_vertices(x0, y0, c, -s))))
    inside_oct = all(((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) >= 0
                     for a, b in zip(octo, octo[1:] + octo[:1]))
    # (4) the axis square is certified at p by the concurrent cross rule: chords >= 1 on x = p_x and y = p_y
    #     (for tilt 0 these hold iff |c'x - p_x| < 1/2 and |c'y - p_y| < 1/2, i.e. p in int Q')
    assert abs(xa - p[0]) < HALF and abs(ya - p[1]) < HALF
    # (5) the rule is sign-aware: for -theta_B the same windows do NOT force p into the square
    bad = [(dx, dy) for dx in (-X, X) for dy in (-X, X) if not strictly_in(p, qx + dx, qy + dy, c, -s)]
    print(path)
    print("  rule A: type theta_B=(%s,%s), probe lines x=%s, y=%s, threshold h=%s, window half-width X=%s"
          % (c, s, qx, qy, h, X))
    print("  certified point p =", p, "~ (%.6f, %.6f)" % (float(p[0]), float(p[1])))
    print("  p in octagon of square %d: %s (expected False)" % (i_t, inside_oct))
    print("  squares certified at p: %d (rule A) and %d (cross rule, tilt 0) -> uniqueness violated" % (i_t, j_a))
    print("  rule A valid for -theta_B as well? %s (expected False; box corners failing: %d)" % (not bad, len(bad)))


if __name__ == "__main__":
    run("../dtl-coupled/witness_E1class_L465.json")
    run("../dtl-coupled/witness_E1class_anchored.json")
    print("OFFSET-RULE COUNTEREXAMPLE: VERIFIED")
