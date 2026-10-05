"""Zeichnet alle LP-Aufrufe eines Knotens auf (HiGHS läuft normal mit), zum exakten Nachspielen mit anderen Lösern.
python3 lp_record.py RUNDIR SKIP OUT.pkl   (Knoten = SKIP-ter vom Stapel, wie im Lauf)"""
import sys, json, os, time, pickle
import numpy as np, highspy
LOG = []
_ORIG = highspy.Highs
class Rec:
    def __init__(self):
        self.h = _ORIG(); self.id = len([x for x in LOG if x[0] == 'new']); LOG.append(('new', self.id))
    def __getattr__(self, name):
        f = getattr(self.h, name)
        if name in ('addVars', 'changeColsCost', 'changeColsBounds', 'addRow', 'changeRowBounds', 'changeRowsBounds', 'deleteRows', 'setOptionValue'):
            def g(*a):
                LOG.append((name, self.id, tuple(np.array(x).copy() if isinstance(x, (np.ndarray, list)) else x for x in a)))
                return f(*a)
            return g
        if name == 'run':
            def g():
                t = time.perf_counter(); r = f(); dt = time.perf_counter() - t
                LOG.append(('run', self.id, (dt, self.h.getInfo().objective_function_value, self.h.modelStatusToString(self.h.getModelStatus()))))
                return r
            return g
        return f
_orig = highspy.Highs
highspy.Highs = Rec
import tbnb
rundir, skip, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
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
highspy.Highs = _orig; tbnb.init_worker(rundir); highspy.Highs = Rec
task = dict(node=dict(id=nid, classes=nd['classes']), libs=[], warm=nd.get('warm'), res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
p = results.get(nd.get('parent')) or {}
task['parent_M'] = p.get('M'); task['parent_width'] = p.get('width')
t = time.time(); r = tbnb.evaluate(task)
pickle.dump(dict(node=nid, family=os.path.basename(rundir), status=r['status'], M=r.get('M'), need=r.get('need'), log=LOG), open(out, 'wb'))
runs = [x for x in LOG if x[0] == 'run']
print(json.dumps(dict(out=out, node=nid[-30:], depth=nd['depth'], status=r['status'], M=r.get('M'), need=r.get('need'),
                      runs=len(runs), highs_lp_s=round(sum(x[2][0] for x in runs), 1), total_s=round(time.time() - t))), flush=True)
