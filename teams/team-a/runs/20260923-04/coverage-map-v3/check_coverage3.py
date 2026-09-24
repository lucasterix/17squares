"""check_coverage3.py -- replays every recorded entry of coverage3.json without search.
Worker coverage-map-v3, Team A run 20260923-04.  From this directory:

    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage3.py
    (last line: COVERAGE3 CHECK: ALL PASS)

Two layers:
  (A) direct evaluation, with the shared rule model (cmap3 / reused v2 kernel), of every
      recorded exclusion (envelope rules) and every recorded survivor (TRUE rules);
  (B) an INDEPENDENT second implementation (own pi, own sin/cos with Lagrange remainders,
      own width/b/F15 tests) of the whole accepted-level complement L0 / L0H:
          excluded(L0)  <=>  w(tau_1) <= 2289/2000  or  tau_3 <= 1/64 rad
                              or  b(tau_1)+b(tau_2)+b(tau_3) > V-2
          excluded(L0H) <=>  excluded(L0)  or  w(tau_2) <= 5479/5000,
      valid because every other inherited L0 rule (FC1-uniform, M1, FF1 and its two
      instances) is contained in CM9 + F15 (checked in layer A).  Layer B re-checks the
      CM9/H16 threshold enclosures, the L0/L0H thresholds, staircases and requirement
      tables, and E1 by exact squared-width comparisons from the raw rotation data.
"""
import sys
sys.dont_write_bytecode = True
import os
import json
import random
from fractions import Fraction as Fr

import cmap3 as C
from cm2_kernel import D, R64, V

HERE = os.path.dirname(os.path.abspath(__file__))
PASS, FAIL = [0], []


def ok(cond, msg):
    if cond:
        PASS[0] += 1
    else:
        FAIL.append(msg)
        print('FAIL', msg)


# ------------------------------------------------------------ layer B kernel (independent)
def _pi_bounds():
    # Machin: pi = 16 atan(1/5) - 4 atan(1/239); alternating series, |terms| decreasing.
    def atan_br(x, n):
        s, p, lo, hi = Fr(0), x, None, None
        for k in range(n):
            t = p / (2 * k + 1)
            s = s + t if k % 2 == 0 else s - t
            if k % 2 == 0:
                hi = s
            else:
                lo = s
            p *= x * x
        return lo, hi
    a = atan_br(Fr(1, 5), 32)
    b = atan_br(Fr(1, 239), 12)
    return 16 * a[0] - 4 * b[1], 16 * a[1] - 4 * b[0]


