"""p2-s1-scout (S1.2 route test, FLOAT): 'branch completion' instead of pairwise SAT type forcing.
The three contact pairs whose pure-pair SAT radius is < 0.05 (pairmargins.py) are (3,6), (3,15), (7,8); each has ONE
E1-tight line (rows pair:3:2:6:0, pair:3:1:15:3, pair:8:1:7:3).  The alternative (non-tight) separating lines are
6:0|3, 15:0|3, 7:3|8 (typemargins targets nt:6:0:3, nt:15:0:3, nt:7:3:8).  An alternative branch replaces the tight
row by the 4 vertex rows pair:o:m:q:k (k = 0..3) of the alternative line.  Question: do P13 hybrid nodes (and the
central box) CLOSE (= no packing with side <= U) in the alternative branches?  If yes, SAT-branch completeness beyond
the pairwise radius 0.018 costs only extra branches in S1.3.
Hessian bounds: arb bounds (hessbox_scout, radius max(D, |p0|+h)) x HINF for chart rows; for the new rows a generic
abs bound of the pair-row Hessian (theta_o^2: |P-C_o| <= |C_q-C_o|+0.75; theta_q^2, theta_o theta_q: 0.7072;
theta_o x (x_q, y_q, x_o, y_o): 1) x HINF.
Usage: alttest.py <alt: 6:0:3|15:0:3|7:3:8|all3> <p0 comma> <D> <h> <classes|all>"""
import sys, os, json, time, itertools
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, BRANCHES, NV, VIDX, name
import fbootstrap as FB
from fibre import CANDIDATES
from hybrid import rows_at, grad_at
from a5_model import E1

HINF = float(os.environ.get("HINF", "1.05"))
ALTS = {"6:0:3": "pair:3:2:6:0", "15:0:3": "pair:3:1:15:3", "7:3:8": "pair:8:1:7:3"}
P = CANDIDATES["P13(t0,t3,t8,t7)"]
PID = [VIDX["%s:%s" % (p[1:], p[0])] for p in P]


def generic_H(o, q):
    M = np.zeros((NV, NV))
    to, tq = VIDX["%d:t" % o], VIDX["%d:t" % q]
    dist = np.hypot(*(E1[q, :2] - E1[o, :2])) + 0.75
    M[to, to] = dist; M[tq, tq] = 0.7072; M[to, tq] = M[tq, to] = 0.7072
    for c in ("x", "y"):
        for s in (o, q):
            j = VIDX["%d:%s" % (s, c)]
            M[to, j] = M[j, to] = 1.0
    return HINF * M


def node_rows(rids, Ms, p0, D, h=0.0, maxit=40):
    z0 = np.zeros(NV); z0[PID] = p0
    pinned = set(PID); free = [j for j in range(NV) if j not in pinned]
    g0 = rows_at(rids, z0); G = grad_at(rids, z0)
    m = len(rids)
    beta = np.ones(NV); beta[PID] = (h / D) if h > 0 else 0.0
    I = np.eye(NV); GT = G.T
    Aub = np.block([[GT, -I], [-GT, -I]]); bnds = [(0, None)] * (m + NV)
    for it in range(maxit):
        qv = np.array([beta @ M @ beta for M in Ms])
        c = np.concatenate([g0 + 0.5 * D * D * qv, D * beta])
        Aeq = np.concatenate([np.ones(m), np.zeros(NV)])[None, :]
        r = linprog(c, A_ub=Aub, b_ub=np.zeros(2 * NV), A_eq=Aeq, b_eq=[1.0], bounds=bnds, method="highs")
        if r.status == 0 and r.fun < -1e-12:
            return True, it + 1, float(r.fun)
        c2 = np.concatenate([g0 / D + 0.5 * D * qv, beta])
        new = beta.copy()
        for j in free:
            vals = []
            for sg in (1, -1):
                b = np.zeros(2 * NV); b[j] = -sg; b[NV + j] = sg
                rr = linprog(c2, A_ub=Aub, b_ub=b, bounds=bnds, method="highs")
                vals.append(rr.fun if rr.status == 0 else np.inf)
            new[j] = min(beta[j], max(vals))
        if np.any(new[free] < -1e-12):
            return True, it + 1, None
        d = np.max(np.abs(new - beta)); beta = np.maximum(new, 0.0)
        if d < 1e-7:
            break
    return False, it + 1, float(r.fun) if r.status == 0 else None


if __name__ == "__main__":
    alt = sys.argv[1]
    p0 = np.array([float(a) for a in sys.argv[2].split(",")]); D = float(sys.argv[3]); h = float(sys.argv[4])
    cls = list(range(len(CLASS_LIST))) if sys.argv[5] == "all" else [int(c) for c in sys.argv[5].split(",")]
    alts = list(ALTS) if alt == "all3" else [alt]
    HB = {r: HINF * M for r, M in FB.actual_hess(max(D, np.abs(p0).max() + h)).items()}
    t0 = time.process_time()
    allok = True
    res = []
    for a in alts:
        o, mm, q = map(int, a.split(":"))
        newrows = ["pair:%d:%d:%d:%d" % (o, mm, q, k) for k in range(4)]
        Hn = generic_H(o, q)
        for ci in cls:
            base = BRANCHES[CLASS_LIST[ci][0]][1]
            assert ALTS[a] in base
            rids = [r for r in base if r != ALTS[a]] + newrows
            Ms = FB.class_Hpos(CLASS_LIST[ci], HB)
            # class_Hpos is slot-wise over the class members; rebuild per row for the modified branch
            Ms = [HB[r] if r in HB else Hn for r in rids]
            ok, its, val = node_rows(rids, Ms, p0, D, h)
            res.append(dict(alt=a, cls=ci, closed=ok, its=its, val=val))
            allok &= ok
            if not ok:
                break
        print("ALT %s p0=%s D=%.3f h=%.4f: %s (%d classes tried) cpu %.1fs" % (
            a, p0, D, h, "CLOSED" if all(r["closed"] for r in res if r["alt"] == a) else "OPEN",
            sum(1 for r in res if r["alt"] == a), time.process_time() - t0), flush=True)
    with open("../data/alttest.jsonl", "a") as fh:
        fh.write(json.dumps(dict(alt=alt, p0=p0.tolist(), D=D, h=h, HINF=HINF, results=res, all_closed=allok,
                                 cpu=time.process_time() - t0, status="FLOAT")) + "\n")
