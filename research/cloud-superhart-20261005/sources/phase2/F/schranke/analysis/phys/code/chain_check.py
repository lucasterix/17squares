"""Für Ketten entarteter Knoten (Länge >= 5): Anfang der Kette, offene Knoten darunter, kleinste Box/Winkelkette am Ende."""
import json, sys, os
from fractions import Fraction as F
for d in sys.argv[1:]:
    nodes = {}; res = {}
    for l in open(os.path.join(d, 'events.jsonl')):
        try: e = json.loads(l)
        except Exception: continue
        if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
        else: res[e['res']['id']] = e['res']
    g = lambda i: (res[i]['M'] - res[i]['need']) if res.get(i, {}).get('M') is not None and res[i].get('need') is not None else None
    deg = {i for i in res if res[i].get('status') == 'split' and g(i) is not None and abs(g(i)) < 1e-3}
    chain = {}
    for i in sorted(deg, key=lambda i: nodes[i]['depth']):
        p = nodes[i].get('parent'); chain[i] = chain.get(p, 0) + 1 if p in deg else 1
    ends = [i for i in deg if chain[i] >= 5 and not any(c in deg and nodes[c].get('parent') == i for c in deg)]
    starts = {}
    for e_ in ends:
        s = e_
        while nodes[s].get('parent') in deg: s = nodes[s]['parent']
        starts.setdefault(s, []).append(e_)
    for s, es in sorted(starts.items(), key=lambda x: -max(chain[e] for e in x[1])):
        sub = [i for i in nodes if i == s or i.startswith(s + '.')]
        op = sum(1 for i in sub if i not in res)
        e_ = max(es, key=lambda e: chain[e]); act = [c for c in nodes[e_]['classes'] if c['n'] >= 1]
        mb = min(min(float(F(c['box'][1]) - F(c['box'][0])), float(F(c['box'][3]) - F(c['box'][2]))) for c in act)
        mk = min(c['k1'] - c['k0'] for c in act)
        print('%-12s Kette ab d=%2d (%s) Länge %2d | Teilbaum %4d Knoten, offen %3d | am Ende: kleinste Box %.3f, kleinste Winkelkette %d' % (
            os.path.basename(d), nodes[s]['depth'], s[-24:], chain[e_], len(sub), op, mb, mk))
