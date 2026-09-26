"""(3) Per-coordinate bootstrap for chart B' (side variable dL; L = U + dL), all 32 first-order classes = 128
raw branches.

CLAIM(delta_max, eps): for every raw branch and every (z, dL) satisfying all 47 rows g_p(z) + aL_p dL >= 0
with 0 < |z|_inf =: delta <= delta_max (<= r_cap of the Hessian bounds):  dL > eps * delta.
  eps = 0      : fixed-side isolation: no chart-feasible z with 0 < |z|_inf <= delta_max at L <= U.
  eps = c/2    : side growth L - U > (c/2) |z|_inf.

Proof (a2_radius_Bp.tex, Thm 3).  Suppose dL <= eps delta and |z_a| <= beta_a delta for all a (beta = 1 at the
start).  For a certificate (j, sigma, lam), lam >= 0 rational, err := A^T lam + sigma e_j (exact in K):
   0 <= sum_p lam_p (g_p(z) + aL_p dL) = -sigma z_j + err.z + lam.R(z) + s_L dL,    s_L = aL.lam >= 0,
so  sigma z_j / delta <= eps s_L + sum_k |err_k| beta_k + (delta/2) sum_p lam_p q_p(beta),
q_p(beta) = sum_a Hd beta_a^2 + 2 sum_{a<b} Ho beta_a beta_b (hess_bounds; entrywise max over the raw branches
of the class).  Hence |z_j| <= beta'_j delta, beta'_j = max_sigma min_lam [...]; replace beta_j by
min(beta_j, beta'_j) (Jacobi sweep), repeat.  If finally max_j beta_j < 1 this contradicts |z|_inf = delta.
Every term is nondecreasing in delta and in beta, so the replay at delta_max dominates the replay at every
smaller delta: success at delta_max proves the claim for all delta in (0, delta_max].

Integer encoding (exact replay): beta_a = B_a / 2^40, weights W / 2^48 (Hd, or 2 Ho; from hess_bounds, already
rounded up), lam_p = Lam_p / 2^64, |err_k| <= Ek / 2^64 (arb enclosure of the exact K gradients, rounded up).
Usage:  bootstrap.py scan <hess.json> <eps_num> <eps_den> <class|all> <d_num> <d_den> ...  (float only)
        bootstrap.py cert <hess.json> <eps_num> <eps_den> <d_num> <d_den> [classes]       (cert + exact replay)
"""
import sys, json, time, math
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from a2common import *

SB, SW, SL, SE = 40, 48, 64, 64       # scaling exponents
import os as _os
# optional robustness margin: every Hessian bound is multiplied by HINF (>= 1) in the float iteration AND in the exact
# replay (inflated upper bounds are still upper bounds); a certificate that replays with HINF > 1 has slack against
# any other valid Hessian bounds that are at most HINF times the producer's.
HINF = Fraction(_os.environ.get("A2_HINFLATE", "1"))
assert HINF >= 1
n = NV


def setup(C):
    rep = C["rep"]; m = len(rep)
    A = np.zeros((m, n)); aL = np.zeros(m)
    for p, sid in enumerate(rep):
        for k, v in GR[sid][0].items():
            A[p, k] = float(enclose(v).mid())
        aL[p] = GR[sid][1]
    Q = []
    for ent in C["Hpos"]:
        ia = np.array([a for (a, b) in ent], dtype=int); ib = np.array([b for (a, b) in ent], dtype=int)
        w = np.array([float(bd * HINF) * (1.0 if a == b else 2.0) for (a, b), bd in ent.items()])
        Q.append((ia, ib, w))
    return A, aL, Q


def qvec(Q, beta):
    return np.array([np.sum(w * beta[ia] * beta[ib]) if len(w) else 0.0 for (ia, ib, w) in Q])


def lp(A, aL, qv, beta, j, sg, eps, delta):
    """min_{lam>=0,u>=0} eps aL.lam + delta/2 q.lam + beta.u  s.t.  -u <= A^T lam + sg e_j <= u"""
    m = A.shape[0]
    c = np.concatenate([eps * aL + (delta / 2.0) * qv, beta])
    AT = A.T
    I = np.eye(n)
    # A^T lam - u <= -sg e_j ;  -A^T lam - u <= sg e_j
    Aub = np.block([[AT, -I], [-AT, -I]])
    b = np.zeros(2 * n); b[j] = -sg; b[n + j] = sg
    res = linprog(c, A_ub=Aub, b_ub=b, bounds=[(0, None)] * (m + n), method="highs")
    assert res.status == 0, res.message
    return np.maximum(res.x[:m], 0.0), res.fun


