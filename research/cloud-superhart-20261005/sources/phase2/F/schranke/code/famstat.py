import json, sys, collections, re
d, cut = sys.argv[1], int(sys.argv[2])   # cut = Anzahl Ergebnisse vor dem Nachtrag-4-Neustart
n = {}; r = {}; ridx = []
for l in open(d + '/events.jsonl'):
    e = json.loads(l)
    if e['kind'] == 'node': n[e['node']['id']] = e['node']['depth']
    else:
        if e['res']['id'] not in r: ridx.append(e['res']['id'])
        r[e['res']['id']] = e['res']
old = set(ridx[:cut]); new = [i for i in ridx[cut:]]
def st(ids): return dict(collections.Counter(r[i]['status'] for i in ids))
def sec(ids, s): v = [r[i].get('secs', 0) for i in ids if r[i]['status'] == s]; return round(sum(v) / len(v)) if v else None
print(d, '| Knoten', len(n), 'fertig', len(r), 'offen', len(n) - len(r), '| max Tiefe alt', max((n[i] for i in old), default=0), 'neu', max((n[i] for i in new), default=0))
print('   alt:', st(old), 'Ø split', sec(old, 'split'), 's')
print('   neu:', st(new), 'Ø split', sec(new, 'split'), 's')
print('   Tiefen offen:', sorted(collections.Counter(min(n[i] // 20 * 20, 120) for i in n if i not in r).items()))
