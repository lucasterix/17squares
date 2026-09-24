"""Exact resolution checks for objection xaudit-b-h16w item 3 (Corollary M3 -> third-tilt bound).

Own code (resolver xaudit-b-h16w-f0).  Nothing imported from Team B or from the auditor.
Exact rationals (fractions.Fraction) and exact integers only.  Every transcendental quantity is
enclosed by partial sums of an ALTERNATING series whose terms decrease strictly in modulus to 0
(the value then lies between any two consecutive partial sums).  pi is enclosed with Hutton's
formula pi/4 = atan(1/2) + atan(1/3) (NOT Machin's, which the auditor used), and the radian
thresholds are also decided by a pi-free route (monotonicity of cos t + sin t).

usage (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/resolve/xaudit-b-h16w-f0/resolve_m3_rounding.py
expected last line: RESOLVE M3 ROUNDING PASS
"""
from fractions import Fraction as Fr
from math import isqrt
import json
import os
import subprocess

W1 = Fr(21, 20)
W_R3 = Fr(5479, 5000)
V = Fr(11689, 2500)
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'


def req(cond, msg):
    if not cond:
        raise SystemExit('FAIL: ' + msg)


def alt_bracket(terms):
    """terms: magnitudes a_0 > a_1 > ... > 0 of an alternating series sum (-1)^k a_k whose full tail
    also decreases to 0 (proved per call site).  Returns (lo, hi) with lo <= sum <= hi."""
    for a, b in zip(terms, terms[1:]):
        req(a > b > 0, 'alternating terms not strictly decreasing')
    s, sums = Fr(0), []
    for k, a in enumerate(terms):
        s += a if k % 2 == 0 else -a
        sums.append(s)
    lo, hi = sorted(sums[-2:])
    return lo, hi


def atan_br(x, n):
    # 0 < x <= 1: a_k = x^(2k+1)/(2k+1) strictly decreasing to 0.
    req(0 < x <= 1, 'atan domain')
    return alt_bracket([x ** (2 * k + 1) / (2 * k + 1) for k in range(n)])


def sin_br(x, n=12):
    # 0 < x < 1: a_k = x^(2k+1)/(2k+1)!, ratio x^2/((2k+2)(2k+3)) < 1.
    req(0 < x < 1, 'sin domain')
    terms, f = [], 1
    for k in range(n):
        if k > 0:
            f *= (2 * k) * (2 * k + 1)
        terms.append(x ** (2 * k + 1) / f)
    return alt_bracket(terms)


def cos_br(x, n=12):
    # 0 < x < 1: a_k = x^(2k)/(2k)!, ratio x^2/((2k+1)(2k+2)) < 1.
    req(0 < x < 1, 'cos domain')
    terms, f = [], 1
    for k in range(n):
        if k > 0:
            f *= (2 * k - 1) * (2 * k)
        terms.append(x ** (2 * k) / f)
    return alt_bracket(terms)


def width_hi(x):
    """Upper bound of cos x + sin x for 0 < x < 1."""
    return cos_br(x)[1] + sin_br(x)[1]


def width_lo(x):
    return cos_br(x)[0] + sin_br(x)[0]


def w_half(m):
    """cos t + sin t with m = tan(t/2): (1 - m^2 + 2m)/(1 + m^2) (exact)."""
    return (1 - m * m + 2 * m) / (1 + m * m)


def pi_bracket():
    # Hutton: tan(atan(1/2)+atan(1/3)) = (5/6)/(1-1/6) = 1 and the sum lies in (0, pi/2).
    a2 = atan_br(Fr(1, 2), 70)
    a3 = atan_br(Fr(1, 3), 50)
    lo, hi = 4 * (a2[0] + a3[0]), 4 * (a2[1] + a3[1])
    req(hi - lo < Fr(1, 10 ** 30), 'pi bracket width')
    req(Fr(314159265358979, 10 ** 14) < lo and hi < Fr(314159265358980, 10 ** 14), 'pi sanity')
    return lo, hi


