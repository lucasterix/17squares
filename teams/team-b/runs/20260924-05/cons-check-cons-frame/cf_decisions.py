"""cf_decisions.py -- compare the producer's decision records and INDEX files with the own results.

usage: python cf_decisions.py > logs/decisions.json
"""
import glob, json, os, sys
from collections import Counter
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
sys.path.insert(0, HERE)
import cf_exact

res = {}
for f in glob.glob(os.path.join(HERE, 'results', 'results_*.jsonl')):
    for line in open(f, encoding='utf-8'):
        if line.strip():
            r = json.loads(line); res[r['file']] = r
out = {'n_decisions': 0, 'mismatches': [], 'missing_exact_files': [], 'decision_sources': Counter(),
       'near_u_records': 0, 'near_u_without_decision': [], 'exact_files_without_decision': []}
used = set()
dec_by_source = {}
for d in sorted(glob.glob(os.path.join(OBJ, 'exact', '*', '*_decision.json'))):
    rel = os.path.relpath(d, OBJ).replace(os.sep, '/')
    D = json.load(open(d, encoding='utf-8'))
    out['n_decisions'] += 1
    src = D.get('source'); dec_by_source.setdefault(src, []).append(rel)
    out['decision_sources'][src.split('/')[0] + '/' + src.split('/')[1]] += 1
    for stage in ('raw', 'dilated'):
        e = D.get(stage)
        if not e:
            continue
        fn = e.get('file'); used.add(fn)
        r = res.get(fn)
        if r is None:
            out['missing_exact_files'].append([rel, stage, fn]); continue
        o, m = r['own'], r['master']
        checks = {
            'sha256': e.get('sha256') == o['sha256'],
            'L': e.get('L') == o['L'],
            'own_feasible': e.get('own_feasible') == o['feasible'],
            'own_cmp_U': e.get('own_cmp_U') == o['cmp_U'],
            'verifier_geometry': (e.get('verifier') or {}).get('geometry') == m['geometry'],
            'verifier_exit': (e.get('verifier') or {}).get('exit') == (0 if m['geometry'] == 'PASS' else 1),
        }
        if not all(checks.values()):
            out['mismatches'].append({'decision': rel, 'stage': stage, 'failed': [k for k, v in checks.items() if not v],
                                      'claimed': {k: e.get(k) for k in ('L', 'own_feasible', 'own_cmp_U', 'verifier')},
                                      'own': {k: o[k] for k in ('L', 'feasible', 'cmp_U')}, 'master': m['geometry']})
    # the decision's overall claim
    stages = [D.get(s) for s in ('raw', 'dilated') if D.get(s)]
    feas_any = any(res.get(s['file'], {}).get('own', {}).get('feasible') for s in stages)
    if D.get('exact_improvement') not in (False,):
        out['mismatches'].append({'decision': rel, 'issue': 'exact_improvement not False', 'value': D.get('exact_improvement')})
    if not feas_any:
        out.setdefault('decisions_without_feasible_export', []).append(rel)
for f in res:
    if f.startswith('exact/') and f not in used:
        out['exact_files_without_decision'].append(f)
# NEAR_U / FROZEN records vs decisions
for d in glob.glob(os.path.join(OBJ, '**', 'NEAR_U', '*.json'), recursive=True) + glob.glob(os.path.join(OBJ, '**', 'FROZEN', '*.json'), recursive=True):
    rel = os.path.relpath(d, OBJ).replace(os.sep, '/')
    if rel.startswith('control_run/'):
        continue
    out['near_u_records'] += 1
    if rel not in dec_by_source:
        out['near_u_without_decision'].append(rel)
# min exact feasible side and its distance to U
feas = [(Fr(r['own']['L']), f) for f, r in res.items() if r['own'].get('feasible')]
Lmin, fmin = min(feas)
a, b = cf_exact.U_bracket()
out['min_feasible_exact'] = {'file': fmin, 'L': str(Lmin), 'L_float': float(Lmin), 'L_minus_U_lower': float(Lmin - b), 'L_minus_U_upper': float(Lmin - a), 'cmp_U': cf_exact.compare_U(Lmin)}
allL = [(Fr(r['own']['L']), f) for f, r in res.items()]
Lm, fm = min(allL)
out['min_any_exact'] = {'file': fm, 'L_float': float(Lm), 'cmp_U': cf_exact.compare_U(Lm), 'feasible': res[fm]['own']['feasible']}
out['decision_sources'] = dict(out['decision_sources'])
json.dump(out, sys.stdout, indent=1); sys.stdout.write('\n')
