"""FLOAT falsifier: multistart min-L NLP for the POCKET sub-packing (8 squares) inside the certified chart C
(sb1's separating-line NLP, copied with N=8: code/nlp8.py). Reports min L - U over converged feasible solutions."""
import sys, json, math, time
import numpy as np
import nlp8 as N8
import bgeom as g
U = 4.675530093604551
P, L0 = g.load_f2()
POCKET = [3, 14, 11, 10, 16, 13, 9, 4]; BLOCK = {14, 11, 10, 4}
ref = np.array([P[q] for q in POCKET])
bB = P[14][2]; u = np.array([math.cos(bB), math.sin(bB)]); v = np.array([-math.sin(bB), math.cos(bB)])
sp = json.load(open(sys.argv[1])); nstart = int(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
from fractions import Fraction as Fr
f = lambda s: float(Fr(s))
rp, ra = f(sp['rp']), f(sp['ra']); b0, b1 = (f(x) for x in sp['beta_range'])
S = {14: (u, v, sp['s14_range']), 4: (v, u, sp['s4_range']), 16: (np.array([1., 0]), np.array([0, 1.]), sp['s16_range'])}
rows = []
for k, q in enumerate(POCKET):
    if q in S:
        a1, a2, rg = S[q]
        rows.append((k, np.array([a1[0], a1[1], 0.]), 0., f(rg[0]) - rp, f(rg[1]) + rp))
        rows.append((k, np.array([a2[0], a2[1], 0.]), 0., -rp, rp))
    else:
        rows.append((k, np.array([1., 0, 0]), 0., -rp, rp)); rows.append((k, np.array([0, 1., 0]), 0., -rp, rp))
    rows.append((k, np.array([0, 0, 1.]), (-1. if q in BLOCK else 0.), -ra, ra))
chart = N8.Chart(ref, rows, beta=(b0, b1))
rng = np.random.default_rng(seed); best = None; nfeas = 0; t0 = time.time(); hist = []
for st in range(nstart):
    beta = rng.uniform(b0, b1)
    X = ref.copy()
    for k, q in enumerate(POCKET):
        if q in S:
            a1, a2, rg = S[q]; s = rng.uniform(f(rg[0]), f(rg[1])); X[k, :2] += s * a1
        X[k, :2] += rng.uniform(-rp, rp, 2) * 0.8
        X[k, 2] += (beta if q in BLOCK else 0) + rng.uniform(-ra, ra) * 0.8
    try:
        out = N8.solve(X, L0 + 0.05, chart, beta0=beta, rounds=4, maxiter=300)
    except Exception as e:
        continue
    Xs, Ls = out['X'], out['L']
    ok, cont, worst = N8.check(Xs, Ls, 1e-9)
    inside = chart.inside(Xs) <= 1e-7
    if ok and inside:
        nfeas += 1; hist.append(Ls - U)
        if best is None or Ls < best:
            best = Ls
print(json.dumps(dict(nstart=nstart, feasible_inside=nfeas, minL_minus_U=None if best is None else best - U,
                      q10=None if not hist else float(np.quantile(hist, 0.1)), secs=round(time.time() - t0, 1))))