import os
STALL = float(os.environ.get("A2_STALL", "1e-5"))


def float_iterate(C, delta, eps, maxit=400, keep=True, tol=1e-9, stall=None):
    stall = STALL if stall is None else stall
    A, aL, Q = setup(C)
    beta = np.ones(n)
    hist = []
    for it in range(maxit):
        qv = qvec(Q, beta)
        new = beta.copy(); lams = {}
        for j in range(n):
            vals = []
            for sg in (1, -1):
                x, f = lp(A, aL, qv, beta, j, sg, eps, delta)
                if keep:
                    lams[(j, sg)] = x
                vals.append(f)
            new[j] = min(beta[j], max(vals))
        hist.append(lams)
        d = np.max(np.abs(new - beta))
        beta = new
        if d < tol or (beta.max() >= 1.0 - 1e-12 and it > 30 and d < stall):
            break
    return beta, hist, (A, aL, Q)


# ---------------- exact certificate ----------------
_ENC = {}


def grad_enc(sid):
    if sid not in _ENC:
        _ENC[sid] = {k: enclose(v) for k, v in GR[sid][0].items()}
    return _ENC[sid]


def lam_int(x):
    """float lam >= 0 -> integer Lam, lam = Lam / 2^64 (any lam >= 0 is admissible; exact err is recomputed)"""
    return [int(round(v * 2 ** SL)) if v > 1e-15 else 0 for v in x]


def err_bounds(rep, Lam, j, sg):
    """integers Ek with |(A^T lam + sigma e_j)_k| <= Ek / 2^64 (arb from exact K gradients, rounded up)"""
    old = ctx.prec; ctx.prec = 256
    acc = [arb(0) for _ in range(n)]
    for p, sid in enumerate(rep):
        if Lam[p] == 0:
            continue
        lp_ = arb(fmpq(Lam[p], 2 ** SL))
        for k, e in grad_enc(sid).items():
            acc[k] = acc[k] + lp_ * e
    acc[j] = acc[j] + sg
    out = [int(math.ceil(q_up(arb(a.abs_upper()), 80) * 2 ** SE)) + 1 for a in acc]
    ctx.prec = old
    return out


