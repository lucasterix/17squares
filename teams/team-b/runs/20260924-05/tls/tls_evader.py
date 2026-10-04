"""tls_evader.py -- worker tls (B-20260924-009 rev 1/2, session 1): EXACT evader test.

An *evader* (for the TLS relaxation at container side L and width parameter w0) is a configuration O of
four closed unit squares, each of width > W0_DESIGN = 2539/2500 (so tilt > 1/64 rad), with pairwise
disjoint interiors, contained in [0,L]^2, such that for EVERY tight quadruple of horizontal lines AND
for EVERY tight quadruple of vertical lines the true capacity sum_b sum_sigma floor|sigma| is >= 13.
An evader is a relaxation witness, NOT a packing: it shows that Lemma TLS (with this w0) cannot by
itself exclude the C13 packings whose four wide squares are exactly O.  Evaders are tested at
w0 = W0_TEST = 2031/2000 < cos(1/64)+sin(1/64): its set of tight quadruples CONTAINS the set for every
w0 >= 2031/2000 (A(w), l(w) decrease), so an evader at W0_TEST is an evader for every admissible w0
in [cos(1/64)+sin(1/64), 2539/2500] and beyond.

Exact arithmetic: fractions.Fraction; rotations from rational t = tan(theta/2).  Floats only for
printed information (degrees).  Tilt bounds that are CLAIMED (e.g. 'max tilt <= 30 deg') are certified
exactly by certify_tan_half_upper/lower (rational enclosures of tan(d*pi/360), proof in TLS.tex).

Usage:
  python tls_evader.py FILE.json [FILE2.json ...]      exact check of evader candidates
  python tls_evader.py --pack16                        control: Team A's actual 14+2 packings (cap >= 14)
JSON format: {"L": "p/q", "obstacles": [{"cx": "p/q", "cy": "p/q", "t": "p/q"}, ...], ...}
Exit code 0 and 'TLS EVADER CHECK DONE' at the end; each file prints EVADER / NOT-EVADER / INVALID.
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tls_exact as X   # noqa: E402

L_VALUES = {'EXT461': X.EXT461, 'U_BELOW': X.U_BELOW, 'V': X.V}


# ----------------------------------------------------------------------------- exact tan bounds
def _pi_bounds():
    # 3.14159265358979 < pi < 3.14159265358980 (classical; Machin value 3.141592653589793...)
    return Fr(314159265358979, 10 ** 14), Fr(314159265358980, 10 ** 14)


def _sin_cos_bounds(x):
    """rigorous rational bounds for sin x, cos x, 0 <= x <= 1 (alternating Taylor series, terms
    decreasing): partial sums alternate around the true value."""
    assert 0 <= x <= 1
    # sin: x - x^3/6 + x^5/120 - x^7/5040 + x^9/362880 ; truncation after a positive term is an upper
    # bound, after a negative term a lower bound (terms decrease in absolute value for 0 <= x <= 1).
    t = [x, -x ** 3 / 6, x ** 5 / 120, -x ** 7 / 5040, x ** 9 / 362880, -x ** 11 / 39916800]
    s_lo = sum(t)            # ends with a negative term -> lower bound
    s_hi = sum(t[:5])        # ends with a positive term -> upper bound
    c = [Fr(1), -x ** 2 / 2, x ** 4 / 24, -x ** 6 / 720, x ** 8 / 40320, -x ** 10 / 3628800]
    c_lo = sum(c)
    c_hi = sum(c[:5])
    return s_lo, s_hi, c_lo, c_hi


def tan_half_deg_bounds(deg):
    """rational (lo, hi) with lo < tan(deg*pi/360) < hi, for 0 < deg <= 90 (rational deg)."""
    deg = Fr(deg)
    plo, phi = _pi_bounds()
    xlo, xhi = deg * plo / 360, deg * phi / 360          # xlo < x < xhi
    s_lo, _, _, c_hi = _sin_cos_bounds(xlo)
    _, s_hi, c_lo, _ = _sin_cos_bounds(xhi)
    # tan increasing: tan(xlo) < tan x < tan(xhi); tan(xlo) >= s_lo(xlo)/c_hi(xlo), etc.
    return s_lo / c_hi, s_hi / c_lo


def t_eff(t):
    """exact tan(tilt/2) of the unsigned tilt in [0, 45 deg] of the square with rotation
    theta = 2 atan(t) (orientations are defined mod 90 deg).  Exact: theta <= 45 deg iff
    (|t|+1)^2 <= 2, theta <= 90 deg iff |t| <= 1; reductions theta -> 90 - theta (t -> (1-t)/(1+t))
    and theta -> theta - 90 (t -> (t-1)/(1+t))."""
    t = abs(Fr(t))
    for _ in range(4):
        if (t + 1) ** 2 <= 2:
            return t
        t = (1 - t) / (1 + t) if t <= 1 else (t - 1) / (1 + t)
    raise AssertionError('t_eff did not converge')


def certify_tilt_le(t, deg):
    """True iff certified: the unsigned tilt (in [0, 45] deg) is <= deg degrees."""
    return t_eff(t) <= tan_half_deg_bounds(deg)[0]


def certify_tilt_gt(t, deg):
    return t_eff(t) > tan_half_deg_bounds(deg)[1]


def tilt_deg(t):
    return 2 * math.degrees(math.atan(float(t_eff(t))))


# ----------------------------------------------------------------------------- evader check
def width_of(o):
    c, s = X.rot_from_t(o['t'])
    return abs(c) + abs(s)


def fc1_rank_ok(L, widths):
    """accepted FC1-RANK (master, fc5bfa7): L >= 2 + 1/w_(1) + 1/w_(2) + 1/w_(3) for the three largest
    widths of an N >= 17 packing.  With 13 squares of width <= w0 < every obstacle width, the three
    largest widths are obstacle widths.  Returns True iff the necessary condition holds (exact)."""
    ws = sorted(widths, reverse=True)[:3]
    return L >= 2 + sum(1 / w for w in ws)


def check_config(D, want_design=True, verbose=True):
    L = Fr(D['L'])
    obst = []
    for i, o in enumerate(D['obstacles']):
        q = {'cx': Fr(o['cx']), 'cy': Fr(o['cy']), 't': Fr(o['t']), 'name': o.get('name', 'O%d' % i)}
        obst.append(q)
    out = {'L': str(L), 'n': len(obst)}
    if len(obst) != 4:
        out['status'] = 'INVALID'
        out['why'] = 'need exactly four obstacles'
        return out
    ws = [width_of(o) for o in obst]
    if not all(w > X.W0_DESIGN for w in ws):
        out['status'] = 'INVALID'
        out['why'] = 'an obstacle has width <= 2539/2500 (it would belong to F)'
        return out
    P = X.polys_from_config(obst)
    try:
        X.check_admissible(P, L)
    except AssertionError as e:
        out['status'] = 'INVALID'
        out['why'] = 'not admissible: %s' % e
        return out
    A, l, T = X.consts(L, X.W0_TEST)
    if not (0 < T < l):
        raise AssertionError('window constants out of range')
    h, v = X.min_capacity_both(P, L, X.W0_TEST)
    out['W0_TEST'] = {'H': h['min'], 'V': v['min'], 'H_window_min': h['window_min'],
                      'V_window_min': v['window_min'], 'H_witness': [str(y) for y in h['witness']],
                      'V_witness': [str(y) for y in v['witness']], 'H_caps': h['witness_caps'],
                      'V_caps': v['witness_caps'], 'cells': [h['ncells'], v['ncells']]}
    if want_design:
        h2, v2 = X.min_capacity_both(P, L, X.W0_DESIGN, want_witness=False)
        out['W0_DESIGN'] = {'H': h2['min'], 'V': v2['min']}
        # monotonicity sanity: the design quadruple set is a subset of the test set
        if h2['min'] < h['min'] or v2['min'] < v['min']:
            raise AssertionError('monotonicity in w0 violated: BUG')
    tilts = sorted((tilt_deg(o['t']) for o in obst), reverse=True)
    out['tilts_deg_float'] = [round(x, 4) for x in tilts]
    tmax = max(t_eff(o['t']) for o in obst)
    # certified integer-degree ceiling of the max tilt
    d = 1
    while not certify_tilt_le(tmax, d):
        d += 1
    out['max_tilt_certified_le_deg'] = d
    out['fc1_rank_ok'] = fc1_rank_ok(L, ws)
    # accepted exclusions touching C13 profiles (sorted tilts tau1 >= tau2 >= tau3 >= tau4)
    ts = sorted((t_eff(o['t']) for o in obst), reverse=True)
    out['accepted_region'] = {
        'CM9_tau1_gt_9': certify_tilt_gt(ts[0], 9),
        'H16R3_tau2_gt_5.79': certify_tilt_gt(ts[1], Fr(579, 100)),
        'H16W105_tau3_gt_2.9415': certify_tilt_gt(ts[2], Fr(29415, 10000)),
    }
    ev = h['min'] >= 13 and v['min'] >= 13
    out['status'] = 'EVADER' if ev else 'NOT-EVADER'
    if verbose:
        print('  L=%s  H=%d V=%d (w0=2031/2000)%s  tilts %s  maxtilt<=%d deg  FC1-RANK %s  %s' % (
            float(L), h['min'], v['min'],
            ('  design H=%d V=%d' % (out['W0_DESIGN']['H'], out['W0_DESIGN']['V'])) if want_design else '',
            out['tilts_deg_float'], d, out['fc1_rank_ok'], out['status']))
    return out


# ----------------------------------------------------------------------------- pack16 control
def pack16_control():
    """Team A's actual exact 16-square packings (14 axis squares + 2 tilted T squares, L = V;
    git show cbf9cf18:teams/team-a/runs/20260924-01/adversary-rks1/pack16/*.json).  Lemma TLS with
    F = the 14 axis squares (width 1 <= w0) and O = the two T squares forces min capacity >= 14 in
    both directions; any smaller value is a BUG.  Also re-verifies the packings exactly here."""
    res = {}
    for fn in sorted(os.listdir(os.path.join(HERE, 'inputs'))):
        if not fn.startswith('pack16_'):
            continue
        D = json.load(open(os.path.join(HERE, 'inputs', fn), encoding='utf-8'))
        L = X.V
        axis = []
        if 'A' in D:
            for k, (x, y, dd) in D['A'].items():
                axis.append({'cx': Fr(x), 'cy': Fr(y), 'raw': dd, 'name': 'A' + k})
        else:
            for k, (x, y) in D['cores'].items():
                axis.append({'cx': Fr(x), 'cy': Fr(y), 'raw': '0', 'name': 'A' + k})
        if len(axis) != 14:
            raise AssertionError('pack16: 14 A squares expected')
        tilted = []
        for j, ((x, y), m, sg) in enumerate(zip(D['T'], D['m'], D['signs'])):
            tilted.append({'cx': Fr(x), 'cy': Fr(y), 't': sg * Fr(m), 'name': 'T%d' % j})
        # the A squares carry a third coordinate; inspect it: axis-parallel iff it is 0
        axp = []
        for q in axis:
            third = Fr(q['raw'])
            c, s = X.rot_from_t(third)
            axp.append({'cx': q['cx'], 'cy': q['cy'], 'c': c, 's': s, 'name': q['name'], 't3': third})
        allp = X.polys_from_config(axp + tilted)
        X.check_admissible(allp, L)
        wa = [abs(q['c']) + abs(q['s']) for q in axp]
        wmax_axis = max(wa)
        O = X.polys_from_config(tilted)
        wT = [width_of(q) for q in tilted]
        w0 = X.W0_TEST if wmax_axis <= X.W0_TEST else X.W0_DESIGN
        if not wmax_axis <= w0:
            raise AssertionError('pack16 %s: an A square has width > w0' % fn)
        if not all(w > w0 for w in wT):
            raise AssertionError('pack16 %s: a T square has width <= w0' % fn)
        h, v = X.min_capacity_both(O, L, w0, want_witness=True)
        ok = h['min'] >= 14 and v['min'] >= 14
        print('  pack16 %-36s w0=%s  maxwidth(A)=%.6f  T tilts %s  min cap H=%d V=%d  window min H%s V%s  %s' % (
            fn, w0, float(wmax_axis), [round(tilt_deg(q['t']), 3) for q in tilted], h['min'], v['min'],
            h['window_min'], v['window_min'], 'OK' if ok else 'BUG'))
        if not ok:
            raise AssertionError('Lemma TLS violated on an actual packing: BUG')
        res[fn] = {'H': h['min'], 'V': v['min'], 'w0': str(w0), 'H_window_min': h['window_min'],
                   'V_window_min': v['window_min']}
    return res


if __name__ == '__main__':
    args = sys.argv[1:]
    # self-test of the certified tan bounds against floats (sanity, not proof)
    for dd in (Fr(1, 1), Fr(9), Fr(14), Fr(1745, 100), Fr(45), Fr(90)):
        lo, hi = tan_half_deg_bounds(dd)
        tv = math.tan(math.radians(float(dd)) / 2)
        assert lo < hi and float(lo) <= tv + 1e-15 and float(hi) >= tv - 1e-15 and hi - lo < Fr(1, 10 ** 7)
    if '--pack16' in args:
        r = pack16_control()
        with open(os.path.join(HERE, 'controls', 'pack16_control.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(r, f, indent=1)
            f.write('\n')
        args = [a for a in args if a != '--pack16']
    allres = {}
    for fn in args:
        D = json.load(open(fn, encoding='utf-8'))
        print(fn)
        allres[fn] = check_config(D)
    if args and '--out' not in args:
        pass
    print('TLS EVADER CHECK DONE')
