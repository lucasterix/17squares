"""p2-s1-scout deliverable (3): FLOAT per-coordinate bootstrap (a2's Thm boot, bootstrap.py) restricted to the
P-fibre of chart B' at p = 0, to predict the fibre-bootstrap radius rho'(P).

Same inequality as a2 (eps = side-growth rate; eps = 0: fixed-side isolation):
   sigma z_j/delta <= sum_k |err_k| beta_k + (delta/2) sum_p lam_p q_p(beta) + eps s_L,
   err = A^T lam + Pm^T mu + sigma e_j,   mu free (fibre constraints P z = 0),
with beta_k = 0 on pinned coordinates (z_k = 0 exactly on the fibre).  Success (float) at delta if the Jacobi
iteration ends with max_j beta_j < 1 in every first-order class.
Hessian bounds: a2's certified per-row bounds at r_cap = 1/100 and 17/1000, EXTRAPOLATED linearly (entrywise)
to r = delta (FLOAT; optional inflation factor HINF).  Status of everything: FLOAT.
Usage: fbootstrap.py <Pname> <delta> <eps> [HINF] [classes]
"""
import sys, json, time, os
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, BRANCHES, branch_matrix, NV, VAR, VIDX, name, load_hess_bounds
from fibre import pmat, CANDIDATES

NFIX = 35  # fixed rows per branch (23 walls, 2 struts, 1 shelf, 9 single-line pairs); then 6 slots of 2 rows


def hess_at(r, HB100, HB17):
    out = {}
    f = max(0.0, r - 0.01) / 0.007
    for rid in HB100:
        out[rid] = HB100[rid] + f * np.maximum(0.0, HB17[rid] - HB100[rid])
    return out


HFILES = [(1, 100), (17, 1000), (1, 50), (1, 40), (3, 100), (1, 25), (9, 200), (1, 20), (3, 50), (7, 100), (2, 25),
          (9, 100), (1, 10), (11, 100), (3, 25), (13, 100), (7, 50), (3, 20)]


def actual_hess(r):
    """HACT=1: arb row-Hessian bounds (hessbox_scout.py) over the box of the smallest computed radius >= r."""
    cands = sorted((a / b, a, b) for a, b in HFILES if a / b >= r - 1e-15)
    if not cands:
        raise SystemExit("no Hessian file with radius >= %g" % r)
    _, a, b = cands[0]
    HB, _ = load_hess_bounds("../data/hess_bounds_%d_%d.json" % (a, b))
    return HB


def class_Hpos(cl, HB):
    """per position p: symmetric bound matrix M_p (diag = Hd, offdiag = Ho), max over members (slot-wise)"""
    mem = [BRANCHES[b][1] for b in cl]
    m = len(mem[0])
    Ms = []
    for p in range(m):
        if p < NFIX:
            rows = {rids[p] for rids in mem}
        else:
            s0 = NFIX + 2 * ((p - NFIX) // 2)
            rows = {rids[q] for rids in mem for q in (s0, s0 + 1)}
        M = np.zeros((NV, NV))
        for r in rows:
            M = np.maximum(M, HB[r])
        Ms.append(M)
    return Ms


def iterate(A, aL, Ms, Pm, pinned, delta, eps, maxit=80, tol=1e-7, verbose=False, pinval=0.0):
    """pinval: fixed bound beta_j = pinval on the pinned (pose) coordinates (0: exactly pinned; >0: P-box |z_P| <=
    pinval*delta around 0, the central box of the hybrid route)"""
    m = A.shape[0]; k = Pm.shape[0]
    beta = np.ones(NV)
    for j in pinned:
        beta[j] = pinval
    free = [j for j in range(NV) if j not in pinned]
    AT = A.T
    I = np.eye(NV)
    PT = Pm.T if k else np.zeros((NV, 0))
    # variables: lam (m) >= 0, u (NV) >= 0, mu+ (k) >= 0, mu- (k) >= 0
    Aub = np.block([[AT, -I, PT, -PT], [-AT, -I, -PT, PT]])
    bnds = [(0, None)] * (m + NV + 2 * k)
    it = 0
    for it in range(maxit):
        qv = np.array([beta @ M @ beta for M in Ms])
        c = np.concatenate([eps * aL + 0.5 * delta * qv, beta, np.zeros(2 * k)])
        new = beta.copy()
        for j in free:
            vals = []
            for sg in (1, -1):
                b = np.zeros(2 * NV); b[j] = -sg; b[NV + j] = sg
                r = linprog(c, A_ub=Aub, b_ub=b, bounds=bnds, method="highs")
                vals.append(r.fun if r.status == 0 else np.inf)
            new[j] = min(beta[j], max(vals))
        d = np.max(np.abs(new - beta))
        beta = new
        if verbose:
            print("   it %d max beta %.6f (%s) change %.2e" % (it, beta[free].max(), name(free[int(np.argmax(beta[free]))]), d),
                  flush=True)
        if beta[free].max() < 1 - 1e-9 and d < tol:
            break
        if d < tol:
            break
    jmax = free[int(np.argmax(beta[free]))]
    return float(beta[free].max()), name(jmax), it + 1, beta


if __name__ == "__main__":
    Pname, delta, eps = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    HINF = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    cls = [int(c) for c in sys.argv[5].split(",")] if len(sys.argv) > 5 else list(range(len(CLASS_LIST)))
    P = CANDIDATES[Pname]
    Pm, pinned = pmat(P)
    Pm = np.array([row for row, p in zip(Pm, P) if p.startswith("mean")]) if any(p.startswith("mean") for p in P) \
        else np.zeros((0, NV))
    HB = actual_hess(delta) if os.environ.get("HACT", "0") == "1" else None
    if HB is None:
        HB100, _ = load_hess_bounds("../data/hess_bounds_1_100.json")
        HB17, _ = load_hess_bounds("../data/hess_bounds_17_1000.json")
        HB = hess_at(delta, HB100, HB17)
    if HINF != 1.0:
        HB = {r: HINF * M for r, M in HB.items()}
    t0 = time.process_time()
    res = []
    ok_all = True
    for ci in cls:
        cl = CLASS_LIST[ci]
        A, aL, rids = branch_matrix(cl[0])
        Ms = class_Hpos(cl, HB)
        mb, arg, its, beta = iterate(A, aL, Ms, Pm, pinned, delta, eps)
        ok = mb < 1 - 1e-9
        ok_all &= ok
        res.append(dict(cls=ci, max_beta=mb, arg=arg, its=its, ok=ok))
        print("P=%s delta=%.4f eps=%g HINF=%g class %2d: max beta %.6f (%s) its %d %s  cpu %.0fs" % (
            Pname, delta, eps, HINF, ci, mb, arg, its, "OK" if ok else "FAIL", time.process_time() - t0), flush=True)
        if not ok and os.environ.get("STOPFAIL", "1") == "1":
            break
    rec = dict(P=Pname, delta=delta, eps=eps, HINF=HINF, hess="actual" if os.environ.get("HACT", "0") == "1" else "extrap", classes=res, all_ok=ok_all and len(res) == len(cls),
               n_classes_run=len(res), cpu_s=time.process_time() - t0, status="FLOAT")
    with open("../data/fbootstrap.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print("RESULT", Pname, delta, eps, HINF, "ALL_OK" if rec["all_ok"] else "FAIL", "cpu %.0fs" % rec["cpu_s"])
