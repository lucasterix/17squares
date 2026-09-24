"""Exact constant, coverage and E1 negative-control checks for H16W(21/20) (Team B adversary
h16w-adv, run 20260923-01).  Own code; imports nothing of the producer.  Every failure raises
AdvError (explicit raise, no assert).  Floats appear only in lines labelled DISCOVERY.

usage (repository root):  python teams/team-b/runs/20260923-01/h16w-adv/adv_constants.py
expected last line:       ADV H16W CONSTANTS PASS
"""
import json
import sys
from fractions import Fraction as Fr
from decimal import Decimal, getcontext

V = Fr(11689, 2500)
W1 = Fr(21, 20)
H1 = Fr(25677, 1000000)
HM = Fr(4143, 10000)
R3 = Fr(110276394, 2 ** 32)
EPS = Fr(1, 64)
W0 = Fr(5479, 5000)
WCM9 = Fr(2289, 2000)


class AdvError(Exception):
    pass


def req(c, msg):
    if not c:
        raise AdvError(msg)


def wid_h(t):
    """projection width of a unit square with half-angle tangent t (any real t):
    |cos| + |sin| with cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2)"""
    return (abs(1 - t * t) + 2 * abs(t)) / (1 + t * t)


def main():
    out = []
    # --- (H) constants at w1 = 21/20, L = V
    A = W1 - (W1 * W1 - 1) / 2
    ell = 1 + W1 - W1 * W1
    delta = 2 * A + 3 * ell - V
    req(A == Fr(799, 800), 'A')
    req(ell == Fr(379, 400), 'ell')
    req(delta == Fr(411, 2500), 'delta')
    req(4 < V < 5 and delta > 0 and ell > delta and A <= 1 and ell <= 1, '(H)')
    gapT = V - 2 * A - 2 * ell
    req(gapT == Fr(7831, 10000), 'interior T-gap')
    # 2 rho0 = sqrt(1-(V-4)^2) < gapT  <=>  1-(V-4)^2 < gapT^2
    req(1 - (V - 4) ** 2 < gapT ** 2, 'free-disk catching limit passed (Lemma DC void at 21/20)')
    out.append('A=799/800 ell=379/400 delta=411/2500 (H) holds; interior T-gap 7831/10000 > 2 rho0')
    # --- tight-set limit w_T: delta(w) > 0 iff 4w^2-5w+(V-4) < 0
    for w in (W1, W0):
        dl = 2 * (w - (w * w - 1) / 2) + 3 * (1 + w - w * w) - V
        req((dl > 0) == (4 * w * w - 5 * w + (V - 4) < 0), 'delta sign identity')
    req(4 * W0 * W0 - 5 * W0 + (V - 4) < 0, '5479/5000 below w_T (tight sets nonempty there)')
    # --- narrow tilt bound h1 and HM
    req(H1 > 0 and H1 * H1 + 2 * H1 - 1 < 0, 'h1 < sqrt2-1')
    req(wid_h(H1) >= W1, 'w(h1) >= w1')
    # m* = (20 - sqrt 359)/41 solves w(m) = 21/20 (41 m^2 - 40 m + 1 = 0, smaller root)
    # h1 >= m*  <=>  41 h1^2 - 40 h1 + 1 <= 0 on the branch h1 < 20/41
    req(41 * H1 * H1 - 40 * H1 + 1 <= 0 and H1 < Fr(20, 41), 'h1 >= m*')
    slack = H1 - R3
    req(HM > 0 and HM * HM + 2 * HM - 1 >= 0 and HM < 1, 'HM covers |theta| <= pi/4')
    out.append('h1=25677/10^6 >= m* (w(h1) >= 21/20), h1 < sqrt2-1; HM=4143/10^4 >= sqrt2-1')
    # --- r3 bracket of the coverage section: w(r3) < 21/20 <= w(r3 + 2^-32)
    req(wid_h(R3) < W1 <= wid_h(R3 + Fr(1, 2 ** 32)), 'r3 bracket')
    req(R3 < H1, 'r3 < h1')
    out.append('r3 = 110276394/2^32: w(r3) < 21/20 <= w(r3+2^-32) (exact)')
    # --- F15 containment: cos(1/64)+sin(1/64) < 21/20 (Taylor upper bounds, alternating series)
    x = EPS
    ub = (1 - x ** 2 / 2 + x ** 4 / 24) + (x - x ** 3 / 6 + x ** 5 / 120)
    req(ub < W1, 'F15 contained')
    req(ub < Fr(10155030, 10000000), 'producer bound 1.0155030')
    # M3 tilt threshold vs 1/64 rad in half-angle form: tan(1/128) < m*  (tan y < y + y^3/3 + y^5 for y small;
    # here: w is increasing in t, so it is equivalent to width comparison above)
    out.append('cos(1/64)+sin(1/64) <= %s < 21/20: M3 contains the F15 conclusion' % ub.limit_denominator(10 ** 9))
    # --- tilt value t(21/20) = 2 arctan m*, DISCOVERY decimal evaluation with a certified bracket:
    getcontext().prec = 50
    s359 = Decimal(359).sqrt()
    mstar = (Decimal(20) - s359) / Decimal(41)
    # arctan series (alternating, |m| < 1): partial sums bracket the value
    def atan_bracket(m, n):
        term = m
        s = Decimal(0)
        lo = hi = None
        for k in range(n):
            s += (term / (2 * k + 1)) * (1 if k % 2 == 0 else -1)
            term *= m * m
            if k % 2 == 0:
                hi = s
            else:
                lo = s
        return lo, hi
    lo, hi = atan_bracket(mstar, 12)
    pi = Decimal('3.14159265358979323846264338327950288419716939937510')
    tlo_deg = 2 * lo * 180 / pi
    thi_deg = 2 * hi * 180 / pi
    out.append('DISCOVERY (50-digit decimal, alternating-series bracket): t(21/20) in [%s, %s] deg'
               % (str(tlo_deg)[:14], str(thi_deg)[:14]))
    tdeg = (tlo_deg + thi_deg) / 2
    out.append('  => t(21/20) %s 2.9416 deg (the rounded value "2.9416" is %s)' %
               ('>' if tlo_deg > Decimal('2.9416') else '<', 'a LOWER bound' if tlo_deg > Decimal('2.9416') else 'ABOVE the true threshold'))
    out.append('  t(21/20) in rad ~ %s' % str(2 * lo)[:12])
    # --- E1 negative controls: count squares of width > 21/20 (and > 5479/5000)
    base = 'teams/team-b/runs/20260922-01/'
    d = json.load(open(base + 'lp-branch/e1_rational_at_V.json', encoding='utf-8'))
    req(Fr(d['L']) == V, 'e1_rational_at_V L')
    cnt21 = cnt0 = 0
    for q in d['squares']:
        co, si = Fr(q['cos']), Fr(q['sin'])
        req(co * co + si * si == 1, 'e1 rational rotation')
        w = abs(co) + abs(si)
        cnt21 += w > W1
        cnt0 += w > W0
    req(len(d['squares']) == 17, 'e1 17 squares')
    req(cnt21 >= 3, 'E1@V has fewer than three squares wider than 21/20: M3 would exclude it')
    out.append('E1@V (lp-branch/e1_rational_at_V.json): %d squares of width > 21/20, %d of width > 5479/5000 -> M3 vacuous' % (cnt21, cnt0))
    d = json.load(open(base + 'struct-extremal/e1v_certificate.json', encoding='utf-8'))
    sq = d['squares_E1V']
    req(len(sq) == 17, 'E1V 17 squares')
    cnt21 = cnt0 = 0
    for q in sq:
        w = wid_h(Fr(q['half_angle_tangent']))
        cnt21 += w > W1
        cnt0 += w > W0
    req(cnt21 >= 3, 'E1V has fewer than three squares wider than 21/20')
    out.append('E1V (struct-extremal/e1v_certificate.json): %d squares of width > 21/20, %d > 5479/5000 -> M3 vacuous' % (cnt21, cnt0))
    # H16-1 vacuity for E1: removing one square leaves >= 6 wide squares, so H16-1 (<= 1 wide) never applies
    out.append('H16-1 at E1: any 16 of the 17 squares keep >= %d squares of width > 21/20 -> vacuous' % (cnt21 - 1))
    for line in out:
        print(line)
    print('ADV H16W CONSTANTS PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except AdvError as e:
        print('ADV H16W CONSTANTS FAIL:', e)
        sys.exit(1)
