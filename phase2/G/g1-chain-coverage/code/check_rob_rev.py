"""independent check of the SAT-robust level-0 value (no bend) on D+ = axes + face normals: the reviewer's DP
(rev-b1-b4/code/my_level0.py, read-only import) with its propagation weights masked to links along a face normal of
one of the two linked squares, versus our chaincov (hull closure, Dinkelbach)."""
import sys, json, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/rev-b1-b4/code')
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
import my_level0 as M
from chaincov import normalise, chain_value
from load_data import basins
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
U = 4.675530093604550951634
B = sorted(basins(), key=lambda e: e['L'])
out = []
for k in list(range(0, 30)):
    P, L = normalise(B[k]['sq'])
    degs = M.dirset(P, None)
    lv = M.Level0(P, degs)
    th = np.radians(degs)
    x = (th[:, None] - P[None, :, 2]) % (math.pi / 2)
    isn = np.minimum(x, math.pi / 2 - x) < 1e-8
    mask = isn[:, :, None] | isn[:, None, :]          # [k, j, i]
    lv.W = np.where(mask, lv.W, -np.inf)
    bb, gL = lv.best_bound(L, Llo=L - 0.6)
    r = chain_value(P, L, grid_deg=0, crit=False, robust=True, bend=False, maxsweep=200, conv=1e-12)
    out.append(dict(basin=k, L=L, rev=bb, ours=r['c'], diff=bb - r['c']))
    print('basin %2d L-U %.6f rev slack %.6f ours slack %.6f diff %.2e' % (k, L - U, L - bb, L - r['c'], bb - r['c']), flush=True)
json.dump(out, open(DIR + '/runs/check_rob_rev.json', 'w'), indent=1)
d = np.array([o['diff'] for o in out])
print('max |diff| %.3e over %d basins' % (np.abs(d).max(), len(d)))