def fmt(q, d=12):
    sgn = '-' if q < 0 else ''
    q = abs(q)
    ip = q.numerator // q.denominator
    fp = (q - ip) * 10 ** d
    return '%s%d.%0*d' % (sgn, ip, d, fp.numerator // fp.denominator)


def main():
    P_LO, P_HI = pi_bracket()
    print('pi in [%s, %s] (Hutton, exact alternating brackets)' % (fmt(P_LO, 20), fmt(P_HI, 20)))

    # ---- (1) exact threshold t1 = t(21/20) ----------------------------------------------------
    # w_half(m) = 21/20  <=>  41 m^2 - 40 m + 1 = 0 (multiply by 20(1+m^2)); smaller root m*.
    for m in (Fr(0), Fr(1, 7), Fr(3, 41), Fr(2, 5)):
        req(20 * (1 - m * m + 2 * m) - 21 * (1 + m * m) == -(41 * m * m - 40 * m + 1), 'quadratic identity')
    N = 10 ** 40
    r = isqrt(359 * N * N)
    s_lo, s_hi = Fr(r, N), Fr(r + 1, N)
    req(s_lo * s_lo < 359 < s_hi * s_hi, 'sqrt(359) strict bracket')
    m_lo, m_hi = (20 - s_hi) / 41, (20 - s_lo) / 41
    tp8 = (Fr(4142135623, 10 ** 10), Fr(4142135624, 10 ** 10))       # bracket of sqrt2 - 1
    req(tp8[0] ** 2 + 2 * tp8[0] - 1 < 0 < tp8[1] ** 2 + 2 * tp8[1] - 1, 'sqrt2-1 bracket')
    req(0 < m_lo < m_hi < tp8[0], 'm* in (0, tan(pi/8))')
    req((20 + s_lo) / 41 > tp8[1], 'other root outside [0, tan(pi/8)]')
    req(w_half(m_lo) < W1 < w_half(m_hi), 'w increasing brackets m*')
    print('m* = (20 - sqrt359)/41 in [%s, %s]' % (fmt(m_lo, 20), fmt(m_hi, 20)))

    # t1 = 2 atan(m*); atan increasing, so 2 atan(m_lo) <= t1 <= 2 atan(m_hi).
    t_lo = 2 * atan_br(m_lo, 14)[0]
    t_hi = 2 * atan_br(m_hi, 14)[1]
    d_lo, d_hi = t_lo * 180 / P_HI, t_hi * 180 / P_LO
    print('t1 in [%s, %s] rad' % (fmt(t_lo, 16), fmt(t_hi, 16)))
    print('t1 in [%s, %s] deg' % (fmt(d_lo, 16), fmt(d_hi, 16)))
    req(Fr(294157493, 10 ** 8) < d_lo and d_hi < Fr(294157494, 10 ** 8), 'auditor deg interval')
    req(Fr(513401678, 10 ** 10) < t_lo and t_hi < Fr(513401679, 10 ** 10), 'auditor rad interval')

    # ---- (2) the disputed display: t1 < 2.9416 deg (route A: atan bracket) --------------------
    req(d_hi < Fr(29416, 10000), 't1 < 2.9416 deg (route A)')
    gap = Fr(29416, 10000) - d_hi
    print('route A: 2.9416 deg - t1 >= %s deg > 0  => "tau3 > 2.9416 deg" NOT implied by M3' % fmt(gap, 10))

    # ---- (3) route B (independent of atan): monotonicity of f(x) = cos x + sin x on [0, pi/4] ---
    # f'(x) = cos x - sin x > 0 on [0, pi/4), so f strictly increasing and f(t1) = 21/20.
    def rad_hi(deg):
        return deg * P_HI / 180

    def rad_lo(deg):
        return deg * P_LO / 180
    # 2.9416 deg: x >= rad_lo, f(x) >= f(rad_lo) >= width_lo(rad_lo) > 21/20  =>  t1 < x.
    xb = rad_lo(Fr(29416, 10000))
    req(width_lo(xb) > W1, 'f(2.9416 deg) > 21/20')
    # 2.9415 deg: x <= rad_hi, f(x) <= f(rad_hi) <= width_hi(rad_hi) < 21/20  =>  t1 > x.
    xa = rad_hi(Fr(29415, 10000))
    req(width_hi(xa) < W1, 'f(2.9415 deg) < 21/20')
    print('route B: f(2.9415 deg) < 21/20 < f(2.9416 deg)  => 2.9415 deg < t1 < 2.9416 deg')
    fb_lo, fb_hi = width_lo(xb), width_hi(rad_hi(Fr(29416, 10000)))
    req(Fr(10500004, 10 ** 7) < fb_lo <= fb_hi < Fr(10500005, 10 ** 7), 'f(2.9416 deg) bracket')
    print('f(2.9416 deg) in [%s, %s]: keeping "2.9416" would need H16W at a width >= this'
          % (fmt(fb_lo, 12), fmt(fb_hi, 12)))
    # finer safe decimal roundings (still lower bounds of t1)
    for deg in (Fr(294157, 100000), Fr(2941574, 1000000), Fr(29415749, 10000000)):
        req(width_hi(rad_hi(deg)) < W1, 'safe %s' % deg)
    req(width_lo(rad_lo(Fr(29415750, 10000000))) > W1, '2.9415750 deg unsafe')
    print('route B: safe degree lower bounds 2.9415, 2.94157, 2.941574, 2.9415749; 2.9415750 is NOT')
    # radians, pi-free: f(0.05134) < 21/20 < f(0.05135)
    req(width_hi(Fr(5134, 100000)) < W1 < width_lo(Fr(5135, 100000)), 'rad pi-free')
    req(width_hi(Fr(513401678, 10 ** 10)) < W1 < width_lo(Fr(513401679, 10 ** 10)), 'rad pi-free fine')
    print('route B (pi-free): 0.05134 < t1 < 0.05135 rad; 0.0513401678 < t1 < 0.0513401679 rad')
    # arcsin form: sqrt2 sin(t + pi/4) = cos t + sin t, same t1 on [0, pi/4]; nothing to compute.

    # ---- (4) C14 half-angle box r3 ------------------------------------------------------------
    r3 = Fr(110276394, 2 ** 32)
    req(w_half(r3) < W1 <= w_half(r3 + Fr(1, 2 ** 32)), 'r3 exact')
    req(r3 < m_lo and m_hi < r3 + Fr(1, 2 ** 32), 'r3 < m* <= r3 + 2^-32')
    print('r3 = 110276394/2^32 < m* <= r3 + 2^-32: every tilt > t1 has m = tan(t/2) > r3')

    # ---- (5) other numbers on the same display lines ---------------------------------------
    # F15 containment: f(1/64) < 21/20, and the stated upper bounds are valid.
    f64 = width_hi(Fr(1, 64))
    req(f64 < Fr(10155030, 10 ** 7) and f64 < Fr(10155023, 10 ** 7) and f64 < W1, 'F15 containment')
    req(width_lo(Fr(1, 64)) > Fr(10155022, 10 ** 7), 'f(1/64) lower')
    print('f(1/64) in [%s, %s]: bounds 1.0155030 and 1.0155023 valid; M3 contains F15' %
          (fmt(width_lo(Fr(1, 64)), 10), fmt(f64, 10)))
    # accepted H16-R3 display: t(5479/5000) > 5.79 deg (same display line "tau2 > 5.79 deg").
    req(width_hi(rad_hi(Fr(579, 100))) < W_R3, 't(5479/5000) > 5.79 deg')
    req(width_lo(rad_lo(Fr(5797, 1000))) > W_R3, 't(5479/5000) < 5.797 deg')
    print('t(5479/5000) in (5.79, 5.797) deg: the "tau2 > 5.79 deg" entry is a safe rounding')
    # CM9 entry is the accepted statement itself (tau1 > 9 deg); nothing to round.

    # ---- (6) negative controls: actual packings (E1 at U, Team B's exact E1 at V) -------------
    xb_hi_width = width_hi(rad_hi(Fr(29416, 10000)))   # f at 2.9416 deg is <= this
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..', '..'))
    e1 = json.load(open(os.path.join(root, 'archive', 'legacy_workspace', 'candidate_data.json')))
    req(Fr(e1['L']) < V, 'E1 L < V')
    cnt, cnt2 = 0, 0
    for sq in e1['squares']:
        c, s = abs(Fr(sq['cos'])), abs(Fr(sq['sin']))
        n2 = c * c + s * s
        # rotation direction (c, s)/sqrt(n2): width = (c + s)/sqrt(n2); compare squares exactly.
        if (c + s) ** 2 > W1 * W1 * n2:
            cnt += 1
        if (c + s) ** 2 > xb_hi_width ** 2 * n2:
            cnt2 += 1
    print('E1 (L = U < V, 60-digit rationals): %d squares of width > 21/20, %d of tilt > 2.9416 deg'
          % (cnt, cnt2))
    req(cnt >= 3 and cnt2 >= 3, 'E1 control')
    blob = subprocess.run([GIT, '-C', root, 'show',
                           '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                          capture_output=True, check=True).stdout
    e1v = json.loads(blob)
    req(Fr(e1v['L']) == V and len(e1v['squares']) == 17, 'E1V header')
    cnt, cnt2 = 0, 0
    for sq in e1v['squares']:
        c, s = abs(Fr(sq['cos'])), abs(Fr(sq['sin']))
        req(c * c + s * s == 1, 'E1V exact rotation')
        cnt += (c + s > W1)
        cnt2 += (c + s > xb_hi_width)
    print('E1V (Team B exact at L = V, 49d4f23): %d squares of width > 21/20, %d of tilt > 2.9416 deg'
          % (cnt, cnt2))
    req(cnt >= 3 and cnt2 >= 3, 'E1V control')
    print('controls: both actual packings satisfy tau3 > 2.9416 deg, hence also the repaired bound;')
    print('          the objection is a deduction gap, not a refutation by a known packing.')
    print('RESOLVE M3 ROUNDING PASS')


if __name__ == '__main__':
    main()
