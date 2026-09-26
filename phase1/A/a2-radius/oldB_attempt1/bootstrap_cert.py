"""(4) Per-certificate bootstrap for chart B (side variable), all 32 first-order classes = 128 raw branches.

CLAIM(delta, eps): every chart-B configuration (z, dL) of any raw branch, satisfying all 48 rows
g_r(z) + aL_r dL >= 0, with |z|_inf = delta <= r_cap, has dL >= eps * delta.

Proof pattern (a2_radius.tex, Thm 3).  Suppose dL < eps delta, |z_a| <= beta_a delta for all a (beta = 1 at
the start).  For a certificate (j, sigma, lam), lam >= 0 rational, A^T lam = -sigma e_j + err:
   sigma z_j <= s_L dL + err.z + lam.R(z) < delta [ eps s_L + sum_k |err_k| beta_k + (delta/2) sum_p lam_p q_p(beta) ]
with s_L = aL.lam >= 0 and q_p(beta) = sum_a Hd beta_a^2 + 2 sum_{a<b} Ho beta_a beta_b (hess_bounds, entrywise
max over the raw branches of the class).  So |z_j| <= beta'_j delta with beta'_j = max_sigma min_lam [...].
Replace beta_j by min(beta_j, beta'_j) (all j simultaneously), repeat.  If finally max_j beta_j < 1 we
contradict |z|_inf = delta.  The map is monotone in delta, so success at delta implies success at every
smaller delta (the Hessian bounds hold on the whole box B(r_cap)).

Integer encoding (exact): beta_a = B_a / 2^40, Ho/Hd = W / 2^48 (from hess_bounds, already rounded up),
lam_p = Lam_p / 2^64, |err_k| <= Ek / 2^64 (arb from the exact K gradients).
Usage:  bootstrap_cert.py scan <class> <delta_num> <delta_den> ...   (float iteration only)
        bootstrap_cert.py cert <delta_num> <delta_den>               (all classes, certificate + exact replay)
"""
import sys, json, time, math
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from classes_B import *

EPS = Fraction(6741, 1000000)        # < c/2, c >= 0.013482034521 (a1, certified)
SB, SW, SL, SE = 40, 48, 64, 64       # scaling exponents


def setup(C):
    rep = C["rep"]; m = len(rep)
    A = np.zeros((m, n)); aL = np.zeros(m)
    for p, sid in enumerate(rep):
        for k, v in GR[sid][0].items():
            A[p, k] = float(enclose(v).mid())
        aL[p] = GR[sid][1]
    Q = []
    for ent in C["Hpos"]:
        ia = np.array([a for (a, b) in ent]); ib = np.array([b for (a, b) in ent])
        w = np.array([float(bd) * (1.0 if a == b else 2.0) for (a, b), bd in ent.items()])
        Q.append((ia, ib, w))
    return A, aL, Q


def qvec(Q, beta):
    return np.array([np.sum(w * beta[ia] * beta[ib]) for (ia, ib, w) in Q])


def lp(A, aL, qv, j, sg, eps, delta):
    m = A.shape[0]
    c = eps * aL + (delta / 2.0) * qv
    beq = np.zeros(n); beq[j] = -sg
    res = linprog(c, A_eq=A.T, b_eq=beq, bounds=[(0, None)] * m, method="highs")
    assert res.status == 0, res.message
    return np.maximum(res.x, 0.0), res.fun


def float_iterate(C, delta, eps, maxit=60, keep=True, verbose=False):
    A, aL, Q = setup(C)
    beta = np.ones(n)
    hist = []
    for it in range(maxit):
        qv = qvec(Q, beta)
        new = beta.copy(); lams = {}
        for j in range(n):
            vals = []
            for sg in (1, -1):
                x, f = lp(A, aL, qv, j, sg, eps, delta)
                if keep:
                    lams[(j, sg)] = x
                vals.append(f)
            new[j] = min(beta[j], max(vals))
        hist.append(lams)
        d = np.max(np.abs(new - beta))
        beta = new
        if verbose:
            print("   it %2d  max beta %.6f  (argmax %s)" % (it, beta.max(), vname(VAR[int(beta.argmax())])), flush=True)
        if d < 1e-10:
            break
    return beta, hist, (A, aL, Q)


# ---------------- exact certificate ----------------
_ENC = {}


def grad_enc(sid):
    if sid not in _ENC:
        _ENC[sid] = {k: enclose(v) for k, v in GR[sid][0].items()}
    return _ENC[sid]


def lam_int(x):
    """float lam >= 0 -> integer Lam with lam = Lam / 2^64 (rounded to nearest; any lam >= 0 is admissible)"""
    return [int(round(v * 2 ** SL)) if v > 1e-14 else 0 for v in x]


