import sys, json, os
import grb_highs; grb_highs.install()
import gurobipy as gp
import highspy, tbnb, capped_lp
st = []
orig = grb_highs.GrbHighs.run
def run(self):
    r = orig(self)
    if len(st) < 3:
        m = self.m
        st.append((m.Status, m.SolCount, m.NumVars, m.NumConstrs))
        if m.Status != 2 and len(st) == 1:
            m.setParam('DualReductions', 0); m.optimize(); print('mit DualReductions=0: Status', m.Status, flush=True)
            if m.Status == 3:
                m.computeIIS(); print('IIS Zeilen', sum(c.IISConstr for c in m.getConstrs()), 'Schranken', sum(v.IISLB or v.IISUB for v in m.getVars()))
                for v in m.getVars():
                    if v.IISLB or v.IISUB: print('  var', v.index, v.LB, v.UB, v.IISLB, v.IISUB)
            m.setParam('DualReductions', 1)
        print('run', st[-1], flush=True)
    return r
grb_highs.GrbHighs.run = run
capped_lp.run_capped.__defaults__  # noop
rundir = sys.argv[1]
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes = {}; results = {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: results[e['res']['id']] = e['res']
stack = [nid for nid in nodes if nid not in results]
stack.sort(key=lambda s: (-nodes[s]['depth'], s), reverse=True)
nid = stack.pop(); nd = nodes[nid]
tbnb.init_worker(rundir)
os.environ['NODE_MAXIT'] = '3'
task = dict(node=dict(id=nid, classes=nd['classes']), libs=[], warm=nd.get('warm'), res_pos=0.05, res_deg=2.0)
r = tbnb.evaluate(task); print(r.get('status'), r.get('M'))
