"""FLOAT: minimise G_chain over b in [50.5,50.75], r2,r3 in [0,0.15], d3,d6,d8 in [-0.15,0.15] (w=0.15 kappas)."""
import os, sys, math, random, itertools
os.environ['S42_KAPPA_BB'] = '26180/10000000'; os.environ['S42_KAPPA_FF'] = '52360/10000000'
sys.path.insert(0, '.')
import geom, flp
from scipy.optimize import minimize
D2R = math.pi/180; U = 4.675530093604550951634
params = geom.SUB['chain']['params']
lo = [float(x) for x in sys.argv[1].split(',')]; hi = [float(x) for x in sys.argv[2].split(',')]
def G(x, full=False):
    x = [min(max(v, l), h) for v, l, h in zip(x, lo, hi)]
    best = (math.inf, -1)
    for bi in range(8):
        r = flp.lp_at('chain', geom.branch_of_index('chain', bi), {k: v*D2R for k, v in zip(params, x)})
        if r['value'] is not None and r['value'] < best[0]: best = (r['value'], bi)
    return best if full else best[0]
rng = random.Random(1)
pts = [list(c) for c in itertools.product(*zip(lo, hi))] + [[rng.uniform(l, h) for l, h in zip(lo, hi)] for _ in range(300)]
vals = sorted((G(p), p) for p in pts)
print('sampled min %.3e at %s' % (vals[0][0] - U, [round(v, 4) for v in vals[0][1]]))
best = (vals[0][0], vals[0][1])
for v, p in vals[:6]:
    r = minimize(G, p, method='Nelder-Mead', options=dict(maxfev=600, xatol=1e-6, fatol=1e-10))
    if r.fun < best[0]: best = (r.fun, [min(max(v, l), h) for v, l, h in zip(r.x, lo, hi)])
print('local min G-U = %.3e at %s branch %s' % (best[0] - U, [round(v, 5) for v in best[1]], G(best[1], True)[1]))
