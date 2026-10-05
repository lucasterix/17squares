"""Prüft, ob MT23/TT14 (feste Bibliotheksvektoren) gegebene Knoten per Float-lib_eval schließen (wie tbnb.py, Nachtrag 13)."""
import sys, json, os, time
import tbnb
rundir = sys.argv[1]; ids = sys.argv[2:]
nodes = {}
for l in open(os.path.join(rundir, 'events.jsonl')):
    e = json.loads(l)
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
tbnb.init_worker(rundir)
for i in ids:
    for lid in ('TT14', 'MT23'):
        t = time.time(); ok, sp = tbnb.lib_eval(nodes[i]['classes'], lid, float(os.environ.get('THM_LIB_SAFETY', '5e-5')))
        print(json.dumps(dict(id=i, depth=nodes[i]['depth'], lib=lid, closes=bool(ok), surplus=sp, secs=round(time.time() - t))), flush=True)
        if ok: break
