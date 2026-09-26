"""Level-0 slack of all catalogue basins below Lmax with D+ (b4) vs D+ + uniform grid (vendored b4 DP + Dinkelbach). FLOAT."""
import sys, os, json, time
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dinkelbach_level0 import exact_normals, dinkel, U, TB, B2DATA
from cclib import normalize
g = float(sys.argv[1]); Lmax = float(sys.argv[2]); kmax = int(sys.argv[3]) if len(sys.argv) > 3 else 0
B = json.load(open(B2DATA)); B.sort(key=lambda r: r['L'])
out = []
for q, rec in enumerate(B):
    if rec['L'] > Lmax:
        continue
    P, L, w, h = normalize(np.array(rec['sq'], float))
    EX = exact_normals(P)
    row = dict(id='B%03d' % q, L=L, margin=L - U)
    for k in range(kmax + 1):
        b0, _ = dinkel(P, L, k, EX)
        bg, _ = dinkel(P, L, k, EX + list(np.arange(0.0, 180.0, g)))
        row['k%d_Dplus' % k] = L - b0['bound']; row['k%d_grid' % k] = L - bg['bound']; row['k%d_grid_nsq' % k] = len(bg['squares'])
    out.append(row)
    print(row, flush=True)
    json.dump(out, open(os.path.join(HERE, '..', 'runs', 'census_grid%g_k%d.json' % (g, kmax)), 'w'), indent=1)
