"""Summary of a B&B run: status counts, depth histogram, open nodes, main-line classes."""
import sys, json, collections
rundir = sys.argv[1]
nodes = {}; results = {}
for line in open(rundir + '/events.jsonl'):
    e = json.loads(line)
    if e['kind'] == 'node':
        nodes[e['node']['id']] = e['node']
    else:
        results[e['res']['id']] = e['res']
st = collections.Counter(r['status'] for r in results.values())
print('nodes', len(nodes) + 1, 'results', len(results), dict(st))
openn = [n for n in nodes if n not in results]
print('open', len(openn), 'depths', collections.Counter(nodes[n]['depth'] for n in openn).most_common(8))
secs = [r.get('secs', 0) for r in results.values() if r['status'] in ('excluded_lp', 'split', 'reduce', 'residual')]
print('LP nodes', len(secs), 'mean secs %.0f' % (sum(secs) / max(1, len(secs))))
if len(sys.argv) > 2:
    nid = sys.argv[2]
    nd = nodes.get(nid)
    if nd:
        for c in nd['classes']:
            print('  %-24s n=%d box=[%.3f,%.3f]x[%.3f,%.3f] k=[%d,%d) signs=%s' % (c['name'][:24], c['n'], *[float(eval(v.replace('/', '/'))) if '/' in v else float(v) for v in c['box']], c['k0'], c['k1'], c['signs']))
