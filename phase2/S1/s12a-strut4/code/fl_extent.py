"""FLOAT: extreme slide coordinates of the non-core squares in the relaxed full-core model.
obj = +/- uB.(a_s - a8E1) for s in {4,13}; also +/- phi_s (angle offset from theta_B).  Status FLOAT."""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from fl_model import Model, strut_quant, E1, angrep
delta = float(sys.argv[1]); nstart = int(sys.argv[2]); seed = int(sys.argv[3])
ALL = [0,1,3,5,6,7,8,10,11,12,14,15,16]
M = Model(ALL, [4,13,9,2], delta)
rng = np.random.default_rng(seed)
uB = np.array([np.cos(E1[8,2]), np.sin(E1[8,2])]); nB = np.array([np.sin(E1[8,2]), -np.cos(E1[8,2])])
res_all = {}
for s in (4, 13):
    k = M.idx[s]
    for name, fun in (("umin", lambda v, k=k: uB @ (v[3*k:3*k+2] - E1[8,:2])),
                      ("umax", lambda v, k=k: -uB @ (v[3*k:3*k+2] - E1[8,:2])),
                      ("nmin", lambda v, k=k: nB @ (v[3*k:3*k+2] - E1[8,:2])),
                      ("nmax", lambda v, k=k: -nB @ (v[3*k:3*k+2] - E1[8,:2])),
                      ("phimin", lambda v, k=k: angrep(v[3*k+2], E1[8,2])),
                      ("phimax", lambda v, k=k: -angrep(v[3*k+2], E1[8,2]))):
        best = None
        for t in range(nstart):
            v0 = M.start(rng)
            try:
                v, r = M.solve(v0, fun, rounds=4, rng=rng, slack=0.02)
            except Exception:
                continue
            ok, wp, ww = M.check(v, 1e-8)
            if ok and (best is None or fun(v) < best):
                best = float(fun(v))
        sgn = -1 if name.endswith("max") else 1
        res_all[f"{s}:{name}"] = None if best is None else sgn * best
print(json.dumps({"delta": delta, "res": res_all, "cpu": time.process_time()}))
