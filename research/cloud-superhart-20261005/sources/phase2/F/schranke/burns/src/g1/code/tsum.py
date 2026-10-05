"""tsum.py RUNDIR: summary of a tbnb run (events.jsonl): nodes, statuses, open, depth, per-LP-node M-need / secs / CG."""
import json, sys, collections
nodes = {}; res = {}
for l in open(sys.argv[1] + '/events.jsonl'):
    e = json.loads(l)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: res[e['res']['id']] = e['res']
st = collections.Counter(r['status'] for r in res.values())
openn = [n for n in nodes if n not in res]
lp = [r for r in res.values() if 'M' in r]
print(json.dumps(dict(nodes=len(nodes), evaluated=len(res), open=len(openn), status=st, maxdepth=max(n.get('depth', 0) for n in nodes.values()),
                      secs_total=round(sum(r.get('secs', 0) for r in res.values()), 1))))
for r in sorted(lp, key=lambda r: r['id'])[:40]:
    print(' %-28s %-14s M-need=%+.5f secs=%6.0f cg_M0=%s cg=%s cg_cpu=%s split=%s' % (r['id'][-28:], r['status'], r['M'] - r['need'], r.get('secs', 0),
          ('%.4f' % r['cg_M0']) if 'cg_M0' in r else '-', r.get('cg', '-'), r.get('cg_cpu', '-'), r.get('split', '')))
