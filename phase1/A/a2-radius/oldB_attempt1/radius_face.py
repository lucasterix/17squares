"""(1)+(3) Face-LP radius (BC-240 style) and side-growth constants for chart B, all 128 branches (32 classes).

Notation: class b (first-order class of raw branches), rows r = 1..48 with exact gradients a_r in K^39,
side flag aL_r in {0,1}; Khat_r = max over the raw branches of the class of K_r (hess_bounds.json) for the
row(s) with that gradient.  Face F = (i, sigma) = {w : w_i = sigma, |w|_inf <= 1}.

FIXED SIDE (L = U).  For y >= 0 (rational) put z = A^T y (exact in K) and
   E_F(y) = -sigma z_i - sum_{k != i} |z_k|    (exact signs of z_k)
If z != 0 is chart-feasible, delta = |z|_inf <= r_cap and z/delta in F, then
   E_F(y) delta <= y.(-A z) <= y.R(z) <= (delta^2/2) y.Khat,   so   delta >= 2 E_F(y) / (y.Khat).
We choose y by the LP  max E_F(y)  s.t.  y.Khat = 1  (float), round, renormalise exactly: rho_F = 2 E_F(y).
rho_fixed = min(r_cap, min_F rho_F) (rounded down).

SIDE GROWTH (L = U + dL, rows g_r(z) + aL_r dL >= 0).  With a1's certificates y (aL.y = 1, type C):
   dL >= E_F delta - (y.Khat/2) delta^2   on face F;   type-F (Farkas, y = 0 on L rows, sum y = 1) faces are
   infeasible for 0 < delta < 2 E_F/(y.Khat) for EVERY dL.
Output radius_face.json.
"""
import sys, json, time
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from a2common import *

t_start = time.time()
HB = json.load(open("hess_bounds.json"))
R_CAP = Fraction(HB["r_cap"])
Kr = {sid: Fraction(v["K"]) for sid, v in HB["rows"].items()}
MOD = json.load(open(A1 + "/moduli_B.json"))
ch = CH.chart_def("B")
VAR = ch["var"]; VIDX = {v: k for k, v in enumerate(VAR)}; n = len(VAR)
SPEC = {}
raw = []
for sel, rows in CH.selections(ch):
    raw.append([CH.spec_str(s) for s in rows])
    for s in rows:
        SPEC[CH.spec_str(s)] = s
GR = {}
for sid, s in SPEC.items():
    g, dL = CH.row_grad(s)
    GR[sid] = ({VIDX[kk]: v for kk, v in g.items()}, dL)


def sig(sid):
    g, dL = GR[sid]
    return (dL,) + tuple(sorted((k, str(v.p)) for k, v in g.items()))


def align(rep, mem):
    """position-wise matching of member rows to representative rows by exact gradient"""
    pool = {}
    for sid in mem:
        pool.setdefault(sig(sid), []).append(sid)
    out = []
    for sid in rep:
        out.append(pool[sig(sid)].pop())
    assert all(len(v) == 0 for v in pool.values())
    return out


classes = []
covered = set()
for br in MOD["branches"]:
    rep = br["rows"]
    key = sorted(sig(s) for s in rep)
    mem = [bi for bi, rows in enumerate(raw) if sorted(sig(s) for s in rows) == key]
    al = [align(rep, raw[bi]) for bi in mem]
    Kpos = [max(Kr[a[p]] for a in al) for p in range(len(rep))]
    classes.append(dict(rep=rep, members=mem, Kpos=Kpos, modK=br["K"], modC=br["C"]))
    covered.update(mem)
assert len(covered) == 128 and sum(len(c["members"]) for c in classes) == 128, "class cover"
print("classes: %d, raw branches covered: %d" % (len(classes), len(covered)), flush=True)


def exact_E(rep, y, i, sg):
    """y: list of Fraction (len m).  returns (E in K, z list)"""
    z = [ZERO] * n
    for sid, yr in zip(rep, y):
        if yr == 0:
            continue
        g, _ = GR[sid]
        fy = fmpq(yr.numerator, yr.denominator)
        for k, v in g.items():
            z[k] = z[k] + v * fy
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


def lp_fixed(A, Kf, i, sg):
    m = A.shape[0]
    others = [k for k in range(n) if k != i]
    nv = m + len(others)
    c = np.zeros(nv); c[:m] = sg * A[:, i]; c[m:] = 1.0
    rows = []
    for a, k in enumerate(others):
        r1 = np.zeros(nv); r1[:m] = A[:, k]; r1[m + a] = -1; rows.append(r1)
        r2 = np.zeros(nv); r2[:m] = -A[:, k]; r2[m + a] = -1; rows.append(r2)
    Aeq = np.zeros((1, nv)); Aeq[0, :m] = Kf
    res = linprog(c, A_ub=np.array(rows), b_ub=np.zeros(len(rows)), A_eq=Aeq, b_eq=[1.0],
                  bounds=[(0, None)] * nv, method="highs")
    assert res.status == 0, res.message
    return res.x[:m], -res.fun


out = dict(chart="B", r_cap=fstr(R_CAP), hess_bounds_sha256=sha256_file("hess_bounds.json"),
           moduli_B_sha256=sha256_file(A1 + "/moduli_B.json"), classes=[])
