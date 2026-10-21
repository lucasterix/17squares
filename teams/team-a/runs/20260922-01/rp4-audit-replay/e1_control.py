"""e1_control.py -- mandatory negative control: E1 (archive/legacy_workspace/
candidate_data.json, 60-digit decimal strings treated as exact rationals) must
lie OUTSIDE every domain excluded by thm:main rows C1-C12, thm:four rows F1-F13
and cor:four, and must have L_E1 < V.

Tilt convention: for a square with rotation (cos, sin) the unsigned tilt folded
modulo quarter turns to [0, pi/4] satisfies tan(tilt) = min(|cos|,|sin|)/max(|cos|,|sin|)
=: r.  (The decimal strings do not satisfy cos^2+sin^2 = 1 exactly; the ratio r
defines the tilt unambiguously.  The archived theta is NOT used.)
Exact comparisons: tilt > delta  iff  r > tan(delta) (tan increasing on [0,pi/2)),
decided with the kernel's tan enclosure: r > tan_hi(delta) => tilt > delta;
r < tan_lo(delta) => tilt < delta; otherwise UNDECIDED (never occurs here).
Degree values of the tilts are certified brackets of width 1e-9 degree found
by a float guess (labelled) and verified with exact kernel comparisons.

A domain D(m, delta, beta) = {all 17 tilts <= beta and at most m tilts > delta}.
E1 is outside D iff (some tilt > beta) or (more than m tilts > delta).
Output: e1_control.json.
"""
from fractions import Fraction as F
from pathlib import Path
from math import atan2, degrees
import json, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from my_kernel import tan_enclosure, dec  # noqa: E402

ROOT = HERE.parents[4]
V = F(11689, 2500)
SRC = ROOT / 'research' / 'master' / 'reflected-probes-20260922'

def cmp_tilt(r, angle, unit):
    lo, hi = tan_enclosure(angle, unit)
    if r > hi: return 'GT'
    if r < lo: return 'LT'
    return 'UNDECIDED'

def deg_bracket(r):
    """Certified [lo, hi] in degrees with hi - lo = 1e-9 and tan(lo) < r < tan(hi)."""
    if r == 0:
        return F(0), F(0)                        # tan is injective on [0,pi/2): tilt exactly 0
    guess = degrees(atan2(float(r), 1.0))      # float: DISCOVERY / display only
    lo = max(F(0), F(int(guess * 10 ** 9) - 1, 10 ** 9)); hi = lo + F(2, 10 ** 9)
    # widen until certified (kernel comparisons are the decision)
    for _ in range(50):
        if lo < 0: lo = F(0)
        ok_lo = (lo == 0 and r > 0) or tan_enclosure(lo, 'deg')[1] < r
        ok_hi = tan_enclosure(hi, 'deg')[0] > r
        if ok_lo and ok_hi: break
        if not ok_lo: lo -= F(1, 10 ** 9)
        if not ok_hi: hi += F(1, 10 ** 9)
    assert (lo == 0 or tan_enclosure(lo, 'deg')[1] < r) and tan_enclosure(hi, 'deg')[0] > r
    return lo, hi

def main():
    data = json.loads((ROOT / 'archive' / 'legacy_workspace' / 'candidate_data.json').read_text())
    L = F(data['L'])
    out = {'L_E1': data['L'], 'L_E1_lt_V': bool(L < V), 'V_minus_L': str(V - L), 'V_minus_L_dec': dec(V - L, 20),
           'squares': []}
    ratios = []
    for sq in data['squares']:
        c, s_ = F(sq['cos']), F(sq['sin'])
        a, b = abs(c), abs(s_)
        r = min(a, b) / max(a, b)
        lo, hi = deg_bracket(r)
        ratios.append(r)
        out['squares'].append({'i': sq['i'], 'tan_tilt': str(r), 'tilt_deg_bracket': [str(lo), str(hi)],
                               'tilt_deg_bracket_dec': [dec(lo, 9), dec(hi, 9)]})
    out['tilt_multiset_deg_sorted_lower_bracket_ends'] = sorted(dec(F(sq['tilt_deg_bracket'][0]), 9) for sq in out['squares'])
    # thresholds appearing in the theorem tables and corollaries
    C = json.loads((SRC / 'chord_core_certificate.json').read_text())['certificates']
    Fj = json.loads((SRC / 'four_tilted_certificate.json').read_text())['certificates']
    domains = []
    for row in C:  domains.append((row['name'], 3, F(row['delta']), row['delta_unit'], F(row['beta_degrees'])))
    for row in Fj: domains.append((row['name'], 4, F(row['delta']), row['delta_unit'], F(row['beta_degrees'])))
    domains += [('cor:four(1)', 4, F(1, 64), 'rad', F(207, 25)), ('cor:four(2)', 4, F(4), 'deg', F(41, 5)),
                ('cor:four(3)', 4, F(9, 2), 'deg', F(801, 100)),
                ('cor:main(1)', 3, F(1, 64), 'rad', F(207, 25)), ('cor:main(2)', 3, F(22, 5), 'deg', F(41, 5)),
                ('cor:main(3)', 3, F(5), 'deg', F(373, 50))]
    cache = {}
    def count_gt(angle, unit):
        key = (angle, unit)
        if key not in cache:
            res = [cmp_tilt(r, angle, unit) for r in ratios]
            cache[key] = (sum(x == 'GT' for x in res), sum(x == 'UNDECIDED' for x in res))
        return cache[key]
    out['domains'] = []
    all_outside = True
    for name, m, delta, unit, beta in domains:
        n_gt_delta, und_d = count_gt(delta, unit)
        n_gt_beta, und_b = count_gt(beta, 'deg')
        outside = (n_gt_beta >= 1) or (n_gt_delta > m)
        if und_d or und_b: outside = False   # be conservative: undecided => do not claim
        all_outside &= outside
        out['domains'].append({'domain': name, 'm': m, 'delta': str(delta), 'delta_unit': unit, 'beta_deg': str(beta),
                               'tilts_gt_delta': n_gt_delta, 'tilts_gt_beta': n_gt_beta,
                               'undecided': und_d + und_b, 'E1_outside': outside,
                               'reason': ('some tilt > beta' if n_gt_beta else '') + (' and ' if n_gt_beta and n_gt_delta > m else '')
                                         + (f'{n_gt_delta} > {m} tilts above delta' if n_gt_delta > m else '')})
    out['E1_outside_every_domain'] = all_outside
    out['tilts_gt_1_64_rad'] = count_gt(F(1, 64), 'rad')[0]
    out['tilts_gt_8.28deg'] = count_gt(F(207, 25), 'deg')[0]
    out['max_tilt_deg_bracket'] = max((sq['tilt_deg_bracket_dec'] for sq in out['squares']), key=lambda x: F(x[0]))
    (HERE / 'e1_control.json').write_text(json.dumps(out, indent=1) + '\n')
    print('L_E1 < V:', out['L_E1_lt_V'], ' V - L_E1 =', out['V_minus_L_dec'])
    print('tilt multiset (deg, lower ends of 1e-9 brackets):')
    print('  ', out['tilt_multiset_deg_sorted_lower_bracket_ends'])
    print('tilts > 1/64 rad:', out['tilts_gt_1_64_rad'], ' tilts > 8.28 deg:', out['tilts_gt_8.28deg'],
          ' max tilt bracket:', out['max_tilt_deg_bracket'])
    print('E1 outside every excluded domain (25 rows + 6 corollary items):', all_outside)
    print('written', HERE / 'e1_control.json')

if __name__ == '__main__':
    main()
