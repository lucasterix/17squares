"""Negative controls for chart B' (adapted from a1-exact-cones/cones_extra.py, A1):
charts with strut S4 / strut S13 / the MIDPOINT shelf row removed have NONZERO first-order cones;
an exact nonzero direction v (in K) with A v >= 0 is produced for every first-order class.
Informational: charts with ONE vertex shelf row only (Bp-v2only, Bp-v3only) instead of the midpoint row.
(Chart A of A1 contains no shelf row and is unchanged; it is not recomputed here.)
Writes cones_extra_Bprime.json."""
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


out = dict(nonzero_cone_controls=[], summary={}, info_single_vertex=[])
# ---------- negative controls: strut / midpoint shelf removed (nonzero cone REQUIRED) ----------
for name in ("Bp-noS4", "Bp-noS13", "Bp-noshelf", "Bp-v2only", "Bp-v3only"):
    ch, VAR, VIDX = setup(name)
    CN.VAR, CN.VIDX, CN.NVAR = VAR, VIDX, len(VAR)
    groups = {}
    for sel, rows in selections(ch):
        groups.setdefault(CN.key_of(rows), []).append((sel, rows))
    npos = nnz = 0
    first = None
    zero_cone_certs = 0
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
            if name in ("Bp-v2only", "Bp-v3only"):
                out["info_single_vertex"].append(ent)
            else:
                out["nonzero_cone_controls"].append(ent)
            if first is None:
                first = ent
        elif name in ("Bp-v2only", "Bp-v3only"):
            c_ = CN.certify(rows)
            zero_cone_certs += c_["status"] == "OK"
    out["summary"][name] = dict(distinct=len(groups), lp_positive_stress=npos, exact_nonzero_direction=nnz,
                                exact_zero_cone_certified=zero_cone_certs)
    print(name, "distinct", len(groups), "branches with strictly positive stress (LP):", npos,
          "branches with exact nonzero cone direction:", nnz, "exact zero-cone certificates (info charts):", zero_cone_certs, flush=True)
    if first:
        print("   example direction (float):", {k: round(v, 4) for k, v in first["direction_float"].items()})
blob = json.dumps(out).encode()
open("cones_extra_Bprime.json", "wb").write(blob)
print("wrote cones_extra_Bprime.json sha256", hashlib.sha256(blob).hexdigest(), "time %.1fs" % (time.time() - t_start))
ok = all(out["summary"][nm]["exact_nonzero_direction"] == out["summary"][nm]["distinct"] == 32 for nm in ("Bp-noS4", "Bp-noS13", "Bp-noshelf"))
sys.exit(0 if ok else 2)
