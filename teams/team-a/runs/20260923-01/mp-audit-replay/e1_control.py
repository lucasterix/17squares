"""Task 8: E1 negative control for MP6/MP7.

(1) E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact
    rationals): L_E1 < V exactly; unsigned tilts from the given (cos, sin); E1 lies
    outside the hypotheses of MP6/MP7 (some tilt exceeds beta), so no row excludes it.
(2) Team B's exact rational packing at L = V
    (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json):
    exact admissibility is re-verified here independently (c^2+s^2=1, all vertices in
    [0,V]^2, pairwise interior-disjointness by exact separating-axis test on the four edge
    normals), then its tilts are classified the same way.

Tilt comparison: unsigned tilt t in [0, pi/4] has tan t = min(|c|,|s|)/max(|c|,|s|) for a
point (c,s) on the unit circle; for the 60-digit data (c,s) is within 1e-59 of the
circle and the comparisons below have margins > 1e-3, recorded explicitly.  tan(beta)
is enclosed by sin/cos enclosures of the own kernel.

Replay: /opt/homebrew/bin/python3 e1_control.py -> e1_control.json
"""
import json
import subprocess
from fractions import Fraction as Fr
from pathlib import Path

import my_kernel as K

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
V = Fr(11689, 2500)
ANGLES = {'beta_8.17': ('817/100', 'deg'), 'beta_7.82': ('391/50', 'deg'), 'delta_4.8': ('24/5', 'deg'),
          'delta_5.25': ('21/4', 'deg'), 'delta_1/64rad': ('1/64', 'rad')}


def tan_encl(val, unit):
    tl, tu = K.angle_encl(val, unit)
    sl, _, _, ch = K.sincos_encl(tl)
    _, sh, cl, _ = K.sincos_encl(tu)
    return sl / ch, sh / cl


def unsigned_tan(c, s):
    c, s = abs(c), abs(s)
    return min(c, s) / max(c, s)


def classify(sq_list):
    tans = [unsigned_tan(Fr(q['cos']), Fr(q['sin'])) for q in sq_list]
    res = {}
    margins = []
    for name, (v, u) in ANGLES.items():
        lo, hi = tan_encl(v, u)
        above = sum(1 for t in tans if t > hi)
        below = sum(1 for t in tans if t < lo)
        undecided = len(tans) - above - below
        res[name] = {'tilts_above': above, 'tilts_below': below, 'undecided': undecided}
        margins += [min(abs(t - lo), abs(t - hi)) for t in tans]
    tmax = max(tans)
    res['max_unsigned_tan'] = f'{float(tmax):.12f}'
    res['min_classification_margin'] = f'{float(min(margins)):.3e}'
    return res, tans


def verts(q):
    x, y, c, s = (Fr(q[k]) for k in ('x', 'y', 'cos', 'sin'))
    h = Fr(1, 2)
    return [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in ((h, h), (-h, h), (-h, -h), (h, -h))]


def interiors_disjoint(P, Q, cp, cq):
    axes = [(cp[0], cp[1]), (-cp[1], cp[0]), (cq[0], cq[1]), (-cq[1], cq[0])]
    for ax in axes:
        pp = [v[0] * ax[0] + v[1] * ax[1] for v in P]
        qq = [v[0] * ax[0] + v[1] * ax[1] for v in Q]
        if max(pp) <= min(qq) or max(qq) <= min(pp):
            return True
    return False


def main():
    out = {}
    e1 = json.loads((ROOT / 'archive/legacy_workspace/candidate_data.json').read_text())
    LE1 = Fr(e1['L'])
    cls, tans = classify(e1['squares'])
    unit_dev = max(abs(Fr(q['cos']) ** 2 + Fr(q['sin']) ** 2 - 1) for q in e1['squares'])
    out['E1'] = {'L': e1['L'][:20] + '...', 'L_lt_V': LE1 < V, 'V_minus_L': f'{float(V - LE1):.6e}',
                 'n_squares': len(e1['squares']), 'max_unit_circle_deviation': f'{float(unit_dev):.1e}',
                 'classification': cls,
                 'outside_MP6_hypothesis(all tilts<=8.17)': cls['beta_8.17']['tilts_above'] > 0,
                 'outside_MP7_hypothesis(all tilts<=7.82)': cls['beta_7.82']['tilts_above'] > 0}
    raw = subprocess.run([GIT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                         cwd=ROOT, capture_output=True, check=True).stdout
    tb = json.loads(raw)
    L = Fr(tb['L'])
    sq = tb['squares']
    on_circle = all(Fr(q['cos']) ** 2 + Fr(q['sin']) ** 2 == 1 for q in sq)
    VS = [verts(q) for q in sq]
    contained = all(0 <= v[0] <= L and 0 <= v[1] <= L for P in VS for v in P)
    cs = [(Fr(q['cos']), Fr(q['sin'])) for q in sq]
    disjoint = all(interiors_disjoint(VS[i], VS[j], cs[i], cs[j]) for i in range(len(sq)) for j in range(i + 1, len(sq)))
    clsB, _ = classify(sq)
    out['TeamB_rational_at_V'] = {'L_equals_V': L == V, 'n_squares': len(sq), 'exact_unit_rotations': on_circle,
                                  'contained': contained, 'pairwise_interiors_disjoint': disjoint,
                                  'admissible_exact': on_circle and contained and disjoint and len(sq) == 17,
                                  'classification': clsB,
                                  'outside_MP6_hypothesis(all tilts<=8.17)': clsB['beta_8.17']['tilts_above'] > 0,
                                  'outside_MP7_hypothesis(all tilts<=7.82)': clsB['beta_7.82']['tilts_above'] > 0}
    ok = out['E1']['L_lt_V'] and out['E1']['outside_MP6_hypothesis(all tilts<=8.17)'] and \
        out['E1']['outside_MP7_hypothesis(all tilts<=7.82)'] and out['TeamB_rational_at_V']['admissible_exact'] and \
        out['TeamB_rational_at_V']['outside_MP6_hypothesis(all tilts<=8.17)'] and \
        out['TeamB_rational_at_V']['outside_MP7_hypothesis(all tilts<=7.82)'] and \
        all(v['undecided'] == 0 for k, v in cls.items() if isinstance(v, dict)) and \
        all(v['undecided'] == 0 for k, v in clsB.items() if isinstance(v, dict))
    out['overall'] = 'PASS' if ok else 'FAIL'
    (HERE / 'e1_control.json').write_text(json.dumps(out, indent=1) + '\n')
    for k in ('E1', 'TeamB_rational_at_V'):
        d = out[k]
        print(k, {kk: vv for kk, vv in d.items() if kk != 'classification'})
        print('  ', d['classification'])
    print('OVERALL', out['overall'])


if __name__ == '__main__':
    main()
