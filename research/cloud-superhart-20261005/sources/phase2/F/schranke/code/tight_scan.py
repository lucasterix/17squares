"""Sucht verdächtige Stellen (mögliche echte Packungen): Ketten entarteter Knoten |M-need|<1e-3, sehr enge Teilungen,
residual/error.  tight_scan.py DIR..."""
import json, sys, os, collections
for d in sys.argv[1:]:
    nodes = {}; res = {}
    try:
        for l in open(os.path.join(d, 'events.jsonl')):
            try: e = json.loads(l)
            except Exception: continue
            if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
            else: res[e['res']['id']] = e['res']
    except OSError: continue
    def gap(i):
        r = res.get(i, {})
        return (r['M'] - r['need']) if r.get('M') is not None and r.get('need') is not None else None
    degen = {i for i in res if res[i].get('status') == 'split' and gap(i) is not None and abs(gap(i)) < 1e-3}
    chain = {}
    for i in sorted(degen, key=lambda i: nodes[i]['depth']):
        p = nodes[i].get('parent'); chain[i] = chain.get(p, 0) + 1 if p in degen else 1
    tight = [i for i in res if res[i].get('status') == 'split' and gap(i) is not None and 1e-3 <= gap(i) < 0.01]
    bad = [(i, res[i]['status']) for i in res if res[i].get('status') in ('residual', 'error')]
    openn = [i for i in nodes if i not in res]
    top = sorted(chain.items(), key=lambda x: -x[1])[:3]
    # offene Knoten unter entarteten Ketten
    open_under = sum(1 for o in openn if any(o.startswith(c + '.') for c, _ in top))
    print('%-12s Knoten %5d offen %5d | entartet %3d, längste Kette %2d %s | eng (0.001-0.01) %3d | residual/error %d %s' % (
        os.path.basename(d), len(nodes), len(openn), len(degen), top[0][1] if top else 0,
        ('bei ' + top[0][0] + ' (d=%d)' % nodes[top[0][0]]['depth']) if top else '', len(tight), len(bad), bad[:3]))
    for c, n in top[1:]:
        if n >= 3: print('%12s weitere Kette %d bei %s (d=%d)' % ('', n, c, nodes[c]['depth']))