def int_H(C):
    """per position: list of (a, b, W) with weight W/2^48 = Hd (a==b) or 2*Ho (a<b), exact integers"""
    out = []
    for ent in C["Hpos"]:
        lst = []
        for (a, b), bd in ent.items():
            w = bd * HINF * (1 if a == b else 2)
            W = w * 2 ** SW
            Wi = -((-W.numerator) // W.denominator)          # ceil (exact when HINF = 1)
            assert HINF != 1 or W.denominator == 1, "Hessian bound not on the 2^-48 grid"
            if Wi:
                lst.append((a, b, int(Wi)))
        out.append(lst)
    return out


def replay(IH, certs, delta, eps, maxsweep=2000):
    """exact integer replay; certs[(j,sg)] = list of (Lam list, s_L int (= sum Lam over L rows), Ek list).
    returns (success, final B list, sweeps)"""
    B = [2 ** SB] * n
    Dn, Dd = delta.numerator, delta.denominator
    En, Ed = eps.numerator, eps.denominator
    sweep = 0
    for sweep in range(1, maxsweep + 1):
        QP = [sum(W * B[a] * B[b] for (a, b, W) in lst) for lst in IH]     # q_p = QP / 2^(48+80)
        newB = list(B)
        for j in range(n):
            worst = None
            for sg in (1, -1):
                best = None
                for Lam, sL, Ek in certs[(j, sg)]:
                    # value * 2^(SL+SW+2SB) * 2 * Ed * Dd  as one integer fraction
                    num = (2 * Dd * En * sL * 2 ** (SW + 2 * SB)
                           + 2 * Ed * Dd * sum(e * b for e, b in zip(Ek, B)) * 2 ** (SL - SE + SW + SB)
                           + Ed * Dn * sum(l * q for l, q in zip(Lam, QP) if l))
                    v = Fraction(num, 2 * Ed * Dd * 2 ** (SL + SW + 2 * SB))
                    if best is None or v < best:
                        best = v
                if worst is None or best > worst:
                    worst = best
            ub = -((-worst.numerator * 2 ** SB) // worst.denominator)   # ceil(worst * 2^40)
            newB[j] = min(B[j], ub)
        if newB == B:
            break
        B = newB
    return max(B) < 2 ** SB, B, sweep


KEEP_ALL = False


def certify_class(C, delta, eps, keep_sweeps=(0, 1, 2, 3, 5, 8, 12, -3, -2, -1)):
    beta, hist, (A, aL, Q) = float_iterate(C, float(delta), float(eps))
    if KEEP_ALL:
        keep_sweeps = tuple(range(len(hist)))
    idx = sorted({(k if k >= 0 else len(hist) + k) for k in keep_sweeps if -len(hist) <= k < len(hist)})
    certs = {}
    rep = C["rep"]
    aLint = [int(GR[sid][1]) for sid in rep]
    for j in range(n):
        for sg in (1, -1):
            lst = []
            seen = set()
            for h in idx:
                Lam = lam_int(hist[h][(j, sg)])
                key = tuple(Lam)
                if key in seen:
                    continue
                seen.add(key)
                sL = sum(l for l, a in zip(Lam, aLint) if a)
                Ek = err_bounds(rep, Lam, j, sg)
                lst.append((Lam, sL, Ek))
            certs[(j, sg)] = lst
    IH = int_H(C)
    succ, B, sweeps = replay(IH, certs, delta, eps)
    return beta, succ, B, sweeps, certs


if __name__ == "__main__":
    mode = sys.argv[1]
    HPATH = sys.argv[2]
    eps = Fraction(int(sys.argv[3]), int(sys.argv[4]))
    HB, classes = build_classes(HPATH, need_moduli=False)
    rcap = Fraction(HB["r_cap"])
    if mode == "scan":
        cs = sys.argv[5]
        cl = range(len(classes)) if cs == "all" else [int(x) for x in cs.split(",")]
        ds = sys.argv[6:]
        for a in range(0, len(ds), 2):
            delta = Fraction(int(ds[a]), int(ds[a + 1]))
            assert delta <= rcap
            for ci in cl:
                t0 = time.time()
                beta, hist, _ = float_iterate(classes[ci], float(delta), float(eps), keep=False)
                print("eps %.6g class %2d delta %.5f: max beta %.6f (%s) its %d  %.0fs" % (
                    float(eps), ci, float(delta), beta.max(), vname(VAR[int(beta.argmax())]), len(hist), time.time() - t0), flush=True)
    elif mode in ("cert", "certall"):
        KEEP_ALL = (mode == "certall")
        delta = Fraction(int(sys.argv[5]), int(sys.argv[6]))
        assert delta <= rcap
        cl = list(range(len(classes))) if len(sys.argv) <= 7 else [int(x) for x in sys.argv[7].split(",")]
        t0 = time.time()
        out = dict(chart=CHART, eps=fstr(eps), delta_max=fstr(delta), r_cap=HB["r_cap"], hess_bounds=HPATH, keep_all_sweeps=KEEP_ALL,
                   hess_inflation=fstr(HINF),
                   hess_bounds_sha256=sha256_file(HPATH), scaling=dict(beta=SB, W=SW, lam=SL, err=SE), classes=[])
        ok_all = True
        for ci in cl:
            C = classes[ci]
            beta, succ, B, sweeps, certs = certify_class(C, delta, eps)
            ok_all &= succ
            out["classes"].append(dict(
                index=ci, members=C["members"], rows=C["rep"],
                member_rows=C["aligned"], float_max_beta=float(beta.max()),
                exact_success=succ, exact_B=[str(b) for b in B], exact_max_beta=float(Fraction(max(B), 2 ** SB)),
                sweeps=sweeps,
                certs=[dict(j=j, sg=sg, lams=[dict(Lam={str(p): str(l) for p, l in enumerate(Lam) if l}, sL=str(sL),
                                                  Ek=[str(e) for e in Ek])
                                             for (Lam, sL, Ek) in certs[(j, sg)]]) for (j, sg) in sorted(certs)]))
            print("class %2d: float max beta %.6f  exact replay %s max beta %.6f (%d sweeps, %d lam)  %.0fs" % (
                ci, beta.max(), succ, max(B) / 2 ** SB, sweeps, sum(len(v) for v in certs.values()), time.time() - t0), flush=True)
        out["all_success"] = ok_all
        out["classes_certified"] = cl
        blob = json.dumps(out).encode()
        tag = "eps%s_%s_d%d_%d" % (sys.argv[3], sys.argv[4], delta.numerator, delta.denominator)
        if HINF != 1:
            tag += "_hinf%d_%d" % (HINF.numerator, HINF.denominator)
        if len(sys.argv) > 7:
            tag += "_c" + sys.argv[7].replace(",", "-")
        fn = "bootstrap_%s.json" % tag
        open(fn, "wb").write(blob)
        print("%s all_success=%s sha256 %s  %.0fs" % (fn, out["all_success"], hashlib.sha256(blob).hexdigest(), time.time() - t0))
