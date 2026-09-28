import os
import pickle, json, glob, sys, numpy as np
from kopt import scaled_system
from anchor_lp import sweep_class
L = 4.675530093604551
d = pickle.load(open('kopt_kU.pkl', 'rb'))
osys, orbs = scaled_system(L)
w = d['w']; M = float(osys.cost @ w); g = M - 17
W = {o: float(w[o]) for o in range(len(w)) if w[o] > 0}
b = 0.4999
dxy = float(sys.argv[1]); dth = float(sys.argv[2])   # half-widths (length units, degrees)
def nb_min(x, y, th):
    best = np.inf
    for t in np.linspace(th - np.radians(dth), th + np.radians(dth), 9):
        tt = t % (np.pi / 2)
        r = 0.5 * (abs(np.cos(tt)) + abs(np.sin(tt)))
        res = sweep_class(osys.fs, W, L, tt, b, r, (x - dxy, x + dxy, y - dxy, y + dxy), None, 1e9, K=1)
        for v, p in res:
            best = min(best, v)
    return best - 1.0
print('g =', g, ' nbhd +-', dxy, 'len, +-', dth, 'deg')
for f in sorted(glob.glob(os.path.join(os.environ.get('NEAR_OPTIMA', 'near_optima'), '*.json'))):
    dd = json.load(open(f)); LB = float(dd['L'])
    ex = []
    for s in dd['squares']:
        X = L / 2 + (s['x'] - LB / 2) * (L - 1) / (LB - 1)
        Y = L / 2 + (s['y'] - LB / 2) * (L - 1) / (LB - 1)
        th = np.radians(s['theta_deg']) % (np.pi / 2)
        ex.append(nb_min(X, Y, th))
    ex = np.array(ex)
    print('%-32s sum of nbhd-min excess = %.4f (margin vs g: %+.4f)' % (f.split('/')[-1], ex.sum(), ex.sum() - g), np.round(np.sort(ex)[::-1][:8], 3), flush=True)
