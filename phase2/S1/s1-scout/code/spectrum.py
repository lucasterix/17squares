"""p2-s1-scout deliverable (1): full first-order modulus spectrum of chart B' at E1 (FLOAT, HiGHS LPs).

For every chart coordinate j (39) and sign s, over all 32 first-order classes (= all 128 raw branches):
  m_box(j,s)  = min { dL : A v + a_L dL >= 0, v_j = s, |v|_inf <= 1 }      (task definition; a1b 'C' faces)
  m_unb(j,s)  = min { dL : A v + a_L dL >= 0, v_j = s }                     (probe-local-e1 'gamma*', no box)
  k_box(j,s)  = min_{v_j = s, |v|_inf <= 1} max_r -(A v)_r                  (fixed-side face modulus, a1b 'K')
Worst branch = min over classes.  Also: collective block rotations and the argmin directions.
Writes ../data/spectrum.json.
"""
import json, sys, time
import numpy as np
from scipy.optimize import linprog
from chartfloat import CLASS_LIST, branch_matrix, NV, VAR, VIDX, name

t0 = time.process_time()


def lp_growth(A, aL, eq=None, box=True, fix=None):
    """min dL s.t. A v + aL dL >= 0, (eq: list of (coef vector, rhs)), |v|<=1 if box, fix: dict j->val"""
    m = A.shape[0]
    c = np.zeros(NV + 1); c[-1] = 1.0
    Aub = -np.hstack([A, aL[:, None]])
    bub = np.zeros(m)
    bnds = [(-1, 1) if box else (None, None)] * NV + [(None, None)]
    if fix:
        for j, v in fix.items():
            bnds[j] = (v, v)
    Aeq = beq = None
    if eq:
        Aeq = np.array([np.append(a, 0.0) for a, _ in eq]); beq = np.array([b for _, b in eq])
    r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bnds, method="highs")
    if r.status == 2:
        return np.inf, None
    if r.status != 0:
        return np.nan, None
    return r.fun, r.x[:NV]


def lp_kappa(A, fix, eq=None):
    """min t s.t. -A w <= t, |w| <= 1, fix"""
    m = A.shape[0]
    c = np.zeros(NV + 1); c[-1] = 1.0
    Aub = np.hstack([-A, -np.ones((m, 1))])
    bnds = [(-1, 1)] * NV + [(None, None)]
    for j, v in fix.items():
        bnds[j] = (v, v)
    Aeq = beq = None
    if eq:
        Aeq = np.array([np.append(a, 0.0) for a, _ in eq]); beq = np.array([b for _, b in eq])
    r = linprog(c, A_ub=Aub, b_ub=np.zeros(m), A_eq=Aeq, b_eq=beq, bounds=bnds, method="highs")
    if r.status != 0:
        return np.nan, None
    return r.fun, r.x[:NV]


def describe(v, tol=0.05):
    if v is None:
        return ""
    idx = np.argsort(-np.abs(v))
    return " ".join("%s%+.2f" % (name(j), v[j]) for j in idx if abs(v[j]) > tol)[:200]


if __name__ == "__main__":
    mats = [branch_matrix(cl[0]) for cl in CLASS_LIST]
    faces = {}
    for j in range(NV):
        for s in (1, -1):
            rec = dict(face=name(j, s), j=j, s=s)
            for kind in ("box", "unb", "kap"):
                vals, argv = [], []
                for (A, aL, rids) in mats:
                    if kind == "box":
                        val, v = lp_growth(A, aL, box=True, fix={j: s})
                    elif kind == "unb":
                        val, v = lp_growth(A, aL, box=False, fix={j: s})
                    else:
                        val, v = lp_kappa(A, fix={j: s})
                    vals.append(val); argv.append(v)
                k = int(np.argmin(vals))
                rec[kind + "_min"] = float(vals[k]); rec[kind + "_max"] = float(np.max(vals))
                rec[kind + "_argclass"] = k
                rec[kind + "_dir"] = describe(argv[k])
                rec[kind + "_vinf"] = float(np.abs(argv[k]).max()) if argv[k] is not None else None
            faces[rec["face"]] = rec
    # collective directions
    blk4 = [VIDX["%d:t" % i] for i in (0, 3, 5, 8)]
    blk3 = [VIDX["%d:t" % i] for i in (0, 3, 8)]
    coll = {}
    for lab, idxs in (("block4_common", blk4), ("block3_common", blk3)):
        for s in (1, -1):
            for box in (True, False):
                vals = []; dirs = []
                for (A, aL, rids) in mats:
                    val, v = lp_growth(A, aL, box=box, fix={j: s for j in idxs})
                    vals.append(val); dirs.append(v)
                k = int(np.argmin(vals))
                coll["%s%s_%s" % (lab, "+" if s > 0 else "-", "box" if box else "unb")] = dict(
                    min=float(vals[k]), max=float(np.max(vals)), dir=describe(dirs[k]))
    # mean-functional faces (mean of block angles = s), boxed and unboxed
    for lab, idxs in (("mean038", blk3), ("mean0358", blk4)):
        a = np.zeros(NV); a[idxs] = 1.0 / len(idxs)
        for s in (1, -1):
            for box in (True, False):
                vals = []; dirs = []
                for (A, aL, rids) in mats:
                    val, v = lp_growth(A, aL, box=box, eq=[(a, s)])
                    vals.append(val); dirs.append(v)
                k = int(np.argmin(vals))
                coll["%s%s_%s" % (lab, "+" if s > 0 else "-", "box" if box else "unb")] = dict(
                    min=float(vals[k]), max=float(np.max(vals)), dir=describe(dirs[k]))
    out = dict(status="FLOAT", n_classes=len(mats), faces=faces, collective=coll,
               cpu_s=time.process_time() - t0)
    json.dump(out, open("../data/spectrum.json", "w"), indent=1)
    order = sorted(faces.values(), key=lambda r: r["box_min"])
    print("%-6s %10s %10s | %10s %8s | %10s   argmin direction (boxed, worst class)" % (
        "face", "m_box_min", "m_box_max", "m_unb_min", "|v|unb", "k_box_min"))
    for r in order:
        print("%-6s %10.6f %10.6f | %10.6f %8.3f | %10.6f   %s" % (
            r["face"], r["box_min"], r["box_max"], r["unb_min"], r["unb_vinf"] or np.nan, r["kap_min"], r["box_dir"]))
    print()
    print("unboxed ordering:")
    for r in sorted(faces.values(), key=lambda r: r["unb_min"])[:20]:
        print("  %-6s m_unb %.6f  |v| %.3f  dir %s" % (r["face"], r["unb_min"], r["unb_vinf"], r["unb_dir"]))
    print()
    for k, v in coll.items():
        print("%-24s min %.6f max %.6f  %s" % (k, v["min"], v["max"], v["dir"]))
    print("cpu %.1fs" % (time.process_time() - t0))
