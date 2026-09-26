import sys, math, time
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, '.')
import geom, flp, rig
D2R = math.pi/180
W = F(1, 10)
sub = 'pocket'; bi = 0
params = geom.SUB[sub]['params']
lo = {'b': F(48)}; hi = {'b': F(4825, 100)}
for nm in params[1:]:
    lo[nm], hi[nm] = F(0), W
br = geom.branch_of_index(sub, bi)
p0 = {nm: float((lo[nm]+hi[nm])/2)*D2R for nm in params}
res = flp.lp_at(sub, br, p0)
rows = flp.pick_basis(res['A'], res['r'], res)
basis = [res['names'][i] for i in rows]
n = geom.nvars(sub); iL = n - 1
def lam_at(p):
    rr = {nm: (co, rhs) for (nm, co, rhs) in flp.float_rows(sub, br, p)}
    B = np.zeros((n, n))
    for i, nm in enumerate(basis):
        for j, v in rr[nm][0].items(): B[i, j] = v
    e = np.zeros(n); e[iL] = 1
    return -np.linalg.solve(B.T, e)
l0 = lam_at(p0)
rng = np.random.default_rng(0)
lmin = l0.copy(); lmax = l0.copy()
for t in range(400):
    p = {nm: float(lo[nm] + (hi[nm]-lo[nm])*F(int(rng.integers(0, 1001)), 1000))*D2R for nm in params}
    l = lam_at(p); lmin = np.minimum(lmin, l); lmax = np.maximum(lmax, l)
ok, info = rig.node_test(sub, br, basis, lo, hi, F(4))
for i, nm in enumerate(basis):
    print('%-14s lam0=%+.6f  sampled [%+.6f, %+.6f]  enclosure lower %s' % (nm, l0[i], lmin[i], lmax[i],
          [x for (k, x) in info['negrows'] if k == i]))
print('HiGHS lam at basis rows:', [round(res['lam'][i], 6) for i in rows])
