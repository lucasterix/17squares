"""cons-check-cons-pt: records vs pool vs exports (read-only consistency scan; floats are data).

usage (from the run directory 20260923-02): python cons-check-cons-pt/records_vs_pool_v1.py cons-pt
"""
import collections
import glob
import hashlib
import json
import os
import sys

root = sys.argv[1]
U_F = 4.6755300936045509516
out = {}


def rel(p):
    return os.path.relpath(p, root).replace(os.sep, '/')


# 1. polish logs: all SLP outputs of the runners
pol = []
for f in sorted(glob.glob(os.path.join(root, 'campaigns', '*', 'p*', 'polish.jsonl'))):
    camp = f.split(os.sep)[-3]
    proc = f.split(os.sep)[-2]
    for ln, line in enumerate(open(f, encoding='utf-8'), 1):
        r = json.loads(line)
        r['_camp'], r['_proc'], r['_line'], r['_file'] = camp, proc, ln, rel(f)
        pol.append(r)
out['n_polish_outputs'] = len(pol)
by = collections.defaultdict(list)
for r in pol:
    by[(r['_camp'], r['_proc'])].append(r)
per = {}
for k, rs in sorted(by.items()):
    ul = [r for r in rs if abs(r['L_out'] - U_F) <= 1e-9]
    per['%s/%s' % k] = {'polishes': len(rs), 'U_level_1e-9': len(ul),
                        'first_U_level_sweep': min((r['sweep'] for r in ul), default=None),
                        'best_side': min(r['L_out'] for r in rs) if rs else None,
                        'retained_near_in_log': sum(1 for r in rs if r.get('retention_class') == 'NEAR_THRESHOLD'),
                        'retained_frozen_in_log': sum(1 for r in rs if r.get('retention_class') == 'APPARENT_IMPROVEMENT'),
                        'min_L_minus_Ufloat': min(r['L_out'] - U_F for r in rs),
                        'min_resid': min(min(r['min_wall'], r['min_pair']) for r in rs)}
out['per_process'] = per
out['polish_below_Ufloat'] = sum(1 for r in pol if r['L_out'] < U_F)
out['polish_negative_float_residual'] = sum(1 for r in pol if r['min_wall'] < 0 or r['min_pair'] < 0)
out['polish_U_level_total_1e-9'] = sum(1 for r in pol if abs(r['L_out'] - U_F) <= 1e-9)
out['polish_distinct_sides_1e-8'] = len({round(r['L_out'], 8) for r in pol})
out['polish_min_L_minus_Ufloat'] = min(r['L_out'] - U_F for r in pol)

# 2. retention-rule re-derivation on the polish logs vs NEAR_U files
near_lines = collections.Counter()
for f in glob.glob(os.path.join(root, 'NEAR_U', '*.jsonl')):
    base = os.path.basename(f)[:-6]
    near_lines[base] = sum(1 for _ in open(f, encoding='utf-8'))
mism = []
for k, rs in sorted(by.items()):
    need = 0
    for r in rs:
        L = r['L_out']
        c = 'A' if L < U_F else ('N' if (L <= U_F + 1e-6 or -1e-9 < r['min_wall'] < 0 or -1e-9 < r['min_pair'] < 0) else None)
        exp = {'A': 'APPARENT_IMPROVEMENT', 'N': 'NEAR_THRESHOLD', None: None}[c]
        if exp != r.get('retention_class'):
            mism.append((r['_file'], r['_line'], exp, r.get('retention_class')))
        need += c == 'N'
    tag = '%s_%s' % k
    if near_lines.get(tag, 0) != need:
        mism.append(('NEAR_U count', tag, need, near_lines.get(tag, 0)))
out['retention_rederivation_mismatches'] = mism

# 3. pool
pool = json.load(open(os.path.join(root, 'pool', 'pool_v1.json'), encoding='utf-8'))
cl = pool['clusters']
out['pool'] = {'n_records': pool.get('n_records'), 'n_clusters': pool.get('n_clusters'), 'len_clusters': len(cl),
               'below_U': pool.get('below_U'), 'sum_members': sum(c['members'] for c in cl),
               'min_side': min(c['L'] for c in cl), 'min_L_minus_Ufloat': min(c['L_minus_Ufloat'] for c in cl),
               'distinct_rep_sides_1e-8': len({round(c['L'], 8) for c in cl}),
               'cluster0_members': cl[0]['members'], 'cluster0_member_range': cl[0]['L_member_range']}
far = [c for c in cl if c.get('outside_basin_radius_0_08_of_every_known_ref')]
out['pool']['n_outside_0_08'] = len(far)
out['pool']['min_side_outside_0_08'] = min((c['L'] for c in far), default=None)
inp_ok = {}
for p, h in pool['inputs'].items():
    inp_ok[p] = hashlib.sha256(open(os.path.join(root, p), 'rb').read()).hexdigest() == h
out['pool']['input_hashes_match'] = all(inp_ok.values())
# 12 lowest representatives vs exact/pool exports
srt = sorted(range(len(cl)), key=lambda i: cl[i]['L'])[:12]
exp_idx = sorted(int(os.path.basename(f).split('_c')[1][:3]) for f in glob.glob(os.path.join(root, 'exact', 'pool', '*_numeric.json')))
out['pool']['12_lowest_cluster_indices'] = sorted(srt)
out['pool']['exported_cluster_indices'] = exp_idx
exp_ok = []
for i in exp_idx:
    num = json.load(open(os.path.join(root, 'exact', 'pool', 'pool_v1_c%03d_numeric.json' % i), encoding='utf-8'))
    c = cl[i]
    exp_ok.append(num['L'] == c['L_str'] and num['squares'] == c['config']['squares'])
out['pool']['exports_equal_cluster_configs'] = all(exp_ok) and len(exp_ok) == 12
# pool representative sides should be polish outputs
pol_sides = {r['L_out_str'] for r in pol}
out['pool']['rep_sides_found_in_polish_logs'] = sum(1 for c in cl if c['L_str'] in pol_sides)

# 4. numeric exports in exact/records vs retained originals
bad = []
n = 0
for f in sorted(glob.glob(os.path.join(root, 'exact', 'records', '*_numeric.json'))):
    num = json.load(open(f, encoding='utf-8'))
    src = os.path.join(root, num['source'])
    lines = open(src, encoding='utf-8').read().splitlines()
    r = json.loads(lines[num['source_line'] - 1])
    n += 1
    if num['L'] != r['L_str'] or num['squares'] != r['squares']:
        bad.append(rel(f))
out['numeric_exports_checked'] = n
out['numeric_exports_not_identical_to_original_line'] = bad
total_retained = sum(sum(1 for _ in open(f, encoding='utf-8')) for f in glob.glob(os.path.join(root, 'NEAR_U', '*.jsonl')) + glob.glob(os.path.join(root, 'FROZEN', '*.jsonl')))
out['retained_lines_total'] = total_retained
print(json.dumps(out, indent=1))
