"""Baum-Fortschritt (Knuth/SCIP-artig): jedes Blatt zählt mit dem Produkt 1/(Kinderzahl) entlang seines Pfades.
erledigt = Summe über fertige Blätter, offen = Summe über offene Knoten; erledigt + offen = 1."""
import json, sys, collections
for d in sys.argv[1:]:
    nodes = {}; res = {}
    for l in open(d + '/events.jsonl'):
        e = json.loads(l)
        if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
        else: res[e['res']['id']] = e['res']
    kids = collections.defaultdict(list)
    for i, n in nodes.items():
        if n.get('parent') is not None: kids[n['parent']].append(i)
    wt = {'r': 1.0}; order = sorted(nodes, key=lambda i: nodes[i]['depth'])
    done = 0.0; openw = 0.0; lost = 0.0; bystat = collections.Counter(); bydepth = collections.Counter()
    for i in order:
        if i not in wt: continue
        w = wt[i]; st = res.get(i, {}).get('status')
        if st in ('split', 'cases') and kids[i]:
            for c in kids[i]: wt[c] = w / len(kids[i])
        elif st is None or (st in ('split', 'cases') and not kids[i]):
            openw += w; bydepth[nodes[i]['depth'] // 10 * 10] += w
        else:
            done += w; bystat[st] += w
            if st in ('residual', 'error'): lost += w
    nleaves = sum(1 for i in nodes if res.get(i, {}).get('status') not in (None, 'split', 'cases'))
    print('%-12s Knoten %6d | erledigt %6.2f %% | offen %6.2f %% | davon Rest/Fehler %.4f %% | Blätter %d' % (d, len(nodes), 100 * done, 100 * openw, 100 * lost, nleaves))
    print('             offen nach Tiefe:', ', '.join('%d-%d: %.2f %%' % (k, k + 9, 100 * v) for k, v in sorted(bydepth.items()) if v > 1e-5))
