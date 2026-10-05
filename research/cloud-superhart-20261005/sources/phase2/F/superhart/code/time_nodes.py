"""Zeitaufteilung je Knoten (ohne cProfile): python3 time_nodes.py RUNDIR N [skip]"""
import sys, json, os, time, collections
import tbnb, capped_lp, interval_class_lp, sweep, kopt, highspy
T = collections.Counter()
def wrap(obj, name, key):
    f = getattr(obj, name)
    def g(*a, **k):
        t = time.perf_counter()
        try: return f(*a, **k)
        finally: T[key] += time.perf_counter() - t
    setattr(obj, name, g)
wrap(highspy.Highs, 'run', 'LP: HiGHS run')
wrap(highspy.Highs, 'addRow', 'LP: addRow')
wrap(highspy.Highs, 'getSolution', 'LP: getSolution')
wrap(sweep, 'fast_boxes', 'Sep: fast_boxes (numpy)')
sweep.FeatureSystem.boxes = lambda self, th, b, w: sweep.fast_boxes(self, th, b, w)
wrap(interval_class_lp, 'sweep_multi', 'Sep: sweep_multi (numba)')
wrap(interval_class_lp, 'legal_point_in_cell', 'Sep: legal_point_in_cell')
wrap(interval_class_lp, 'box_lines', 'Sep: box_lines')
wrap(interval_class_lp.IntervalClassLP, 'sweep_iv', 'Sep: sweep_iv gesamt')
wrap(capped_lp.CappedLP, 'true_check', 'Check: true_check gesamt')
wrap(kopt.OrbitSystem, 'row', 'Zeilen: OrbitSystem.row')
import tied_lp
tied_lp.TiedCappedLP.true_check = capped_lp.CappedLP.true_check
wrap(tbnb, 'lib_eval', 'Bibliothek: lib_eval')
rundir, N = sys.argv[1], int(sys.argv[2]); skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0
root = json.load(open(os.path.join(rundir, 'root.json')))
nodes = {}; results = {}
for line in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(line)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
    else: results[e['res']['id']] = e['res']
stack = [nid for nid in nodes if nid not in results]
stack.sort(key=lambda s: (-nodes[s]['depth'], s), reverse=True)
for _ in range(skip): stack.pop()
tbnb.init_worker(rundir)
TOT = collections.Counter(); wall = 0
for k in range(N):
    nid = stack.pop(); nd = nodes[nid]
    task = dict(node=dict(id=nid, classes=nd['classes']), libs=nd.get('libs', []), warm=nd.get('warm'),
                res_pos=root.get('res_pos', 0.05), res_deg=root.get('res_deg', 2.0))
    p = results.get(nd.get('parent')) or {}
    task['parent_M'] = p.get('M'); task['parent_width'] = p.get('width')
    T.clear(); t = time.time(); r = tbnb.evaluate(task); dt = time.time() - t; wall += dt; TOT.update(T)
    print('KNOTEN d=%d %s it=%s %.0fs | ' % (nd['depth'], r['status'], r.get('lp_iters'), dt) +
          ', '.join('%s %.0f%%' % (k2, 100 * v / dt) for k2, v in sorted(T.items(), key=lambda x: -x[1])), flush=True)
print('GESAMT %.0fs: ' % wall + ', '.join('%s %.0fs (%.0f%%)' % (k2, v, 100 * v / wall) for k2, v in sorted(TOT.items(), key=lambda x: -x[1])), flush=True)
