"""a5 (FLOAT falsification of A4 Lemma 6.1 input): for each of the 15 core contact pairs and each of its 8 lines
that is NOT E1-tight, maximise over both poses in the r-box (r = 17/1000, sup norm, angles in rad) the value
t = min_k n_{o,m}.(P_{q,k}-a_o) - 1/2. Lemma 6.1 needs t < 0 everywhere (certified bound for the binding line (7,8),
line (7,3): <= -0.00219). Also reports the tight lines (must reach t >= 0) as a control."""
import json, numpy as np
from scipy.optimize import minimize
from a5_model import E1, EPS, N0, rot, CORE
r = 17 / 1000
pairs = [(0, 5), (0, 8), (3, 8), (11, 12), (11, 16), (12, 16), (0, 10), (0, 14), (1, 7), (3, 6), (3, 15), (5, 16),
         (7, 8), (7, 10), (7, 15)]
rng = np.random.default_rng(81)

def gvals(p, o, m, q):
    X = E1.copy(); X[o] += p[:3]; X[q] += p[3:6]
    n = rot(X[o, 2]) @ N0[m]
    return np.array([n @ (X[q, :2] + rot(X[q, 2]) @ EPS[k] - X[o, :2]) - 0.5 for k in range(4)])

out = []
for (i, j) in pairs:
    for (o, q) in ((i, j), (j, i)):
        for m in range(4):
            g0 = gvals(np.zeros(6), o, m, q).min()
            tight = abs(g0) < 1e-9
            best = -1e9
            for s in range(6):
                p0 = np.concatenate([rng.uniform(-r, r, 6), [g0]])
                cons = {'type': 'ineq', 'fun': lambda v: gvals(v[:6], o, m, q) - v[6]}
                res = minimize(lambda v: -v[6], p0, bounds=[(-r, r)] * 6 + [(-5, 5)], constraints=[cons],
                               method='SLSQP', options={'maxiter': 200, 'ftol': 1e-14})
                t = gvals(res.x[:6], o, m, q).min()
                best = max(best, t)
            out.append(dict(pair=[i, j], owner=o, edge=m, other=q, tight=bool(tight), g0=float(g0), max_t=float(best)))
nt = [o for o in out if not o['tight']]
tt = [o for o in out if o['tight']]
w = max(nt, key=lambda o: o['max_t'])
print('non-tight lines:', len(nt), 'max over box of min_k g:', w)
print('any non-tight line able to separate (max_t >= 0):', sum(o['max_t'] >= 0 for o in nt))
print('tight lines:', len(tt), 'all reach >= 0 (control):', all(o['max_t'] >= -1e-12 for o in tt))
json.dump(out, open('satvalid_r17.json', 'w'), indent=1)
