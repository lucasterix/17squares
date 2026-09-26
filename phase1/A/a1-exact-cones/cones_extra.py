"""Chart A (keep square 2) certificate: first-order cone = ray {s e_x2 : s >= 0} (exact), and
negative controls: charts with strut S4 / strut S13 / shelf rows removed have NONZERO first-order cones;
an exact nonzero direction v (in K) with A v >= 0 is produced for every branch.
Writes cones_extra.json."""
import sys, json, time, hashlib
import numpy as np
from fractions import Fraction
from scipy.optimize import linprog
from scipy.linalg import qr
from flint import fmpq
from kfield import *
from chart import *
import cones as CN

t_start = time.time()


def setup(name):
    ch = chart_def(name)
    VAR = ch["var"]; VIDX = {v: n for n, v in enumerate(VAR)}
    return ch, VAR, VIDX


def fmat(rows, VAR, VIDX):
    A = np.zeros((len(rows), len(VAR))); aL = np.zeros(len(rows))
    for a, r in enumerate(rows):
        g, dL = row_grad(r)
        for kk, v in g.items():
            A[a, VIDX[kk]] = fl(v)
        aL[a] = dL
    return A, aL


def rref_kernel(rows, n):
    """exact kernel basis over K of the matrix given by rows (dict col->K), n columns"""
    rows = [dict(r) for r in rows]
    pivcols = []; prow = []
    used = set()
    for col in range(n):
        pr = None
        for ri in range(len(rows)):
            if ri in used or col not in rows[ri]:
                continue
            if pr is None or rows[ri][col].is_rational():
                pr = ri
                if rows[ri][col].is_rational():
                    break
        if pr is None:
            continue
        pinv = rows[pr][col].inv()
        rows[pr] = {c2: v * pinv for c2, v in rows[pr].items()}
        for ri in range(len(rows)):
            if ri != pr and col in rows[ri]:
                f = rows[ri][col]
                for c2, v in rows[pr].items():
                    nv = (rows[ri][c2] - f * v) if c2 in rows[ri] else -(f * v)
                    if nv.is_zero():
                        rows[ri].pop(c2, None)
                    else:
                        rows[ri][c2] = nv
                rows[ri].pop(col, None)
        used.add(pr); pivcols.append(col); prow.append(pr)
    free = [c for c in range(n) if c not in pivcols]
    basis = []
    for f in free:
        v = [ZERO] * n; v[f] = ONE
        for col, pr in zip(pivcols, prow):
            if f in rows[pr]:
                v[col] = -rows[pr][f]
        basis.append(v)
    return basis


def nonzero_direction(rows, VAR, VIDX):
    A, aL = fmat(rows, VAR, VIDX)
    m, n = A.shape
    # LP: max sum s  s.t. A v - s >= 0, 0 <= s <= 1, -1 <= v <= 1
    c = np.concatenate([np.zeros(n), -np.ones(m)])
    Aub = np.hstack([-A, np.eye(m)])
    res = linprog(c, A_ub=Aub, b_ub=np.zeros(m), bounds=[(-1, 1)] * n + [(0, 1)] * m, method="highs")
    v = res.x[:n]; Av = A @ v
    T = [r for r in range(m) if Av[r] < 1e-9]
    kb = rref_kernel([{VIDX[kk]: val for kk, val in row_grad(rows[r])[0].items()} for r in T], n)
    if not kb:
        return None, "empty kernel"
    Bf = np.array([[fl(x) for x in b] for b in kb]).T      # n x d
    mu, *_ = np.linalg.lstsq(Bf, v, rcond=None)
    vK = [ZERO] * n
    for b, mu_i in zip(kb, mu):
        fr = Fraction(float(mu_i)).limit_denominator(2 ** 40)
        q = fmpq(fr.numerator, fr.denominator)
        vK = [a + bb * q for a, bb in zip(vK, b)]
    vals = []
    for r in range(m):
        g, _ = row_grad(rows[r])
        tot = ZERO
        for kk, val in g.items():
            tot = tot + val * vK[VIDX[kk]]
        vals.append(sign(tot))
    ok = all(s_ >= 0 for s_ in vals) and any(s_ > 0 for s_ in vals) and any(not x.is_zero() for x in vK)
    return (vK, vals, float(res.fun)), ("OK" if ok else "FAIL")


out = dict(nonzero_cone_controls=[], summary={})
# ---------- negative controls: strut / shelf removed ----------
for name in ("B-noS4", "B-noS13", "B-noshelf"):
    ch, VAR, VIDX = setup(name)
    CN.VAR, CN.VIDX, CN.NVAR = VAR, VIDX, len(VAR)
    groups = {}
    for sel, rows in selections(ch):
        groups.setdefault(CN.key_of(rows), []).append((sel, rows))
    npos = nnz = 0
    first = None
    for k, members in groups.items():
        rows = members[0][1]
        A, aL = fmat(rows, VAR, VIDX)
        lp = CN.lp_stress(A, aL)
        tau = lp.x[-1] if lp.status == 0 else None
        if tau is not None and tau > 1e-9:
            npos += 1
        d, st = nonzero_direction(rows, VAR, VIDX)
        if st == "OK":
            nnz += 1
            vK, vals, obj = d
            ent = dict(chart=name, rows=[spec_str(r) for r in rows], selections=[list(s_) for s_, _ in members],
                       direction={"%d:%s" % kk: vK[VIDX[kk]].to_json() for kk in VAR if not vK[VIDX[kk]].is_zero()},
                       direction_float={"%d:%s" % kk: fl(vK[VIDX[kk]]) for kk in VAR if not vK[VIDX[kk]].is_zero()},
                       n_rows_positive=sum(1 for s_ in vals if s_ > 0))
            out["nonzero_cone_controls"].append(ent)
            if first is None:
                first = ent
    out["summary"][name] = dict(distinct=len(groups), lp_positive_stress=npos, exact_nonzero_direction=nnz)
    print(name, "distinct", len(groups), "branches with strictly positive stress (LP):", npos,
          "branches with exact nonzero cone direction:", nnz, flush=True)
    if first:
        print("   example direction (float):", {k: round(v, 4) for k, v in first["direction_float"].items()})

