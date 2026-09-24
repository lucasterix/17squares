"""cf_replay_cmp.py -- compare replayed runner records with the object's logged records (all fields except ms/slp_ms).

usage: python cf_replay_cmp.py > logs/replay_compare.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
pairs = [('replay/cal1_SE1_104/starts.jsonl', 'calibration/S_E1_p2/starts.jsonl', 104),
         ('replay/cal1_SE1_0/starts.jsonl', 'calibration/S_E1_p1/starts.jsonl', 0),
         ('replay/cen1_K4_75/starts.jsonl', 'census1/K4/starts.jsonl', 75),
         ('replay/cen1_K6_99/starts.jsonl', 'census1/K6/starts.jsonl', 99)]
IGN = {'ms', 'slp_ms'}
out = []
for rp, op, k in pairs:
    a = [json.loads(l) for l in open(os.path.join(HERE, rp), encoding='utf-8') if l.strip()][0]
    b = [json.loads(l) for l in open(os.path.join(OBJ, op), encoding='utf-8') if l.strip() and json.loads(l)['start'] == k][0]
    diff = sorted(x for x in set(a) | set(b) if x not in IGN and a.get(x) != b.get(x))
    # retained-file paths differ only by base directory; compare class and file name
    for key in ('retained_repaired', 'retained_slp'):
        if key in diff and a.get(key) and b.get(key) and a[key]['cls'] == b[key]['cls'] and \
                a[key]['file'].split('/')[-1] == b[key]['file'].split('/')[-1]:
            diff.remove(key)
    out.append({'replay': rp, 'object': op, 'start': k, 'identical_except_timing': not diff, 'differing_fields': diff,
                'L_slp': [a.get('L_slp'), b.get('L_slp')], 'evals': [a.get('evals'), b.get('evals')],
                'ms': [a.get('ms'), b.get('ms')]})
json.dump(out, sys.stdout, indent=1); sys.stdout.write('\n')
