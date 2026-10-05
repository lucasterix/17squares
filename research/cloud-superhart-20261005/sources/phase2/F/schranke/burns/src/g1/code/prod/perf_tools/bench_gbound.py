"""HiGHS mit beschränkten freien Variablen (Klassenwerte G in [-B, B]): python3 bench_gbound.py RUNDIR SKIP LABEL B"""
import sys, json, os, time
import numpy as np, highspy
B = float(sys.argv[4])
T = {'lp': 0.0, 'n': 0, 'max': 0.0, 'unb': 0}
class BHighs(highspy.Highs):
    def addVars(self, n, lo, hi):
        lo = np.maximum(np.asarray(lo, float), -B); hi = np.minimum(np.asarray(hi, float), B)
        return super().addVars(n, lo, hi)
    def run(self):
        t = time.perf_counter(); r = super().run(); dt = time.perf_counter() - t
        T['lp'] += dt; T['n'] += 1; T['max'] = max(T['max'], dt)
        if self.getModelStatus() != highspy.HighsModelStatus.kOptimal: T['unb'] += 1
        return r
highspy.Highs = BHighs
import tbnb
rundir, skip, label = sys.argv[1], int(sys.argv[2]), sys.argv[3]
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
                      lp_iters=r.get('lp_iters'), split=r.get('split'), lp_timeout=r.get('lp_timeout'), total_s=round(dt), lp_s=round(T['lp']),
                      lp_solves=T['n'], nicht_optimal=T['unb'], lp_max_s=round(T['max'], 1))), flush=True)
