"""p2-s1-scout deliverables (2)+(3): fibre moduli c'(P), kappa'(P), Hessian scales K'(P), crude radius
rho'_crude = 2 kappa'/K' on the P-fibre of chart B' at E1 (FLOAT).

Pose sets P are lists of linear functionals of the chart coordinates v (39):
  'x1','t7',...          : the coordinate itself (pinned: v_k = 0 on the fibre)
  'mean0358' / 'mean038' : block angle theta_B = mean of the block-square angles phi_0,phi_3,phi_5,phi_8
                           (resp. phi_0,phi_3,phi_8); pinned: sum = 0 on the fibre (a linear constraint).
Fibre F(P) = {v : P v = 0}, normed by the ORIGINAL chart sup norm (the chart distance delta is that norm).
  c'(P)     = min over faces (j,s), j not pinned, of min{dL : A v + a_L dL >= 0, Pv = 0, v_j = s, |v|_inf <= 1}
  kappa'(P) = min over faces of min_{Pv=0, v_j=s, |v|<=1} max_r -(A v)_r         (fixed side)
  K'(P)     = max over rows r of sum_{a,b not pinned} Hb_r[a,b] (a2's certified bounds at r_cap; diag = pos. part,
              off-diagonal counted twice) -- an upper bound of max_{v in F, |v|<=1} v^T H_r v.
All: worst over the 32 first-order classes (= 128 raw branches). Writes ../data/fibre_moduli.json.
"""
import sys, json, time
import numpy as np
from scipy.optimize import linprog
sys.dont_write_bytecode = True
from chartfloat import CLASS_LIST, BRANCHES, branch_matrix, NV, VAR, VIDX, name, load_hess_bounds

BLOCK = {"mean0358": [0, 3, 5, 8], "mean038": [0, 3, 8], "mean03458": [0, 3, 5, 8]}


def pmat(P):
    rows, pinned = [], set()
    for p in P:
        if p.startswith("mean"):
            a = np.zeros(NV)
            for i in BLOCK[p]:
                a[VIDX["%d:t" % i]] = 1.0 / len(BLOCK[p])
            rows.append(a)
        else:
            k = VIDX["%s:%s" % (p[1:], p[0])]
            a = np.zeros(NV); a[k] = 1.0
            rows.append(a); pinned.add(k)
    return (np.array(rows) if rows else np.zeros((0, NV))), pinned


def lp_face(A, aL, Pm, j, s, kind):
    m = A.shape[0]
    c = np.zeros(NV + 1); c[-1] = 1.0
    if kind == "C":
        Aub = -np.hstack([A, aL[:, None]])
    else:
        Aub = np.hstack([-A, -np.ones((m, 1))])
    bnds = [(-1, 1)] * NV + [(None, None)]
    bnds[j] = (s, s)
    Aeq = np.hstack([Pm, np.zeros((Pm.shape[0], 1))]) if Pm.shape[0] else None
    beq = np.zeros(Pm.shape[0]) if Pm.shape[0] else None
    r = linprog(c, A_ub=Aub, b_ub=np.zeros(m), A_eq=Aeq, b_eq=beq, bounds=bnds, method="highs")
    if r.status == 2:
        return np.inf, None
    assert r.status == 0, r.message
    return r.fun, r.x[:NV]


def describe(v, tol=0.05):
    idx = np.argsort(-np.abs(v))
    return " ".join("%s%+.2f" % (name(j), v[j]) for j in idx if abs(v[j]) > tol)[:160]


def fibre_moduli(P, mats, spectrum=False):
    Pm, pinned = pmat(P)
    res = {}
    for kind in ("C", "K"):
        worst = (np.inf, None, None, None)
        faces = {}
        for j in range(NV):
            if j in pinned:
                continue
            for s in (1, -1):
                vals = []
                for ci, (A, aL, rids) in enumerate(mats):
                    val, v = lp_face(A, aL, Pm, j, s, kind)
                    vals.append((val, ci, v))
                val, ci, v = min(vals, key=lambda t: t[0])
                faces[name(j, s)] = val
                if val < worst[0]:
                    worst = (val, name(j, s), ci, v)
        res[kind] = dict(min=float(worst[0]), face=worst[1], cls=worst[2],
                         dir=describe(worst[3]) if worst[3] is not None else "")
        if spectrum:
            res[kind]["spectrum"] = sorted(((k, float(v)) for k, v in faces.items()), key=lambda t: t[1])[:12]
    return res


