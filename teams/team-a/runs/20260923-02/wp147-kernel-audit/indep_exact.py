"""indep_exact.py -- the auditor's own exact geometry (wp147-kernel-audit).

Imports nothing from wp_indep.py or from the producer.  Two independent tools:

1. surely_inside(px, py, box, S, T): exact decision of
       "p lies in the closed square S(c, arctan m) for EVERY (c, m) in the box"
   box = (x0, x1, y0, y1, M0, M1), all integers; c at scale 2^S, m = M / 2^T,
   p = (px, py) at scale 2^S; 0 <= M0 <= M1 <= 2^T.
   Method (different from the kernel's Lemma 3.2):
   * p in S(c, arctan m)  iff  for the four pairs (alpha, beta) in
       {(d_x, d_y), (-d_x, -d_y), (d_y, -d_x), (-d_y, d_x)},  d = p - c,
     alpha + beta m <= sqrt(1+m^2)/2      (n (d.u) = d_x + m d_y, n (d.v) = d_y - m d_x).
   * For fixed m each left side is affine in c, so its maximum over the centre
     rectangle is attained at one of the FOUR corners; we test all 4 corners for
     each of the 4 pairs (16 tests, no sign analysis used).
   * One test "alpha + beta m <= sqrt(1+m^2)/2 on [m0, m1]": on the set J where
     s(m) = alpha + beta m > 0 it is equivalent to
         q(m) = 4 s(m)^2 - (1 + m^2) <= 0;
     elsewhere it holds trivially.  J is an interval with rational closure
     [j0, j1]; at a closure endpoint with s = 0, q = -(1+m^2) < 0.  So the test
     holds iff max over [j0, j1] of the quadratic q is <= 0, i.e. q(j0) <= 0,
     q(j1) <= 0, and, if q is strictly concave (4 beta^2 < 1) with vertex v in
     (j0, j1), q(v) <= 0.  All evaluated exactly with Fractions (q(v) evaluated
     directly, not through a simplified closed form).
2. inside_rot(p, c, cos, sin): definitional membership at a rational rotation:
     |(p-c).u| <= 1/2 and |(p-c).v| <= 1/2, u = (cos, sin), v = (-sin, cos).
   inside_slope(p, c, m): the same at slope m (4 s^2 <= 1+m^2 for s = d_x + m d_y
     and s = d_y - m d_x; equivalent to the rotation form with cos = 1/n, sin = m/n).
"""
from fractions import Fraction as F


def _test_one(alpha, beta, m0, m1):
    """alpha, beta, m0, m1 Fractions, 0 <= m0 <= m1.  True iff
    alpha + beta m <= sqrt(1+m^2)/2 for all m in [m0, m1]."""
    def s(m):
        return alpha + beta * m

    def q(m):
        v = s(m)
        return 4 * v * v - (1 + m * m)

    # closure of J = {m in [m0,m1] : s(m) > 0}
    if beta == 0:
        if alpha <= 0:
            return True
        j0, j1 = m0, m1
    else:
        r = -alpha / beta          # root of s
        if beta > 0:               # s > 0 iff m > r
            if not s(m1) > 0:
                return True
            j0, j1 = max(m0, r), m1
        else:                      # s > 0 iff m < r
            if not s(m0) > 0:
                return True
            j0, j1 = m0, min(m1, r)
    if q(j0) > 0 or q(j1) > 0:
        return False
    a2 = 4 * beta * beta - 1       # coefficient of m^2 in q
    if a2 < 0:
        a1 = 8 * alpha * beta      # coefficient of m
        v = -a1 / (2 * a2)
        if j0 < v < j1 and q(v) > 0:
            return False
    return True


def surely_inside(px, py, box, S, T):
    x0, x1, y0, y1, M0, M1 = box
    one = F(1, 1 << S)
    m0, m1 = F(M0, 1 << T), F(M1, 1 << T)
    for cx in (x0, x1):
        for cy in (y0, y1):
            dx = (px - cx) * one
            dy = (py - cy) * one
            for (a, b) in ((dx, dy), (-dx, -dy), (dy, -dx), (-dy, dx)):
                if not _test_one(a, b, m0, m1):
                    return False
    return True


def inside_rot(px, py, cx, cy, co, si):
    dx, dy = px - cx, py - cy
    a = dx * co + dy * si
    b = -dx * si + dy * co
    h = F(1, 2)
    return -h <= a <= h and -h <= b <= h


def inside_slope(px, py, cx, cy, m):
    dx, dy = px - cx, py - cy
    n2 = 1 + m * m
    s1 = dx + m * dy
    s2 = dy - m * dx
    return 4 * s1 * s1 <= n2 and 4 * s2 * s2 <= n2


