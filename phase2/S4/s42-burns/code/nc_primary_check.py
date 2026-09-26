"""FLOAT check of the one root that nc_primary.py (window 0.8 deg) certified: chain slab [50.5,50.75] x [-0.8,0]^5.
If the float minimum of G_chain over the box is >= T1, the acceptance is legitimate (the control expectation was wrong);
a float value < U inside the box would mean an unsound primary."""
import os, sys, math, itertools, random
os.environ['S42_KAPPA_BB'] = '139622/10000000'
os.environ['S42_KAPPA_FF'] = '279217/10000000'
sys.path.insert(0, '.')
import geom, flp
from scipy.optimize import minimize
D2R = math.pi/180
U = 4.675530093604550951634
params = geom.SUB['chain']['params']
lo = [50.5, -0.8, -0.8, -0.8, -0.8, -0.8]; hi = [50.75, 0, 0, 0, 0, 0]
def G(x):
    x = [min(max(v, l), h) for v, l, h in zip(x, lo, hi)]
    best = math.inf
    for bi in range(8):
        r = flp.lp_at('chain', geom.branch_of_index('chain', bi), {k: v*D2R for k, v in zip(params, x)})
        if r['value'] is not None: best = min(best, r['value'])
    return best
pts = [list(c) for c in itertools.product(*zip(lo, hi))]
rng = random.Random(3)
pts += [[rng.uniform(l, h) for l, h in zip(lo, hi)] for _ in range(300)]
vals = sorted((G(p), p) for p in pts)
print('min over %d corner/random points: %.7f (G-U=%.2e) at %s' % (len(pts), vals[0][0], vals[0][0]-U, [round(v, 3) for v in vals[0][1]]))
best = vals[0][0]
for v, p in vals[:5]:
    r = minimize(G, p, method='Nelder-Mead', options=dict(maxfev=400, xatol=1e-4, fatol=1e-9))
    best = min(best, r.fun)
print('after local search: min G_chain = %.7f (G-U=%.2e)' % (best, best-U))
