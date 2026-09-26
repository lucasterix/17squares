import sys, json
import numpy as np
sys.dont_write_bytecode = True
from fl_model import Model, strut_quant, E1
delta=0.03; umin=-0.16
M = Model([8,16,5,0,12,3,11], [4], delta)
rng = np.random.default_rng(11)
uB = np.array([np.cos(E1[8,2]), np.sin(E1[8,2])]); k4 = M.idx[4]
q = lambda v: strut_quant(M.X(v))
for s in range(12):
    sphi = 1.0 if s % 2 == 0 else -1.0
    v0 = M.start(rng, jit=0.05); v0[3*k4+2] += sphi * rng.uniform(0, 0.2)
    extra = [{"type": "ineq", "fun": lambda v: uB @ (v[3*k4:3*k4+2] - E1[8,:2]) - umin},
             {"type": "ineq", "fun": lambda v, sphi=sphi: sphi * q(v)[2]},
             {"type": "ineq", "fun": lambda v, sphi=sphi: -(0.5 - q(v)[1] - np.tan(sphi * q(v)[2] / 2))}]
    try:
        v, r = M.solve(v0, lambda v: q(v)[0], extra=extra, rounds=4, rng=rng, slack=0.02)
    except Exception:
        continue
    ok, wp, ww = M.check(v, 1e-8)
    if ok and all(c["fun"](v) >= -1e-8 for c in extra):
        print(np.round(q(v)[:4],4), "Q pose", np.round(v[3*k4:3*k4+3],4), "E1 4:", np.round(E1[4],4))
