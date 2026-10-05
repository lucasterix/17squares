"""Probe unberührter/wartender flacher Knoten (auf einer KOPIE eines Laufs): python3 probe.py RUNDIR K OUT.jsonl
Wertet die K flachsten offenen Knoten einmal aus (je Wurzelfall zuerst einen), ohne Teilbäume anzulegen."""
import sys, json, os, time
import tbnb
rundir, K, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes = {}; results = {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: results[e['res']['id']] = e['res']
openn = sorted([i for i in nodes if i not in results], key=lambda i: (nodes[i]['depth'], i))
pick = []; seen = set()
for i in openn:                       # erst je Wurzelfall der flachste offene Knoten
    rc = '.'.join(i.split('.')[:2])
    if rc not in seen: seen.add(rc); pick.append(i)
for i in openn:                       # dann weitere flache Knoten
    if len(pick) >= K: break
    if i not in pick: pick.append(i)
pick = pick[:K]
tbnb.init_worker(rundir)
for nid in pick:
    nd = nodes[nid]
    task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
                res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
    p = results.get(nd.get('parent')) or {}
    task['parent_M'] = p.get('M'); task['parent_width'] = p.get('width')
    t = time.time(); r = tbnb.evaluate(task)
    rec = dict(family=os.path.basename(rundir), id=nid, depth=nd['depth'], status=r['status'], M=r.get('M'), need=r.get('need'),
               lp_iters=r.get('lp_iters'), split=r.get('split'), secs=round(time.time() - t), n_classes=sum(c['n'] >= 1 for c in nd['classes']))
    open(out, 'a').write(json.dumps(rec) + '\n'); print(rec, flush=True)
