"""FLOAT (interface study for the open lemma SLIDE-4): relaxed model with all 13 core squares independent in their
delta-boxes, non-core squares 4 and 13 free (9, 2 omitted), plus the hypothesis  uB.(a13 - a3E1) >= c13  (a slide
bound for 13, as a per-configuration 9-2-wall chain step would supply it).  Reports min uB.(a4 - a8E1) and the range of
theta4 - thetaB.  Status FLOAT (local optima = inner estimates of the extent)."""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from fl_model import Model, E1, angrep
delta = float(sys.argv[1]); c13 = float(sys.argv[2]); nstart = int(sys.argv[3]); seed = int(sys.argv[4])
ALL = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
M = Model(ALL, [4, 13], delta)
rng = np.random.default_rng(seed)
uB = np.array([np.cos(E1[8, 2]), np.sin(E1[8, 2])])
k4, k13 = M.idx[4], M.idx[13]
hyp = lambda v: uB @ (v[3*k13:3*k13+2] - E1[3, :2]) - c13
extra = ({"type": "ineq", "fun": hyp},)
objs = {"u4min": lambda v: uB @ (v[3*k4:3*k4+2] - E1[8, :2]),
        "phi4min": lambda v: angrep(v[3*k4+2], E1[8, 2]),
        "phi4max": lambda v: -angrep(v[3*k4+2], E1[8, 2])}
res = {}
for name, fun in objs.items():
    best = None
    for t in range(nstart):
        v0 = M.start(rng, jit=0.05)
        try:
            v, r = M.solve(v0, fun, extra=extra, rounds=4, rng=rng, slack=0.02)
        except Exception:
            continue
        ok, wp, ww = M.check(v, 1e-8)
        if ok and hyp(v) >= -1e-8 and (best is None or fun(v) < best):
            best = float(fun(v))
    res[name] = None if best is None else (-best if name.endswith("max") else best)
    if name.startswith("phi") and best is not None:
        res[name] = float(np.degrees(res[name]))
print(json.dumps({"delta": delta, "c13": c13, "res": res, "cpu": round(time.process_time(), 1)}))
