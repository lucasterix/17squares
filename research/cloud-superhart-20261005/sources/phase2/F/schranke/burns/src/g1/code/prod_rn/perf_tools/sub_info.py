"""Teilbaum-Info zu gegebenen Knoten-IDs bzw. Suche großer Teilbäume in einer Tiefe: sub_info.py DIR [ID ...] [--depth D]"""
import json, sys, collections
d = sys.argv[1]; args = sys.argv[2:]
depth = None
if '--depth' in args: i = args.index('--depth'); depth = int(args[i + 1]); args = args[:i] + args[i + 2:]
nodes = {}; res = {}
for l in open(d + '/events.jsonl'):
    e = json.loads(l)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']['depth']
    else: res[e['res']['id']] = e['res']
def info(i):
    sub = [k for k in nodes if k == i or k.startswith(i + '.')]
    return len(sub), sum(1 for k in sub if k not in res), res.get(i, {}).get('status'), nodes.get(i)
for i in args:
    print(i[-40:], 'existiert' if i in nodes else 'FEHLT', info(i) if i in nodes else '')
if depth is not None:
    cand = [(info(k), k) for k in nodes if nodes[k] == depth]
    for (n, o, st, dd), k in sorted(cand, key=lambda x: -x[0][0])[:5]:
        print('Tiefe %d: %-60s Teilbaum %d offen %d %s' % (dd, k, n, o, st))
