"""Task 6: exact bisection of the thm:main criterion thresholds (H = 1, R, J fixed).

For fixed delta and mode (six-T: M < L_J, seven-T: G < L_J) the criterion is monotone
in beta: w(beta) increases with beta on [0, pi/4]; b <= 1/w(beta), L_R <= ell_R(w(beta)),
L_J <= ell_J(w(beta)) all decrease (ell_h decreasing for h > 1/2); every margin of
replay_mp.margins is nondecreasing in b, L_R, L_J.  Likewise it is monotone in delta
(a, S decrease and E increases with delta).  So bisection on the 10^-6-degree grid is valid.

HOLDS(beta)  : all hypotheses of thm:main verified with own rigorous enclosures, using
               a,b,S,L_R,L_J = rigorous lower bounds, E = rigorous upper bound and
               eps = 10^-12 (a valid choice; the theorem allows any 0 < eps < 1-E).
FAILS(beta)  : an upper bound for the best margin attainable by ANY valid constants
               (true values, eps -> 0+) is <= 0 for some named inequality, so the
               criterion with H = 1 cannot be satisfied at that parameter.
The reported certified threshold is the largest grid value with HOLDS, and the next grid
value is shown to FAIL, so the grid threshold is exact (not only a lower bound).

Replay: /opt/homebrew/bin/python3 threshold_scan.py -> threshold_scan.json   (about 10 s)
"""
import json
from fractions import Fraction as Fr
from pathlib import Path

import my_kernel as K
from replay_mp import margins

HERE = Path(__file__).resolve().parent
V = Fr(11689, 2500)
R, J = V - 4, (V - 3) / 2
GRID = 10**6  # grid step 10^-6 degree
EPS = Fr(1, 10**12)


def constants(dval, dunit, beta_deg, best=False):
    wd = K.width_encl(dval, dunit)
    wb = K.width_encl(beta_deg, 'deg')
    if not best:  # rigorous valid constants
        c = {'a': 1 / wd[1], 'b': 1 / wb[1], 'S': K.ell(1, wd[1]), 'E': max(Fr(0), K.e_fn(1, wd[1])),
             'eps': EPS, 'L_R': K.ell(R, wb[1]), 'L_J': K.ell(J, wb[1])}
    else:  # upper bounds for any valid choice (E lower bound, eps -> 0)
        c = {'a': 1 / wd[0], 'b': 1 / wb[0], 'S': K.ell(1, wd[0]), 'E': max(Fr(0), K.e_fn(1, wd[0])),
             'eps': Fr(0), 'L_R': K.ell(R, wb[0]), 'L_J': K.ell(J, wb[0])}
    return c


def named(c, mode):
    G, M, m = margins(c)
    m = dict(m)
    m['strong_middle_chords'] = m['strong_six'] if mode == 6 else m['strong_seven']
    del m['strong_six'], m['strong_seven']
    return m


def holds(dval, dunit, beta_deg, mode):
    tl, tu = K.angle_encl(dval, dunit)
    bl, _ = K.angle_encl(beta_deg, 'deg')
    if not tu < bl:
        return False, ['delta<beta']
    m = named(constants(dval, dunit, beta_deg), mode)
    c = constants(dval, dunit, beta_deg)
    bad = [k for k, v in m.items() if v <= 0]
    if not (c['a'] >= c['b'] > 0 and c['S'] > 0 and c['L_R'] > 0 and c['L_J'] > 0):
        bad.append('positivity')
    return not bad, bad


def fails(dval, dunit, beta_deg, mode):
    m = named(constants(dval, dunit, beta_deg, best=True), mode)
    return [k for k, v in m.items() if v <= 0]


def deg(k):
    return Fr(k, GRID)


def bisect_beta(dval, dunit, mode, lo_k, hi_k):
    assert holds(dval, dunit, deg(lo_k), mode)[0] and not holds(dval, dunit, deg(hi_k), mode)[0]
    while hi_k - lo_k > 1:
        mid = (lo_k + hi_k) // 2
        if holds(dval, dunit, deg(mid), mode)[0]:
            lo_k = mid
        else:
            hi_k = mid
    return lo_k


def bisect_delta(beta_deg, mode, lo_k, hi_k):
    assert holds(deg(lo_k), 'deg', beta_deg, mode)[0] and not holds(deg(hi_k), 'deg', beta_deg, mode)[0]
    while hi_k - lo_k > 1:
        mid = (lo_k + hi_k) // 2
        if holds(deg(mid), 'deg', beta_deg, mode)[0]:
            lo_k = mid
        else:
            hi_k = mid
    return lo_k


def main():
    out = {'grid_deg': '1e-6', 'eps_used': str(EPS), 'beta_thresholds': [], 'delta_thresholds': []}
    ok = True
    cases = [('1/64', 'rad', 6), ('24/5', 'deg', 6), ('1/64', 'rad', 7), ('21/4', 'deg', 7)]
    for dval, dunit, mode in cases:
        k = bisect_beta(dval, dunit, mode, 6 * GRID, 12 * GRID)
        b_ok = holds(dval, dunit, deg(k), mode)
        b_fail = fails(dval, dunit, deg(k + 1), mode)
        m_at = named(constants(dval, dunit, deg(k)), mode)
        rec = {'delta': f'{dval} {dunit}', 'mode': mode, 'largest_beta_deg_certified': str(deg(k)),
               'decimal': f'{k / GRID:.6f}', 'holds_at_threshold': b_ok[0],
               'fails_next_grid_point_for_every_valid_choice': b_fail,
               'binding_inequality': min(m_at, key=lambda z: m_at[z]),
               'binding_margin_at_threshold': f'{float(min(m_at.values())):.3e}'}
        ok &= b_ok[0] and bool(b_fail)
        out['beta_thresholds'].append(rec)
        print('delta', dval, dunit, 'mode', mode, '-> largest beta', rec['decimal'], 'deg; binding',
              rec['binding_inequality'], '; fails at next point:', b_fail)
    for beta, mode in (('817/100', 6), ('391/50', 7)):
        k = bisect_delta(beta, mode, 1 * GRID, 7 * GRID)
        d_ok = holds(deg(k), 'deg', beta, mode)
        d_fail = fails(deg(k + 1), 'deg', beta, mode)
        m_at = named(constants(deg(k), 'deg', beta), mode)
        rec = {'beta_deg': beta, 'mode': mode, 'largest_delta_deg_certified': str(deg(k)),
               'decimal': f'{k / GRID:.6f}', 'holds_at_threshold': d_ok[0],
               'fails_next_grid_point_for_every_valid_choice': d_fail,
               'binding_inequality': min(m_at, key=lambda z: m_at[z]),
               'binding_margin_at_threshold': f'{float(min(m_at.values())):.3e}'}
        ok &= d_ok[0] and bool(d_fail)
        out['delta_thresholds'].append(rec)
        print('beta', beta, 'mode', mode, '-> largest delta', rec['decimal'], 'deg; binding',
              rec['binding_inequality'], '; fails at next point:', d_fail)
    out['overall'] = 'PASS' if ok else 'FAIL'
    (HERE / 'threshold_scan.json').write_text(json.dumps(out, indent=1) + '\n')
    print('OVERALL', out['overall'])


if __name__ == '__main__':
    main()
