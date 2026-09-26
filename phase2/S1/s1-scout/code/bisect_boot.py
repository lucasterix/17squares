"""p2-s1-scout: bisection of the FLOAT fibre-bootstrap radius (eps = 0) per pose set, on a list of classes.
Usage: bisect_boot.py <Pname> <lo> <hi> <classes> [HINF] [steps]"""
import sys, json, time
import numpy as np
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, branch_matrix, NV, load_hess_bounds
from fibre import pmat, CANDIDATES
from fbootstrap import hess_at, class_Hpos, iterate

Pname, lo, hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
cls = [int(c) for c in sys.argv[4].split(",")] if sys.argv[4] != "all" else list(range(len(CLASS_LIST)))
HINF = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
steps = int(sys.argv[6]) if len(sys.argv) > 6 else 6
P = CANDIDATES[Pname]
Pm, pinned = pmat(P)
Pm = np.array([row for row, p in zip(Pm, P) if p.startswith("mean")]) if any(p.startswith("mean") for p in P) \
    else np.zeros((0, NV))
HB100, _ = load_hess_bounds("../data/hess_bounds_1_100.json")
HB17, _ = load_hess_bounds("../data/hess_bounds_17_1000.json")
t0 = time.process_time()


def ok_at(d):
    HB = hess_at(d, HB100, HB17)
    if HINF != 1.0:
        HB = {r: HINF * M for r, M in HB.items()}
    for ci in cls:
        cl = CLASS_LIST[ci]
        A, aL, _ = branch_matrix(cl[0])
        mb, arg, its, _ = iterate(A, aL, class_Hpos(cl, HB), Pm, pinned, d, 0.0)
        if mb >= 1 - 1e-9:
            return False, ci, arg
    return True, None, None


for _ in range(steps):
    mid = 0.5 * (lo + hi)
    ok, ci, arg = ok_at(mid)
    print("  %s d=%.5f %s %s" % (Pname, mid, "OK" if ok else "FAIL(class %s, %s)" % (ci, arg),
                                "cpu %.0fs" % (time.process_time() - t0)), flush=True)
    if ok:
        lo = mid
    else:
        hi = mid
rec = dict(P=Pname, classes=cls, HINF=HINF, radius_lo=lo, radius_hi=hi, cpu_s=time.process_time() - t0, status="FLOAT")
open("../data/bisect_boot.jsonl", "a").write(json.dumps(rec) + "\n")
print("RESULT %s rho' in [%.5f, %.5f] (classes %s, HINF %g) cpu %.0fs" % (Pname, lo, hi, sys.argv[4], HINF,
                                                                         time.process_time() - t0))
