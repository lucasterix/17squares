# FLOAT diagnostic: grid-row LP UB, dense sampling of small-class intervals
import sys, time, math, json
sys.path.insert(0, 'src')
import numpy as np
from fractions import Fraction as Fr
from design import *
import lpclass
alpha = float(sys.argv[1]); nsm = int(sys.argv[2]); step = int(sys.argv[3]); h = float(sys.argv[4]); pts = float(sys.argv[5])
des, wK = kleddamag_design('split')
L = float(des.Lc)
if pts > 0:
    reps = []
    n = int(round((L / 2) / pts))
    for i in range(n + 1):
        for j in range(i, n + 1):
            x = min(i * pts + pts / 3, L / 2); y = min(j * pts + pts / 3, L / 2)
            if x <= y: reps.append((Fr(x).limit_denominator(10 ** 6), Fr(y).limit_denominator(10 ** 6)))
    des, added = add_point_orbits(des, reps)
rows = interval_chain(2048)
small = [r['idx'] for r in rows if r['lo_deg'] <= alpha]
sel_s = sorted(set(small[::max(1, len(small) // nsm)] + [small[-1]]))
sel_l = sorted(set(list(range(small[-1] + 1, 2048, step)) + [2047]))
Rs, Rl = [], []
for j in sel_s + sel_l:
    r = rows[j]; rr = float(r['r'])
    g = np.append(np.arange(rr, L / 2 + 1e-12, h), L / 2)
    C = np.array([[a, b] for a in g for b in g])
    F = orbit_rows_fast(des, r['theta'], float(r['B']), C)
    (Rs if j in small else Rl).append(F)
Rs = np.vstack(Rs); Rl = np.vstack(Rl)
res = lpclass.solve(Rs, Rl, des.Mo)
print('alpha %.4f nsmall_int %d sampled %d/%d rows %d/%d: class %.5f 17Gs %.4f 17Ga %.4f' % (alpha, len(small), len(sel_s), len(sel_l), len(Rs), len(Rl), res['value'], 17*res['gs'], 17*res['ga']))
