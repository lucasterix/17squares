"""Wirkung der Teilungen in Band-zuerst-Bäumen (nur lesend): je Teilungsgrund Elternlücke und Lücken der bewerteten Kinder
(Startlücke I0/N0; ausgeschlossene mit ihrer Lücke), Anteil sofort geschlossener Kinder.  usage: python3 tools/split_gain.py DIR [DIR ...]"""
import os, sys, json, glob, statistics
from collections import defaultdict
agg = defaultdict(lambda: dict(n=0, kids=0, ev=0, closed=0, d=[], par=[]))
for B in sys.argv[1:]:
    for p in sorted(glob.glob(os.path.join(B, 'state', 'tree_*.json'))):
        N = json.load(open(p))['nodes']
        for n in N.values():
            if n['status'] != 'split' or not n.get('steps') or n.get('gap') is None:
                continue
            why = n.get('why'); a = agg[why]; a['n'] += 1; a['par'].append(n['gap'])
            for c in n.get('children') or []:
                k = N.get(c)
                while k is not None and k.get('why') == 'quadrant' and k.get('children'):
                    k = N.get(k['children'][0])
                if k is None:
                    continue
                a['kids'] += 1
                if k['status'] == 'empty':
                    a['closed'] += 1; continue
                st = [s for s in (k.get('steps') or []) if s.get('gap') is not None]
                if not st:
                    continue
                a['ev'] += 1
                g0 = st[0]['gap']
                if abs(g0) < 1e-6 and len(st) > 1:
                    g0 = st[1]['gap']
                a['d'].append(g0 - n['gap'])
                if k['status'] == 'excluded' and len([s for s in st if s['tag'].startswith('PR')]) == 0:
                    a['closed'] += 1
for why, a in sorted(agg.items(), key=lambda kv: -kv[1]['n']):
    q = statistics.quantiles(a['d'], n=4) if len(a['d']) >= 4 else None
    print('%-10s Teilungen %3d (Elternlücke Median %s) Kinder %4d bewertet %4d sofort zu %3d | Startverbesserung Median %s Quartile %s' % (
        why, a['n'], ('%+.3f' % statistics.median(a['par'])) if a['par'] else '-', a['kids'], a['ev'], a['closed'],
        ('%+.4f' % statistics.median(a['d'])) if a['d'] else '-', ('%+.3f/%+.3f' % (q[0], q[2])) if q else '-'))
