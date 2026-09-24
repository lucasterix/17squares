"""tls_v2_checks.py -- worker tls, versioned corrections of TEAM-B-R05-TLS (B-20260924-009 rev 5).

New file for TLS_v2.tex; the session-1 files (commit ec6d3f2) are not modified and are imported
read-only.  Python 3.12 standard library, exact fractions.Fraction.  Never run with -O.

(A) Positive-control thinness example (TLS_v2.tex, Section 9, item 6).  E1V's seven tilted squares
    (inputs/e1v.json, pinned from 1184c11), orientations fixed, centres dilated by a factor r:
      centroid dilation   c -> cbar + r (c - cbar)                (the session-1 example), and
      wall-centred        c -> (L, ybar) + r (c - (L, ybar))      (the repair proposed by tls-adv),
    cbar = mean centre of the seven squares, ybar = its y-coordinate.  For each: exact admissibility
    (containment in [0,L]^2, disjoint interiors by the separating-axis test of tls_exact.py) and,
    if admissible, the exact minimum over all tight quadruples of the true capacity in both
    directions at w0 in {2031/2000, 2539/2500}; loss = 16 - minimum.
(B) Existence threshold of tight quadruples depends on L (TLS_v2.tex, Section 10): T > 0 iff
    4 w0^2 - 5 w0 + delta < 0 iff w0 < w_T(L) = (5 + sqrt(25 - 16 delta))/8; exact 6-decimal brackets
    at the three values of L.
(C) Lemma W hypothesis chain (TLS_v2.tex, Section 6, Lemma 8): g >= delta (since A, l <= 1), sqrt2 - delta > g, hence
    delta < sqrt2/2 < 2 sqrt2 - 2 and phi(sqrt2) = sqrt2 - delta/2 > 1; checked exactly at the three
    values of L for w0 in {2031/2000, 2539/2500} (the proof in TLS_v2.tex is general).
(D) Maximal tilts of the four exact L = 4.9 evaders (display only; tilt from the exact tan(theta/2)
    reduced mod 90 degrees by tls_evader.t_eff, converted with float atan).

Replay (from this directory):  python tls_v2_checks.py
Expected output ends with 'TLS V2 CHECKS PASS'; writes v2/v2_checks_result.json.
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tls_exact as X      # noqa: E402  (session-1 exact evaluator, unchanged)
import tls_evader as E     # noqa: E402  (t_eff only)

LS = {'EXT461': X.EXT461, 'U_BELOW': X.U_BELOW, 'V': X.V}
W0S = (X.W0_TEST, X.W0_DESIGN)


def load_e1v_tilted():
    D = json.load(open(os.path.join(HERE, 'inputs', 'e1v.json'), encoding='utf-8'))
    L = Fr(D['L'])
    out = []
    for i, q in enumerate(D['squares']):
        c, s = Fr(q['cos']), Fr(q['sin'])
        if s != 0:
            out.append({'i': i, 'cx': Fr(q['x']), 'cy': Fr(q['y']), 'c': c, 's': s})
    return L, out


def polys(til, fx, fy):
    return [X.Poly(X.square_vertices(fx(q['cx']), fy(q['cy']), q['c'], q['s']), 'S%d' % q['i'])
            for q in til]


def wall_margin(P_list, L):
    best, who = None, None
    for P in P_list:
        for (x, y) in P.v:
            m = min(x, y, L - x, L - y)
            if best is None or m < best:
                best, who = m, P.name
    return best, who


def part_a():
    L, til = load_e1v_tilted()
    assert L == X.V and len(til) == 7
    xb = sum(q['cx'] for q in til) / 7
    yb = sum(q['cy'] for q in til) / 7
    res = []
    cases = [('identity', Fr(1), 'centroid')]
    for r in (Fr(10001, 10000), Fr(1001, 1000)):
        cases.append(('centroid', r, 'centroid'))
        cases.append(('wall', r, 'wall'))
    for (name, r, kind) in cases:
        if kind == 'centroid':
            fx = (lambda xb_, r_: (lambda x: xb_ + r_ * (x - xb_)))(xb, r)
        else:
            fx = (lambda r_: (lambda x: L + r_ * (x - L)))(r)
        fy = (lambda yb_, r_: (lambda y: yb_ + r_ * (y - yb_)))(yb, r)
        P = polys(til, fx, fy)
        marg, who = wall_margin(P, L)
        rec = {'dilation': name, 'factor': str(r), 'min_vertex_wall_margin': float(marg),
               'argmin_square': who}
        try:
            X.check_admissible(P, L)
            rec['admissible'] = True
            for w0 in W0S:
                h, v = X.min_capacity_both(P, L, w0)
                rec['loss_w0=%s' % w0] = [16 - h['min'], 16 - v['min']]
                rec['window_min_H_w0=%s' % w0] = h['window_min']
                rec['window_min_V_w0=%s' % w0] = v['window_min']
        except AssertionError as e:
            rec['admissible'] = False
            rec['reason'] = str(e)
        print('(A) %-8s r=%-11s admissible=%s  min vertex-wall margin %.3e (%s)%s' % (
            name, r, rec['admissible'], float(marg), who,
            ''.join('  loss(w0=%s) H,V=%s' % (w0, rec['loss_w0=%s' % w0]) for w0 in W0S)
            if rec['admissible'] else '  -- ' + rec['reason']))
        res.append(rec)
    by = {(d['dilation'], d['factor']): d for d in res}
    assert by[('identity', '1')]['admissible']
    assert all(by[('identity', '1')]['loss_w0=%s' % w] == [6, 6] for w in W0S)
    for r in ('10001/10000', '1001/1000'):
        assert not by[('centroid', r)]['admissible'], 'centroid dilation unexpectedly admissible'
        assert by[('centroid', r)]['min_vertex_wall_margin'] < 0
        assert by[('wall', r)]['admissible'], 'wall-centred dilation not admissible'
    return {'xbar': str(xb), 'ybar': str(yb), 'cases': res}


def isqrt_bracket_wT(delta, digits=6):
    """exact bracket a < w_T < a + 10^-digits for w_T = (5 + sqrt(25 - 16 delta))/8."""
    D = 25 - 16 * delta
    assert D > 0
    approx = (5 + math.sqrt(float(D))) / 8
    q = 10 ** digits
    a = Fr(math.floor(approx * q) - 1, q)
    while True:            # move up until the exact test fails, then a is the last success
        t = 8 * (a + Fr(1, q)) - 5
        if t >= 0 and t * t < D:
            a += Fr(1, q)
        else:
            break
    lo, hi = a, a + Fr(1, q)
    t_lo, t_hi = 8 * lo - 5, 8 * hi - 5
    assert t_lo >= 0 and t_lo * t_lo < D and t_hi * t_hi > D
    return lo, hi


def part_b():
    out = {}
    for name, L in LS.items():
        d = L - 4
        lo, hi = isqrt_bracket_wT(d)
        for w0 in W0S:
            assert 4 * w0 * w0 - 5 * w0 + d < 0      # T > 0 at the working w0
        out[name] = {'w_T_bracket': [str(lo), str(hi)], 'w_T_float': [float(lo), float(hi)]}
        print('(B) L=%-8s w_T(L) in (%.6f, %.6f)' % (name, float(lo), float(hi)))
    return out


def part_c():
    out = {}
    for name, L in LS.items():
        d = L - 4
        for w0 in W0S:
            A, l, T = X.consts(L, w0)
            g = l - T
            ok = {
                'A<=1,l<=1': A <= 1 and l <= 1,
                'g>=delta': g >= d,
                'sqrt2-delta>g': (g + d) > 0 and (g + d) ** 2 < 2,
                'delta<sqrt2/2': 2 * d * d < 1,
                'sqrt2/2<2sqrt2-2': True,          # iff 3 sqrt2 > 4 iff 18 > 16
                'phi(sqrt2)>1': (1 + d / 2) ** 2 < 2,   # sqrt2 - d/2 > 1 iff (1 + d/2)^2 < 2
                'm<1': A - T < 1,
            }
            assert 18 > 16
            assert all(ok.values()), (name, w0, ok)
            out['%s w0=%s' % (name, w0)] = ok
        print('(C) L=%-8s Lemma W chain holds exactly for w0 in %s' % (name, [str(w) for w in W0S]))
    return out


def part_d():
    out = {}
    for k in range(4):
        fn = os.path.join(HERE, 'scan', 'positive_control', 'pc4_L4.9_exact_%d.json' % k)
        D = json.load(open(fn, encoding='utf-8'))
        tilts = [2 * math.degrees(math.atan(float(E.t_eff(Fr(o['t']))))) for o in D['obstacles']]
        out['pc4_L4.9_exact_%d' % k] = {'max_tilt_deg_float': round(max(tilts), 3),
                                        'tilts_deg_float': [round(t, 3) for t in tilts]}
        print('(D) pc4_L4.9_exact_%d: max tilt %.3f deg (float display)' % (k, max(tilts)))
    return out


if __name__ == '__main__':
    R = {'A_dilation': part_a(), 'B_wT': part_b(), 'C_lemmaW': part_c(), 'D_evader_tilts': part_d()}
    os.makedirs(os.path.join(HERE, 'v2'), exist_ok=True)
    with open(os.path.join(HERE, 'v2', 'v2_checks_result.json'), 'w', encoding='utf-8',
              newline='\n') as f:
        json.dump(R, f, indent=1, sort_keys=True)
        f.write('\n')
    print('TLS V2 CHECKS PASS')
