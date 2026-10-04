"""Per-stratum / per-grid-point summary of all exact exports of cons-lpx (reads exact/*_index.json and the
v2 retention exact indices).  Exact L values are read as Fractions from the exported candidates; the difference
L - U is printed from a 120-step exact bisection enclosure of U (reference_U.json), for information only; the
admission comparison is the master verifier's Sturm comparison recorded in each index.
python final_summary_v2.py OUT.json PREFIX1 [PREFIX2 ...]"""
import json, sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent


def u_enclosure():
    r = json.load(open(HERE / 'inputs' / 'reference_U.json', encoding='utf-8'))
    co = [F(c) for c in r['coefficients_descending']]

    def p(x):
        v = F(0)
        for c in co:
            v = v * x + c
        return v
    a, b = F(r['isolating_interval'][0]), F(r['isolating_interval'][1])
    sa = p(a) > 0
    for _ in range(120):
        m = (a + b) / 2
        if (p(m) > 0) == sa:
            a = m
        else:
            b = m
    return a, b


def main():
    out, prefixes = sys.argv[1], sys.argv[2:]
    ulo, uhi = u_enclosure()
    res = {'U_enclosure_width': float(uhi - ulo), 'strata': {}}
    for pre in prefixes:
        idx = json.load(open(HERE / 'exact' / ('%s_index.json' % pre), encoding='utf-8'))
        for e in idx:
            if not e.get('L'):
                continue
            L = F(e['L'])
            pid = e.get('point') or '?'
            stratum = pid.rsplit('@', 1)[0]
            d = res['strata'].setdefault(stratum, {'points': {}, 'refined': []})
            ent = {'prefix': pre, 'kind': e['kind'], 'point': pid, 'L_exact_float': float(L), 'L_minus_U_approx': float(L - ulo),
                   'compare_U': e.get('compare_U'), 'geometry': (e.get('master_verifier') or {}).get('geometry'),
                   'candidate_path': e.get('candidate_path')}
            if e['kind'] == 'grid_point_best':
                cur = d['points'].get(pid)
                if cur is None or ent['L_exact_float'] < cur['L_exact_float']:
                    d['points'][pid] = ent
            else:
                ent.update({'L_refined_float_optimum': e.get('L_refined_float'), 'angs_deg_float_optimum': e.get('angs_deg_float_optimum'),
                            'offsets_deg': e.get('offsets_deg'), 'class_t': e.get('class_t'),
                            'exact_minus_float_optimum': float(L) - e['L_refined_float'] if e.get('L_refined_float') else None})
                d['refined'].append(ent)
    for s, d in res['strata'].items():
        d['refined'].sort(key=lambda e: e['L_exact_float'])
        pts = sorted(d['points'].values(), key=lambda e: e['L_exact_float'])
        d['best_grid_point'] = pts[0] if pts else None
        d['best_refined'] = d['refined'][0] if d['refined'] else None
        d['n_points'] = len(pts)
        d['all_greater'] = all(e['compare_U'] == 'greater' for e in list(d['points'].values()) + d['refined'])
        d['all_pass'] = all(e['geometry'] == 'PASS' for e in list(d['points'].values()) + d['refined'])
    json.dump(res, open(HERE / out, 'w', encoding='utf-8', newline='\n'), indent=1)
    for s, d in sorted(res['strata'].items()):
        bp, br = d['best_grid_point'], d['best_refined']
        print(s, d['n_points'], 'bestpt', bp and ('%.12f' % bp['L_exact_float'], bp['point'].rsplit('@', 1)[1]),
              'bestref', br and ('%.12f' % br['L_exact_float'], [round(a, 5) for a in br['angs_deg_float_optimum']]),
              'greater' if d['all_greater'] else 'NOT-ALL-GREATER', 'PASS' if d['all_pass'] else 'NOT-ALL-PASS')


if __name__ == '__main__':
    main()
