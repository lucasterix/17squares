import sys, json, math
sys.path.insert(0, 'scripts')
import g10_match as gm, nodes_b2 as nb
from fractions import Fraction as F
from scipy.optimize import linear_sum_assignment
import numpy as np
B = nb.load_basins()
for spec in sys.argv[1:]:
    bn, cert = spec.split('=')
    c = json.load(open(gm.G10 + cert))['B0']
    R = [(float(F(x)), float(F(y)), 2 * math.atan(float(F(t)))) for x, y, t in zip(c['X'], c['Y'], c['t'])]
    b = B[bn]; s = gm.U / b['L']
    sq = [(x * s, y * s, t) for x, y, t in b['P']]
    best = None
    for g, img in gm.d4(sq, gm.U):
        cost = np.array([[max(abs(a[0] - r[0]) / 0.05, abs(a[1] - r[1]) / 0.05, gm.angdiff(a[2], r[2]) / (1 / 30)) for r in R] for a in img])
        ri, ci = linear_sum_assignment(cost)
        v = cost[ri, ci].max()
        if best is None or v < best[0]:
            best = (v, g, img, ci)
    v, g, img, ci = best
    bad = []
    for i, j in enumerate(ci):
        a, r = img[i], R[j]
        e = (abs(a[0] - r[0]), abs(a[1] - r[1]), math.degrees(gm.angdiff(a[2], r[2])))
        if max(e[0] / 0.05, e[1] / 0.05, e[2] / 1.9099) > 0.5:
            bad.append((i, j, tuple(round(x, 4) for x in e), tuple(round(x, 3) for x in a[:2]), round(math.degrees(a[2]) % 90, 2), round(math.degrees(r[2]) % 90, 2)))
    print(bn, cert, 'g', g, 'maxratio(LSA) %.2f' % v, 'squares >0.5:', bad)
