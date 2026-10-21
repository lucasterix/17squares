"""E1 negative control for MP6/MP7 (ADJACENT_CHORD_THEOREM.tex @ 4973931).

E1 (archive/legacy_workspace/candidate_data.json; 60-digit decimals read as exact
rationals) is an actual admissible packing at U < V; Team B's exact rational
packing at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json,
read via git into memory, not copied) is another.  MP6/MP7 must not exclude them.
Check: each has a square with unsigned tilt > 8.17 deg (so the hypothesis
"all tilts <= beta" fails for both MP6 and MP7), proved by exact comparison
tan(t) = min(|c|,|s|)/max(|c|,|s|) > tan_hi(8.17 deg).  For E1 the decimals
approximate cos/sin to ~1e-60; the margins below are ~0.6, so rounding cannot
matter (stated, not hidden).  For the Team B packing c^2+s^2 = 1 exactly.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/mp-audit-analytic/e1_control.py
Expected last line: E1_CONTROL PASS
"""
from fractions import Fraction as F
from pathlib import Path
import json, subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'


def _atan(x, n=80):
    s, lo, hi = F(0), None, None
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        hi, lo = (s, lo) if k % 2 == 0 else (hi, s)
    return lo, hi


def _fl(x, d):
    return F((x.numerator * d) // x.denominator, d)


a2, a3 = _atan(F(1, 2)), _atan(F(1, 3))
PI = (_fl(4 * (a2[0] + a3[0]), 10 ** 40), -_fl(-4 * (a2[1] + a3[1]), 10 ** 40))


def sin_cos(x, n=30):
    s, c = [F(0)] * 2, [F(0)] * 2
    ts, tc, S, C = x, F(1), F(0), F(0)
    lo_s = hi_s = lo_c = hi_c = None
    for k in range(n):
        S += ts if k % 2 == 0 else -ts
        C += tc if k % 2 == 0 else -tc
        if k % 2 == 0:
            hi_s, hi_c = S, C
        else:
            lo_s, lo_c = S, C
        ts = ts * x * x / ((2 * k + 2) * (2 * k + 3))
        tc = tc * x * x / ((2 * k + 1) * (2 * k + 2))
    return (lo_s, hi_s), (lo_c, hi_c)


def tan_bounds_deg(d):
    xl, xh = _fl(F(d) * PI[0] / 180, 10 ** 38), -_fl(-F(d) * PI[1] / 180, 10 ** 38)
    (sl, _), (_, ch) = sin_cos(xl)
    (_, sh), (cl, _) = sin_cos(xh)
    return sl / ch, sh / cl  # tan increasing on [0, pi/2)


TAN_B6 = tan_bounds_deg('817/100')
TAN_B7 = tan_bounds_deg('782/100')


def ratios(sq):
    out = []
    for q in sq:
        c, s = abs(F(q['cos'])), abs(F(q['sin']))
        out.append(min(c, s) / max(c, s))
    return out


e1 = json.loads((ROOT / 'archive/legacy_workspace/candidate_data.json').read_text())
tb = json.loads(subprocess.run([GIT, '-C', str(ROOT), 'show',
                                '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                               capture_output=True, text=True, check=True).stdout)
res = {}
allok = True
for name, data, L in (('E1', e1, F(e1['L'])), ('TeamB_E1_at_V', tb, F(tb['L']))):
    r = ratios(data['squares'])
    exact_unit = all(F(q['cos']) ** 2 + F(q['sin']) ** 2 == 1 for q in data['squares'])
    above6 = sum(1 for x in r if x > TAN_B6[1])
    above7 = sum(1 for x in r if x > TAN_B7[1])
    zero = sum(1 for x in r if x == 0)
    margin = max(r) - TAN_B6[1]
    good = L <= F(11689, 2500) and above6 >= 1 and above7 >= 1
    allok &= good
    res[name] = {'L_le_V': L <= F(11689, 2500), 'n_squares': len(r), 'exact_unit_cos_sin': exact_unit,
                 'n_tilt_above_8.17deg': above6, 'n_tilt_above_7.82deg': above7, 'n_axis_parallel': zero,
                 'max_tan_minus_tan_hi(8.17deg)_float_label': float(margin),
                 'outside_MP6_and_MP7_domains': good}
    print(name, res[name])
res['status'] = 'PASS' if allok else 'FAIL'
res['meaning'] = ('Both actual packings violate "all tilts <= beta" for beta = 8.17 and 7.82 deg, '
                  'so MP6/MP7 make no claim about them; no conflict.')
(HERE / 'e1_control.json').write_text(json.dumps(res, indent=1) + '\n')
print('E1_CONTROL', res['status'])
