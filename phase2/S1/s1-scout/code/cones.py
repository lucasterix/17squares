"""(4) Exact zero-cone certificates for every branch of a reduced chart (default: chart B).
For each derivative-distinct linearisation A_b (rows = exact gradients at E1 in K, side fixed):
  - float LP: max tau s.t. A_b^T lam = 0, a_L^T lam = 1, lam >= tau      (a_L = side column)
  - choose 'basic' rows B (|B| = #vars) by pivoted QR, round lam_N to exact binary rationals,
    solve A_B^T lam_B = -A_N^T lam_N EXACTLY over K (sparse Gauss, every pivot a nonzero K-element
    => A_B nonsingular => rank A_b = #vars)
  - verify A_b^T lam = 0 exactly in K, certify every lam_r > 0 by arb enclosure on an isolating interval.
Writes certs_Bprime.json for chart Bp (certs_<chart>.json otherwise).  Usage: cones.py [Bp|B|...]
Adapted from a1-exact-cones/cones.py (A1) for chart B' (single midpoint shelf row); algorithm unchanged."""
import sys, json, time, hashlib
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from scipy.linalg import qr
from flint import fmpq
from kfield import *
from chart import *

CH = sys.argv[1] if len(sys.argv) > 1 else "Bp"
ch = chart_def(CH)
VAR = ch["var"]; VIDX = {v: n for n, v in enumerate(VAR)}; NVAR = len(VAR)
t_start = time.time()

GRAD = {}


def grad(spec):
    if spec not in GRAD:
        GRAD[spec] = row_grad(spec)
    return GRAD[spec]


def key_of(rows):
    """exact derivative signature: multiset of exact gradient rows (restricted to chart variables)"""
    ks = []
    for r in rows:
        g, dL = grad(r)
        ks.append((dL,) + tuple(sorted((VIDX[kk], str(v.p)) for kk, v in g.items())))
    return tuple(sorted(ks))


def fmat(rows):
    A = np.zeros((len(rows), NVAR)); aL = np.zeros(len(rows))
    for a, r in enumerate(rows):
        g, dL = grad(r)
        for kk, v in g.items():
            A[a, VIDX[kk]] = fl(v)
        aL[a] = dL
    return A, aL


def lp_stress(A, aL):
    m = A.shape[0]
    # variables lam (m), tau ; maximize tau
    c = np.zeros(m + 1); c[-1] = -1
    Aeq = np.zeros((NVAR + 1, m + 1)); Aeq[:NVAR, :m] = A.T; Aeq[NVAR, :m] = aL
    beq = np.zeros(NVAR + 1); beq[NVAR] = 1
    Aub = np.zeros((m, m + 1)); Aub[:, :m] = -np.eye(m); Aub[:, -1] = 1
    res = linprog(c, A_ub=Aub, b_ub=np.zeros(m), A_eq=Aeq, b_eq=beq,
                  bounds=[(0, None)] * m + [(None, None)], method="highs")
    return res


def ksolve(rows, rhs, n):
    """exact sparse Gaussian elimination over K; rows: list of dict col->K; returns list of K"""
    rows = [dict(r) for r in rows]; rhs = list(rhs)
    remaining = set(range(n)); piv = []
    for step in range(n):
        colcnt = {}
        for ri in remaining:
            for cc in rows[ri]:
                colcnt[cc] = colcnt.get(cc, 0) + 1
        best = None
        for ri in remaining:
            if not rows[ri]:
                raise ZeroDivisionError("singular")
            for cc, v in rows[ri].items():
                score = ((len(rows[ri]) - 1) * (colcnt[cc] - 1), 0 if v.is_rational() else 1)
                if best is None or score < best[0]:
                    best = (score, ri, cc)
        _, ri, cc = best
        pv = rows[ri][cc]
        assert not pv.is_zero()
        pinv = pv.inv()
        for rj in list(remaining):
            if rj == ri or cc not in rows[rj]:
                continue
            f = rows[rj][cc] * pinv
            for c2, v in rows[ri].items():
                nv = (rows[rj][c2] - f * v) if c2 in rows[rj] else (-(f * v))
                if nv.is_zero():
                    rows[rj].pop(c2, None)
                else:
                    rows[rj][c2] = nv
            rows[rj].pop(cc, None)
            rhs[rj] = rhs[rj] - f * rhs[ri]
        remaining.remove(ri); piv.append((ri, cc))
    x = {}
    for (ri, cc) in reversed(piv):
        acc = rhs[ri]
        for c2, v in rows[ri].items():
            if c2 != cc:
                acc = acc - v * x[c2]
        x[cc] = acc / rows[ri][cc]
    return [x[j] for j in range(n)], [p[0] for p in piv]


