# FLOAT diagnostic: where does the dual mass (fractional obstruction) of the grid LP sit?
import sys, time, math, json
sys.path.insert(0, 'src')
import numpy as np
from design import *
import lpclass
mode = sys.argv[1]; alpha = float(sys.argv[2]); step = int(sys.argv[3]); h = float(sys.argv[4])
des, wK = kleddamag_design(mode)
rows = interval_chain(2048)
L = float(des.Lc)
Rs, Rl, Ps, Pl = [], [], [], []
sel = list(range(0, 2048, step)) + [2047]
for j in sel:
    r = rows[j]; rr = float(r['r'])
    g = np.append(np.arange(rr, L / 2 + 1e-12, h), L / 2)
    C = np.array([[a, b] for a in g for b in g])
    F = orbit_rows_fast(des, r['theta'], float(r['B']), C)
    small = r['lo_deg'] <= alpha
    (Rs if small else Rl).append(F)
    (Ps if small else Pl).extend([(j, r['lo_deg'], a, b) for a, b in C])
Rs = np.vstack(Rs); Rl = np.vstack(Rl) if Rl else np.zeros((0, des.norb))
res = lpclass.solve(Rs, Rl, des.Mo)
print(res['status'], 'value %.5f 17Gs %.4f 17Ga %.4f dualM %.4f' % (res['value'], 17*res['gs'], 17*res['ga'], res['dual_M']))
ds, dl = np.abs(res['dual_s']), np.abs(res['dual_l'])
print('dual mass small %.4f large %.4f' % (ds.sum(), dl.sum()))
for name, d, P in (('small', ds, Ps), ('large', dl, Pl)):
    idx = np.argsort(-d)[:25]
    for i in idx:
        if d[i] < 1e-4: break
        j, deg, x, y = P[i]
        # classify position: distance to walls in the quarter
        print('%s mass %.3f  deg %.2f  centre (%.3f, %.3f)' % (name, d[i], deg, x, y))
