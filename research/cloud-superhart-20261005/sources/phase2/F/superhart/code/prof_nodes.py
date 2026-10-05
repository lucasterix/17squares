"""Profilierung einzelner tbnb-Knoten (Kopie eines Laufs, 1 Prozess): python3 prof_nodes.py RUNDIR N"""
import sys, json, os, time, cProfile, pstats, io
sys.setrecursionlimit(10000)
import tbnb
rundir, N = sys.argv[1], int(sys.argv[2])
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes = {}; results = {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: results[e['res']['id']] = e['res']
stack = [nid for nid in nodes if nid not in results]
stack.sort(key=lambda s: (-nodes[s]['depth'], s), reverse=True)
tbnb.init_worker(rundir)
pr = cProfile.Profile()
out = []
for k in range(N):
    nid = stack.pop(); nd = nodes[nid]
    task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
                res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
    p = results.get(nd.get('parent')) or {}
    task['parent_M'] = p.get('M'); task['parent_width'] = p.get('width')
    t = time.time(); pr.enable(); r = tbnb.evaluate(task); pr.disable()
    out.append((nid[-30:], nd['depth'], r['status'], r.get('lp_iters'), round(time.time() - t, 1)))
    print(out[-1], flush=True)
s = io.StringIO(); ps = pstats.Stats(pr, stream=s).sort_stats('tottime'); ps.print_stats(25); print(s.getvalue())
s = io.StringIO(); ps = pstats.Stats(pr, stream=s).sort_stats('cumulative'); ps.print_stats(30); print(s.getvalue())
