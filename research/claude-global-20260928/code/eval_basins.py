import os
import pickle, json, glob, numpy as np
from kopt import scaled_system
L = 4.675530093604551
d = pickle.load(open('kopt_kU.pkl', 'rb'))
osys, orbs = scaled_system(L)
w = d['w']; M = float(osys.cost @ w)
b = 0.4999
def charge(p):
    return float(osys.row(p, b) @ w)
print('budget M =', M, ' gap g =', M - 17)
for f in sorted(glob.glob(os.path.join(os.environ.get('NEAR_OPTIMA', 'near_optima'), '*.json'))):
    dd = json.load(open(f)); LB = float(dd['L'])
    sc = (L - 1) / (LB - 1)   # centre transport toward (1/2,1/2)-frame? use centre scaling about container centre
    ex = []
    for s in dd['squares']:
        x, y = s['x'], s['y']
        # map into [0,L]^2 by scaling centres about the container centre
        X = L / 2 + (x - LB / 2) * (L - 1) / (LB - 1)
        Y = L / 2 + (y - LB / 2) * (L - 1) / (LB - 1)
        th = np.radians(s['theta_deg']) % (np.pi / 2)
        ex.append(charge((X, Y, th)) - 1.0)
    ex = np.array(ex)
    print('%-32s L=%.6f  sum excess=%.4f  max=%.3f  #>0.05: %d' % (f.split('/')[-1], LB, ex.sum(), ex.max(), (ex > 0.05).sum()))
    print('    excesses:', np.round(np.sort(ex)[::-1], 3))
