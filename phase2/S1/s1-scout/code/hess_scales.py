"""p2-s1-scout (deliverable 3): Hessian scales restricted to P-fibres (FLOAT use of arb bounds).
K'_r(P, rcap) = q_r(1_fibre) = sum_{a,b in fibre} Hbound_r[a,b] (diag = positive part), K'(P) = max_r;  crude radius
rho_crude = 2 kappa'/K' (a2's formula) with kappa' from fibre_moduli*.json.  Box radii from hessbox_scout.py."""
import sys, json
import numpy as np
sys.dont_write_bytecode = True
from chartfloat import load_hess_bounds, NV, VIDX
from fibre import pmat, CANDIDATES

PS = ["none", "t7", "P0a(mean038,t7)", "P1a(P0a+x1,y1,t1)", "P12(mean038,t7,t0)", "P14(t0,t8,t7)", "P13(t0,t3,t8,t7)", "P3(t0,t3,t5,t8,t7)"]
RADII = [(1, 100), (3, 100), (1, 20), (7, 100), (1, 10)]
kap = {}
for fn in ("../data/fibre_moduli.json", "../data/fibre_moduli_extra.json"):
    try:
        d = json.load(open(fn))
    except Exception:
        continue
    for k, v in (d.items() if isinstance(d, dict) else []):
        if isinstance(v, dict) and "kappa" in v:
            kap[k] = v["kappa"]
        elif isinstance(v, dict) and "kappa_prime" in v:
            kap[k] = v["kappa_prime"]
out = {}
HBs = {r: load_hess_bounds("../data/hess_bounds_%d_%d.json" % r)[0] for r in RADII}
for P in PS:
    Pl = CANDIDATES.get(P, []) if P != "none" else []
    _, pinned = pmat(Pl) if Pl else (None, set())
    fib = np.array([j for j in range(NV) if j not in pinned])
    row = {}
    for r in RADII:
        HB = HBs[r]
        Ks = {rid: float(M[np.ix_(fib, fib)].sum()) for rid, M in HB.items()}
        rid = max(Ks, key=Ks.get)
        row["%d/%d" % r] = (Ks[rid], rid)
    out[P] = row
    print("%-22s " % P + "  ".join("r=%s K'=%.3f(%s)" % (k, v[0], v[1]) for k, v in row.items()))
json.dump(dict(status="FLOAT (arb bounds, float sums)", results=out), open("../data/hess_scales.json", "w"), indent=1)
