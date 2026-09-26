"""FLOAT search for a strut-violating witness in the relaxed 7-obstacle model (negative control input):
core squares 8,16,5,0,12,3,11 within delta - 1e-5 of E1, Q free with uB.(aQ-a8E1) >= umin + 1e-5 and centre in the
Q-box, all separations >= 1e-5 (strictly feasible after rounding); minimise h.  Output: data/witness_<tag>.json
(rational poses, 1e-12 grid). Status FLOAT (the witness is then verified exactly in negctl.py)."""
import sys, json
import numpy as np
from fractions import Fraction as Fr
sys.dont_write_bytecode = True
from fl_model import Model, strut_quant, E1
delta = float(sys.argv[1]); umin = float(sys.argv[2]); tag = sys.argv[3]; seed = int(sys.argv[4])
M = Model([8,16,5,0,12,3,11], [4], delta - 1e-5)
k4 = M.idx[4]
uB = np.array([np.cos(E1[8,2]), np.sin(E1[8,2])])
rng = np.random.default_rng(seed)
q = lambda v: strut_quant(M.X(v))
best = None
for s in range(60):
    sphi = 1.0
    v0 = M.start(rng, jit=0.05); v0[3*k4+2] += rng.uniform(0, 0.6)
    extra = [{"type": "ineq", "fun": lambda v: uB @ (v[3*k4:3*k4+2] - E1[8,:2]) - umin - 1e-5},
             {"type": "ineq", "fun": lambda v: np.array([v[3*k4]-2.5-1e-3, 3.9-1e-3-v[3*k4], v[3*k4+1]-1.35-1e-3, 2.85-1e-3-v[3*k4+1]])}]
    def cons_shift(rows):
        return {"type": "ineq", "fun": lambda w, rows=rows: M.cons(w, rows)[:len(rows)] - 1e-5}
    v = v0.copy()
    try:
        for rd in range(4):
            rows = M.select(v, rng if rd == 0 else None, 0.02)
            from scipy.optimize import minimize
            res = minimize(lambda w: q(w)[0], v, bounds=M.bounds, method="SLSQP",
                           constraints=[cons_shift(rows)] + extra, options={"maxiter": 400, "ftol": 1e-12})
            v = res.x
    except Exception:
        continue
    ok, wp, ww = M.check(v, 0.0)
    if ok and wp > 5e-6 and all(np.all(np.asarray(c["fun"](v)) >= 0) for c in extra):
        h = q(v)[0]
        if best is None or h < best[0]:
            best = (h, v.copy())
h, v = best
X = M.X(v)
out = {"delta": delta, "umin": umin, "h_float": h, "strut": [float(z) for z in strut_quant(X)],
       "poses": {str(s): [str(Fr(float(c)).limit_denominator(10**12)) for c in X[s]] for s in X}}
json.dump(out, open(f"../data/witness_{tag}.json", "w"), indent=1)
print(json.dumps({"h": h, "phi_deg": float(np.degrees(strut_quant(X)[2])), "beta": float(strut_quant(X)[1]),
                  "Q": [float(c) for c in X[4]], "u": float(uB @ (X[4][:2]-E1[8,:2]))}))
