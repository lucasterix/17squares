"""Recount the capacity-screen table and re-derive the pre-registered job lists from screen/screen_v1.jsonl
(own code; float discovery data).  Usage: python recount_screen.py -> results/recount_screen.json
"""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-obst'))
recs = [json.loads(l) for l in open(os.path.join(OBJ, 'screen', 'screen_v1.jsonl'), encoding='utf-8') if l.strip()]
sets = json.load(open(os.path.join(OBJ, 'obstacles', 'sets_v1.json'), encoding='utf-8'))['sets']
out = {'n_sets_file': len(sets), 'n_screen_records': len(recs)}
fam_sets = collections.Counter(s['family'] for s in sets)
out['sets_per_family'] = dict(fam_sets)
out['sets_per_sub'] = dict(collections.Counter(s['sub'] for s in sets))
tab = {}
pass_rule_violations = []
status = collections.Counter()
for tgt in ('U-1e-4', 'U-1e-3'):
    c = collections.Counter()
    for r in recs:
        t = r['targets'][tgt]
        status[(tgt, t.get('status'))] += 1
        if t.get('status') != 'screened':
            continue
        m = 17 - r['k']
        if r['m'] != m:
            pass_rule_violations.append((r['id'], 'm'))
        c[('All', 'screened')] += 1
        c[(r['family'], 'screened')] += 1
        for b in ('b1', 'b64_65', 'b0923'):
            x = t[b]
            if x['pass'] != (x['flow_min'] >= m):
                pass_rule_violations.append((r['id'], tgt, b))
            if x['flow_min'] > min(x['xsum_min'], x['ysum_min']):
                pass_rule_violations.append((r['id'], tgt, b, 'flow>strip'))
            if x['xsum_min'] != min(x['xsums']) or x['ysum_min'] != min(x['ysums']):
                pass_rule_violations.append((r['id'], tgt, b, 'summin'))
            c[('All', b)] += x['pass']
            c[(r['family'], b)] += x['pass']
    tab[tgt] = {'|'.join(k): v for k, v in sorted(c.items())}
out['table'] = tab
out['status_counts'] = {'|'.join(map(str, k)): v for k, v in status.items()}
out['pass_rule_violations'] = pass_rule_violations[:20]
out['n_pass_rule_violations'] = len(pass_rule_violations)
# re-derive jobs
p1, p2, fail = [], [], []
for r in sorted(recs, key=lambda r: r['id']):
    t = r['targets']['U-1e-4']
    if t.get('status') != 'screened':
        continue
    m = 17 - r['k']
    if t['b64_65']['flow_min'] >= m:
        p1.append(r['id'])
    elif t['b0923']['flow_min'] >= m:
        p2.append(r['id'])
    else:
        fail.append(r['id'])
s = len(fail) // 60
p0 = fail[::s][:60]
mine = [{'id': i, 'arm': 'P1'} for i in p1] + [{'id': i, 'arm': 'P2'} for i in p2] + [{'id': i, 'arm': 'P0'} for i in p0]
jobs = json.load(open(os.path.join(OBJ, 'place', 'jobs_v1.json'), encoding='utf-8'))['jobs']
out['jobs_rederived_equal'] = mine == jobs
out['n_P1_P2_fail_P0'] = [len(p1), len(p2), len(fail), len(p0), s]
# surplus claim: sets with flow_min(0.923) >= m+1 among placed jobs, OBST1 final < 4.70
import glob
v1 = {r['id']: r for p in glob.glob(os.path.join(OBJ, 'place', 'place_v1_p*.jsonl')) for r in (json.loads(l) for l in open(p, encoding='utf-8') if l.strip())}
byid = {r['id']: r for r in recs}
sur = [i for i in v1 if byid[i]['targets']['U-1e-4']['b0923']['flow_min'] >= 17 - byid[i]['k'] + 1]
out['surplus_sets_placed'] = len(sur)
out['surplus_OBST1_lt470'] = sum(v1[i]['final']['L'] < 4.70 for i in sur)
out['surplus_k_counts'] = dict(collections.Counter(byid[i]['k'] for i in sur))
# arms of the best records
out['arm_of_a0156'] = [j['arm'] for j in jobs if j['id'] == 'a0156']
with open(os.path.join(HERE, 'results', 'recount_screen.json'), 'w', encoding='utf-8', newline='\n') as fo:
    json.dump(out, fo, indent=1)
print(json.dumps(out, indent=1)[:4000])
