"""Independent recount of the placement and comparator statistics from the producer's raw JSONL records
(float discovery data; nothing here is exact).  Usage: python recount_stats.py  -> results/recount_stats.json
"""
import collections
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-obst'))
UF = 4.675530093604551


def jl(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


out = {}
distinct = collections.defaultdict(set)
for run in ('v1', 'v2'):
    recs = []
    for p in sorted(glob.glob(os.path.join(OBJ, 'place', 'place_%s_p*.jsonl' % run))):
        recs += jl(p)
    ids = [r['id'] for r in recs]
    g = collections.defaultdict(lambda: collections.Counter())
    for r in recs:
        L = r['final']['L']
        keys = ['All', r['job']['arm'], 'family_' + r['family']]
        for k in keys:
            g[k]['n'] += 1
            g[k]['lt470'] += L < 4.70
            g[k]['Ulevel'] += abs(L - UF) <= 1e-9
            g[k]['belowU'] += L < UF
            g[k]['feasible_at_Lt'] += bool(r['phaseB']['feasible_at_Lt'])
            g[k]['evals'] += r['evals']
            g[k]['ms'] += r['ms']
            g[k]['minimizations'] += r['minimizations']
            g[k]['descent_L_below_UF'] += r['descent']['L'] < UF
            g[k]['polished_L_below_UF'] += r['polished']['L'] < UF
            g[k]['slp_L_below_UF'] += ('slp' in r and r['slp']['L'] < UF)
        if L < 4.70:
            distinct['OBST_' + run].add(round(L, 7))
    out['OBST_' + run] = {'n_records': len(recs), 'n_unique_ids': len(set(ids)),
                          'groups': {k: dict(v) for k, v in sorted(g.items())},
                          'min_final_L': min(r['final']['L'] for r in recs),
                          'retained_counts': dict(collections.Counter(x['cls'] for r in recs for x in r['retained']))}

# pairing: same ids, same seeds
v1 = {r['id']: r for p in glob.glob(os.path.join(OBJ, 'place', 'place_v1_p*.jsonl')) for r in jl(p)}
v2 = {r['id']: r for p in glob.glob(os.path.join(OBJ, 'place', 'place_v2_p*.jsonl')) for r in jl(p)}
out['paired_ids_equal'] = set(v1) == set(v2)
out['paired_seeds_equal'] = all(v1[i]['seed'] == v2[i]['seed'] for i in v1)
out['paired_start_config_equal'] = sum(v1[i]['start_config'] == v2[i]['start_config'] for i in v1)

fc = collections.Counter()
for d in (v1, v2):
    for r in d.values():
        if r['family'] == 'c':
            fc['evals'] += r['evals']; fc['ms'] += r['ms']; fc['lt470'] += r['final']['L'] < 4.70
            fc['Ulevel'] += abs(r['final']['L'] - UF) <= 1e-9
out['family_c_both'] = dict(fc)

# comparator
cm = {}
allc = collections.Counter()
pref = collections.Counter()
numeric_below = []
for fam in ('uniform', 'grid', 'insert'):
    recs = jl(os.path.join(OBJ, 'campaigns', 'CMP1', fam, 'starts.jsonl'))
    c = collections.Counter()
    for r in recs:
        c['n'] += 1; c['evals'] += r['evals']; c['ms'] += r['ms']
        pre = r['start'] < 123
        if pre:
            pref['n'] += 1; pref['evals'] += r['evals']; pref['ms'] += r['ms']
        if not r['ok']:
            c['not_ok'] += 1
            continue
        L = r['L_repaired']
        if 'L_slp' in r:
            L = min(L, r['L_slp'])
        if r['L_numeric'] < UF:
            numeric_below.append((fam, r['start'], r['L_numeric'], r['res_numeric']))
        for cc in ((c, pref) if pre else (c,)):
            cc['lt470'] += L < 4.70; cc['Ulevel'] += abs(L - UF) <= 1e-9; cc['belowU'] += L < UF
        if L < 4.70:
            distinct['CMP1'].add(round(L, 7))
        c['L_slp_gt_L_repaired'] += ('L_slp' in r and r['L_slp'] > r['L_repaired'])
        c['has_slp'] += 'L_slp' in r
        c['repaired_between_470_472'] += 4.70 <= r['L_repaired'] < 4.72
    cm[fam] = dict(c)
    allc.update(c)
out['CMP1'] = {'families': cm, 'total': dict(allc), 'prefix123': dict(pref), 'L_numeric_below_UF': numeric_below[:50],
               'n_L_numeric_below_UF': len(numeric_below)}
out['distinct_sides_below_470'] = {k: sorted(v) for k, v in distinct.items()}
e1 = out['OBST_v1']['groups']['All']['evals']; e2 = out['OBST_v2']['groups']['All']['evals']
out['rates_U_per_1e8'] = {'OBST1': out['OBST_v1']['groups']['All']['Ulevel'] / e1 * 1e8,
                          'OBST2': out['OBST_v2']['groups']['All']['Ulevel'] / e2 * 1e8,
                          'family_c': fc['Ulevel'] / fc['evals'] * 1e8,
                          'CMP1': allc['Ulevel'] / allc['evals'] * 1e8,
                          'CMP1_prefix': pref['Ulevel'] / pref['evals'] * 1e8}
out['budget'] = {'E_OBST1': e1, 'E_OBST2': e2, 'sum': e1 + e2, 'E_CMP1': allc['evals'],
                 'N_rule': math.ceil((e1 + e2) / (3 * 893014.3333333334)),
                 'N1_rule': math.ceil(e1 / (3 * 893014.3333333334)),
                 'CPU_s_OBST1': out['OBST_v1']['groups']['All']['ms'] / 1000, 'CPU_s_OBST2': out['OBST_v2']['groups']['All']['ms'] / 1000,
                 'CPU_s_CMP1': allc['ms'] / 1000}
with open(os.path.join(HERE, 'results', 'recount_stats.json'), 'w', encoding='utf-8', newline='\n') as fo:
    json.dump(out, fo, indent=1)
print(json.dumps({k: out[k] for k in ('paired_ids_equal', 'paired_seeds_equal', 'paired_start_config_equal', 'family_c_both', 'distinct_sides_below_470', 'rates_U_per_1e8', 'budget')}, indent=1))
for run in ('OBST_v1', 'OBST_v2'):
    print(run, out[run]['n_records'], out[run]['n_unique_ids'], out[run]['min_final_L'], out[run]['retained_counts'])
    for k, v in out[run]['groups'].items():
        print('  ', k, v)
print('CMP1', json.dumps(out['CMP1']['total']), json.dumps(out['CMP1']['prefix123']), 'n_L_numeric_below_UF', out['CMP1']['n_L_numeric_below_UF'])
