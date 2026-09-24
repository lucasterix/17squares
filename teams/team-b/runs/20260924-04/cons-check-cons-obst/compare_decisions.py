"""Compare (a) own exact checker rows, (b) master-verifier rows, (c) the producer's *_decision.json records.
Writes results/compare_summary.json (newline='\n').  Usage: python compare_decisions.py
"""
import collections
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-obst'))


def load(fn):
    rows = {}
    for line in open(os.path.join(HERE, 'results', fn), encoding='utf-8'):
        r = json.loads(line)
        rows[os.path.basename(r['file'])] = r
    return rows


own = {}
mv = {}
for fn in ('own_frozen.jsonl', 'own_near_u.jsonl', 'own_pool.jsonl'):
    own.update(load(fn))
for fn in ('mv_frozen.jsonl', 'mv_rest.jsonl'):
    mv.update(load(fn))

issues = []
cnt = collections.Counter()
assert set(own) == set(mv), 'file sets differ'
for name in sorted(own):
    o, m = own[name], mv[name]
    if o['sha256'] != m['sha256']:
        issues.append(('sha', name))
    if 'error' in o or not o.get('norm_ok'):
        issues.append(('own_error', name, o.get('error')))
        continue
    mf = m['geometry'] == 'PASS'
    if o['feasible'] != mf:
        issues.append(('feasibility_disagree', name, o['feasible'], m['geometry']))
    if mf and m['comparison'] != o['cmp_U']:
        issues.append(('cmp_disagree', name, o['cmp_U'], m['comparison']))
    if mf and F(m['L']) != F(o['L']):
        issues.append(('L_disagree', name))
    cnt[('feasible', o['feasible'], o['cmp_U'])] += 1
    if o['feasible'] and o['cmp_U'] != 'greater':
        issues.append(('FEASIBLE_NOT_GREATER', name, o['L'], o['cmp_U']))
    if m['exit_req'] != 1:
        issues.append(('REQ_IMPROVEMENT_EXIT_NOT_1', name, m['exit_req']))

# producer decisions
pd = collections.Counter()
nd = 0
for sub, cls in (('frozen', 'FROZEN'), ('near_u', 'NEAR_U'), ('pool', 'POOL')):
    d = os.path.join(OBJ, 'exact', sub)
    for f in sorted(os.listdir(d)):
        if not f.endswith('_decision.json'):
            continue
        nd += 1
        dec = json.load(open(os.path.join(d, f), encoding='utf-8'))
        pd[(cls, 'exact_improvement', dec.get('exact_improvement'))] += 1
        for part in ('raw', 'dilated'):
            p = dec.get(part)
            if not p:
                pd[(cls, part, 'absent')] += 1
                continue
            base = os.path.basename(p['file'])
            if base not in own:
                issues.append(('decision_file_missing', f, base))
                continue
            o, m = own[base], mv[base]
            if p['sha256'] != o['sha256']:
                issues.append(('decision_sha_mismatch', f, part))
            if p['own_feasible'] != o['feasible']:
                issues.append(('producer_own_feasible_vs_mine', f, part, p['own_feasible'], o['feasible']))
            if p['own_cmp_U'] != o['cmp_U']:
                issues.append(('producer_cmp_vs_mine', f, part, p['own_cmp_U'], o['cmp_U']))
            if p['verifier']['geometry'] != m['geometry'] or p['verifier']['exit'] != m['exit']:
                issues.append(('producer_verifier_record_vs_rerun', f, part))
            vr = p.get('verifier_require_improvement')
            if vr is None:
                pd[(cls, part, 'no_req_improvement_run_recorded')] += 1
            elif vr['exit'] != m['exit_req']:
                issues.append(('producer_req_exit_vs_rerun', f, part))
            if p['L'] != o['L'] and F(p['L']) != F(o['L']):
                issues.append(('producer_L_vs_file', f, part))
            if p.get('verifier', {}).get('comparison') not in (None, m.get('comparison')):
                issues.append(('producer_verifier_cmp_vs_rerun', f, part))
            pd[(cls, part, 'feasible' if o['feasible'] else 'infeasible', o['cmp_U'])] += 1

feas = [(F(o['L']), n) for n, o in own.items() if o.get('feasible')]
feas.sort()
summary = {
    'n_exact_files': len(own),
    'n_decisions': nd,
    'own_counts': {'|'.join(map(str, k)): v for k, v in sorted(cnt.items(), key=str)},
    'producer_decision_counts_by_my_check': {'|'.join(map(str, k)): v for k, v in sorted(pd.items(), key=str)},
    'smallest_feasible': [{'file': n, 'L': str(L), 'L_float': float(L)} for L, n in feas[:5]],
    'n_issues': len(issues),
    'issues': issues[:200],
}
with open(os.path.join(HERE, 'results', 'compare_summary.json'), 'w', encoding='utf-8', newline='\n') as fo:
    json.dump(summary, fo, indent=1)
print(json.dumps({k: summary[k] for k in ('n_exact_files', 'n_decisions', 'own_counts', 'n_issues')}, indent=1))
print(json.dumps(summary['smallest_feasible'], indent=1))
for i in issues[:30]:
    print(i)
