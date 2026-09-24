"""Compare replayed records (replay/) with the producer's original records, ignoring timing fields ('ms', 'retained'
file locations are compared by class only).  Usage: python compare_replay.py -> results/replay_compare.json"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-obst'))


def jl(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]


def strip(r):
    r = dict(r)
    r.pop('ms', None)
    if 'retained' in r:
        r['retained'] = [x['cls'] for x in r['retained']]
    return r


out = {}
for run, rid, fn in (('v1', 'a0156', 'place_v1_a0156.jsonl'), ('v2', 'a0098', 'place_v2_a0098.jsonl'), ('v1', 'c0516', 'place_v1_c0516.jsonl')):
    orig = {r['id']: r for p in glob.glob(os.path.join(OBJ, 'place', 'place_%s_p*.jsonl' % run)) for r in jl(p)}[rid]
    rep = jl(os.path.join(HERE, 'replay', fn))[0]
    a, b = strip(orig), strip(rep)
    diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
    out['place_%s_%s' % (run, rid)] = {'identical_except_ms': not diff, 'differing_keys': diff, 'final_L': rep['final']['L'], 'evals': rep['evals']}
orig = [r for r in jl(os.path.join(OBJ, 'campaigns', 'CMP1', 'grid', 'starts.jsonl')) if r['start'] == 34][0]
rep = jl(os.path.join(HERE, 'replay', 'cmp_grid34', 'starts.jsonl'))[0]
a, b = strip(orig), strip(rep)
diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
out['CMP1_grid_4602_34'] = {'identical_except_ms': not diff, 'differing_keys': diff, 'L_slp': rep.get('L_slp'), 'evals': rep['evals']}
# retained files of the replay vs the producer's retained numeric originals
chk = []
for sub, pref in (('retain_v1', ''), ('retain_v2', 'v2_')):
    for cls in ('FROZEN', 'NEAR_U'):
        d = os.path.join(HERE, 'replay', sub, cls)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            mine = json.load(open(os.path.join(d, f), encoding='utf-8'))
            p = os.path.join(OBJ, cls, pref + f if not f.startswith(pref) else f)
            if not os.path.exists(p):
                p = os.path.join(OBJ, cls, f)
            th = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
            chk.append((sub, cls, f, os.path.basename(p), th is not None and th.get('config') == mine.get('config')))
out['retained_config_identical'] = chk
with open(os.path.join(HERE, 'results', 'replay_compare.json'), 'w', encoding='utf-8', newline='\n') as fo:
    json.dump(out, fo, indent=1)
print(json.dumps(out, indent=1))