def certify(rows):
    A, aL = fmat(rows)
    m = len(rows)
    res = lp_stress(A, aL)
    if res.status != 0:
        return dict(status="LP-fail", lp_status=int(res.status))
    lam = res.x[:m]; tau = res.x[-1]
    rank_f = np.linalg.matrix_rank(A)
    if tau <= 1e-9:
        return dict(status="NO-POSITIVE-STRESS", tau=float(tau), float_rank=int(rank_f))
    # basis: pivoted QR on A^T picks well-conditioned rows
    _, _, perm = qr(A.T, pivoting=True)
    B = sorted(perm[:NVAR].tolist()); Nn = sorted(perm[NVAR:].tolist())
    lamN = {}
    for r in Nn:
        fr = Fraction(float(lam[r])).limit_denominator(2 ** 40)
        lamN[r] = K(fmpq(fr.numerator, fr.denominator))
    # equations: for each var j: sum_{r in B} A[r,j] lam_r = - sum_{r in N} A[r,j] lam_r
    eq_rows = [dict() for _ in range(NVAR)]; rhs = [ZERO] * NVAR
    Bpos = {r: n for n, r in enumerate(B)}
    for r in range(m):
        g, _ = grad(rows[r])
        for kk, v in g.items():
            j = VIDX[kk]
            if r in Bpos:
                eq_rows[j][Bpos[r]] = v
            else:
                rhs[j] = rhs[j] - v * lamN[r]
    xB, _ = ksolve(eq_rows, rhs, NVAR)   # raises if A_B singular
    lamK = [None] * m
    for r in B:
        lamK[r] = xB[Bpos[r]]
    for r in Nn:
        lamK[r] = lamN[r]
    # exact verification A^T lam = 0
    tot = [ZERO] * NVAR; sL = ZERO
    for r in range(m):
        g, dL = grad(rows[r])
        for kk, v in g.items():
            tot[VIDX[kk]] = tot[VIDX[kk]] + v * lamK[r]
        if dL:
            sL = sL + lamK[r]
    eq_ok = all(x.is_zero() for x in tot)
    signs = [sign(x) for x in lamK]
    pos_ok = all(sg == 1 for sg in signs)
    sL_pos = sign(sL) == 1
    lows = [float(enclose(x / sL).lower()) for x in lamK] if sL_pos else None
    return dict(status="OK" if (eq_ok and pos_ok and sL_pos) else "FAIL", tau=float(tau), float_rank=int(rank_f),
                eq_ok=eq_ok, pos_ok=pos_ok, basis=B, lam=[x.to_json() for x in lamK],
                lam_norm_lower=lows, min_norm_lower=min(lows) if lows else None,
                side_sum=sL.to_json(), height_bits=max(x.height_bits() for x in lamK))


if __name__ == "__main__":
    groups = {}
    nraw = 0
    for sel, rows in selections(ch):
        nraw += 1
        k = key_of(rows)
        groups.setdefault(k, []).append((sel, rows))
    print("chart", CH, "squares", len(ch["squares"]), "vars", NVAR, "fixed rows", len(ch["fixed"]),
          "multi-line pairs", [(p, len(o)) for p, o in ch["multi"]], "raw selections", nraw,
          "derivative-distinct", len(groups))
    out = dict(chart=CH, squares=ch["squares"], variables=[f"{c}{i}" for (i, c) in VAR],
               multi_pairs=[[list(p), [[spec_str(s) for s in opt] for opt in o]] for p, o in ch["multi"]],
               n_raw=nraw, n_distinct=len(groups), branches=[])
    nok = 0
    for bi, (k, members) in enumerate(groups.items()):
        rows = members[0][1]
        t1 = time.time()
        cert = certify(rows)
        cert.update(index=bi, rows=[spec_str(s) for s in rows], selections=[list(s) for s, _ in members])
        out["branches"].append(cert)
        nok += cert["status"] == "OK"
        print("branch %2d sels %d rows %d status %s tau %.3e minlam_norm %s hbits %s  %.1fs" % (
            bi, len(members), len(rows), cert["status"], cert.get("tau", float("nan")),
            ("%.5f" % cert["min_norm_lower"]) if cert.get("min_norm_lower") else None, cert.get("height_bits"),
            time.time() - t1), flush=True)
    out["n_ok"] = nok
    out["all_ok"] = nok == len(groups)
    fn = "certs_Bprime.json" if CH == "Bp" else "certs_%s.json" % CH
    blob = json.dumps(out).encode()
    open(fn, "wb").write(blob)
    print("wrote", fn, "sha256", hashlib.sha256(blob).hexdigest(), "OK %d / %d" % (nok, len(groups)),
          "time %.1fs" % (time.time() - t_start))
    sys.exit(0 if out["all_ok"] else 2)
