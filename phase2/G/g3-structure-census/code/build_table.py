"""Build the census table (FLOAT): all configurations with bbox side <= U+0.05 from catalogue, basins_all,
S6 witnesses and C path records; per configuration: L, tilts, centres, wall gaps, pair gaps, loose flags."""
import sys, time, json, numpy as np
from census_lib import *
t0 = time.time()
data = load_all(Lmax=U + 0.05)
print('loaded', len(data), '%.1fs' % (time.time() - t0), flush=True)
M = len(data)
iu = np.triu_indices(N, 1)
Ls = np.empty(M); TAU = np.empty((M, N), np.float32); SG = np.empty((M, N), np.float32)
XY = np.empty((M, 2, N), np.float32); WG = np.empty((M, 4, N), np.float32); PG = np.empty((M, len(iu[0])), np.float32)
LO = np.zeros((M, N), bool); TH = np.empty((M, N))
src = []; key = []
for k, (s, kk, X, L) in enumerate(data):
    f = features(X, L)
    Ls[k] = L; TAU[k] = f['tau']; SG[k] = f['sg']; XY[k, 0] = f['x']; XY[k, 1] = f['y']
    for a, w in enumerate('WESN'):
        WG[k, a] = f['wall_gap'][w]
    PG[k] = f['G'][iu]
    LO[k] = loose_squares(X, L)
    src.append(s); key.append(kk)
    if k % 20000 == 0:
        print(k, '%.1fs' % (time.time() - t0), flush=True)
np.savez_compressed('../data/census_table.npz', L=Ls, tau=TAU, sg=SG, xy=XY, wg=WG, pg=PG, loose=LO,
                    src=np.array(src), key=np.array(key))
print('done', M, '%.1fs' % (time.time() - t0), 'cpu %.1fs' % time.process_time())
