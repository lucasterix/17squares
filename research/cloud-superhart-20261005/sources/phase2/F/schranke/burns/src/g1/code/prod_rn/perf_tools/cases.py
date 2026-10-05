import json, sys, collections
for d in sys.argv[1:]:
    nodes = {}; res = {}
    for l in open(d + '/events.jsonl'):
        e = json.loads(l)
        if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
        else: res[e['res']['id']] = e['res']
    top = sorted([i for i, n in nodes.items() if n['depth'] == 1], key=lambda s: int(s.split('.')[1]))
    print('%s: %d Wurzelfälle' % (d, len(top)))
    for t in top:
        sub = [i for i in nodes if i == t or i.startswith(t + '.')]
        done = sum(1 for i in sub if i in res); opn = len(sub) - done
        leaves = sum(1 for i in sub if res.get(i, {}).get('status') not in (None, 'split', 'cases'))
        st = res.get(t, {}).get('status', 'offen')
        state = 'FERTIG' if opn == 0 else ('unberührt' if st == 'offen' else 'in Arbeit')
        print('   %-6s %-10s Knoten %5d offen %5d Blätter %5d  max Tiefe %3d' % (t, state, len(sub), opn, leaves, max(nodes[i]['depth'] for i in sub)))
