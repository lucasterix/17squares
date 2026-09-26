"""Print the level-0 certificate tree found by the vendored b4 DP on a minimal direction set (axes + exact normals +
given extra directions), with every propagation gap recomputed by own vertex projections. FLOAT."""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tree_verify as TV
import turnbudget as TB
from dinkelbach_level0 import load, exact_normals, U
from cclib import normalize
idq = sys.argv[1]; extra = [float(x) for x in sys.argv[2].split(',')]
P, L, w, h = normalize(np.array(load(idq)['sq'], float))
EX = exact_normals(P)
degs, D, a, b, wd, mfac, wfac, negk, (mk, m1, m2, ma, mb, ok) = TV.setup(P, tuple(EX + extra))
r = TV.solve_and_verify(P, L, 0, extra_deg=tuple(EX + extra))
Lsel = r['bound_indep']
p0, p1, ptype, parg, pb1, ns = TB._tb_solve(a, wd, float(Lsel), mfac, mk, m1, m2, ma, mb, ok, 1e-7, 200, 0, 1.0, 1)
r2 = TV.solve_and_verify(P, L, 0, extra_deg=tuple(EX + extra), Lsel=Lsel)
print(idq, 'L %.9f  bound %.9f  slack %.6f  margin %.6f  root dir %.4f centre sq %d' % (L, r2['bound_indep'], L - r2['bound_indep'], L - U, r2['dir'], r2['center']))
k0 = int(np.argmin(np.abs(((degs - r2['dir']) + 180) % 360 - 180))); i0 = r2['center']
Vm = TV.my_verts(P)
seen = set()
def show(k, i, ind):
    key = (k, i)
    t = ptype[0, k, i]; d = D[k]
    if key in seen:
        print(' ' * ind + '(sq %d, %.3f deg) [shared node]' % (i, degs[k])); return
    seen.add(key)
    if t == 0:
        print(' ' * ind + 'sq %d dir %.3f: WALL (R0)' % (i, degs[k]))
    elif t == 1:
        j = int(parg[0, k, i])
        pj = [d[0] * x + d[1] * y for x, y in Vm[j]]; pi_ = [d[0] * x + d[1] * y for x, y in Vm[i]]
        print(' ' * ind + 'sq %d dir %.3f: PROP from sq %d, gap %.3e, w_j %.4f' % (i, degs[k], j, min(pi_) - max(pj), max(pj) - min(pj)))
        show(k, j, ind + 2)
    elif t == 2:
        q = int(parg[0, k, i])
        print(' ' * ind + 'sq %d dir %.3f: CORNER (R2) from %.3f (al %.4f) and %.3f (be %.4f), L-coef %.4f' % (i, degs[k], degs[m1[q]], ma[q], degs[m2[q]], mb[q], ma[q] * mfac[m1[q]] + mb[q] * mfac[m2[q]] - mfac[k]))
        show(int(m1[q]), i, ind + 2); show(int(m2[q]), i, ind + 2)
print('ROOT +d'); show(k0, i0, 2)
print('ROOT -d'); show(int(negk[k0]), i0, 2)
# tilt of every square used
print('angles (deg mod 90):', {i: round(math.degrees(P[i, 2]) % 90, 4) for i in range(len(P))})
