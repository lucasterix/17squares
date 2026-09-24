"""Re-derive, with own code, which runner outputs rules v2 require to be retained, and compare with the
producer's FROZEN/ and NEAR_U/ directories.  Usage: python retention_completeness.py -> results/retention_completeness.json"""
import collections
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-obst'))
UF = 4.675530093604551


def cls(L, w, p):
    if L < UF:
        return 'FROZEN'
    if L <= UF + 1e-6:
        return 'NEAR_U'
    if (-1e-9 < w < 0) or (-1e-9 < p < 0):
        return 'NEAR_U'
    return None


expected = {}
for run, pref in (('v1', ''), ('v2', 'v2_')):
    for p in glob.glob(os.path.join(OBJ, 'place', 'place_%s_p*.jsonl' % run)):
        for l in open(p, encoding='utf-8'):
            if not l.strip():
                continue
            r = json.loads(l)
            outs = [('phaseB_Lt', r['L_t'], r['phaseB']['wall'], r['phaseB']['pair']),
                    ('polished', r['polished']['L'], r['polished']['wall'], r['polished']['pair'])]
            if 'slp' in r:
                outs.append(('slp', r['slp']['L'], r['slp']['wall'], r['slp']['pair']))
            for st, L, w, q in outs:
                c = cls(L, w, q)
                if c:
                    expected['%s/%s%s_%s.json' % (c, pref, r['id'], st)] = 1
for fam in ('uniform', 'grid', 'insert'):
    for l in open(os.path.join(OBJ, 'campaigns', 'CMP1', fam, 'starts.jsonl'), encoding='utf-8'):
        r = json.loads(l)
        if not r['ok']:
            continue
        lab = 'CMP1_%s_%s_%s' % (r['family'], r['seed'], r['start'])
        c = cls(r['L_repaired'], r['res_repaired']['wall'], r['res_repaired']['pair'])
        if c:
            expected['%s/%s_repaired.json' % (c, lab)] = 1
        if 'L_slp' in r:
            c = cls(r['L_slp'], r['res_slp']['wall'], r['res_slp']['pair'])
            if c:
                expected['%s/%s_slp.json' % (c, lab)] = 1
actual = set('%s/%s' % (c, f) for c in ('FROZEN', 'NEAR_U') for f in os.listdir(os.path.join(OBJ, c)))
exp = set(expected)
out = {'expected': len(exp), 'actual': len(actual), 'missing': sorted(exp - actual)[:20], 'n_missing': len(exp - actual),
       'extra': sorted(actual - exp)[:20], 'n_extra': len(actual - exp),
       'by_class': dict(collections.Counter(x.split('/')[0] for x in exp))}
with open(os.path.join(HERE, 'results', 'retention_completeness.json'), 'w', encoding='utf-8', newline='\n') as fo:
    json.dump(out, fo, indent=1)
print(json.dumps(out, indent=1))
