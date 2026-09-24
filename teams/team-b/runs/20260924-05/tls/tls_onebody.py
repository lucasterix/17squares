"""tls_onebody.py -- worker tls (B-20260924-009, session 1): exact constants of the deep-band lemma and
the one-body corollary (a CONTROL, weaker than the accepted H16-R3/H16W105; not a claim).

For L in {461300/99853, 4675530093/10^9, 11689/2500} and delta = L - 4:
  * gap g(w0) = l - T = L - 2A - 2l = 3 w0^2 - 4 w0 + L - 3, margin m = A - T = L - A - 3l;
  * lambda_min = sqrt2 - delta (deep-band lemma, lambda decreasing on [0, pi/4] since delta > 1/2);
  * one-body threshold w*(L) = (2 + sqrt(25 - 6L + 3 sqrt2))/3: for 1 <= w0 < w*(L) one has
    lambda_min > g(w0), so every square forces a line with capacity <= 3 in some window (Lemma W);
    exact rational bracket r1 < w*(L) < r2 with |r2 - r1| = 10^-6 (exact comparison with sqrt 2);
  * sharpness control: for w0 = r2 + 10^-4 (> w*), a rational square of tilt ~45 deg placed with
    its deep band centred in the middle gap has NO window line with chord > delta (exact check), so
    the mechanism of Lemma W fails above the threshold.  Its exact minimum capacity is reported.
  * margin non-binding: the deep band of a square inside [0,L]^2 has upper end >= 1 > m (exact).
Replay: python tls_onebody.py   -> 'TLS ONEBODY DONE'
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tls_exact as X  # noqa: E402

LS = [('EXT461', X.EXT461), ('U_BELOW', X.U_BELOW), ('V', X.V)]


def lt_sqrt2(q):
    """exact: q < sqrt 2."""
    return q < 0 or q * q < 2


def gt_sqrt2(q):
    return q > 0 and q * q > 2


def below_threshold(w, L):
    """exact: w < w*(L)  <=>  3w^2 - 4w + 2L - 7 < sqrt2 (for w >= 1 on the increasing branch)."""
    return lt_sqrt2(3 * w * w - 4 * w + 2 * L - 7)


def bracket(L, den=10 ** 6):
    lo, hi = Fr(1), Fr(141421, 100000)
    assert below_threshold(lo, L) and not below_threshold(hi, L)
    while hi - lo > Fr(1, den):
        mid = (lo + hi) / 2
        if below_threshold(mid, L):
            lo = mid
        else:
            hi = mid
    r1 = Fr(math.floor(lo * den), den)
    r2 = Fr(math.ceil(hi * den), den)
    assert below_threshold(r1, L) and not below_threshold(r2, L)
    return r1, r2


def main():
    out = {}
    for name, L in LS:
        d = L - 4
        rec = {}
        for w0name, w0 in (('W0_TEST', X.W0_TEST), ('W0_DESIGN', X.W0_DESIGN)):
            A, l, T = X.consts(L, w0)
            g = l - T
            m = A - T
            assert g == 3 * w0 * w0 - 4 * w0 + L - 3 and m == L - A - 3 * l
            rec[w0name] = {'A': float(A), 'l': float(l), 'T': float(T), 'gap': float(g), 'margin': float(m),
                           'lambda_min_gt_gap': gt_sqrt2(g + d) is False and lt_sqrt2(g + d),
                           'w0_below_threshold': below_threshold(w0, L)}
            # lambda_min = sqrt2 - d > g  <=>  g + d < sqrt2
            assert lt_sqrt2(g + d) == below_threshold(w0, L)
            assert m < 1          # margin non-binding: band top >= 1 > m
        r1, r2 = bracket(L)
        rec['w_star_bracket'] = [str(r1), str(r2)]
        rec['w_star_float'] = (2 + math.sqrt(25 - 6 * float(L) + 3 * math.sqrt(2))) / 3
        # sharpness control at w0 = r2 + 1/10^4 with a rational ~45 deg square in the middle gap
        w0 = r2 + Fr(1, 10 ** 4)
        A, l, T = X.consts(L, w0)
        t = Fr(41421, 100000)          # tan(theta/2) < sqrt2 - 1: theta just below 45 deg
        c, s = X.rot_from_t(t)
        lam = c + s - d * 2 * s * c
        g = l - T
        ok_fit = lam < g                # the band of this square fits into a gap
        # centre the band in the middle gap (top_2, top_3 - T) and x at the box centre
        cy = (A + l + A + 2 * l - T) / 2
        cx = L / 2
        P = X.polys_from_config([{'cx': cx, 'cy': cy, 'c': c, 's': s}])
        X.check_admissible(P, L)
        # exact: every window line has chord <= delta  <=>  the open band (cy - lam/2, cy + lam/2)
        # misses every open window (top_b - T, top_b)
        tops = [A + b * l for b in range(4)]
        misses = all(cy + lam / 2 <= tb - T or cy - lam / 2 >= tb for tb in tops)
        h = X.min_capacity(P, L, w0, want_witness=False)
        rec['sharpness'] = {'w0': str(w0), 'tilt_deg': 2 * math.degrees(math.atan(float(t))),
                            'band_fits_gap': ok_fit, 'band_misses_all_windows': misses,
                            'minH_cap': h['min']}
        assert ok_fit and misses
        # below the threshold: the same square at w0 = r1 must force a line with cap <= 3 (Lemma W)
        A1, l1, T1 = X.consts(L, r1)
        h1 = X.min_capacity(P, L, r1, want_witness=False)
        rec['below_threshold_minH_cap'] = h1['min']
        assert h1['min'] <= 15
        out[name] = rec
        print('%-7s w* in (%s, %s) = (%.7f, %.7f); float %.7f; design w0 below w*: %s; sharpness: band misses '
              'windows at w0=%.6f, min H-cap %d; below: min H-cap %d' % (
                  name, r1, r2, float(r1), float(r2), rec['w_star_float'],
                  rec['W0_DESIGN']['w0_below_threshold'], float(w0), h['min'], h1['min']))
    with open(os.path.join(HERE, 'controls', 'onebody.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print('TLS ONEBODY DONE')


if __name__ == '__main__':
    main()
