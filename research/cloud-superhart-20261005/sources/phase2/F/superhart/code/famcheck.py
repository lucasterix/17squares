"""Zustand einer Familie seit einem Zeitpunkt (Ergebnisindex ab Neustart): famcheck.py DIR [ab_index]"""
import json, sys, collections, os
d = sys.argv[1]; start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
nodes = {}; res = {}; order = []
for l in open(d + '/events.jsonl'):
    e = json.loads(l)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else:
        i = e['res']['id']
        if i not in res: order.append(i)
        res[i] = e['res']
new = order[start:]
st = collections.Counter(res[i]['status'] for i in new)
lib = collections.Counter(res[i].get('lib') for i in new if res[i]['status'] == 'excluded_lib')
lp = collections.Counter(res[i].get('lp_status') for i in new if 'lp_status' in res[i])
print('%s: Knoten %d, fertig %d, offen %d | seit Index %d: %d Ergebnisse %s | lib: %s | lp_status: %s | Fehler gesamt %d | lp_timeout %d' % (
    os.path.basename(d), len(nodes), len(res), len(nodes) - len(res), start, len(new), dict(st), dict(lib), dict(lp),
    sum(1 for r in res.values() if r['status'] == 'error'), sum(1 for r in res.values() if r.get('lp_timeout'))))
