"""p2-s12a-strut4 FLOAT exploration.
Modes:
  slack  : minimise strut slack 1/2-|beta|-tan(|phi|/2) (sign case sphi) [optionally with h <= 3/2 + hcap]
  hmin   : minimise h subject to slack <= 0 (direct form: where STRUT-A hypothesis fails, is h >= 3/2?)
Usage: fl_explore.py mode delta nstart seed coreset ncset [hcap]
Status: FLOAT.
"""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from fl_model import Model, strut_quant, E1

mode = sys.argv[1]
delta = float(sys.argv[2])
nstart = int(sys.argv[3])
seed = int(sys.argv[4])
core = [int(x) for x in sys.argv[5].split(",")]
nc = [int(x) for x in sys.argv[6].split(",")]
hcap = float(sys.argv[7]) if len(sys.argv) > 7 else None
rng = np.random.default_rng(seed)
M = Model(core, nc, delta)
i4, i8, i16 = M.idx[4], M.idx[8], M.idx[16]


def quant(v):
    X = M.X(v)
    return strut_quant(X)


out = []
t0 = time.time()
for s in range(nstart):
    sphi = 1.0 if s % 2 == 0 else -1.0
    v0 = M.start(rng)
    # tilt start of square 4 in the sign direction
    v0[3 * i4 + 2] += sphi * rng.uniform(0, 0.15)
    extra = []
    if mode == "slack":
        def obj(v, sphi=sphi):
            h, beta, phi, sl, f = quant(v)
            return 0.5 - beta - np.tan(sphi * phi / 2)
        extra.append({"type": "ineq", "fun": lambda v, sphi=sphi: sphi * quant(v)[2]})
        if hcap is not None:
            extra.append({"type": "ineq", "fun": lambda v: 1.5 + hcap - quant(v)[0]})
    elif mode == "hmin":
        def obj(v):
            return quant(v)[0]
        extra.append({"type": "ineq", "fun": lambda v, sphi=sphi: -(0.5 - quant(v)[1] - np.tan(sphi * quant(v)[2] / 2))})
        extra.append({"type": "ineq", "fun": lambda v, sphi=sphi: sphi * quant(v)[2]})
    else:
        raise SystemExit("mode?")
    try:
        v, res = M.solve(v0, obj, extra=extra, rounds=4, rng=rng, slack=0.02)
    except Exception as e:
        continue
    ok, wp, ww = M.check(v, tol=1e-7)
    h, beta, phi, sl, f = quant(v)
    feas_extra = all(c["fun"](v) >= -1e-7 for c in extra)
    rec = {"s": s, "sphi": sphi, "ok": bool(ok and feas_extra), "worst_pair": wp, "h": h, "beta": beta,
           "phi_deg": float(np.degrees(phi)), "slack": sl, "f": f, "obj": float(res.fun)}
    out.append((rec, v))
best = [r for r in out if r[0]["ok"]]
key = (lambda r: r[0]["slack"]) if mode == "slack" else (lambda r: r[0]["h"])
best.sort(key=key)
summ = {"mode": mode, "delta": delta, "core": core, "nc": nc, "hcap": hcap, "nstart": nstart, "seed": seed,
        "n_ok": len(best), "cpu_s": time.process_time(), "best": [b[0] for b in best[:5]]}
print(json.dumps(summ))
if best:
    np.save(f"../data/fl_{mode}_{delta}_{sys.argv[5].replace(',', '-')}_{sys.argv[6].replace(',', '-')}_{hcap}_{seed}.npy",
            np.array([b[1] for b in best[:10]]))
