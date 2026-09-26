import sys, json
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, rig, bb
from rig import *
d = json.loads(open('../runs/test_pocket21.jsonl').readline())
sub = 'pocket'; params = geom.SUB[sub]['params']
lo, hi = bb.root_box(sub, d['slab'], d['orth'])
hi2 = dict(hi); hi2['b'] = (lo['b'] + hi['b'])/2; hi2['r6'] = (lo['r6'] + hi['r6'])/2
c = d['tree'][2][1][0]; bi, basis = c[0], c[1]
branch = geom.branch_of_index(sub, bi)
n = geom.nvars(sub); iL = n - 1; K = len(params)
wanted = set(basis)
p0 = {nm: (F(lo[nm]) + F(hi2[nm]))/2 for nm in params}
rp = {nm: (co, rhs) for (nm, co, rhs) in rows_point(sub, branch, p0, wanted)}
B0 = arb_mat(n, n)
for i, nm in enumerate(basis):
    for j, v in rp[nm][0].items(): B0[i, j] = v
e = arb_mat(n, 1); e[iL, 0] = -ONE
lam0 = B0.transpose().solve(e, algorithm='precond')
rb = {nm: (co, rhs) for (nm, co, rhs) in rows_box(sub, branch, lo, hi2, wanted)}
BT = arb_mat(n, n); R = arb_mat(n, K)
for i, nm in enumerate(basis):
    co, rhs = rb[nm]; li0 = lam0[i, 0]
    for j, v in co.items():
        if isinstance(v, AD):
            BT[j, i] = v.v
            for k, a in v.g.items(): R[j, k] = R[j, k] + a*li0
        else:
            BT[j, i] = v
for alg in ('precond', 'lu', None):
    Y = BT.solve(R, algorithm=alg)
    print(alg, 'Y[9,:] rad', [float(Y[9, k].rad()) for k in range(K)])
    print(alg, 'Y[9,:] mid', [float(Y[9, k].mid()) for k in range(K)])
# widths of BT entries and R
print('max rad BT', max(float(BT[i, j].rad()) for i in range(n) for j in range(n)))
print('max rad R', max(float(R[i, k].rad()) for i in range(n) for k in range(K)))
# own Krawczyk-like with arb: C = approx inverse of mid
import numpy as np
Am = np.array([[float(BT[i, j].mid()) for j in range(n)] for i in range(n)])
C = np.linalg.inv(Am)
Ca = arb_mat([[arb(C[i, j]) for j in range(n)] for i in range(n)])
M = arb_mat(n, n)
CA = Ca*BT
for i in range(n):
    for j in range(n):
        M[i, j] = (ONE if i == j else arb(0)) - CA[i, j]
beta = max(sum(float(abs(M[i, j]).upper().mid()) for j in range(n)) for i in range(n))
print('beta', beta)
Rm = np.array([[float(R[i, k].mid()) for k in range(K)] for i in range(n)])
Xt = C @ Rm
Xta = arb_mat([[arb(Xt[i, k]) for k in range(K)] for i in range(n)])
Z = Ca*(R - BT*Xta)
zn = [max(float(abs(Z[i, k]).upper().mid()) for i in range(n)) for k in range(K)]
print('zn', zn)