PIL, PIH = _pi_bounds()
assert PIL < PIH and PIH - PIL < Fr(1, 10 ** 30)
PIL, PIH = Fr((PIL.numerator * 10 ** 40) // PIL.denominator, 10 ** 40), -Fr(((-PIH).numerator * 10 ** 40) // (-PIH).denominator, 10 ** 40)


G30 = 10 ** 30


def _dn(x):
    return Fr((x.numerator * G30) // x.denominator, G30)


def _up(x):
    return -_dn(-x)


def _sincos(x, n=10):
    """Enclosures of sin x, cos x for 0 <= x <= 1: Taylor polynomials of degree 2n+1 with the
    Lagrange remainder |R| <= x^(2n+2)/(2n+2)! (all derivatives are bounded by 1); results are
    rounded outward on the grid 1e-30."""
    s, c = Fr(0), Fr(0)
    term = Fr(1)            # x^j / j!
    for j in range(0, 2 * n + 2):
        if j > 0:
            term = term * x / j
        if j % 2 == 1:
            s += term if (j // 2) % 2 == 0 else -term
        else:
            c += term if (j // 2) % 2 == 0 else -term
    rem = term * x / (2 * n + 2)
    return (_dn(s - rem), _up(s + rem)), (_dn(c - rem), _up(c + rem))


def rad_br(a):
    u, v = a
    v = Fr(v)
    if u == 'rad':
        return v, v
    return _dn(v * PIL / 180), _up(v * PIH / 180)


_WC = {}


def w_br(a):
    """Enclosure of w = cos t + sin t, increasing on [0, pi/4]: lower value from the lower
    enclosures at the lower radian end, upper value from the upper enclosures at the upper end."""
    if a in _WC:
        return _WC[a]
    xl, xh = rad_br(a)
    (sl, _), (cl, _) = _sincos(xl)
    (_, sh), (_, ch) = _sincos(xh)
    _WC[a] = (sl + cl, sh + ch)
    return _WC[a]


def gt_r64(a):
    """exact decision tau > 1/64 rad for a degree grid angle (or R64 itself)."""
    if a == R64:
        return False
    xl, xh = rad_br(a)
    if xl > Fr(1, 64):
        return True
    if xh <= Fr(1, 64):
        return False
    raise ValueError('undecided 1/64')


def exclB(p, with_h16):
    """Independent L0 / L0H exclusion test on a sorted profile of angle tuples."""
    w1 = w_br(p[0])
    if w1[1] <= C.W_CM9:
        return 'CM9'
    assert w1[0] > C.W_CM9, 'undecided CM9'
    if not gt_r64(p[2]):
        return 'F15'
    bl = sum(1 / w_br(p[i])[1] for i in range(3))
    bh = sum(1 / w_br(p[i])[0] for i in range(3))
    if bl > V - 2:
        return 'FC1-bsum'
    assert bh <= V - 2, 'undecided FC1'
    if with_h16:
        w2 = w_br(p[1])
        if w2[1] <= C.W_H16:
            return 'H16'
        assert w2[0] > C.W_H16, 'undecided H16'
    return None


# ------------------------------------------------------------ main
def main():
    d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'coverage3.json')))
    ok(not C.check_pins(), 'input/code pins')
    levels, groups, notes = C.build()

    # B1: width threshold enclosures with the independent kernel
    for name, W0 in (('CM9 w=2289/2000', C.W_CM9), ('H16 w=5479/5000', C.W_H16)):
        a, b = (Fr(x) for x in d['width_thresholds_deg'][name])
        ok(w_br(D(a))[1] <= W0 < w_br(D(b))[0], 'B1 threshold ' + name)
        ok(b - a == Fr(1, 10 ** 7), 'B1 width ' + name)

    # A1: inherited L0 orthants and all audited-not-accepted count rules are inside CM9 + F15
    for g in ('inherited', 'COND'):
        for r in groups[g]:
            if r.kind != 'orthant' or r.group == 'NURP':
                continue
            ok(C.excluded_env(levels['BASE'], r.gen) is not None, 'A1 contained in BASE: ' + r.id)
    for r in groups['TA']:
        if r.id == 'RD-EXT':
            ok(C.excluded_env(levels['BASE'], r.gen) is not None, 'A1 RD-EXT in BASE')
    for r in groups['COND']:
        ok(C.excluded_env(levels['L1'], r.gen) is not None, 'A1 COND in L1: ' + r.id)
    # recorded not-contained counts
    for ref, tab in d['orthant_rules_not_contained'].items():
        L = ref.replace('not_contained_in_', '')
        for key, (n_out, n_tot) in tab.items():
            g, grp = key.split('/', 1)
            rs = [r for r in groups[g] if r.kind == 'orthant' and r.group == grp]
            ok(len(rs) == n_tot, 'A1 count ' + key)
            ok(sum(1 for r in rs if C.excluded_env(levels[L], r.gen) is None) == n_out, 'A1 out ' + ref + key)

    # A2 / B2: per-k thresholds
    for L, row in d['per_k_thresholds'].items():
        rs = levels[L]
        byid = {r.id: r for r in rs}
        for k_, v in row.items():
            k = int(k_)
            if v.get('excluded') == 'all':
                ok(byid[v['rule']].excl_env(C.pmax(k, D(45))), 'A2 all %s k=%d' % (L, k))
                if L in ('L0', 'L0H'):
                    ok(exclB(C.pmax(k, D(45)), L == 'L0H') is not None, 'B2 all %s %d' % (L, k))
                continue
            n, sv = v['T_star_1e4'], v['true_survivor_1e4']
            ok(sv == n + 1, 'A2 sharp %s k=%d' % (L, k))
            ok(byid[v['rule']].excl_env(C.pmax(k, C.g4(n))), 'A2 excl %s k=%d' % (L, k))
            ok(C.excluded_true(rs, C.pmax(k, C.g4(sv))) is None, 'A2 surv %s k=%d' % (L, k))
            if L in ('L0', 'L0H'):
                ok(exclB(C.pmax(k, C.g4(n)), L == 'L0H') is not None, 'B2 excl %s k=%d' % (L, k))
                ok(exclB(C.pmax(k, C.g4(sv)), L == 'L0H') is None, 'B2 surv %s k=%d' % (L, k))

    # A3 / B3: staircases
    for L, tab in d['tau2_staircases'].items():
        rs = levels[L]
        byid = {r.id: r for r in rs}
        for k_, row in tab.items():
            k = int(k_)
            for t, v in row.items():
                T1 = D(Fr(t))
                if v == 'EMPTY':
                    ok(C.excluded_env(rs, C.pmax(k, T1, T1)) is not None, 'A3 empty %s %d %s' % (L, k, t))
                    continue
                if not isinstance(v, dict):
                    ok(C.excluded_true(rs, C.pmax(k, T1, D(Fr(90, 100)))) is None, 'A3 none %s %d %s' % (L, k, t))
                    continue
                x, sv = v['x_excl_centi'], v['true_survivor_centi']
                ok(sv == x + 1, 'A3 sharp %s %d %s' % (L, k, t))
                ok(byid[v['rule']].excl_env(C.pmax(k, T1, D(Fr(x, 100)))), 'A3 excl %s %d %s' % (L, k, t))
                ok(C.excluded_true(rs, C.pmax(k, T1, D(Fr(sv, 100)))) is None, 'A3 surv %s %d %s' % (L, k, t))
                if L in ('L0', 'L0H'):
                    ok(exclB(C.pmax(k, T1, D(Fr(x, 100))), L == 'L0H') is not None, 'B3 excl %s %d %s' % (L, k, t))
                    ok(exclB(C.pmax(k, T1, D(Fr(sv, 100))), L == 'L0H') is None, 'B3 surv %s %d %s' % (L, k, t))

    # A4 / B4: requirement tables
    dvals = {'1/64 rad': R64}
    for dn in d['requirement_deltas']:
        if dn != '1/64 rad':
            dvals[dn] = D(Fr(dn))
    for L, tab in d['requirement_tables'].items():
        rs = levels[L]
        for t, row in tab.items():
            T = D(Fr(t))
            if row == 'EMPTY':
                ok(C.excluded_env(rs, [T] * 17) is not None, 'A4 empty %s %s' % (L, t))
                continue
            for dn, c in row.items():
                dv = dvals[dn]
                if c > 0:
                    p = [T] * (c - 1) + [dv] * (18 - c)
                    ok(C.excluded_env(rs, p) is not None, 'A4 excl %s %s %s' % (L, t, dn))
                    if L in ('L0', 'L0H'):
                        ok(exclB(p, L == 'L0H') is not None, 'B4 excl %s %s %s' % (L, t, dn))
                if c < 17:
                    p = [T] * c + [dv] * (17 - c)
                    ok(C.excluded_true(rs, p) is None, 'A4 surv %s %s %s' % (L, t, dn))
                    if L in ('L0', 'L0H'):
                        ok(exclB(p, L == 'L0H') is None, 'B4 surv %s %s %s' % (L, t, dn))

    # A5: new-region witnesses
    for e in d['new_region_witnesses']:
        p = [D(Fr(x)) for x in e['profile_head_deg']] + [D(0)] * (17 - len(e['profile_head_deg']))
        lower = [k for k in e if k.startswith('excluded_by_lower_level_')][0].replace('excluded_by_lower_level_', '')
        rs = [r for r in levels[e['level']] if r.id == e['rule'] or r.group == e['rule']]
        ok(C.excluded_true(rs, p) is not None, 'A5 excl ' + e['name'])
        ok(C.excluded_true(levels[lower], p) is None, 'A5 not lower ' + e['name'])
        if lower in ('BASE', 'L0'):
            ok(exclB(p, False) is None or lower == 'BASE', 'B5 ' + e['name'])

    # A6 / B6: E1
    for name, e in d['packings'].items():
        ok(e['k'] == [7, 7], 'A6 k ' + name)
        for L in C.LEVEL_TEXT:
            ok(e['possibly_excluded_by_' + L] == [], 'A6 %s %s' % (name, L))
    for rel, Lval in (('teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json', V),
                      ('archive/legacy_workspace/candidate_data.json', None)):
        pk = json.load(open(os.path.join(C.ROOT, rel)))
        sq = pk['squares']
        ok(len(sq) == 17, 'B6 17 squares ' + rel)
        n_cm9 = n_h16 = n_tilt = 0
        bmax = []
        t64 = Fr(1, 64) + Fr(1, 64) ** 3 / 3 * Fr(101, 100)      # > tan(1/64)
        for q in sq:
            c, s = abs(Fr(q['cos'])), abs(Fr(q['sin']))
            n2 = c * c + s * s
            w2 = (c + s) ** 2 / n2                                # exact width^2 of the unit square
            n_cm9 += w2 > C.W_CM9 ** 2
            n_h16 += w2 > C.W_H16 ** 2
            r = min(c, s) / max(c, s)
            if r > t64:
                n_tilt += 1
            else:
                ok(r < Fr(1, 64), 'B6 near-axis decided')   # r < 1/64 < tan(1/64)
            bmax.append(1 / w2)                                   # b^2
        ok(n_cm9 >= 1 and n_h16 >= 2 and n_tilt == 7, 'B6 E1 widths/tilts ' + rel)
        b2 = sorted(bmax)[:3]                                     # three smallest b^2 (largest tilts)
        ok(all(x < Fr(72, 100) ** 2 for x in b2) and 3 * Fr(72, 100) <= V - 2, 'B6 E1 FC1 ' + rel)
        Lp = Fr(pk['L'])
        ok(Lp >= C.L_WP147 and Lp <= V, 'B6 E1 L range ' + rel)

    # C7 (COMPUTED): random consistency of the down-closure argument at L0H and L1H
    rng = random.Random(20260923)
    for trial in range(1500):
        k = rng.randint(3, 17)
        L = 'L0H' if trial % 2 == 0 else 'L1H'
        n = d['per_k_thresholds'][L][str(k)]['T_star_1e4']
        tl = sorted([rng.randint(8953, n) for _ in range(k)], reverse=True)
        p = [C.g4(x) for x in tl] + [D(Fr(rng.randint(0, 8952), 10000)) for _ in range(17 - k)]
        p = p[:k] + sorted(p[k:], key=lambda a: a[1], reverse=True)
        ok(C.excluded_env(levels[L], p) is not None, 'C7 below threshold %s k=%d' % (L, k))
        if L == 'L0H':
            ok(exclB(p, True) is not None, 'C7B below threshold k=%d' % k)

    print('checks passed:', PASS[0], 'failed:', len(FAIL))
    print('COVERAGE3 CHECK: ' + ('ALL PASS' if not FAIL else 'FAILURES'))
    return 0 if not FAIL else 1


if __name__ == '__main__':
    sys.exit(main())
