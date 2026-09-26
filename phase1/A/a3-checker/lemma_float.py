"""a3 FLOAT falsification attempts for A4's human lemmas (own code).
SHELF (A4 Lemma 5.1): Q2 in {y>=0}; |phi2|,|psi6| < pi/4; (2,6) separated by edge 1 of Q2 (case A) or edge 3 of Q6
  (case B); |x(M6)-x2| <= (cos phi2 - |sin phi2|)/2  ==>  y(M6) >= 1/cos(phi2) >= 1.   Minimise y(M6) - 1/cos(phi2).
STRUT (A4 Lemma 4.1, case A): holder H at origin angle 0 (WLOG), slider S separated from H by edge 3 of H... here tested
  in its chart form: h = (-v_H).(P - a_H) with P a corner of K separated from S by edge 3 of S (alpha >= 1/2), S separated
  from H by the line of edge 3 of H... omitted (geometry of K not specified by the lemma alone) -- only SHELF is tested."""
import math, json
import numpy as np
from scipy.optimize import minimize
EPS = np.array([[1, 1], [-1, 1], [-1, -1], [1, -1]]) / 2

def verts(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return [(x + e1 * c - e2 * s, y + e1 * s + e2 * c) for e1, e2 in EPS]

def cons_case(z, case):
    x2, y2, p2, x6, y6, q6 = z
    V2, V6 = verts(x2, y2, p2), verts(x6, y6, q6)
    out = [min(v[1] for v in V2)]                                   # Q2 in y >= 0
    if case == 'A':  # edge 1 of Q2: n = v2 = (-sin p2, cos p2); all vertices of Q6 beyond
        n = (-math.sin(p2), math.cos(p2)); out += [n[0] * (v[0] - x2) + n[1] * (v[1] - y2) - 0.5 for v in V6]
    else:            # edge 3 of Q6: n = -v6 = (sin q6, -cos q6); all vertices of Q2 beyond
        n = (math.sin(q6), -math.cos(q6)); out += [n[0] * (v[0] - x6) + n[1] * (v[1] - y6) - 0.5 for v in V2]
    xm = x6 + math.sin(q6) / 2
    out.append((math.cos(p2) - abs(math.sin(p2))) / 2 - abs(xm - x2))
    out += [math.pi / 4 - 1e-9 - abs(p2), math.pi / 4 - 1e-9 - abs(q6)]
    return np.array(out)

def obj(z):
    x2, y2, p2, x6, y6, q6 = z
    return (y6 - math.cos(q6) / 2) - 1 / math.cos(p2)

rng = np.random.default_rng(3); worst = {}
for case in ('A', 'B'):
    best = None
    for run in range(400):
        z0 = np.array([rng.uniform(0, 1), rng.uniform(0.5, 1.2), rng.uniform(-0.7, 0.7), rng.uniform(-0.5, 1.5), rng.uniform(1.0, 2.5), rng.uniform(-0.7, 0.7)])
        try:
            r = minimize(obj, z0, method='SLSQP', constraints=[dict(type='ineq', fun=lambda z, c=case: cons_case(z, c))], options=dict(maxiter=400, ftol=1e-14))
        except Exception:
            continue
        if np.min(cons_case(r.x, case)) >= -1e-10:
            v = obj(r.x)
            if best is None or v < best[0]: best = (float(v), r.x.tolist())
    worst[case] = best
print(json.dumps({'min_yM6_minus_1_over_cos_phi2': {k: (v[0] if v else None) for k, v in worst.items()}, 'argmin': {k: (v[1] if v else None) for k, v in worst.items()}}))
