"""B1-grammar value v2 (critical dirs dmax 3.0, 1 deg grid, admission tol 1e-3) on a random sample of path records
(uniform over all 113592, seed 5) -> runs/paths_b1v2_sample.npz (idx, L, c_b1)."""
import sys, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
d = np.load(DIR + '/data/paths.npz')
XX = d['X']                      # decompress once (the first run re-read it per record: ~80 ms overhead each)
idx = np.random.default_rng(5).choice(len(XX), N, replace=False)
out = []
t0 = time.process_time()
for n, k in enumerate(idx):
    P, L = normalise(XX[k])
    rb = chain_value(P, L, grid_deg=1.0, crit=True, dmax=3.0, bend=True, corner=False, maxsweep=20, conv=1e-10, tol=1e-3)
    out.append([k, L, rb['c']])
    if (n + 1) % 1000 == 0:
        np.savez_compressed(DIR + '/runs/paths_b1v2_sample.npz', data=np.array(out, float), cols=np.array(['idx', 'L', 'c_b1']))
        print(n + 1, round(time.process_time() - t0, 1), flush=True)
np.savez_compressed(DIR + '/runs/paths_b1v2_sample.npz', data=np.array(out, float), cols=np.array(['idx', 'L', 'c_b1']))
print('done', len(out), time.process_time() - t0)
