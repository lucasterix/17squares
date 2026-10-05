"""Wertet einen Knoten mit dem aktuellen (korrigierten) tbnb.py auf einer KOPIE aus: eval_head.py RUNDIR ID"""
import sys, json, os, time
import tbnb
rundir, nid = sys.argv[1], sys.argv[2]
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes = {}; results = {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: results[e['res']['id']] = e['res']
nd = nodes[nid]
tbnb.init_worker(rundir)
task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
            res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
p = results.get(nd.get('parent')) or {}
task['parent_M'] = p.get('M'); task['parent_width'] = p.get('width')
t = time.time(); r = tbnb.evaluate(task)
old = results.get(nid, {})
print(json.dumps(dict(family=os.path.basename(rundir), id=nid, depth=nd['depth'], neu=r['status'], lib=r.get('lib'), M=r.get('M'), need=r.get('need'),
                      width=r.get('width'), surplus=r.get('surplus'), alt=old.get('status'), alt_M=old.get('M'), secs=round(time.time() - t))), flush=True)
