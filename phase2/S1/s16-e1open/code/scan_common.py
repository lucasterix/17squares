"""FLOAT: word LP at common angles (all deviations 0): G(theta, phi7), min over phi7, vs chain f(theta)."""
import math, json, time, numpy as np
from scipy.optimize import minimize_scalar
import word, flp, e1data
br0 = word.branches()[0]
def Gc(th, p7):
    p = e1data.base_params(); p['th'] = th; p['p7'] = p7
    res = flp.lp_at(br0, p)
    return res['value'] if res['status'] == 'optimal' else float('inf')
def f(th):
    c, s = math.cos(th), math.sin(th); return (3+2*c+3*s)/(c+s)
U = e1data.U; T0 = e1data.TH0; P0 = e1data.PHI7
out = []
t0 = time.process_time()
for dth_deg in [-12, -8, -5, -3, -2, -1.5, -1, -0.5, -0.25, 0, 0.25, 0.5, 1, 2, 3, 5]:
    th = T0 + math.radians(dth_deg)
    # min over phi7 by bounded scalar search in +-8 deg
    r = minimize_scalar(lambda d: Gc(th, P0 + math.radians(d)), bounds=(-8, 8), method='bounded', options={'xatol':1e-4})
    gmin, dp = r.fun, r.x
    out.append(dict(dth=dth_deg, G=gmin, dphi7=dp, f=f(th)))
    print('dth %6.2f deg: min_phi7 G - U = %+.6f at dphi7 %+.3f deg;  f - U = %+.6f' % (dth_deg, gmin-U, dp, f(th)-U), flush=True)
print('phi7 profile at theta0:')
for d in [-3,-2,-1,-0.5,-0.25,0,0.25,0.5,1,2,3]:
    print('  dphi7 %+5.2f deg: G - U = %+.6f' % (d, Gc(T0, P0+math.radians(d))-U))
print('cpu %.1f s' % (time.process_time()-t0))
json.dump(out, open('../runs/scan_common.json','w'), indent=1)
