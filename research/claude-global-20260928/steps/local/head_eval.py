"""Evaluate one node of a tied B&B run in isolation with the current code (for chain-fix head checks):
head_eval.py RUNDIR NODE_ID   ->  prints the result as JSON.  Run on a COPY of RUNDIR (lib/rows are written)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tbnb
rundir, nid = sys.argv[1], sys.argv[2]
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes, results = {}, {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node':
        nodes[e['node']['id']] = e['node']
    elif e['kind'] == 'result':
        results[e['res']['id']] = e['res']
nd = nodes[nid]
task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
            res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
pr = results.get(nd.get('parent')) or {}
task['parent_M'] = pr.get('M'); task['parent_width'] = pr.get('width')
tbnb.init_worker(rundir)
r = tbnb.evaluate(task)
print('HEAD_RESULT', json.dumps({k: v for k, v in r.items() if k not in ('rows',)}), flush=True)
# a quadrant reduction carries no LP: evaluate its single child as well (what the restarted run would do next)
depth = 0
while r.get('op') == 'reduce' and depth < 5:
    ch = tbnb.split_children_tied(nd['classes'], tuple(r['split']))
    assert len(ch) == 1
    nd = dict(id=nid + '.0', classes=ch[0]); nid = nd['id']; depth += 1
    t2 = dict(task); t2['node'] = dict(id=nid, classes=ch[0]); t2['parent_M'] = task['parent_M']
    r = tbnb.evaluate(t2)
    print('HEAD_RESULT', json.dumps({k: v for k, v in r.items() if k not in ('rows',)}), flush=True)
