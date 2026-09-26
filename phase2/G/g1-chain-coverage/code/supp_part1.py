"""robx and robg for a random subsample of the part-1 records (they were evaluated before these grammars existed).
usage: supp_part1.py <n> -> runs/paths_supp_part1.npz (idx, c_robx, c_robg)"""
import sys, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import normalise, chain_value
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
N = int(sys.argv[1])
p1 = np.load(DIR + '/runs/paths_part1.npz'); cols = list(p1['cols'])
idx = p1['data'][:, cols.index('idx')].astype(int)
sel = np.random.default_rng(9).choice(idx, min(N, len(idx)), replace=False)
X = np.load(DIR + '/data/paths.npz')['X']
out = []; t0 = time.process_time()
for n, k in enumerate(sel):
    P, L = normalise(X[k])
    rx = chain_value(P, L, grid_deg=2.0, crit=False, robust=True, maxsweep=40, conv=1e-10, exact=True, xeps=1e-6)
    rg = chain_value(P, L, grid_deg=2.0, crit=False, dmax=3.0, robust=True, gen_gap=0.01, maxsweep=40, conv=1e-10)
    out.append([k, rx['c'], rg['c']])
np.savez_compressed(DIR + '/runs/paths_supp_part1.npz', data=np.array(out, float), cols=np.array(['idx', 'c_robx', 'c_robg']))
print('done', len(out), time.process_time() - t0)
