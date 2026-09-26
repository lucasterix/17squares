"""box radii on a stratified sample. usage: box_driver.py <out.npz> [n_per_bin]
(a) r_cont / r_triv every 3rd sample (absolute boxes, interval DP); (b) r_type_scan (type-fixed angle boxes)."""
import sys, time, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from boxrad import *
from load_data import basins
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage'
outf = sys.argv[1]
nper = int(sys.argv[2]) if len(sys.argv) > 2 else 20
rng = np.random.default_rng(12345)
samples = []
for b in sorted(basins(), key=lambda e: e['L']):
    samples.append(('basin', b['idx'], b['sq']))
d = np.load(DIR + '/data/paths.npz')
Lp = d['Lsq']
edges = [0, 1e-4, 1e-3, 2e-3, 5e-3, 1e-2, 2e-2, 0.03]
for a, b in zip(edges[:-1], edges[1:]):
    idx = np.where((Lp - U >= a) & (Lp - U < b))[0]
    for k in rng.choice(idx, min(nper, len(idx)), replace=False):
        samples.append(('path', int(k), d['X'][k]))
print('samples', len(samples), flush=True)
cols = ['src', 'idx', 'L', 'c_full', 'c_rob', 'r_cont', 'r_triv', 'F0', 'r_type', 'first_bad', 'gc_norm', 'gi_norm', 'ngroups', 'cpu']
rows = []; t0 = time.process_time()
for s, (src, k, X) in enumerate(samples):
    c0 = time.process_time()
    P, L = normalise(X)
    rf = chain_value(P, L, grid_deg=2.0, crit=True, maxsweep=15)
    rr = chain_value(P, L, grid_deg=2.0, crit=False, robust=True, maxsweep=40, conv=1e-10)
    if s % 3 == 0:
        rc, _ = r_cont(P, L); rt = r_triv(P)
    else:
        rc, rt = np.nan, np.nan
    o = r_type_scan(P, L, seed=s)
    rows.append([{'basin': 0, 'path': 2}[src], k, L, rf['c'], rr['c'], rc, rt, o['F0'], o['r_type'], o['first_bad'],
                 o['gc_norm'], o['gi_norm'], o['ngroups'], time.process_time() - c0])
    if (s + 1) % 20 == 0 or s + 1 == len(samples):
        np.savez_compressed(outf, data=np.array(rows, float), cols=np.array(cols))
        print('%d/%d cpu %.1f' % (s + 1, len(samples), time.process_time() - t0), flush=True)
