"""LP-Varianten an einem festen Knoten: python3 bench_lp.py RUNDIR SKIP LABEL 'JSON-Optionen'
Setzt vor jedem Highs.run() die Optionen (z. B. {"solver":"ipm","run_crossover":"off"}) und misst LP-Zeit."""
import sys, json, os, time
import highspy, tbnb
rundir, skip, label, opts = sys.argv[1], int(sys.argv[2]), sys.argv[3], json.loads(sys.argv[4])
T = {'lp': 0.0, 'n': 0, 'max': 0.0}
orig = highspy.Highs.run
def run(self):
    for k, v in opts.items():
        self.setOptionValue(k, v)
    t = time.perf_counter(); r = orig(self); dt = time.perf_counter() - t
    T['lp'] += dt; T['n'] += 1; T['max'] = max(T['max'], dt); return r
highspy.Highs.run = run
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes = {}; results = {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: results[e['res']['id']] = e['res']
stack = [nid for nid in nodes if nid not in results]
stack.sort(key=lambda s: (-nodes[s]['depth'], s), reverse=True)
for _ in range(skip): stack.pop()
nid = stack.pop(); nd = nodes[nid]
tbnb.init_worker(rundir)
task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
            res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
p = results.get(nd.get('parent')) or {}
task['parent_M'] = p.get('M'); task['parent_width'] = p.get('width')
t = time.time(); r = tbnb.evaluate(task); dt = time.time() - t
print(json.dumps(dict(label=label, node=nid[-30:], depth=nd['depth'], status=r['status'], M=r.get('M'), need=r.get('need'),
                      lp_iters=r.get('lp_iters'), split=r.get('split'), total_s=round(dt), lp_s=round(T['lp']), lp_solves=T['n'],
                      lp_max_s=round(T['max'], 1))), flush=True)
