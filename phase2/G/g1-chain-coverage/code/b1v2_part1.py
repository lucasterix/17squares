"""recompute the B1-grammar value (v2: critical dirs dmax 3.0, 1 deg grid, admission tol 1e-3) for the records
of runs/paths_part1.npz -> runs/paths_part1_b1v2.npz (columns idx, c_b1; graph/groups copied for the loader)."""
import sys, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
p1 = np.load(DIR + '/runs/paths_part1.npz')
cols = list(p1['cols']); idx = p1['data'][:, cols.index('idx')].astype(int)
X = np.load(DIR + '/data/paths.npz')['X']
out = []
t0 = time.process_time()
for n, k in enumerate(idx):
    P, L = normalise(X[k])
    rb = chain_value(P, L, grid_deg=1.0, crit=True, dmax=3.0, bend=True, corner=False, maxsweep=20, conv=1e-10, tol=1e-3)
    out.append([k, rb['c']])
    if (n + 1) % 2000 == 0:
        print(n + 1, time.process_time() - t0, flush=True)
np.savez_compressed(DIR + '/runs/paths_part1_b1v2.npz', data=np.array(out, float), cols=np.array(['idx', 'c_b1']),
                    graph=p1['graph'], groups=p1['groups'])
print('done', len(out), time.process_time() - t0)
