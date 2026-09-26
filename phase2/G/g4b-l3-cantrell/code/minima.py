"""Global minima of the closed forms over the angle domains (FLOAT; grid + Nelder-Mead polish)."""
import sys, math, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from closed import *
import numpy as np
from scipy.optimize import minimize

out = {}


def gridmin(f, lo1, hi1, lo2, hi2, n=361):
    best = (math.inf, None)
    for a in np.linspace(lo1, hi1, n):
        for b in np.linspace(lo2, hi2, n):
            v = f(a, b)
            if v < best[0]:
                best = (v, (a, b))
    r = minimize(lambda p: f(p[0], p[1]), best[1], method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-14, maxiter=4000))
    return float(r.fun), [float(x) for x in r.x], best


e = 1e-6
v, x, b = gridmin(H_C2, e, 90 - e, e, 90 - e)
print('min H_C2 over (0,90)^2: %.12f at %s' % (v, x)); out['HC2_min'] = (v, x)
# boundary behaviour
print('  H_C2 near corners: (0,0)->%.4f (90,90)->%.4f (0,90)->%.4f' % (H_C2(e, e), H_C2(90 - e, 90 - e), H_C2(e, 90 - e)))
v, x, b = gridmin(H_L3, e, 90 - e, e, 90 - e)
print('min H_L3 over (0,90)^2: %.12f at %s' % (v, x)); out['HL3_min'] = (v, x)
for th in [20, 30, 40, 45, 49.594, 55, 60, 70, 80]:
    r = minimize(lambda p: H_L3(th, p[0]), [30.0], method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-14))
    print('   th=%6.3f  min_ga H_L3 = %.9f at ga=%.4f' % (th, r.fun, r.x[0]))
mx = lambda a, b: max(F_L3(a, b), H_L3(a, b))
v, x, b = gridmin(mx, 1, 89, 0.5, 88.5)
print('min max(F_L3,H_L3) over gamma<theta domain-ish: %.12f at %s' % (v, x)); out['maxFH_min'] = (v, x)
json.dump(out, open(DIR + '/runs/minima.json', 'w'), indent=1)
