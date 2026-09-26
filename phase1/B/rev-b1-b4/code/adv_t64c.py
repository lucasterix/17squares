"""T64c: inequality (ii) of B1 Thm 6.4 tested on valid six-square configurations (disjoint, inside [0,L']^2) obtained by
dilation lambda in [1,1.03] + perturbation (centres 0.02, angles 2 deg), keeping only those in which the forced chain
relations actually hold (6 <_u' 3 exactly; 2-6 upward; others via admitted normals) -- the proof of (ii) uses only these.
Then Nelder-Mead minimisation of the slack (same constraints). FLOAT."""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from adv_tests import Z0, F0, t64_eval, verts, gapdir, rng
keys = (2, 6, 3, 8, 0, 14)
def rel_ok(z, f):
    V = {k: verts(z[k][0], z[k][1], f[k]) for k in keys}
    n = lambda ang: np.array([math.cos(ang), math.sin(ang)])
    c1 = max(gapdir(V[2], V[6], n(f[2] + math.pi / 2)), gapdir(V[2], V[6], n(f[6] + math.pi / 2))) >= 0
    c2 = gapdir(V[6], V[3], n(f[3])) >= 0
    c3 = max(gapdir(V[3], V[8], n(f[3])), gapdir(V[3], V[8], n(f[8]))) >= 0
    c4 = max(gapdir(V[8], V[0], n(f[8])), gapdir(V[8], V[0], n(f[0]))) >= 0
    c5 = gapdir(V[0], V[14], n(f[0])) >= 0
    return c1 and c2 and c3 and c4 and c5
rec = dict(n=0, nvalid=0, nrel=0, viol=0, min_slack=1e9)
cands = []
for it in range(30000):
    lam = 1 + rng.uniform(0, 0.03)
    z = {k: lam * Z0[k] + rng.normal(0, 0.01, 2) for k in keys}
    f = {k: F0[k] + rng.normal(0, math.radians(1.0)) for k in keys}
    rec['n'] += 1
    r = t64_eval(z, f)
    if r is None:
        continue
    rec['nvalid'] += 1
    if not rel_ok(z, f):
        continue
    rec['nrel'] += 1
    rec['min_slack'] = min(rec['min_slack'], r['slack']); rec['viol'] += int(r['slack'] < -1e-9)
    cands.append((r['slack'], z, f))
cands.sort(key=lambda x: x[0])
for s0, z0, f0 in cands[:6]:
    x0 = np.concatenate([np.concatenate([z0[k] - Z0[k], [f0[k] - F0[k]]]) for k in keys])
    def fobj(x):
        z = {k: Z0[k] + x[3 * i:3 * i + 2] for i, k in enumerate(keys)}
        f = {k: F0[k] + x[3 * i + 2] for i, k in enumerate(keys)}
        r = t64_eval(z, f)
        if r is None or not rel_ok(z, f):
            return 10.0
        return r['slack']
    res = minimize(fobj, x0, method='Nelder-Mead', options=dict(maxiter=4000, xatol=1e-12, fatol=1e-14))
    if res.fun < 10:
        rec['min_slack'] = min(rec['min_slack'], res.fun); rec['viol'] += int(res.fun < -1e-9)
print(rec)
json.dump(rec, open(os.path.join(HERE, '..', 'runs', 'adv_t64c.json'), 'w'), indent=1, default=float)
