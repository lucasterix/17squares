"""cons-class: demotion curves from cap-homotopy (family 'caphom', runner v2) sub-batches. Floats, discovery only.

Usage: python tools/caphom_table.py OUT.json campaigns/CID/SUB [more SUB dirs]
For every start: the demoted set, jitter flag (first start of each set is unjittered), and the curve
(phase, common cap in degrees, side L reached by the local run at that cap, exact-free float wide counts),
the class-W point (cap = tW - 1e-9) and the final class result after bisection/SLP (tau of the run).
Each curve value is an UPPER BOUND for the restricted class along this one path, not a class optimum.
"""
import json
import sys
from pathlib import Path


def main():
    out_path = sys.argv[1]
    res = {'note': 'Cap-homotopy demotion curves (runner v2 family caphom). L values are float sides of actual '
                   'configurations found by local runs along one path; not optima, no lower-bound implication. '
                   'Cross level 4 + 1/sqrt2 = 4.70710678118655.', 'subs': {}}
    for d in sys.argv[2:]:
        d = Path(d)
        summ = json.loads((d / 'summary.json').read_text(encoding='utf-8')) if (d / 'summary.json').exists() else {}
        rows = []
        for line in open(d / 'starts.jsonl', encoding='utf-8'):
            r = json.loads(line)
            cur = r.get('curve', [])
            wpt = [p for p in cur if 'W_point_config' in p]
            ci = r.get('class_info_slp') or r.get('class_info') or {}
            rows.append({'start': r['start'], 'demoted': r['meta'].get('demoted'), 'set_index': r['meta'].get('set_index'),
                         'ok': r['ok'], 'n_designated': r.get('n_class'),
                         'curve_cap_deg_L': [[round(p['cap_deg'], 4), p['L'], p['wide_W'], p['wide_M']] for p in cur],
                         'min_curve_L_above_W_cap': min((p['L'] for p in cur if p['cap_deg'] > 9.0260069), default=None),
                         'W_point_L (class N(n,W) configuration)': wpt[0]['L'] if wpt else None,
                         'final_L_best (class N(n,tau) after bisection/SLP)': r.get('L_best'),
                         'final_wide_W': ci.get('wide_count_W'), 'final_wide_M': ci.get('wide_count_M'), 'final_cap_active': ci.get('cap_active'),
                         'retained': r.get('retained')})
        res['subs'][d.as_posix()] = {'seedcfg': summ.get('seedcfg'), 'tau': summ.get('tau'), 'params_ch': {k: (summ.get('params') or {}).get(k) for k in ('chK', 'chMaxMin', 'chDelta0')},
                                     'rows': rows}
    Path(out_path).write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')
    for k, v in res['subs'].items():
        for r in v['rows']:
            print(k.split('/')[-1], r['start'], r['demoted'], 'W-pt', r['W_point_L (class N(n,W) configuration)'], 'final', r['final_L_best (class N(n,tau) after bisection/SLP)'], r['final_wide_M'])


if __name__ == '__main__':
    main()
