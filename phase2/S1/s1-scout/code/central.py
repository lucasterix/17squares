"""p2-s1-scout: central box of the hybrid route (FLOAT): pose coordinates in [-h, h] around E1 (beta_P = h/D fixed),
fibre |w| <= D; per-coordinate bootstrap (a2) -> final fibre bound max beta*D.  If max(h, max beta*D) <= 1/100 the
configuration lies in the LOCAL-E1 ball (certified theorem) -> E1 family.
Usage: central.py <Pname> <D> <h> <classes|all>"""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, branch_matrix, NV, load_hess_bounds, name
from fibre import pmat, CANDIDATES
from fbootstrap import hess_at, class_Hpos, iterate
Pname, D, h = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
cls = list(range(len(CLASS_LIST))) if sys.argv[4] == "all" else [int(c) for c in sys.argv[4].split(",")]
if sys.argv[4] == "all" and len(sys.argv) > 5:        # hardest-first order
    first = [int(c) for c in sys.argv[5].split(",")]
    cls = first + [c for c in cls if c not in first]
P = CANDIDATES[Pname]
Pm, pinned = pmat(P)
assert not any(p.startswith("mean") for p in P)
Pm = np.zeros((0, NV))
HB100, _ = load_hess_bounds("../data/hess_bounds_1_100.json")
HB17, _ = load_hess_bounds("../data/hess_bounds_17_1000.json")
HB = hess_at(D, HB100, HB17)
import os
HINF = float(os.environ.get("HINF", "1.0"))
if os.environ.get("HACT", "0") == "1":        # arb row-Hessian bounds of radius max(D, h) (hessbox_scout) x HINF
    from fbootstrap import actual_hess
    HB = actual_hess(max(D, h))
HB = {r: HINF * M for r, M in HB.items()}
t0 = time.process_time()
worst = 0.0; res = []
for ci in cls:
    cl = CLASS_LIST[ci]
    A, aL, _ = branch_matrix(cl[0])
    mb, arg, its, beta = iterate(A, aL, class_Hpos(cl, HB), Pm, pinned, D, 0.0, pinval=h / D)
    worst = max(worst, mb * D)
    res.append(dict(cls=ci, final_fibre_bound=mb * D, arg=arg, its=its))
    print("  class %2d: final fibre bound %.5f (%s) its %d  cpu %.0fs" % (ci, mb * D, arg, its, time.process_time() - t0),
          flush=True)
    if mb >= 1 - 1e-9 or mb * D > 0.01:
        break
ok = worst <= 0.01 and h <= 0.01 and len(res) == len(cls)
rec = dict(P=Pname, D=D, h=h, HINF=HINF, hess="actual" if os.environ.get("HACT", "0") == "1" else "extrap", classes=res, worst_fibre_bound=worst, inside_LOCAL_E1=ok, cpu_s=time.process_time() - t0,
           status="FLOAT")
open("../data/central.jsonl", "a").write(json.dumps(rec) + "\n")
print("CENTRAL %s D=%.3f h=%.4f: worst final fibre bound %.5f -> %s  cpu %.0fs" % (
    Pname, D, h, worst, "inside LOCAL-E1 ball" if ok else "NOT closed", time.process_time() - t0))
