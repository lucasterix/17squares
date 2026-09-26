"""Exact lower bounds for the first-order moduli of chart B' (midpoint shelf row), all 32 first-order classes.
(Adapted from a1-exact-cones/moduli_exact.py, A1; algorithm unchanged, chart changed to 'Bp'.)

(K) fixed-side face-LP modulus (BC-240):  kappa_b = min_{|w|_inf = 1} max_j -(A_b w)_j.
(C) side-growth modulus: for first-order motions (v, dL) with A_b v + a_L dL >= 0:  dL >= c_b |v|_inf.

Dual certificate per face F = {w_i = sigma, |w|_inf <= 1}: rational y >= 0 with
   (K) sum_j y_j = 1,   (C) a_L . y = 1,
then for every w in F:  max_j -(A w)_j >= -y.(A w)  resp.  dL >= -y.(A v),  and
   min_{w in F} -(A^T y).w = -sigma z_i - sum_{k != i} |z_k| =: E_F,   z = A^T y in K^n (exact),
|z_k| evaluated with the EXACT sign of z_k.  Hence kappa_b >= min_F E_F (resp. c_b >= min_F E_F).
Writes moduli_Bprime.json."""
import sys, json, time, hashlib
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from flint import fmpq
from kfield import *
from chart import *
import cones as CN

ch = chart_def("Bp"); VAR = ch["var"]; VIDX = {v: n for n, v in enumerate(VAR)}; n = len(VAR)
CN.VAR, CN.VIDX, CN.NVAR = VAR, VIDX, n
groups = {}
for sel, rows in selections(ch):
    groups.setdefault(CN.key_of(rows), []).append(rows)
t_start = time.time()


def dual_lp(A, aL, i, sg, kind):
    """maximize -sg*z_i - sum_{k!=i} t_k,  z = A^T y,  t_k >= |z_k|,  y >= 0, norm(y) = 1
    kind K: sum y = 1;  C: aL.y = 1;  F (Farkas, face infeasible for every dL): sum y = 1 and y = 0 on L-rows"""
    m = A.shape[0]
    others = [k for k in range(n) if k != i]
    nv = m + len(others)
    c = np.zeros(nv)
    c[:m] = sg * A[:, i]                  # minimize sg*z_i + sum t
    c[m:] = 1.0
    rows = []; rhs = []
    for a, k in enumerate(others):
        r1 = np.zeros(nv); r1[:m] = A[:, k]; r1[m + a] = -1; rows.append(r1); rhs.append(0)   # z_k - t_k <= 0
        r2 = np.zeros(nv); r2[:m] = -A[:, k]; r2[m + a] = -1; rows.append(r2); rhs.append(0)  # -z_k - t_k <= 0
    Aeq = np.zeros((1, nv)); Aeq[0, :m] = aL if kind == "C" else 1.0
    yb = [(0, 0) if (kind == "F" and aL[r]) else (0, None) for r in range(m)]
    res = linprog(c, A_ub=np.array(rows), b_ub=np.array(rhs), A_eq=Aeq, b_eq=[1.0],
                  bounds=yb + [(0, None)] * len(others), method="highs")
    return res


def exact_bound(rows, y, i, sg):
    z = [ZERO] * n
    for r, yr in zip(rows, y):
        if yr == 0:
            continue
        g, _ = row_grad(r)
        for kk, v in g.items():
            z[VIDX[kk]] = z[VIDX[kk]] + v * yr
    E = z[i] * (-sg)
    for k in range(n):
        if k == i:
            continue
        s_ = sign(z[k])
        if s_ > 0:
            E = E - z[k]
        elif s_ < 0:
            E = E + z[k]
    return E


out = dict(chart="Bp", n_distinct=len(groups), faces_per_branch=2 * n, branches=[])
glob = {"K": None, "C": None}
for bi, (key, mem) in enumerate(groups.items()):
    rows = mem[0]
    m = len(rows)
    A = np.zeros((m, n)); aL = np.zeros(m)
    for a, r in enumerate(rows):
        g, dL = row_grad(r)
        for kk, v in g.items():
            A[a, VIDX[kk]] = fl(v)
        aL[a] = dL
    br = dict(index=bi, rows=[spec_str(r) for r in rows], K=[], C=[])
    for kind in ("K", "C"):
        worst = None
        for i in range(n):
            for sg in (1, -1):
                res = dual_lp(A, aL, i, sg, kind)
                ftype = kind
                if kind == "C" and res.status == 3:
                    # dual unbounded <=> face infeasible for every dL: Farkas certificate on non-L rows
                    res = dual_lp(A, aL, i, sg, "F"); ftype = "F"
                assert res.status == 0, (kind, i, sg, res.message)
                y = res.x[:m]
                yq = [Fraction(float(v)).limit_denominator(2 ** 32) if v > 1e-13 else Fraction(0) for v in y]
                if ftype == "F":
                    yq = [q if not aL[r] else Fraction(0) for r, q in enumerate(yq)]
                norm = sum(yq) if ftype in ("K", "F") else sum(q for q, l in zip(yq, aL) if l)
                yq = [q / norm for q in yq]
                yK = [fmpq(q.numerator, q.denominator) for q in yq]
                E = exact_bound(rows, yK, i, sg)
                lo = enclose(E).lower()
                lo_f = float(lo)
                ent = dict(face=[i, sg], type=ftype, y={str(r): str(q) for r, q in enumerate(yq) if q != 0},
                           E_lower=lo_f, lp_value=float(-res.fun))
                br[kind].append(ent)
                if ftype == "F":
                    assert lo_f > 0, ("Farkas certificate not positive", i, sg)
                    continue          # face infeasible: contributes +infinity
                if worst is None or lo_f < worst[0]:
                    worst = (lo_f, "%s%d%s" % (VAR[i][1], VAR[i][0], "+" if sg > 0 else "-"), float(-res.fun))
        br[kind + "_min"] = worst
        glob[kind] = worst if glob[kind] is None or worst[0] < glob[kind][0] else glob[kind]
    out["branches"].append(br)
    print("branch %2d  kappa_b >= %.9e (%s, LP %.9e)   c_b >= %.9e (%s, LP %.9e)   %.1fs" % (
        bi, br["K_min"][0], br["K_min"][1], br["K_min"][2], br["C_min"][0], br["C_min"][1], br["C_min"][2],
        time.time() - t_start), flush=True)
out["kappa_Bprime_lower"] = glob["K"]; out["c_Bprime_lower"] = glob["C"]
blob = json.dumps(out).encode()
open("moduli_Bprime.json", "wb").write(blob)
print("kappa_Bprime >=", glob["K"], " c_Bprime >=", glob["C"], " sha256", hashlib.sha256(blob).hexdigest(), "time %.1fs" % (time.time() - t_start))
