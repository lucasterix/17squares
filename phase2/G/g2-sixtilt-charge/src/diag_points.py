# FLOAT diagnostic: Kleddamag(split) + lattice of candidate point orbits; grid-row LP upper bound
import sys, time, math, json
sys.path.insert(0, 'src')
import numpy as np
from fractions import Fraction as Fr
from design import *
import lpclass
alpha = float(sys.argv[1]); step = int(sys.argv[2]); h = float(sys.argv[3]); sp_ = float(sys.argv[4])
keepK = int(sys.argv[5]) if len(sys.argv) > 5 else 1
des0, wK = kleddamag_design('split')
L = float(des0.Lc)
reps = []
n = int(round((L / 2) / sp_))
for i in range(n + 1):
    for j in range(i, n + 1):
        x = min(i * sp_ + sp_ / 3, L / 2); y = min(j * sp_ + sp_ / 3, L / 2)
        if x <= y: reps.append((Fr(x).limit_denominator(10 ** 6), Fr(y).limit_denominator(10 ** 6)))
des, added = add_point_orbits(des0, reps)
print('added point orbits', added, 'total orbits', des.norb, 'sites', des.nsites, flush=True)
rows = interval_chain(2048)
Rs, Rl = [], []
sel = list(range(0, 2048, step)) + [2047]
t0 = time.time()
for j in sel:
    r = rows[j]; rr = float(r['r'])
    g = np.append(np.arange(rr, L / 2 + 1e-12, h), L / 2)
    C = np.array([[a, b] for a in g for b in g])
    F = orbit_rows_fast(des, r['theta'], float(r['B']), C)
    (Rs if r['lo_deg'] <= alpha else Rl).append(F)
Rs = np.vstack(Rs); Rl = np.vstack(Rl)
print('rows', Rs.shape, Rl.shape, round(time.time() - t0, 1), flush=True)
fz = None if keepK else np.arange(des0.norb)
res = lpclass.solve(Rs, Rl, des.Mo, fixed_zero=fz)
wt = res['w']
print(res['status'], 'class value %.5f 17Gs %.4f 17Ga %.4f' % (res['value'], 17 * res['gs'], 17 * res['ga']),
      'budget share Kleddamag %.3f points %.3f' % ((des.Mo * wt)[:des0.norb].sum(), (des.Mo * wt)[des0.norb:].sum()), flush=True)
res2 = lpclass.solve(np.zeros((0, des.norb)), np.vstack([Rs, Rl]), des.Mo, ns=0, na=17, fixed_zero=fz)
print('universal 17Ga (grid UB) = %.5f' % res2['value'])