def contained(cx, cy, m, L):
    """closed square S(c, arctan m), 0 <= m <= 1, inside [0,L]^2.  Own derivation:
    vertices c +- u/2 +- v/2 with u = (1,m)/n, v = (-m,1)/n; the x-extent is
    (|u_x| + |v_x|)/2 = (1+m)/(2n) = r(m), same for y.  So containment iff
    r(m) <= c_x, c_y <= L - r(m), i.e. 4 t^2 (1+m^2) >= (1+m)^2 for t >= 0."""
    for t in (cx, cy, L - cx, L - cy):
        if t < 0 or 4 * t * t * (1 + m * m) < (1 + m) ** 2:
            return False
    return True


def violation_witness(px, py, box, S, T):
    """If surely_inside is False, return an exact placement (corner cx, cy at scale 2^S
    as Fractions, slope m Fraction) of the box whose closed square does NOT contain p;
    else None.  Used to certify every 'not sure' decision independently."""
    x0, x1, y0, y1, M0, M1 = box
    one = F(1, 1 << S)
    m0, m1 = F(M0, 1 << T), F(M1, 1 << T)
    P = (px * one, py * one)
    for cx in (x0, x1):
        for cy in (y0, y1):
            C = (cx * one, cy * one)
            cands = {m0, m1}
            dx, dy = P[0] - C[0], P[1] - C[1]
            for (a, b) in ((dx, dy), (-dx, -dy), (dy, -dx), (-dy, dx)):
                a2 = 4 * b * b - 1
                if a2 < 0:
                    v = -(8 * a * b) / (2 * a2)
                    if m0 < v < m1:
                        cands.add(v)
            for m in sorted(cands):
                if not inside_slope(P[0], P[1], C[0], C[1], m):
                    return (C[0], C[1], m)
    return None


# ---------------------------------------------------------------------------
# integer transcription of the SAME method (speed); cross-checked against the
# Fraction version in audit_traversal.py (self-consistency test IE-INT).
# alpha = A/2^S, beta = B/2^S, m = M/2^T; a rational slope M = P/Q (Q > 0) in M units.
def _q_nonpos(A, B, P, Q, S, T):
    """q(m) <= 0 at m = P/(Q 2^T):  4 (A 2^T Q + B P)^2 <= 2^(2S) (2^(2T) Q^2 + P^2)."""
    s = A * (Q << T) + B * P
    return 4 * s * s <= (((Q * Q) << (2 * T)) + P * P) << (2 * S)


def _lt(P1, Q1, P2, Q2):
    return P1 * Q2 < P2 * Q1      # Q1, Q2 > 0


def _test_one_int(A, B, M0, M1, S, T):
    # s(M) > 0  iff  A 2^T + B M > 0
    def spos(M):
        return (A << T) + B * M > 0
    if B == 0:
        if A <= 0:
            return True
        j0, j1 = (M0, 1), (M1, 1)
    else:
        # root M_r = -A 2^T / B, as a fraction with positive denominator
        rp, rq = (-(A << T), B) if B > 0 else ((A << T), -B)
        if B > 0:
            if not spos(M1):
                return True
            j0 = (M0, 1) if not _lt(M0, 1, rp, rq) else (rp, rq)
            j1 = (M1, 1)
        else:
            if not spos(M0):
                return True
            j0 = (M0, 1)
            j1 = (M1, 1) if _lt(M1, 1, rp, rq) else (rp, rq)
    if not _q_nonpos(A, B, j0[0], j0[1], S, T) or not _q_nonpos(A, B, j1[0], j1[1], S, T):
        return False
    D = (1 << (2 * S)) - 4 * B * B          # (1 - 4 beta^2) 2^(2S); concave iff D > 0
    if D > 0:
        vp, vq = (4 * A * B) << T, D        # vertex in M units: 2^T 4AB / (2^2S - 4B^2)
        if _lt(j0[0], j0[1], vp, vq) and _lt(vp, vq, j1[0], j1[1]) and not _q_nonpos(A, B, vp, vq, S, T):
            return False
    return True


def surely_inside_int(px, py, box, S, T):
    x0, x1, y0, y1, M0, M1 = box
    for cx in (x0, x1):
        for cy in (y0, y1):
            dx, dy = px - cx, py - cy
            for (a, b) in ((dx, dy), (-dx, -dy), (dy, -dx), (-dy, dx)):
                if not _test_one_int(a, b, M0, M1, S, T):
                    return False
    return True
