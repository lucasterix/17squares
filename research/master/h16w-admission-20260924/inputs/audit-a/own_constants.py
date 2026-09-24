"""Team A (xaudit-b-h16w) exact constant checks for H16W(21/20) and Corollary M3.

Own code; nothing imported from Team B.  Exact rationals only; every transcendental quantity is
bracketed rigorously (alternating Taylor series with explicit remainder signs, Machin pi).

usage:  python3 own_constants.py      expected last line: OWN H16W CONSTANTS PASS
"""
from fractions import Fraction as Fr
from math import isqrt
import sys

V = Fr(11689, 2500)
W1 = Fr(21, 20)


def req(c, m):
    if not c:
        raise SystemExit('FAIL: ' + m)


def width_h(t):
    return (1 - t * t + 2 * t) / (1 + t * t)


def atan_bracket(x, n=12):
    """0 < x < 1: alternating series x - x^3/3 + ...; partial sums with an odd number of terms
    are upper bounds, even number lower bounds (terms decrease in modulus)."""
    s = Fr(0)
    sums = []
    for k in range(n):
        s += Fr((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1)
        sums.append(s)
    lo, hi = sums[-2], sums[-1]
    if lo > hi:
        lo, hi = hi, lo
    return lo, hi


def pi_bracket():
    a5 = atan_bracket(Fr(1, 5), 14)
    a239 = atan_bracket(Fr(1, 239), 6)
    lo = 4 * (4 * a5[0] - a239[1])
    hi = 4 * (4 * a5[1] - a239[0])
    return lo, hi


def sin_cos_bracket(t, n=10):
    """0 < t < 1: alternating Taylor series brackets for sin t and cos t."""
    s, c = Fr(0), Fr(0)
    ss, cc = [], []
    fact = 1
    for k in range(2 * n + 2):
        if k > 0:
            fact *= k
        term = t ** k / fact
        if k % 2 == 1:
            s += (-1) ** ((k - 1) // 2) * term
            ss.append(s)
        else:
            c += (-1) ** (k // 2) * term
            cc.append(c)
    sl = sorted(ss[-2:])
    cl = sorted(cc[-2:])
    return (sl[0], sl[1]), (cl[0], cl[1])


def main():
    L = V
    A = W1 - (W1 * W1 - 1) / 2
    ell = 1 + W1 - W1 * W1
    delta = 2 * A + 3 * ell - L
    print('w1 = 21/20, L = V = 11689/2500: A = %s, ell = %s, delta = %s' % (A, ell, delta))
    req(A == Fr(799, 800) and ell == Fr(379, 400) and delta == Fr(411, 2500), 'A, ell, delta')
    req(4 < L < 5 and delta > 0 and ell > delta and A <= 1 and ell <= 1, '(H)')
    T = [(L - A - (4 - k) * ell, A + (k - 1) * ell) for k in range(1, 5)]
    gaps = [T[0][0]] + [T[k + 1][0] - T[k][1] for k in range(3)] + [L - T[3][1]]
    print('  T-gaps (end, inner x3, end): %s' % [str(g) for g in gaps])
    print('  (all < 1: %s; used only by the unused Lemmas NC/DC)' % all(g < 1 for g in gaps))
    # h1 and HM
    h1 = Fr(25677, 1000000)
    HM = Fr(4143, 10000)
    req(h1 * h1 + 2 * h1 - 1 < 0, 'h1 < sqrt2-1')
    req(width_h(h1) >= W1, 'width(h1) >= 21/20')
    print('  h1 = 25677/1000000: width(h1) - 21/20 = %s (> 0)' % (width_h(h1) - W1))
    req(HM * HM + 2 * HM - 1 >= 0 and HM < 1, 'HM >= sqrt2-1')
    print('  HM = 4143/10000: HM^2 + 2HM - 1 = %s (>= 0, so HM >= tan(pi/8))' % (HM * HM + 2 * HM - 1))
    # width = 21/20 at half-angle m*: 41 m^2 - 40 m + 1 = 0, m* = (20 - sqrt359)/41
    req(all(width_h(m) != W1 or 41 * m * m - 40 * m + 1 == 0 for m in (Fr(1, 41),)), 'sanity')
    # rational bracket of sqrt(359) to 1e-30
    N = 10 ** 30
    r = isqrt(359 * N * N)
    s_lo, s_hi = Fr(r, N), Fr(r + 1, N)
    req(s_lo * s_lo <= 359 <= s_hi * s_hi, 'sqrt bracket')
    m_lo, m_hi = (20 - s_hi) / 41, (20 - s_lo) / 41
    req(width_h(m_lo) <= W1 <= width_h(m_hi), 'm* bracket')
    print('  half-angle threshold m* = (20 - sqrt359)/41 in [%.15f, %.15f]' % (float(m_lo), float(m_hi)))
    # r3 claim: width(r3) < 21/20 <= width(r3 + 2^-32)
    r3 = Fr(110276394, 2 ** 32)
    req(width_h(r3) < W1 <= width_h(r3 + Fr(1, 2 ** 32)), 'r3')
    print('  r3 = 110276394/2^32: width(r3) < 21/20 <= width(r3 + 2^-32): OK')
    # t1 = 2 atan(m*) (radians); rigorous bracket
    a_lo = atan_bracket(m_lo)[0]
    a_hi = atan_bracket(m_hi)[1]
    t_lo, t_hi = 2 * a_lo, 2 * a_hi
    p_lo, p_hi = pi_bracket()
    req(p_lo < p_hi and p_hi - p_lo < Fr(1, 10 ** 15), 'pi bracket')
    d_lo, d_hi = t_lo * 180 / p_hi, t_hi * 180 / p_lo
    print('  t(21/20) in [%.12f, %.12f] rad = [%.10f, %.10f] deg' % (float(t_lo), float(t_hi),
                                                                     float(d_lo), float(d_hi)))
    req(d_lo > Fr(294, 100), 'tilt > 2.94 deg')
    req(d_lo > Fr(29415, 10000) and d_hi < Fr(29416, 10000), '2.9415 < t < 2.9416 deg')
    req(t_lo > Fr(5134, 100000) and t_hi < Fr(5135, 100000), '0.05134 < t < 0.05135 rad')
    print('  => SAFE ROUNDINGS: tau_3 > 2.9415 deg and tau_3 > 0.05134 rad (both certified).')
    print('  => UNSAFE: t(21/20) < 2.9416 deg, so the displayed "tau_3 > 2.9416 deg" is NOT certified.')
    # independent route: cos t + sin t at the rounded angles
    for deg, sgn in ((Fr(29415, 10000), -1), (Fr(29416, 10000), 1)):
        tl, th = deg * p_lo / 180, deg * p_hi / 180
        (sl, sh), (cl, ch) = sin_cos_bracket(tl)
        (sl2, sh2), (cl2, ch2) = sin_cos_bracket(th)
        wlo = min(cl2, cl) + min(sl, sl2)
        whi = max(ch, ch2) + max(sh, sh2)
        if sgn < 0:
            req(whi < W1, 'cos+sin at 2.9415 deg < 21/20')
        else:
            req(wlo > W1, 'cos+sin at 2.9416 deg > 21/20')
    print('  cross-check: cos t + sin t < 21/20 at t = 2.9415 deg and > 21/20 at t = 2.9416 deg')
    # F15 containment: cos(1/64) + sin(1/64) < 21/20
    (sl, sh), (cl, ch) = sin_cos_bracket(Fr(1, 64))
    req(sh + ch < W1, 'cos(1/64)+sin(1/64) < 21/20')
    print('  cos(1/64)+sin(1/64) <= %.10f < 21/20: M3 contains the F15 conclusion' % float(sh + ch))
    # comparison with H16-R3's width 5479/5000
    req(W1 < Fr(5479, 5000), '21/20 < 5479/5000')
    print('OWN H16W CONSTANTS PASS')


if __name__ == '__main__':
    main()
