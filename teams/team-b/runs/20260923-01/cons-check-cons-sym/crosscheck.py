"""Cross-check own checker vs master verifier output exactly, plus negative tests.

python crosscheck.py  -> writes out/crosscheck.json, prints summary.
"""
import copy
import json
from fractions import Fraction as Q
from pathlib import Path

import check_exact as ce

HERE = Path(__file__).resolve().parent
CANDS = ['S000', 'S001', 'S004', 'S005', 'S006', 'S007']


def own_exact(data):
    """Recompute exact min wall margin and the full list of per-pair best gaps."""
    L = ce.rat(data['L'])
    S = [tuple(ce.rat(r[k]) for k in ('x', 'y', 'cos', 'sin')) for r in data['squares']]
    wall = min(min(x - (abs(c) + abs(s)) / 2, y - (abs(c) + abs(s)) / 2,
                   L - x - (abs(c) + abs(s)) / 2, L - y - (abs(c) + abs(s)) / 2)
               for x, y, c, s in S)
    gaps = {}
    for i in range(17):
        xi, yi, ci, si = S[i]
        for j in range(i + 1, 17):
            xj, yj, cj, sj = S[j]
            best = None
            for nx, ny in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                wi = (abs(nx * ci + ny * si) + abs(-nx * si + ny * ci)) / 2
                wj = (abs(nx * cj + ny * sj) + abs(-nx * sj + ny * cj)) / 2
                g = abs(nx * (xj - xi) + ny * (yj - yi)) - wi - wj
                best = g if best is None else max(best, g)
            gaps[(i, j)] = best
    return wall, gaps


def main():
    res = {'agreement': {}, 'negative_tests': {}}
    for s in CANDS:
        data = json.loads((HERE / f'../cons-sym/exact/{s}_rational.json').read_text(encoding='utf-8'))
        m = json.loads((HERE / f'out/master_{s}_rational.json').read_text(encoding='utf-8'))
        wall, gaps = own_exact(data)
        mg = {tuple(w['pair']): Q(w['gap']) for w in m['pair_witnesses']}
        res['agreement'][s] = {
            'wall_equal': wall == Q(m['minimum_wall_margin']),
            'pairs_equal': len(mg) == 136 and all(gaps[k] == mg[k] for k in gaps),
            'L_equal': ce.rat(data['L']) == Q(m['L']),
            'U_comparison_equal': ce.compare_U(ce.rat(data['L'])) == m['comparison_to_reference_U'],
        }
    # negative tests on the own checker (each must NOT pass)
    base = json.loads((HERE / '../cons-sym/exact/S000_rational.json').read_text(encoding='utf-8'))
    L0 = ce.rat(base['L'])
    t = {}
    d = copy.deepcopy(base); d['L'] = str(L0 - Q(2, 10 ** 14))
    t['L_shrunk_2e-14_feasible'] = ce.check(d)['feasible']
    wall, gaps = own_exact(base)
    (i, j) = min(gaps, key=gaps.get)
    d = copy.deepcopy(base)
    xi = ce.rat(d['squares'][i]['x']); xj = ce.rat(d['squares'][j]['x'])
    yi = ce.rat(d['squares'][i]['y']); yj = ce.rat(d['squares'][j]['y'])
    # move square i towards j by 1e-12 along the centre line direction (rational step)
    d['squares'][i]['x'] = str(xi + (xj - xi) * Q(1, 10 ** 12))
    d['squares'][i]['y'] = str(yi + (yj - yi) * Q(1, 10 ** 12))
    t['closest_pair_pushed_feasible'] = ce.check(d)['feasible']
    d = copy.deepcopy(base); d['squares'][0]['cos'] = str(ce.rat(d['squares'][0]['cos']) + Q(1, 10 ** 30))
    try:
        ce.check(d); t['norm_broken_rejected'] = False
    except ValueError:
        t['norm_broken_rejected'] = True
    d = copy.deepcopy(base); d['squares'][0]['x'] = '4.1'
    try:
        ce.check(d); t['decimal_rejected'] = False
    except ValueError:
        t['decimal_rejected'] = True
    d = copy.deepcopy(base); d['squares'] = d['squares'][:16]
    try:
        ce.check(d); t['16_squares_rejected'] = False
    except ValueError:
        t['16_squares_rejected'] = True
    lo, hi = ce.U_interval(120)
    t['compare_lo_enclosure'] = ce.compare_U(lo)
    t['compare_hi_enclosure'] = ce.compare_U(hi)
    t['compare_9351/2000'] = ce.compare_U(Q(9351, 2000))
    t['compare_11689/2500'] = ce.compare_U(Q(11689, 2500))
    t['U_decimal_enclosure'] = [ce.dec(lo, 25), ce.dec(hi, 25)]
    # E1 check: E1's 60-digit L vs U
    e1 = json.loads((ce.REPO / 'archive/legacy_workspace/candidate_data.json').read_text(encoding='utf-8'))
    t['E1_L_60digit_minus_U_lo'] = float(Q(e1['L']) - lo)
    # Team B E1-at-V certificate (independently known admissible) as positive control
    for p in ['teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json']:
        try:
            dd = json.loads((ce.REPO / p).read_text(encoding='utf-8'))
            r = ce.check(dd)
            t['positive_control_' + p.split('/')[-1]] = [r['feasible'], r['comparison_to_U'], r['L']]
        except Exception as e:  # format may differ; record
            t['positive_control_' + p.split('/')[-1]] = 'not in candidate format: ' + repr(e)[:120]
    res['negative_tests'] = t
    with open(HERE / 'out/crosscheck.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
