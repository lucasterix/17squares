"""retro control (f): Q(sqrt 2) threshold control at n = 10, version control_f_q2_n10_v1.

s(10) = 3 + 1/sqrt 2 is proved (Stromquist 2003, as cited on the Squares-in-Squares pages; see SOURCES.md).
Input: the n = 10 runs of retro_search_v1.js in controls/control_f_runs/ (9 starts, seeds 1001-1003 x starts 0-2;
command in checkpoint.json). Checks:
  (1) the best SLP output, admitted exactly (exact_admit_n_v1, reference q2:3,1/2), is exactly feasible and compares
      'greater' than 3 + sqrt2/2 (as it must, s(10) being proved); no HIT;
  (2) SYNTHETIC record: that configuration with centres and L scaled by (3 + 1/sqrt2 - 1e-12)/L_float (float side
      3 + 1/sqrt 2 - 1e-12): its raw exact reconstruction must compare 'less' (own Q(sqrt2) comparison AND the
      verifier's compare_q2) and must FAIL geometry (own check and versioned verifier); its dilated repair must
      compare 'greater'; HIT must be False.
Usage (from retro/): python controls/control_f_q2_n10_v1.py -> controls/control_f_result_v1.json
"""
import glob, importlib.util, json, math, os, sys, time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location('ea', os.path.join(HERE, 'exact_admit_n_v1.py'))
ea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ea)
spec2 = importlib.util.spec_from_file_location('vn', os.path.join(HERE, 'verify_rational_packing_n_v1.py'))
vn = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(vn)


def main():
    t0 = time.process_time()
    recs = []
    for f in sorted(glob.glob(os.path.join(HERE, 'controls', 'control_f_runs', '*', 'starts.jsonl'))):
        for line in open(f):
            recs.append(json.loads(line))
    s10 = 3 + 1 / math.sqrt(2)
    n_at = sum(1 for r in recs if r.get('L_slp') is not None and abs(r['L_slp'] - s10) <= 1e-9)
    best = min((r for r in recs if r.get('L_slp') is not None), key=lambda r: r['L_slp'])
    out = os.path.join(HERE, 'controls', 'control_f_exact')
    os.makedirs(out, exist_ok=True)
    src = os.path.join(out, 'n10_best.json')
    with open(src, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'config': best['config_slp'], 'origin': {'seed': best['seed'], 'family': best['family'], 'start': best['start'], 'L_slp': best['L_slp']}}, f, indent=1)
    d1 = ea.decide(src, out, 10, 'q2:3,1/2', 'repaired', None)
    Lf = float(best['config_slp']['L'])
    Ls = s10 - 1e-12
    k = Ls / Lf
    syn = {'L': repr(Ls), 'squares': [{'x': repr(float(q['x']) * k), 'y': repr(float(q['y']) * k), 'theta': q['theta']} for q in best['config_slp']['squares']]}
    src2 = os.path.join(out, 'n10_synthetic_below_s10.json')
    with open(src2, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'config': syn, 'retention_class': 'FROZEN', 'note': 'SYNTHETIC control record: float side 3 + 1/sqrt2 - 1e-12; must compare below and fail geometry'}, f, indent=1)
    d2 = ea.decide(src2, out, 10, 'q2:3,1/2', 'repaired', None)
    Lraw = F(d2['raw']['L'])
    ver_cmp = vn.compare_q2(Lraw, F(3), F(1, 2))
    c1 = d1['exact_feasible_L'] is not None and not d1['HIT'] and (d1.get('dilated') or d1['raw'])['own_cmp'] == 'greater'
    c2 = (d2['raw']['own_cmp'] == 'less' and ver_cmp == 'less' and not d2['raw']['own_feasible'] and d2['raw']['verifier']['geometry'] == 'FAIL'
          and d2['raw']['verifier_require_improvement']['exit'] == 1 and not d2['HIT']
          and ('dilated' not in d2 or d2['dilated']['own_cmp'] == 'greater'))
    res = {'control': 'f (Q(sqrt 2) threshold at n = 10; s(10) = 3 + 1/sqrt 2 proved)', 'tool': 'controls/control_f_q2_n10_v1.py',
           'n10_runs': {'starts': len(recs), 'at_s10_within_1e-9_after_SLP': n_at, 'cpu_seconds': sum(r['cpu_ms'] for r in recs) / 1000,
                        'best_L_slp': best['L_slp'], 'best_origin': [best['family'], best['seed'], best['start']]},
           'best_exact': {'raw_feasible': d1['raw']['own_feasible'], 'raw_cmp': d1['raw']['own_cmp'], 'dilated': {k2: d1['dilated'][k2] for k2 in ('L', 'own_feasible', 'own_cmp')} if 'dilated' in d1 else None,
                          'exact_feasible_L': d1['exact_feasible_L'], 'HIT': d1['HIT'], 'ok': c1},
           'synthetic': {'float_side': Ls, 'raw_L': d2['raw']['L'], 'own_cmp': d2['raw']['own_cmp'], 'verifier_compare_q2': ver_cmp,
                         'own_feasible': d2['raw']['own_feasible'], 'own_min_pair': d2['raw']['own_min_pair'], 'own_min_wall': d2['raw']['own_min_wall'],
                         'verifier': d2['raw']['verifier'], 'verifier_require_improvement': d2['raw']['verifier_require_improvement'],
                         'dilated_cmp': d2.get('dilated', {}).get('own_cmp'), 'dilated_L': d2.get('dilated', {}).get('L'), 'HIT': d2['HIT'], 'ok': c2},
           'PASS': c1 and c2, 'cpu_seconds_python': time.process_time() - t0}
    with open(os.path.join(HERE, 'controls', 'control_f_result_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({'PASS': res['PASS'], 'n10': res['n10_runs'], 'synthetic_cmp': c2, 'best': c1}))
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