def hess_scale(P, HB):
    Pm, pinned = pmat(P)
    free = np.array([k not in pinned for k in range(NV)])
    best = (0.0, None)
    for rid, M in HB.items():
        # q_r(beta) with beta = 1 on free coordinates, 0 on pinned: sum_a Hd + 2 sum_{a<b} Ho
        sub = M[np.ix_(free, free)]
        q = np.trace(sub) + (np.sum(sub) - np.trace(sub))
        if q > best[0]:
            best = (q, rid)
    return best


CANDIDATES = {
    "none": [],
    "t7": ["t7"],
    "P0a(mean038,t7)": ["mean038", "t7"],
    "P0b(mean0358,t7)": ["mean0358", "t7"],
    "P1a(P0a+x1,y1,t1)": ["mean038", "t7", "x1", "y1", "t1"],
    "P1b(P0b+x1,y1,t1)": ["mean0358", "t7", "x1", "y1", "t1"],
    "P2b(P1b+t6)": ["mean0358", "t7", "x1", "y1", "t1", "t6"],
    "P5(mean0358,t7,t6)": ["mean0358", "t7", "t6"],
    "P3(t0,t3,t5,t8,t7)": ["t0", "t3", "t5", "t8", "t7"],
    "P4(P3+t6)": ["t0", "t3", "t5", "t8", "t7", "t6"],
    "P6(P3+x1,y1,t1)": ["t0", "t3", "t5", "t8", "t7", "x1", "y1", "t1"],
    "P7(P3+t6+x1,t1)": ["t0", "t3", "t5", "t8", "t7", "t6", "x1", "t1"],
    "P8(mean038,t7,t5)": ["mean038", "t7", "t5"],
    "P9(mean038,t7,t5,t6)": ["mean038", "t7", "t5", "t6"],
    "P10(mean038,t7,t6)": ["mean038", "t7", "t6"],
    "P11(mean038,t7,t5,x1,y1,t1)": ["mean038", "t7", "t5", "x1", "y1", "t1"],
    "P12(mean038,t7,t0)": ["mean038", "t7", "t0"],
    "P13(t0,t3,t8,t7)": ["t0", "t3", "t8", "t7"],
    "P14(t0,t8,t7)": ["t0", "t8", "t7"],
    "P15(t0,t7)": ["t0", "t7"],
}

if __name__ == "__main__":
    t0 = time.process_time()
    mats = [branch_matrix(cl[0]) for cl in CLASS_LIST]
    HB100, K100 = load_hess_bounds("../data/hess_bounds_1_100.json")
    HB17, K17 = load_hess_bounds("../data/hess_bounds_17_1000.json")
    out = {}
    sel = sys.argv[1].split(";") if len(sys.argv) > 1 else list(CANDIDATES)
    outfn = "../data/fibre_moduli.json" if len(sys.argv) <= 1 else "../data/fibre_moduli_extra.json"
    for lab in sel:
        P = CANDIDATES[lab]
        r = fibre_moduli(P, mats, spectrum=True)
        k100, rid100 = hess_scale(P, HB100)
        k17, _ = hess_scale(P, HB17)
        r["K_1_100"] = k100; r["K_row"] = rid100; r["K_17_1000"] = k17
        r["rho_crude"] = 2 * r["K"]["min"] / k100
        r["dim"] = len(P)
        out[lab] = r
        print("%-22s dim %d  c'=%.6f (%s cls %s)  kappa'=%.6f (%s)  K'=%.4f (%s)  rho_crude=%.3e   cpu %.0fs" % (
            lab, len(P), r["C"]["min"], r["C"]["face"], r["C"]["cls"], r["K"]["min"], r["K"]["face"], k100, rid100,
            r["rho_crude"], time.process_time() - t0), flush=True)
        print("      weakest fibre dir:", r["C"]["dir"])
        print("      next faces:", ", ".join("%s %.4f" % t for t in r["C"]["spectrum"][:8]))
    json.dump(dict(status="FLOAT", candidates=out, cpu_s=time.process_time() - t0), open(outfn, "w"),
              indent=1)
    print("cpu %.1fs" % (time.process_time() - t0))
