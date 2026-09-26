# FLOAT diagnostic: class LP with grid rows only (upper bound on the achievable LP value for these sites)
import sys, time, math, json
sys.path.insert(0, 'src')
import numpy as np
from design import *
import lpclass
mode = sys.argv[1] if len(sys.argv) > 1 else 'split'
alpha = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
step = int(sys.argv[3]) if len(sys.argv) > 3 else 32
h = float(sys.argv[4]) if len(sys.argv) > 4 else 0.08
t0 = time.time()
des, wK = kleddamag_design(mode)
rows = interval_chain(2048)
L = float(des.Lc)
Rs, Rl = [], []
sel = list(range(0, 2048, step)) + [2047]
for j in sel:
    r = rows[j]
    rr = float(r['r'])
    g = np.arange(rr, L / 2 + 1e-12, h)
    g = np.append(g, L / 2)
    C = np.array([[a, b] for a in g for b in g])
    F = orbit_rows_fast(des, r['theta'], float(r['B']), C)
    (Rs if r['lo_deg'] <= alpha else Rl).append(F)
Rs = np.vstack(Rs) if Rs else np.zeros((0, des.norb)); Rl = np.vstack(Rl) if Rl else np.zeros((0, des.norb))
t1 = time.time()
print('rows', Rs.shape, Rl.shape, 'time', round(t1 - t0, 1), flush=True)
# frozen weights for reference
wn = wK / (des.Mo @ wK)
print('frozen: Gs*17=%.4f Ga*17=%.4f' % (17 * (Rs @ wn).min(), 17 * min((Rs @ wn).min(), (Rl @ wn).min())))
res = lpclass.solve(Rs, Rl, des.Mo)
print(res['status'], 'value(12Gs+5Ga)/M = %.5f  17Gs=%.4f 17Ga=%.4f' % (res['value'], 17 * res['gs'], 17 * res['ga']), 'lp time', round(time.time() - t1, 1))
res2 = lpclass.solve(np.zeros((0, des.norb)), np.vstack([Rs, Rl]), des.Mo, ns=0, na=17)
print('universal 17Ga (grid UB) = %.5f' % res2['value'])
