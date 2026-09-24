"""Exact constants and hypotheses used in H16W.tex (Team B worker h16w, run 20260923-01).

For each width bound w1 given (default: 1, 1029/1000, 1015/1000... see main) the script
checks EXACTLY (Fractions, explicit raises):
  (H)   4 < L < 5, delta = 2A + 3 ell - L > 0, ell > delta, A <= 1, ell <= 1;
  gaps  all T-gaps < 1 (needed only by Lemma NC / Lemma F);
  (DC)  Lemma DC hypotheses: (L - 2A - 2 ell)^2 < 1 - (L-4)^2 and a_1 < 1/2 + rho0,
        i.e. (a_1 - 1/2)^2 < (1 - (L-4)^2)/4 when a_1 >= 1/2;
  (NC)  the non-catching threshold w_NC = (1 + sqrt(21 - 4L))/2 (bracketed exactly);
  (FC)  w1 >= cos(1/64) + sin(1/64)  (fifteen-core comparison; Taylor bounds with remainders).
usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/h16w_lemmas_check.py
expected last line: H16W LEMMA CONSTANTS PASS
"""
import sys
from fractions import Fraction as F

V = F(11689, 2500)


class LemmaError(Exception):
    pass


def need(c, msg):
    if not c:
        raise LemmaError(msg)


def consts(w1, L=V):
    A = w1 - (w1 * w1 - 1) / 2
    l = 1 + w1 - w1 * w1
    T = [(L - A - (3 - k) * l, A + k * l) for k in range(4)]
    delta = 2 * A + 3 * l - L
    return A, l, T, delta


def check_H(w1, L=V):
    A, l, T, delta = consts(w1, L)
    need(4 < L < 5, 'L')
    need(delta > 0, 'delta <= 0 at w1=%s' % w1)
    need(l > delta, 'ell <= delta')
    need(A <= 1 and l <= 1, 'A, ell')
    gaps = [T[0][0]] + [T[k + 1][0] - T[k][1] for k in range(3)] + [L - T[3][1]]
    need(all(g > 0 for g in gaps), 'T sets overlap')
    return A, l, T, delta, gaps


def dc_holds(w1, L=V):
    A, l, T, delta = consts(w1, L)
    g_int = L - 2 * A - 2 * l
    r2 = 1 - (L - 4) ** 2            # (2 rho0)^2
    c1 = g_int < 0 or g_int * g_int < r2
    a1 = T[0][0]
    c2 = a1 < F(1, 2) or (a1 - F(1, 2)) ** 2 < r2 / 4
    return c1 and c2


def sqrt_bracket(x, den=10 ** 9):
    """rationals lo < sqrt(x) < hi with hi - lo = 1/den (x > 0 rational)"""
    import math
    g = F(math.isqrt(int(x * den * den)), den)
    lo, hi = g, g + F(1, den)
    while lo * lo > x:
        lo -= F(1, den)
    while hi * hi <= x:
        hi += F(1, den)
    need(lo * lo <= x < hi * hi, 'sqrt bracket')
    return lo, hi


def fifteen_core_width_upper():
    """exact upper bound for cos(1/64) + sin(1/64): cos t <= 1 - t^2/2 + t^4/24, sin t <= t"""
    t = F(1, 64)
    return 1 - t * t / 2 + t ** 4 / 24 + t


def main():
    L = V
    print('L = V = %s' % L)
    for w1 in (F(1), F(1016, 1000), F(1029, 1000), F(10295, 10000), F(207, 200), F(521, 500), F(21, 20)):
        A, l, T, delta, gaps = check_H(w1)
        print('  w1 = %s: A = %s (%.6f), ell = %.6f, delta = %.6f, T-gaps = %s, all < 1: %s, Lemma DC: %s'
              % (w1, A, float(A), float(l), float(delta), [round(float(g), 6) for g in gaps],
                 all(g < 1 for g in gaps), dc_holds(w1)))
    need(dc_holds(F(1)) and dc_holds(F(1029, 1000)), 'Lemma DC fails at 1 or 1029/1000')
    need(not dc_holds(F(10296, 10000)), 'Lemma DC unexpectedly holds at 1.0296')
    need(all(g < 1 for g in check_H(F(1029, 1000))[4]), 'T-gaps')
    # w* bracket: 3w^2 - 4w + (L-3) = 2 rho0 has root near 1.02953
    lo, hi = F(102952, 100000), F(102953, 100000)
    need(dc_holds(lo) and not dc_holds(hi), 'w* bracket')
    print('  Lemma DC holds for w1 <= 1.02952 and fails at 1.02953 (w* in between)')
    # NC threshold
    s_lo, s_hi = sqrt_bracket(21 - 4 * L)
    wlo, whi = (1 + s_lo) / 2, (1 + s_hi) / 2
    print('  Lemma NC: non-catching Z needs width >= (1+sqrt(21-4L))/2 in (%.7f, %.7f)' % (float(wlo), float(whi)))
    # fifteen-core comparison
    ub = fifteen_core_width_upper()
    need(F(1029, 1000) > ub, 'fifteen-core comparison')
    print('  cos(1/64)+sin(1/64) <= %.8f < 1029/1000' % float(ub))
    # added at the rev-4 resume: the certified width 207/200 (Theorem H16W) and 127/125
    for w1 in (F(127, 125), F(207, 200), F(521, 500), F(21, 20)):
        A, l, T, delta, gaps = check_H(w1)
        need(w1 > ub, 'fifteen-core comparison at %s' % w1)
        need(all(g < 1 for g in gaps), 'T-gaps at %s' % w1)
    need(check_H(F(207, 200))[3] == F(429, 2000), 'delta(207/200) = 429/2000')
    need(not dc_holds(F(207, 200)), 'Lemma DC unexpectedly holds at 207/200')
    print('  207/200: (H) holds, delta = 429/2000, T-gaps < 1, Lemma DC FAILS (w1 > w*): the certificate')
    print('           does not rely on Lemma DC; 127/125 and 207/200 exceed cos(1/64)+sin(1/64)')
    # the finally certified width 21/20 (Theorem H16W) and 521/500
    need(check_H(F(521, 500))[3] == F(11959, 62500), 'delta(521/500)')
    need(check_H(F(21, 20))[3] == F(411, 2500), 'delta(21/20)')
    need(check_H(F(21, 20))[0] == F(799, 800) and check_H(F(21, 20))[1] == F(379, 400), 'A, ell at 21/20')
    need(not dc_holds(F(21, 20)) and not dc_holds(F(521, 500)), 'Lemma DC unexpectedly holds')
    h1 = F(25677, 1000000)                       # H1 of cert/cert_w1050.json.gz
    need(h1 * h1 + 2 * h1 - 1 < 0 and (1 - h1 * h1 + 2 * h1) / (1 + h1 * h1) >= F(21, 20), 'h1 at 21/20')
    r4 = F(110276394, 2 ** 32)                   # half-angle bracket of t(21/20) (coverage statement)
    wf = lambda m: (1 - m * m + 2 * m) / (1 + m * m)
    need(wf(r4) < F(21, 20) <= wf(r4 + F(1, 2 ** 32)), 'r(21/20) bracket')
    print('  521/500, 21/20: (H) holds, delta = 11959/62500, 411/2500; Lemma DC fails (not used);')
    print('           h1 = 25677/1000000 valid at 21/20; w(r4) < 21/20 <= w(r4 + 2^-32), r4 = 110276394/2^32')
    print('H16W LEMMA CONSTANTS PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
