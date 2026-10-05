import os, sys, pickle, time
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import tbnb, sysbuild
from face_split import face_split
st = pickle.load(open(sys.argv[1], 'rb'))
tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
need = int(st['meta']['need'])
print('M', st['vertex']['M'], 'need', need)
best, table = face_split(st, tbnb, sysbuild, log=lambda s: print(s, flush=True), need=need)
print('best', best)
for r in sorted(table, key=lambda r: (len(r['surv']), r['dim']))[:20]:
    print('  %-28s n=%d %s cut %-12s %s überlebend %s' % (r['name'], r['n'], r['dim'], r['cut'], r.get('vals') or (r.get('fmin'), r.get('fmax')), r['surv']))
