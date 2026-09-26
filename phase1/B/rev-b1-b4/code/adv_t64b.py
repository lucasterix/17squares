"""T64b: B1 Thm 6.4 on VALID perturbations of E1's six chain squares: dilation about the origin by lambda (keeps
disjointness) + random centre/angle perturbation, total |z'-z| <= rho, |phi'-phi| <= a; configuration must be pairwise
disjoint (own SAT) and inside [0,L']^2 (L' = max extent). Records slack of (ii) and the largest non-chain relation gap
(i). Then Nelder-Mead minimisation of the slack from the best valid samples. FLOAT."""
import sys, os, json, math
sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from adv_tests import Z0, F0, t64_eval, rng
keys = (2, 6, 3, 8, 0, 14)
out = []
for rho, adeg in ((0.005, 1.14), (0.01, 0.891), (0.02, 0.393), (0.0278, 0.0)):
    a = math.radians(adeg)
    zmax = max(np.linalg.norm(Z0[k]) for k in keys)
    rec = dict(rho=rho, a_deg=adeg, n=0, nvalid=0, viol_i=0, viol_ii=0, min_slack=1e9, max_nonchain=-1e9)
    best = []
    for it in range(6000):
        lam = 1 + rng.uniform(0, 0.95 * rho / zmax) if rho > 0 else 1.0
        z, f = {}, {}
        for k in keys:
            base = lam * Z0[k]
            rem = rho - np.linalg.norm(base - Z0[k])
            dz = rng.normal(0, 1, 2); dz *= rng.uniform(0, max(rem, 0)) / (np.linalg.norm(dz) + 1e-300)
            z[k] = base + dz
            f[k] = F0[k] + rng.uniform(-a, a)
        rec['n'] += 1
        r = t64_eval(z, f)
        if r is None:
            continue
        rec['nvalid'] += 1
        rec['min_slack'] = min(rec['min_slack'], r['slack']); rec['max_nonchain'] = max(rec['max_nonchain'], r['worst_nonchain'])
        rec['viol_ii'] += int(r['slack'] < -1e-9); rec['viol_i'] += int(r['worst_nonchain'] >= 0)
        best.append((r['slack'], lam, {k: z[k].copy() for k in keys}, dict(f)))
    best.sort(key=lambda x: x[0])
    for s0, lam0, z0, f0 in best[:3]:
        x0 = np.concatenate([np.concatenate([z0[k] - Z0[k], [f0[k] - F0[k]]]) for k in keys])
        def fobj(x):
            z = {k: Z0[k] + x[3 * i:3 * i + 2] for i, k in enumerate(keys)}
            f = {k: F0[k] + x[3 * i + 2] for i, k in enumerate(keys)}
            for i, k in enumerate(keys):
                if np.linalg.norm(x[3 * i:3 * i + 2]) > rho + 1e-15 or abs(x[3 * i + 2]) > a + 1e-15:
                    return 10.0
            r = t64_eval(z, f)
            return 10.0 if r is None else r['slack']
        res = minimize(fobj, x0, method='Nelder-Mead', options=dict(maxiter=3000, xatol=1e-12, fatol=1e-14))
        if res.fun < 10:
            rec['min_slack'] = min(rec['min_slack'], res.fun); rec['viol_ii'] += int(res.fun < -1e-9)
    out.append(rec); print(rec, flush=True)
json.dump(out, open(os.path.join(HERE, '..', 'runs', 'adv_t64b.json'), 'w'), indent=1, default=float)
