import math
from fractions import Fraction as F
import numpy as np
import word, flp, rig, e1data
th0 = F(501950410202322, 10**13); p70 = F(366237863834466, 10**13)
model = 'full'; M = rig.MODELS[model]
lo = {}; hi = {}
w = F(1, 20)
for k in M['params']:
    lo[k], hi[k] = -w, w
lo['th'], hi['th'] = th0-F(2)-F(1,32), th0-F(2)
lo['p7'], hi['p7'] = p70-F(1,4), p70-F(1,4)+F(1,32)
lo['r313'], lo['r48'] = F(0), F(0)
p0 = {k: math.radians(float((lo[k]+hi[k])/2)) for k in M['params']}
br = word.branches(rig.model_pp(model))[0]
res = flp.lp_at(br, p0, links=M['links'], squares=M['squares'], merge=M['merge'])
rows = flp.pick_basis(res['A'], res['r'], res)
names = res['names']; lam = res['lam']
print('basis rows with float dual:')
print(' '.join('%s:%.3g' % (names[i], lam[i]) for i in rows))
print('positive-dual rows not in basis:', [names[i] for i in range(len(lam)) if lam[i] > 1e-9 and i not in rows])
# per-parameter spread of lambda: finite differences of lambda(p) = -B(p)^-T e_L with the fixed basis
def lam_at(p):
    rr = flp.float_rows(br, word.angles_from_params(p), links=M['links'], squares=M['squares'], merge=M['merge'])
    A, r, nm = flp.to_matrix(rr, word.NVARS)
    B = A[rows]; e = np.zeros(word.NVARS); e[-1] = -1
    return np.linalg.solve(B.T, e)
l0 = lam_at(p0)
h = math.radians(0.05)
print('d lambda / d param (per rad) for rows with |lambda0| < 1e-6:')
zr = [t for t in range(len(rows)) if abs(l0[t]) < 1e-6]
for k in M['params']:
    q = dict(p0); q[k] += 1e-6
    d = (lam_at(q) - l0)/1e-6
    big = [(names[rows[t]], round(d[t], 3)) for t in zr if abs(d[t]) > 1e-3]
    if big: print(' ', k, big[:8])
