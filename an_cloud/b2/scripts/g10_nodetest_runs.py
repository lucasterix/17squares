"""Run the g10 node test on (a) dyn-run nodes (root + deepest) and (b) synthetic basin nodes of several sizes.
Usage: g10_nodetest_runs.py OUT.jsonl spec [spec ...]; spec = run:RUNDIR:NODEID | syn:BASIN:p:a:shift"""
import sys, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/scripts')
import g10_nodebox as gn, nodes_b2 as nb
B = nb.load_basins()
out = open(sys.argv[1], 'a')
for spec in sys.argv[2:]:
    parts = spec.split(':')
    if parts[0] == 'run':
        rd, nid = parts[1], parts[2]
        root = json.load(open(rd + '/root.json'))
        nodes = {'r': dict(classes=root['classes'])}
        for line in open(rd + '/events.jsonl'):
            e = json.loads(line)
            if e['kind'] == 'node':
                nodes[e['node']['id']] = e['node']
        if nid == 'deepest':
            res = [json.loads(l)['res']['id'] for l in open(rd + '/events.jsonl') if json.loads(l)['kind'] == 'result']
            nid = max(res, key=lambda n: n.count('.'))
        cls = nodes[nid]['classes']; tag = rd.rstrip('/').split('/')[-1] + '_' + ('root' if nid == 'r' else 'd%d' % nid.count('.'))
    else:
        bn, p, a, sh = parts[1], float(parts[2]), float(parts[3]), parts[4]
        cls = nb.build_classes(B[bn], p, a, None if sh == 'c' else 'half', 1); tag = 'syn_%s_p%g_a%g_%s' % (bn, p, a, sh)
    r = gn.certify(cls, tag); r['spec'] = spec
    out.write(json.dumps(r, default=str) + '\n'); out.flush()
    print(json.dumps(r, default=str), flush=True)
