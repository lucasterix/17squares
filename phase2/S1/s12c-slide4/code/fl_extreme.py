"""p2-s12c-slide4 FLOAT falsification control: extreme configurations of the per-configuration relaxed model
(core squares 0,3,5,6,8,12,16 independent in their 3/100-boxes, non-core 2,9,13,4 free inside [0, U+1e-3]^2, all
non-core/core and non-core/non-core pairs interior-disjoint; model code copied from p2-s12a-strut4 fl_model.py) that
minimise u13 resp. u4 must lie in code-1 leaves of the SA resp. SB certificates (they are feasible in the relaxation
used by the certificates, which is weaker).  Status FLOAT (can refute, never prove).  Writes logs/fl_extreme.json."""
import sys, os, json, math, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from fl_model_s12a import Model, E1, angrep

UNIT = 1 << 20
delta = 0.03
M = Model([0, 3, 5, 6, 8, 12, 16], [2, 9, 13, 4], delta)
rng = np.random.default_rng(7)
uB = np.array([np.cos(E1[8, 2]), np.sin(E1[8, 2])])
k4, k13, k9, k2 = M.idx[4], M.idx[13], M.idx[9], M.idx[2]
objs = {"u13": lambda v: uB @ (v[3 * k13:3 * k13 + 2] - E1[3, :2]),
        "u4": lambda v: uB @ (v[3 * k4:3 * k4 + 2] - E1[8, :2])}


def rep(t):
    return (t + 1.0) % (math.pi / 2) - 1.0


def reps(t):
    r = rep(t)
    return [r] + ([r + math.pi / 2] if r + math.pi / 2 <= 0.625 else [])


def lookup(path, X, Y=None):
    z = np.load(path)
    L, C = z["leaves"], z["codes"]
    m = np.ones(len(L), bool)
    for d in range(3):
        m &= (L[:, 1 + 2 * d] <= X[d]) & (X[d] <= L[:, 2 + 2 * d])
        if Y is not None:
            m &= (L[:, 7 + 2 * d] <= Y[d]) & (Y[d] <= L[:, 8 + 2 * d])
    return sorted(set(int(c) for c in C[m]))


out = {"model": "core 0,3,5,6,8,12,16 in 3/100 boxes; non-core 2,9,13,4 free", "runs": {}}
t0 = time.process_time()
for name, fun in objs.items():
    best = None
    for t in range(12):
        v0 = M.start(rng, jit=0.03)
        try:
            v, r = M.solve(v0, fun, rounds=4, rng=rng, slack=0.02)
        except Exception:
            continue
        ok, wp, ww = M.check(v, 1e-9)
        if ok and (best is None or fun(v) < best[0]):
            best = (float(fun(v)), v.copy(), float(wp), float(ww))
    if best is None:
        out["runs"][name] = None
        continue
    val, v, wp, ww = best
    X = M.X(v)
    p13, p9, p4, p2 = X[13], X[9], X[4], X[2]
    rec = {"value": val, "worst_pair": wp, "worst_wall": ww, "u13": float(uB @ (p13[:2] - E1[3, :2])),
           "u4": float(uB @ (p4[:2] - E1[8, :2])), "phi4_deg": float(np.degrees(angrep(p4[2], E1[8, 2]))),
           "phi13_deg": float(np.degrees(angrep(p13[2], E1[8, 2])))}
    U = lambda p, t: [p[0] * UNIT, p[1] * UNIT, t * UNIT]
    rec["S0_codes"] = sorted(set(sum([lookup("cert/S0_d03.npz", U(p2, t)) for t in reps(p2[2])], [])))
    rec["SA_codes"] = sorted(set(sum([lookup("cert/SA_d03_c14.npz", U(p13, t), U(p9, s)) for t in reps(p13[2]) for s in reps(p9[2])], [])))
    rec["SB_codes"] = sorted(set(sum([lookup("cert/SB_d03_u16_c14_w.npz", U(p4, t), U(p13, s)) for t in reps(p4[2]) for s in reps(p13[2])], [])))
    rec["poses"] = {str(k): [float(a) for a in X[k]] for k in (2, 9, 13, 4)}
    out["runs"][name] = rec
bad = []
for name, rec in out["runs"].items():
    if rec is None:
        continue
    for st in ("S0_codes", "SA_codes", "SB_codes"):
        if any(c != 1 for c in rec[st]):
            bad.append((name, st, rec[st]))
out["bad"] = bad
out["cpu_s"] = round(time.process_time() - t0, 1)
out["exit"] = 0 if not bad and all(out["runs"].values()) else 1
json.dump(out, open("logs/fl_extreme.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "runs"}), json.dumps({n: {k: r[k] for k in r if k != "poses"} for n, r in out["runs"].items() if r}))
sys.exit(out["exit"])
