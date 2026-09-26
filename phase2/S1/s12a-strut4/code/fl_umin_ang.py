"""FLOAT: relaxed model with core squares independent in delta-boxes, only square 4 (=Q) free, hypothesis
uB.(a_Q - a8E1) >= umin instead of the chain 13-9-2. Modes slack / hmin as in fl_explore. Status FLOAT."""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from fl_model import Model, strut_quant, E1
mode = sys.argv[1]; delta = float(sys.argv[2]); umin = float(sys.argv[3]); nstart = int(sys.argv[4]); seed = int(sys.argv[5])
core = [int(x) for x in sys.argv[6].split(",")]
hcap = None
phimax = float(sys.argv[7])
M = Model(core, [4], delta)
rng = np.random.default_rng(seed)
uB = np.array([np.cos(E1[8,2]), np.sin(E1[8,2])])
k4 = M.idx[4]
q = lambda v: strut_quant(M.X(v))
out = []
for s in range(nstart):
    sphi = 1.0 if s % 2 == 0 else -1.0
    v0 = M.start(rng, jit=0.05); v0[3*k4+2] += sphi * rng.uniform(0, phimax)
    extra = [{"type": "ineq", "fun": lambda v: uB @ (v[3*k4:3*k4+2] - E1[8,:2]) - umin},
             {"type": "ineq", "fun": lambda v, sphi=sphi: sphi * q(v)[2]},
             {"type": "ineq", "fun": lambda v: phimax - abs(q(v)[2])},
             {"type": "ineq", "fun": lambda v: np.array([v[3*k4]-2.5, 3.9-v[3*k4], v[3*k4+1]-1.35, 2.85-v[3*k4+1]])}]
    if mode == "slack":
        obj = lambda v, sphi=sphi: 0.5 - q(v)[1] - np.tan(sphi * q(v)[2] / 2)
        if hcap is not None:
            extra.append({"type": "ineq", "fun": lambda v: 1.5 + hcap - q(v)[0]})
    else:
        obj = lambda v: q(v)[0]
        extra.append({"type": "ineq", "fun": lambda v, sphi=sphi: -(0.5 - q(v)[1] - np.tan(sphi * q(v)[2] / 2))})
    try:
        v, r = M.solve(v0, obj, extra=extra, rounds=4, rng=rng, slack=0.02)
    except Exception:
        continue
    ok, wp, ww = M.check(v, 1e-8)
    fe = all(np.all(np.asarray(c["fun"](v)) >= -1e-8) for c in extra)
    if ok and fe:
        h, beta, phi, sl, f = q(v)
        out.append({"slack": sl, "h": h, "beta": beta, "phi_deg": float(np.degrees(phi)), "u4": float(uB @ (v[3*k4:3*k4+2] - E1[8,:2]))})
out.sort(key=(lambda r: r["slack"]) if mode == "slack" else (lambda r: r["h"]))
print(json.dumps({"phimax_deg": float(np.degrees(phimax)), "mode": mode, "delta": delta, "umin": umin, "hcap": hcap, "n_ok": len(out), "best": out[:2], "cpu": round(time.process_time(), 1)}))
