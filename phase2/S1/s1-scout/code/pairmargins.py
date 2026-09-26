"""p2-s1-scout (deliverable 5): PURE-PAIR radii of the SAT type conditions (FLOAT).
For each vf/nt target of typemargins.py that involves two CORE squares o, q: minimise the margin over poses of o and q
alone within sup-norm chart distance delta of E1 (centres and angles), all other squares ignored (no packing
constraint).  This is the radius a pairwise (Taylor / interval) check like A4's Lemma 6.1 can certify; compare with the
genuine-packing margins of typemargins.jsonl (which use all packing constraints and L <= U + 0.01).
Method: 6-dim box minimisation, L-BFGS-B from the 64 sign-corners of (dx, dy, dphi) x 2 plus 40 random starts."""
import sys, json, itertools, time
import numpy as np
from scipy.optimize import minimize
sys.dont_write_bytecode = True
from a5_model import E1, CORE
import typemargins as TM

TARGETS = ["vf:3:2:6:0", "vf:3:1:15:3", "nt:6:0:3", "nt:15:0:3", "nt:7:3:8", "vf:8:1:7:3", "vf:7:1:1:3",
           "vf:0:0:14:2", "vf:16:1:5:2", "vf:7:2:15:0", "vf:0:1:10:3", "vf:7:0:10:2", "nt:14:2:0", "nt:1:0:7",
           "nt:15:0:7", "nt:5:3:16", "nt:10:0:0", "nt:10:2:7"]
DELTAS = [0.01, 0.017, 0.02, 0.03, 0.05, 0.07, 0.1]


def mfun(name):
    f, nt = TM.target(name)
    if nt is None:
        return f
    o, m, q = nt
    return lambda X: float(-np.min(TM.nt_vertex_vals(X, o, m, q)))


def squares(name):
    p = name.split(":")
    return (int(p[1]), int(p[3])) if p[0] == "vf" else (int(p[1]), int(p[3]))


rng = np.random.default_rng(1)
t0 = time.process_time()
out = {}
for name in TARGETS:
    f = mfun(name)
    a, b = squares(name)
    assert a in CORE and b in CORE, name
    def F(v):
        X = E1.copy(); X[a] += v[:3]; X[b] += v[3:]
        return f(X)
    row = {}
    for d in DELTAS:
        best = np.inf
        starts = [np.array(s) * d for s in itertools.product((-1, 1), repeat=6)] + [rng.uniform(-d, d, 6) for _ in range(40)]
        for s in starts:
            r = minimize(F, s, method="L-BFGS-B", bounds=[(-d, d)] * 6)
            best = min(best, r.fun)
        row[str(d)] = best
    # pure-pair failure radius (linear interpolation of the sign change)
    ds = DELTAS; vals = [row[str(d)] for d in ds]
    rad = None
    prev = (0.0, F(np.zeros(6)))
    for d, v in zip(ds, vals):
        if v < 0:
            rad = prev[0] + (d - prev[0]) * prev[1] / (prev[1] - v)
            break
        prev = (d, v)
    out[name] = dict(E1=F(np.zeros(6)), min_by_delta=row, pure_pair_fail_radius=rad)
    print("%-12s E1 %.4f  pure-pair fail radius %s | %s" % (name, F(np.zeros(6)), "%.4f" % rad if rad else ">0.1",
          " ".join("%g:%+.4f" % (d, row[str(d)]) for d in ds)), flush=True)
json.dump(dict(status="FLOAT", method=__doc__, results=out, cpu_s=time.process_time() - t0), open("../data/pairmargins.json", "w"), indent=1)
print("cpu %.0fs" % (time.process_time() - t0))
