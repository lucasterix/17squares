"""p2-s1-scout: bisection of the FLOAT fibre-bootstrap radius over ALL 32 first-order classes, with the arb row-Hessian
bounds of the actual radius (HACT=1, hessbox_scout.py) times HINF (default 1.05 = the 5 % Hessian reserve of PLAN.md).
Classes are tried hardest-first (order from a previous failure) and the run stops at the first failing class.
Usage: bisect_all.py <Pname> <lo_ok> <hi_fail> <steps> [HINF] [eps]"""
import sys, os, json, time
import numpy as np
sys.dont_write_bytecode = True
os.environ["HACT"] = "1"
from chartfloat import CLASS_LIST, branch_matrix
import fbootstrap as FB
from fibre import pmat, CANDIDATES

Pname, lo, hi, steps = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
HINF = float(sys.argv[5]) if len(sys.argv) > 5 else 1.05
eps = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
P = CANDIDATES[Pname]
Pm, pinned = pmat(P)
Pm = np.array([row for row, p in zip(Pm, P) if p.startswith("mean")]) if any(p.startswith("mean") for p in P) \
    else np.zeros((0, FB.NV))
order = list(range(len(CLASS_LIST)))
t0 = time.process_time()
log = []


def test(delta):
    global order
    HB = FB.actual_hess(delta)
    HB = {r: HINF * M for r, M in HB.items()}
    for k, ci in enumerate(order):
        cl = CLASS_LIST[ci]
        A, aL, rids = branch_matrix(cl[0])
        Ms = FB.class_Hpos(cl, HB)
        mb, arg, its, beta = FB.iterate(A, aL, Ms, Pm, pinned, delta, eps)
        if not mb < 1 - 1e-9:
            order = [ci] + [c for c in order if c != ci]
            return False, ci, arg
    return True, None, None


# verify lo first (if lo > 0)
if lo > 0:
    ok, ci, arg = test(lo)
    print("  %s d=%.5f %s cpu %.0fs" % (Pname, lo, "OK" if ok else "FAIL(class %d, %s)" % (ci, arg), time.process_time() - t0), flush=True)
    log.append((lo, ok, ci, arg))
    if not ok:
        hi = lo; lo = 0.0
for s in range(steps):
    mid = 0.5 * (lo + hi)
    ok, ci, arg = test(mid)
    print("  %s d=%.5f %s cpu %.0fs" % (Pname, mid, "OK" if ok else "FAIL(class %d, %s)" % (ci, arg), time.process_time() - t0), flush=True)
    log.append((mid, ok, ci, arg))
    if ok:
        lo = mid
    else:
        hi = mid
rec = dict(P=Pname, classes="all32", HINF=HINF, eps=eps, hess="actual(arb box bounds, hessbox_scout)", radius_lo=lo,
           radius_hi=hi, trials=log, cpu_s=time.process_time() - t0, status="FLOAT")
with open("../data/bisect_all.jsonl", "a") as fh:
    fh.write(json.dumps(rec) + "\n")
print("RESULT %s rho'(all classes, HINF %.2f, eps %g) in [%.5f, %.5f] cpu %.0fs" % (Pname, HINF, eps, lo, hi, rec["cpu_s"]), flush=True)
