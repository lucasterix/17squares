import sys, time, math
sys.path.insert(0, 'src')
from design import *
from fractions import Fraction as Fr
import numpy as np
t0=time.time()
raw = kleddamag_raw()
AK = raw['A']; TK = raw['L']/AK
# identity-in-unit-coordinates design: Lc = TK needs Lc*D even integer
D = (TK.denominator*2)*10**6
f = site_map_factory('scale', TK, TK)
sites = [(round_half_even(f(x/AK), D), round_half_even(f(y/AK), D)) for (x,y) in raw['pts']]
des = Design(TK, sites, raw['images'], D=D)
w = np.array(raw['weights'], float)
print('built', time.time()-t0, 'nsites', des.nsites, 'norb', des.norb, 'M', float(des.Mo@w), raw['cert']['budget_units'])
rows = interval_chain(2048)
for idx, cxy in [(1207,(0.6696,1.42715)),(547,(1.54305,1.54844)),(0,(0.49709,0.49707))]:
    r = rows[idx]
    B = float(r['B'])  # A=1 here
    cx, cy = cxy[0]/float(AK), cxy[1]/float(AK)
    g = np.linspace(-0.004,0.004,81)
    C = np.array([[cx+a, cy+b] for a in g for b in g])
    rmin = float(r['r'])
    C = C[(C[:,0]>=rmin)&(C[:,1]>=rmin)&(C[:,0]<=float(TK)-rmin)&(C[:,1]<=float(TK)-rmin)]
    t1=time.time()
    F = des.orbit_rows(r['theta'], B, C) @ w
    print(idx, 'min near argmin', int(F.min()), 'n', len(C), 'time', round(time.time()-t1,3))
des.check_d4(); print('d4 ok', time.time()-t0)
