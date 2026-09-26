"""Vendored b4 DP + Dinkelbach, level 0, with fine direction grids (FLOAT). Usage: grid_fine.py ID grid [offset]"""
import sys, os, json, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dinkelbach_level0 import load, exact_normals, dinkel, U, TB
from cclib import normalize
idq = sys.argv[1]; g = float(sys.argv[2]); off = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
P, L, w, h = normalize(np.array(load(idq)['sq'], float))
extra = exact_normals(P) + list(np.arange(off, 180.0, g))
t0 = time.time()
best, hist = dinkel(P, L, 0, extra)
r = dict(id=idq, grid=g, offset=off, L=L, margin=L - U, bound=best['bound'], slack=L - best['bound'], dir=best['dir'],
         squares=best['squares'], turns=best['turns'], hist=hist, secs=time.time() - t0)
json.dump(r, open(os.path.join(HERE, '..', 'runs', 'gridfine_%s_g%g_o%g.json' % (idq, g, off)), 'w'), indent=1)
print(idq, 'grid', g, 'off', off, 'slack %.6f margin %.6f nsq %d dir %.3f %.0fs' % (L - best['bound'], L - U, len(best['squares']), best['dir'], time.time() - t0), flush=True)
