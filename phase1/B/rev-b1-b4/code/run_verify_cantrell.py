import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tree_verify as TV
from dinkelbach_level0 import load, exact_normals, U
from cclib import normalize
idq = sys.argv[1]; grid = float(sys.argv[2]); Bud = int(sys.argv[3]) if len(sys.argv) > 3 else 0
rec = load(idq)
P, L, w, h = normalize(np.array(rec['sq'], float))
EX = exact_normals(P)
extra = list(EX) + (list(np.arange(0.0, 180.0, grid)) if grid > 0 else [])
ov = TV.pair_overlap_check(P)
r = TV.solve_and_verify(P, L, Bud, extra_deg=tuple(extra))
# Dinkelbach re-selection
r2 = TV.solve_and_verify(P, L, Bud, extra_deg=tuple(extra), Lsel=r['bound_indep'])
out = dict(id=idq, grid=grid, budget=Bud, L=L, margin=L-U, max_overlap_depth=ov, at_L=r, dinkel=r2,
           slack_at_L=L-r['bound_indep'], slack_dinkel=L-max(r['bound_indep'], r2['bound_indep']))
json.dump(out, open(os.path.join(HERE, '..', 'runs', 'verify_%s_g%g_k%d.json' % (idq, grid, Bud)), 'w'), indent=1)
print(idq, 'grid', grid, 'k', Bud, 'L %.9f margin %.6f overlapdepth %.2e' % (L, L-U, ov))
print('  DP bound %.9f  indep bound %.9f  slack %.6f  dir %.3f  nsq %d  stats %s' % (r['bound_dp'], r['bound_indep'], L-r['bound_indep'], r['dir'], len(r['squares']), r['stats']))
print('  Dinkelbach: indep bound %.9f slack %.6f' % (r2['bound_indep'], L-r2['bound_indep']))
print('  containment', r['containment'])