# ---------- chart A: cone = ray e_x2 ----------
ch, VAR, VIDX = setup("A")
CN.VAR, CN.VIDX, CN.NVAR = VAR, VIDX, len(VAR)
groups = {}
for sel, rows in selections(ch):
    groups.setdefault(CN.key_of(rows), []).append((sel, rows))
print("chart A: raw", sum(len(m) for m in groups.values()), "distinct", len(groups))
ix2 = VIDX[(2, "x")]
nA_ok = 0
certA = []
minA = None
for bi, (k, members) in enumerate(groups.items()):
    rows = members[0][1]
    m = len(rows)
    Z = [r for r in range(m) if rows[r][0] == "wall" and rows[r][1] == 2 and rows[r][3] == "x>=0"]
    A, aL = fmat(rows, VAR, VIDX)
    n = len(VAR)
    # LP: max tau, A^T lam = 0, aL.lam = 1, lam_Z = 0, lam_r >= tau else
    c = np.zeros(m + 1); c[-1] = -1
    Aeq = np.zeros((n + 1, m + 1)); Aeq[:n, :m] = A.T; Aeq[n, :m] = aL
    beq = np.zeros(n + 1); beq[n] = 1
    Aub = np.zeros((m, m + 1)); Aub[:, :m] = -np.eye(m); Aub[:, -1] = 1
    for r in Z:
        Aub[r, -1] = 0
    bnds = [(0, 0) if r in Z else (0, None) for r in range(m)] + [(None, None)]
    res = linprog(c, A_ub=Aub, b_ub=np.zeros(m), A_eq=Aeq, b_eq=beq, bounds=bnds, method="highs")
    tau = res.x[-1]; lam = res.x[:m]
    # also: without the zero restriction the best tau is 0 (float confirmation)
    res0 = CN.lp_stress(A, aL)
    cols = [j for j in range(n) if j != ix2]
    NZ = [r for r in range(m) if r not in Z]
    Ared = A[np.ix_(NZ, cols)]
    _, _, perm = qr(Ared.T, pivoting=True)
    B = sorted(NZ[p] for p in perm[:len(cols)]); Nn = [r for r in NZ if r not in B]
    lamK = [ZERO] * m
    for r in Nn:
        fr = Fraction(float(lam[r])).limit_denominator(2 ** 40); lamK[r] = K(fmpq(fr.numerator, fr.denominator))
    Bpos = {r: i for i, r in enumerate(B)}; cpos = {j: i for i, j in enumerate(cols)}
    eqr = [dict() for _ in cols]; rhs = [ZERO] * len(cols)
    for r in range(m):
        g, _ = row_grad(rows[r])
        for kk, v in g.items():
            j = VIDX[kk]
            if j == ix2:
                continue
            if r in Bpos:
                eqr[cpos[j]][Bpos[r]] = v
            elif r not in Z:
                rhs[cpos[j]] = rhs[cpos[j]] - v * lamK[r]
    xB, _ = CN.ksolve(eqr, rhs, len(cols))
    for r in B:
        lamK[r] = xB[Bpos[r]]
    tot = [ZERO] * n; sL = ZERO
    for r in range(m):
        g, dL = row_grad(rows[r])
        for kk, v in g.items():
            tot[VIDX[kk]] = tot[VIDX[kk]] + v * lamK[r]
        if dL:
            sL = sL + lamK[r]
    eq_ok = all(x.is_zero() for x in tot)
    pos_ok = all(sign(lamK[r]) == 1 for r in NZ) and all(lamK[r].is_zero() for r in Z)
    colx2 = all((2, "x") not in row_grad(rows[r])[0] for r in NZ)
    ok = eq_ok and pos_ok and colx2 and sign(sL) == 1
    nA_ok += ok
    mn = min(float(enclose(lamK[r] / sL).lower()) for r in NZ)
    minA = mn if minA is None else min(minA, mn)
    certA.append(dict(index=bi, rows=[spec_str(r) for r in rows], zero_rows=Z, basis=B, lam=[x.to_json() for x in lamK],
                      tau=float(tau), tau_unrestricted=float(res0.x[-1]) if res0.status == 0 else None,
                      min_norm_lower=mn, ok=ok, selections=[list(s) for s, _ in members]))
    print("chart A branch %d sels %d: ok %s tau %.3e (unrestricted LP tau %.1e) min lam_norm %.5f" % (
        bi, len(members), ok, tau, res0.x[-1] if res0.status == 0 else float("nan"), mn), flush=True)
out["chart_A_ray"] = certA[0]
out["chart_A_all"] = certA
out["summary"]["A"] = dict(raw=sum(len(m) for m in groups.values()), distinct=len(groups), ray_certified=nA_ok, min_norm_lower=minA)
blob = json.dumps(out).encode()
open("cones_extra.json", "wb").write(blob)
print("wrote cones_extra.json sha256", hashlib.sha256(blob).hexdigest(), "time %.1fs" % (time.time() - t_start))