glob = dict(rho_fixed=None, rho_fixed_a1y=None, cprime=None, Kprime=None, rho_farkas=None)


def upd(key, val, where, smaller=True):
    if glob[key] is None or (val < glob[key][0] if smaller else val > glob[key][0]):
        glob[key] = (val, where)


for ci, C in enumerate(classes):
    rep = C["rep"]; m = len(rep)
    A = np.zeros((m, n))
    for a, sid in enumerate(rep):
        for k, v in GR[sid][0].items():
            A[a, k] = float(enclose(v).mid())
    Kf = np.array([float(x) for x in C["Kpos"]])
    cent = dict(index=ci, members=C["members"], rows=rep, Kpos=[fstr(x) for x in C["Kpos"]], fixed=[], a1K=[], a1C=[])
    for i in range(n):
        for sg in (1, -1):
            face = "%s%d%s" % (VAR[i][1], VAR[i][0], "+" if sg > 0 else "-")
            # (a) own LP with remainder weights
            yf, lpval = lp_fixed(A, Kf, i, sg)
            yq = [Fraction(float(v)).limit_denominator(2 ** 30) if v > 1e-12 else Fraction(0) for v in yf]
            yK = sum(q * k for q, k in zip(yq, C["Kpos"]))
            yq = [q / yK for q in yq]                     # exact normalisation y.Khat = 1
            E = exact_E(rep, yq, i, sg)
            Elo = q_low(enclose(E), 80)
            rho = 2 * Elo
            cent["fixed"].append(dict(face=[i, sg], y={str(r): fstr(q) for r, q in enumerate(yq) if q != 0},
                                      E_lower=fstr(Elo), rho_F=fstr(rho), rho_float=float(rho), lp=2 * lpval))
            upd("rho_fixed", rho, (ci, face))
            # (b) a1's K-type y (normalised sum y = 1): rho = 2 E / (y.Khat)
            e = [x for x in C["modK"] if x["face"] == [i, sg]][0]
            y1 = [Fraction(0)] * m
            for rr, s in e["y"].items():
                y1[int(rr)] = Fraction(s)
            E1_ = exact_E(rep, y1, i, sg)
            E1lo = q_low(enclose(E1_), 80)
            yK1 = sum(q * k for q, k in zip(y1, C["Kpos"]))
            rho1 = 2 * E1lo / yK1
            cent["a1K"].append(dict(face=[i, sg], E_lower=fstr(E1lo), yK=fstr(yK1), rho_F=float(rho1)))
            upd("rho_fixed_a1y", rho1, (ci, face))
            # (c) a1's C-type / F-type y: side growth
            e = [x for x in C["modC"] if x["face"] == [i, sg]][0]
            y2 = [Fraction(0)] * m
            for rr, s in e["y"].items():
                y2[int(rr)] = Fraction(s)
            E2 = exact_E(rep, y2, i, sg)
            E2lo = q_low(enclose(E2), 80)
            yK2 = sum(q * k for q, k in zip(y2, C["Kpos"]))
            aLy = sum(q for q, sid in zip(y2, rep) if GR[sid][1])
            ent = dict(face=[i, sg], type=e["type"], E_lower=fstr(E2lo), yK=fstr(yK2), aL_y=fstr(aLy))
            if e["type"] == "C":
                assert aLy == 1
                upd("cprime", E2lo, (ci, face))
                upd("Kprime", yK2 / 2, (ci, face), smaller=False)
            else:
                assert e["type"] == "F" and aLy == 0 and sum(y2) == 1 and E2lo > 0
                rf = 2 * E2lo / yK2
                ent["rho_F"] = float(rf)
                upd("rho_farkas", rf, (ci, face))
            cent["a1C"].append(ent)
    out["classes"].append(cent)
    print("class %2d (%d raw)  rho_fixed(own y) >= %.6e  [a1 y: %.6e]  c' >= %.9f  K' <= %.4f  rho_farkas %.4e  %.0fs" % (
        ci, len(C["members"]), glob["rho_fixed"][0], glob["rho_fixed_a1y"][0], glob["cprime"][0], glob["Kprime"][0],
        glob["rho_farkas"][0] if glob["rho_farkas"] else -1, time.time() - t_start), flush=True)

rf = min(R_CAP, glob["rho_fixed"][0])
out["summary"] = dict(
    rho_fixed_min_face=[fstr(glob["rho_fixed"][0]), float(glob["rho_fixed"][0]), glob["rho_fixed"][1]],
    rho_fixed_with_a1_y=[float(glob["rho_fixed_a1y"][0]), glob["rho_fixed_a1y"][1]],
    rho_fixed_certified=fstr(rf),
    side_growth_cprime=[fstr(glob["cprime"][0]), float(glob["cprime"][0]), glob["cprime"][1]],
    side_growth_Kprime=[fstr(glob["Kprime"][0]), float(glob["Kprime"][0]), glob["Kprime"][1]],
    farkas_rho=[fstr(glob["rho_farkas"][0]), float(glob["rho_farkas"][0]), glob["rho_farkas"][1]] if glob["rho_farkas"] else None,
)
blob = json.dumps(out).encode()
open("radius_face.json", "wb").write(blob)
print(json.dumps(out["summary"], indent=1))
print("radius_face.json sha256 %s  time %.1fs" % (hashlib.sha256(blob).hexdigest(), time.time() - t_start))
