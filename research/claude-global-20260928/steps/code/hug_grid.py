"""Tied grid LP (numerical probe) for the f=12 no-corner pattern with corner-hugging side squares:
classes interior (5), hugL (hL), hugR (hR), middle (12-hL-hR); hugger zone width W (default 0.4).
Usage: python3 hug_grid.py hL hR [W]"""
import sys, json, math, time
import numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from capclass_lp import CapClassLP, seed
T = float(F(4675530093604551, 10**15)); D = 0.8
hL, hR = int(sys.argv[1]), int(sys.argv[2]); W = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
th = np.radians(np.linspace(0, 45, 91))
cl = [dict(n=5, thetas=th, box=(D, T - D, D, T - D))]
if hL: cl.append(dict(n=hL, thetas=th, box=(D, D + W, 0, D)))
if hR: cl.append(dict(n=hR, thetas=th, box=(T - D - W, T - D, 0, D)))
m = 12 - hL - hR
if m: cl.append(dict(n=m, thetas=th, box=(D + W, T - D - W, 0, D)))
osys, orbs = scaled_system(T)
lp = CapClassLP(osys, T, cl, [])
seed(lp, T)
t0 = time.time()
M = lp.loop(price_on=False, verbose=False)
print('HUG hL %d hR %d W %.3f grid max interior mass %.6f need 5 margin %+.6f status %s G %s time %.0f' % (
    hL, hR, W, M, M - 5, lp.h.modelStatusToString(lp.h.getModelStatus()), np.round(lp.G, 4), time.time() - t0), flush=True)
