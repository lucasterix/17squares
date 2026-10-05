"""Gitterblätter eines Band-zuerst-Baums mit Zählvektor und Lücke (nur lesend).  usage: S=... python3 tools/bf_leaves.py FAM RID"""
import os, sys, json, math
S = os.environ['S']; fam, rid = sys.argv[1], sys.argv[2]
N = json.load(open(os.path.join(S, 'state', 'tree_%s_%s.json' % (fam, rid))))['nodes']
def deg(k): return int(round(math.degrees(2 * math.atan(k / 6000.0))))
rows = []
for n in N.values():
    par = N.get(n.get('parent') or '')
    if not par or par.get('why') != 'grid' or n.get('grid'):
        continue
    x = n
    while x.get('why') == 'quadrant' and x.get('children'):
        x = N[x['children'][0]]
    st = [s for s in (x.get('steps') or []) if s.get('gap') is not None]
    g0 = None
    for s in st:
        if abs(s['gap']) > 1e-6 or s['tag'] != 'I0':
            g0 = (s['tag'], s['gap']); break
    prof = ' '.join('%s%d[%d-%d)' % (c['name'].split('.')[0][:4], c['n'], deg(c['k0']), deg(c['k1'])) for c in x['classes'] if not c['name'].startswith('corner'))
    rows.append((x['status'], g0[1] if g0 else 9, x['id'], prof, g0, x.get('why') or '', len(st)))
rows.sort(key=lambda r: (r[0] != 'excluded', r[1]))
for stt, g, nid, prof, g0, why, ns in rows:
    print('%-9s %-10s %-26s %s %s' % (stt, ('%s %+.4f' % g0) if g0 else '-', nid, prof, ('-> ' + why) if why else ''))
from collections import Counter
print(Counter(r[0] for r in rows))
