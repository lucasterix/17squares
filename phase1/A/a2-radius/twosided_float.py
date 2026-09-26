"""EXPLORATION (FLOAT only, not a certificate): two-sided per-coordinate bootstrap with SIGNED Hessian bounds.
State: z_j / delta in [-bm_j, bp_j].  For a target (j, sigma) and lam >= 0 with e = A^T lam + sigma e_j = u+ - u-:
   sigma z_j / delta <= eps s_L + bp.u+ + bm.u- + (delta/2) sum_p lam_p Q_p(bp, bm),
Q_p = sum_a max(Hhi_aa, 0) m_a^2 + 2 sum_{a<b} max(Hlo p_lo, Hlo p_hi, Hhi p_lo, Hhi p_hi)  (m_a = max(bp_a, bm_a),
p_hi = max(bp_a bp_b, bm_a bm_b), p_lo = -max(bp_a bm_b, bm_a bp_b)); signed box enclosures of the Hessian entries
(arb, max/min over the raw branches of the class).  sigma=+1 updates bp_j, sigma=-1 updates bm_j.
Usage: twosided_float.py <hess r_num> <r_den> <eps_num> <eps_den> <classes> <d_num> <d_den>
"""
import sys, time
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from a2common import *

rn, rd, en, ed = map(int, sys.argv[1:5])
r = Fraction(rn, rd); eps = en / ed
HB, classes = build_classes("hess_bounds_%d_%d.json" % (rn, rd), need_moduli=False)
cl = [int(x) for x in sys.argv[5].split(",")]
delta = int(sys.argv[6]) / int(sys.argv[7])
n = NV


def signed_bounds(C):
    out = []
    for p in range(len(C["rep"])):
        ent = {}
        for al in C["aligned"]:
            H = row_hess_arb(SPEC[al[p]], r)
            for (a, b), v in H.items():
                ia, ib = VIDX[a], VIDX[b]
                key = (min(ia, ib), max(ia, ib))
                lo, hi = float(v.lower()), float(v.upper())
                if key in ent:
                    ent[key] = (min(ent[key][0], lo), max(ent[key][1], hi))
                else:
                    ent[key] = (lo, hi)
        out.append(ent)
    return out


def Qvec(SB_, bp, bm):
    m = np.maximum(bp, bm)
    Q = []
    for ent in SB_:
        q = 0.0
        for (a, b), (lo, hi) in ent.items():
            if a == b:
                q += max(hi, 0.0) * m[a] ** 2
            else:
                phi = max(bp[a] * bp[b], bm[a] * bm[b]); plo = -max(bp[a] * bm[b], bm[a] * bp[b])
                q += 2 * max(lo * plo, lo * phi, hi * plo, hi * phi)
        Q.append(q)
    return np.array(Q)


for ci in cl:
    C = classes[ci]
    t0 = time.time()
    rep = C["rep"]; mrow = len(rep)
    A = np.zeros((mrow, n)); aL = np.zeros(mrow)
    for p, sid in enumerate(rep):
        for k, v in GR[sid][0].items():
            A[p, k] = float(enclose(v).mid())
        aL[p] = GR[sid][1]
    SB_ = signed_bounds(C)
    bp = np.ones(n); bm = np.ones(n)
    I = np.eye(n)
    Aeq = np.hstack([A.T, -I, I])
    for it in range(300):
        Q = Qvec(SB_, bp, bm)
        nbp, nbm = bp.copy(), bm.copy()
        for j in range(n):
            for sg in (1, -1):
                c = np.concatenate([eps * aL + (delta / 2) * Q, bp, bm])
                beq = np.zeros(n); beq[j] = -sg
                res = linprog(c, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * (mrow + 2 * n), method="highs")
                assert res.status == 0
                if sg > 0:
                    nbp[j] = min(bp[j], res.fun)
                else:
                    nbm[j] = min(bm[j], res.fun)
        d = max(np.max(np.abs(nbp - bp)), np.max(np.abs(nbm - bm)))
        bp, bm = nbp, nbm
        if d < 1e-9:
            break
    mx = max(bp.max(), bm.max())
    k = int(np.argmax(np.maximum(bp, bm)))
    print("TWO-SIDED FLOAT eps %.6f delta %.5f r %s class %2d: max beta %.6f at %s (bp %.4f bm %.4f) its %d  %.0fs" % (
        eps, delta, r, ci, mx, vname(VAR[k]), bp[k], bm[k], it + 1, time.time() - t0), flush=True)