def err_bounds(rep, Lam, j, sg):
    """integers Ek with |(A^T lam + sigma e_j)_k| <= Ek / 2^64 (arb from exact K gradients)"""
    old = ctx.prec; ctx.prec = 256
    acc = [arb(0) for _ in range(n)]
    for p, sid in enumerate(rep):
        if Lam[p] == 0:
            continue
        lp_ = arb(fmpq(Lam[p], 2 ** SL))
        for k, e in grad_enc(sid).items():
            acc[k] = acc[k] + lp_ * e
    acc[j] = acc[j] + sg
    out = [int(math.ceil(float(q_up(arb(a.abs_upper()), 80) * 2 ** SE))) + 1 for a in acc]
    ctx.prec = old
    return out


def int_H(C):
    """per position: list of (a, b, W) with weight W/2^48 = Hd (a==b) or 2*Ho (a<b), exact integers"""
    out = []
    for ent in C["Hpos"]:
        lst = []
        for (a, b), bd in ent.items():
            w = bd * (1 if a == b else 2)
            W = w * 2 ** SW
            assert W.denominator == 1, "Hessian bound not on the 2^-48 grid"
            lst.append((a, b, int(W)))
        out.append(lst)
    return out


def replay(IH, aLint, certs, delta, eps, maxsweep=400):
    """exact integer replay; certs[(j,sg)] = list of (Lam list, s_L int (=sum Lam over L rows), Ek list).
    returns (success, final B list, sweeps)"""
    B = [2 ** SB] * n
    Dn, Dd = delta.numerator, delta.denominator
    En, Ed = eps.numerator, eps.denominator
    for sweep in range(maxsweep):
        QP = [sum(W * B[a] * B[b] for (a, b, W) in lst) for lst in IH]     # q_p = QP / 2^(48+80)
        newB = list(B)
        for j in range(n):
            worst = None
            for sg in (1, -1):
                best = None
                for Lam, sL, Ek in certs[(j, sg)]:
                    t1 = Fraction(En * sL, Ed * 2 ** SL)
                    t2 = Fraction(sum(e * b for e, b in zip(Ek, B)), 2 ** (SE + SB))
                    t3 = Fraction(Dn * sum(l * q for l, q in zip(Lam, QP) if l), 2 * Dd * 2 ** (SL + SW + 2 * SB))
                    v = t1 + t2 + t3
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


def certify(delta, eps, keep_sweeps=(0, 1, 2, 3, -2, -1), verbose=True):
    HB, classes = build()
    t0 = time.time()
    out = dict(chart="B", eps=fstr(eps), delta=fstr(delta), r_cap=HB["r_cap"],
               hess_bounds_sha256=sha256_file("hess_bounds.json"), scaling=dict(beta=SB, W=SW, lam=SL, err=SE),
               classes=[])
    ok_all = True
    for ci, C in enumerate(classes):
        beta, hist, (A, aL, Q) = float_iterate(C, float(delta), float(eps))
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
        succ, B, sweeps = replay(IH, aLint, certs, delta, eps)
        ok_all &= succ
        cent = dict(index=ci, members=C["members"], rows=rep, float_max_beta=float(beta.max()),
                    exact_success=succ, exact_max_beta=fstr(Fraction(max(B), 2 ** SB)), sweeps=sweeps,
                    certs=[dict(j=j, sg=sg, lams=[dict(Lam={str(p): str(l) for p, l in enumerate(Lam) if l}, sL=str(sL))
                                                  for (Lam, sL, Ek) in certs[(j, sg)]]) for (j, sg) in sorted(certs)])
        out["classes"].append(cent)
        if verbose:
            print("class %2d: float max beta %.6f  exact replay %s max beta %.6f (%d sweeps, %d lam)  %.0fs" % (
                ci, beta.max(), succ, max(B) / 2 ** SB, sweeps, sum(len(v) for v in certs.values()), time.time() - t0), flush=True)
    out["all_success"] = ok_all
    return out


if __name__ == "__main__":
    if sys.argv[1] == "scan":
        HB, classes = build()
        ci = int(sys.argv[2])
        ds = sys.argv[3:]
        for a in range(0, len(ds), 2):
            delta = Fraction(int(ds[a]), int(ds[a + 1]))
            t0 = time.time()
            beta, hist, _ = float_iterate(classes[ci], float(delta), float(EPS), keep=False)
            print("class %d delta %.5f: max beta %.6f (%s) its %d  %.0fs" % (ci, float(delta), beta.max(), vname(VAR[int(beta.argmax())]),
                                                                        len(hist), time.time() - t0), flush=True)
    elif sys.argv[1] == "cert":
        delta = Fraction(int(sys.argv[2]), int(sys.argv[3]))
        out = certify(delta, EPS)
        blob = json.dumps(out).encode()
        fn = "bootstrap_B.json"
        open(fn, "wb").write(blob)
        print("%s all_success=%s sha256 %s" % (fn, out["all_success"], hashlib.sha256(blob).hexdigest()))
