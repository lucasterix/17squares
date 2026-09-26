"""Exact-pattern profile of the M2 word from the closed forms (FLOAT): P(b) = min over (a, a7) of max(F2, F3) and of max(F, F2, F3),
(a, a7) in the box b < a7 < b + 12 deg, b < a < b + 20 deg (grid 0.25 deg + Nelder-Mead). Writes runs/m2_pocket_profile.json."""
import sys, json, math
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import F_chain, D2R, U, LM2
from m2_pocket import F2
from m2_pocket3 import F3
out = []
for bd in (30, 32, 33, 34, 35, 36, 36.5746, 37, 38, 39, 39.5, 40, 40.5007603, 41, 42, 44):
    b = bd * D2R
    best2 = (math.inf, None); best3 = (math.inf, None)
    for ad in np.arange(bd + 0.25, bd + 20, 0.25):
        for a7d in np.arange(bd + 0.25, bd + 12, 0.25):
            f2 = F2(b, ad * D2R); f3 = F3(b, ad * D2R, a7d * D2R)
            v2 = max(f2, f3); v3 = max(F_chain(b), v2)
            if v2 < best2[0]: best2 = (v2, (ad, a7d))
            if v3 < best3[0]: best3 = (v3, (ad, a7d))
    for key in ('2', '3'):
        bb = best2 if key == '2' else best3
        fun = (lambda p: max(F2(b, p[0] * D2R), F3(b, p[0] * D2R, p[1] * D2R))) if key == '2' else \
              (lambda p: max(F_chain(b), F2(b, p[0] * D2R), F3(b, p[0] * D2R, p[1] * D2R)))
        r = minimize(fun, np.array(bb[1]), method='Nelder-Mead', options=dict(xatol=1e-8, fatol=1e-12, maxfev=2000))
        if r.fun < bb[0] and bd < r.x[0] < bd + 90 and bd < r.x[1] < bd + 90:
            bb = (r.fun, tuple(r.x))
        if key == '2': best2 = bb
        else: best3 = bb
    out.append(dict(b=bd, F=F_chain(b), pocket=best2[0], pocket_arg=best2[1], full=best3[0], full_arg=best3[1]))
    print('b=%8.4f  F-U=%.3e  min max(F2,F3)-U=%.3e at (a,a7)=(%.3f,%.3f)  min max(F,F2,F3)-U=%.3e' % (bd, F_chain(b) - U, best2[0] - U, best2[1][0], best2[1][1], best3[0] - U), flush=True)
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/m2_pocket_profile.json', 'w'), indent=1)
