"""stress_cert.py -- rigorous certificates for the stressed / zero-multiplier partition of a selection
(worker e1-contacts).  Python stdlib only; never run with -O.

For a selection sigma (one active face per closed-contact pair of E1) with exact rows G (entries in K),
a partition rows = P u Z is CERTIFIED by
  (Z)  an exact first-order motion d (entries in K or Q) with d_L = 0, (G d)_j >= 0 for every row j
       (decided exactly: zero test on the representative, otherwise a rigorous enclosure) and
       (G d)_j > 0 for j in Z.  Then lambda_j = 0 for every j in Z in EVERY stress, because
       0 = d_L = e_L.d = sum_j lambda_j (G d)_j with all terms >= 0.
  (P)  an exact stress lambda with lambda_j > 0 for all j in P (and 0 on Z), proved to exist by an
       interval (Krawczyk-type) argument:
         * exact null vectors of G_P (zero columns; slides of squares 4 and 13 along their edge
           direction u, checked exactly) show that the dropped equations are implied by the kept ones;
         * a basis B of |kept equations| rows of P, lambda_N (N = P \\ B) fixed at positive rationals;
         * the kept square system A lambda_B = b has entries in K, enclosed in rational intervals
           (A in [Ah - E, Ah + E], b in [bh - eb, bh + eb]); with a rational approximate inverse R,
           beta = ||I - R Ah|| + ||R|| ||E|| < 1 (infinity norms) proves A nonsingular, and
           ||lambda_B* - x|| <= (||R (bh - Ah x)|| + max_i sum_k |R_ik| (eb_k + sum_j E_kj |x_j|)) / (1 - beta)
           for the rational approximation x;  lambda_B* > 0 is then checked on the enclosure.
       lambda* = (lambda_B*, lambda_N, 0 on Z) satisfies sum lambda_j G_j = e_L exactly.
  Uniqueness: the stress is NOT unique iff |P| > rank(G_P).  rank(G_P) = |B| is proved by the two facts
  above (the nonsingular square block gives rank >= |B|; the exact null vectors give rank <= 52 - m = |B|).
  If |P| > |B| a second exact stress (different lambda_N, certified the same way) is exhibited.
Everything floating point in this file only PROPOSES candidates (x, R, basis); all conclusions use
exact rational / K arithmetic.
"""
from fractions import Fraction as Fr
import geom
from geom import sgn
import stress

NV, IL = stress.NV, stress.IL
PREC = 400


def enc(x):
    if isinstance(x, (int, Fr)):
        return Fr(x), Fr(x)
    return x.enclose(PREC)


def mid_rad(x):
    lo, hi = enc(x)
    return (lo + hi) / 2, (hi - lo) / 2


def row_dot(row, d):
    s = 0
    for c, v in row.items():
        if c in d and d[c] != 0:
            s = s + v * d[c]
    return s


def check_motion(rows, Z, d):
    """exact: d_L = 0, (G d)_j >= 0 all j, > 0 on Z.  d: dict col -> K/Fraction."""
    assert d.get(IL, 0) == 0
    out = []
    for j, (name, row) in enumerate(rows):
        v = row_dot(row, d)
        sg = sgn(v) if not isinstance(v, int) else (v > 0) - (v < 0)
        out.append(sg)
        assert sg >= 0, f'motion violates row {name}'
        if j in Z:
            assert sg > 0, f'motion does not open Z row {name}'
    return out


def null_vectors(sq, rows, P):
    """exact null vectors of G_P used to drop equations: returns list of (dropped column, vector dict)."""
    used = set()
    for j in P:
        for c, v in rows[j][1].items():
            if sgn(v) != 0:
                used.add(c)
    out = []
    for c in range(NV):
        if c not in used:
            out.append((c, {c: Fr(1)}))
    for k in (13, 4):
        c, s = sq[k][2], sq[k][3]
        dvec = {3 * k: c, 3 * k + 1: s}
        if 3 * k in used or 3 * k + 1 in used:
            if all(sgn(row_dot(rows[j][1], dvec)) == 0 for j in P):
                assert sgn(c) != 0
                out.append((3 * k, dvec))
    return out


def _float_solve(A, b):
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda i: abs(M[i][col]))
        M[col], M[piv] = M[piv], M[col]
        p = M[col][col]
        for i in range(n):
            if i != col and M[i][col] != 0.0:
                f = M[i][col] / p
                for k in range(col, n + 1):
                    M[i][k] -= f * M[col][k]
    return [M[i][n] / M[i][i] for i in range(n)]


def _float_inverse(A):
    n = len(A)
    M = [list(map(float, A[i])) + [1.0 if k == i else 0.0 for k in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda i: abs(M[i][col]))
        M[col], M[piv] = M[piv], M[col]
        p = M[col][col]
        M[col] = [x / p for x in M[col]]
        for i in range(n):
            if i != col and M[i][col] != 0.0:
                f = M[i][col]
                M[i] = [x - f * y for x, y in zip(M[i], M[col])]
    return [row[n:] for row in M]


def pick_basis(Gf, P, keep_cols):
    """greedy numerically independent subset of rows P (vectors restricted to keep_cols)."""
    basis = []
    vecs = []
    for j in P:
        v = [Gf[j][c] for c in keep_cols]
        w = list(v)
        for (piv, bv) in vecs:
            f = w[piv] / bv[piv]
            if f:
                w = [x - f * y for x, y in zip(w, bv)]
        piv = max(range(len(w)), key=lambda i: abs(w[i]))
        if abs(w[piv]) > 1e-7:
            vecs.append((piv, w))
            basis.append(j)
        if len(basis) == len(keep_cols):
            break
    return basis


def rigorous_solve(Aenc, benc, xf, Rf):
    """Aenc[i][j] = (mid, rad), benc[i] = (mid, rad) rationals; xf approximate solution (floats),
    Rf approximate inverse (floats).  Returns (x rational, err bound) with ||x* - x||_inf <= err."""
    n = len(Aenc)
    Ah = [[Aenc[i][j][0] for j in range(n)] for i in range(n)]
    E = [[Aenc[i][j][1] for j in range(n)] for i in range(n)]
    bh = [benc[i][0] for i in range(n)]
    eb = [benc[i][1] for i in range(n)]
    R = [[Fr(v) for v in row] for row in Rf]
    x = [Fr(v) for v in xf]
    # two exact refinement steps x <- x + R (bh - Ah x)
    for _ in range(3):
        r = [bh[i] - sum(Ah[i][j] * x[j] for j in range(n)) for i in range(n)]
        x = [x[i] + sum(R[i][k] * r[k] for k in range(n)) for i in range(n)]
        x = [Fr(round(v * 2 ** 330), 2 ** 330) for v in x]
    r = [bh[i] - sum(Ah[i][j] * x[j] for j in range(n)) for i in range(n)]
    Rr = max(abs(sum(R[i][k] * r[k] for k in range(n))) for i in range(n))
    absR = [[abs(v) for v in row] for row in R]
    normR = max(sum(row) for row in absR)
    normE = max(sum(row) for row in E)
    beta = Fr(0)
    for i in range(n):
        s = Fr(0)
        for j in range(n):
            v = sum(R[i][k] * Ah[k][j] for k in range(n))
            s += abs((1 if i == j else 0) - v)
        beta = max(beta, s)
    beta = beta + normR * normE
    assert beta < 1, f'Krawczyk contraction fails: beta = {float(beta)}'
    pert = [eb[k] + sum(E[k][j] * abs(x[j]) for j in range(n)) for k in range(n)]
    extra = max(sum(absR[i][k] * pert[k] for k in range(n)) for i in range(n))
    err = (Rr + extra) / (1 - beta)
    return x, err, beta


def certify_stress(sq, rows, P, lam_guess, Gf, lam_fixed=None):
    """rigorous exact stress positive on P (see module doc).  lam_guess: dict j -> float (> 0 on P).
    Returns dict with basis, fixed values, lower bounds."""
    nulls = null_vectors(sq, rows, P)
    dropped = [c for c, _ in nulls]
    assert len(set(dropped)) == len(dropped) and IL not in dropped
    keep = [c for c in range(NV) if c not in dropped]
    B = pick_basis(Gf, P, keep)
    assert len(B) == len(keep), f'basis size {len(B)} != kept equations {len(keep)}'
    N = [j for j in P if j not in B]
    if lam_fixed is not None:
        assert set(lam_fixed) == set(N), 'stored non-basic set differs'
        lamN = dict(lam_fixed)
    else:
        lamN = {j: Fr(round(max(lam_guess[j], 1e-6) * 10 ** 12), 10 ** 12) for j in N}
    assert all(v > 0 for v in lamN.values())
    n = len(keep)
    # A[i][b] = G_{B[b]}[keep[i]], b_i = e_L[keep[i]] - sum_N lamN_j G_j[keep[i]]
    Aenc = [[mid_rad(rows[jb][1].get(c, 0)) for jb in B] for c in keep]
    benc = []
    for c in keep:
        val = 1 if c == IL else 0
        acc = Fr(val)
        rad = Fr(0)
        for j in N:
            m, r = mid_rad(rows[j][1].get(c, 0))
            acc -= lamN[j] * m
            rad += lamN[j] * r
        benc.append((acc, rad))
    Af = [[float(a[0]) for a in row] for row in Aenc]
    bf = [float(b[0]) for b in benc]
    xf = _float_solve(Af, bf)
    Rf = _float_inverse(Af)
    x, err, beta = rigorous_solve(Aenc, benc, xf, Rf)
    lows = {jb: x[b] - err for b, jb in enumerate(B)}
    ok = all(v > 0 for v in lows.values())
    return {'ok': ok, 'dropped_cols': dropped, 'basis': B, 'fixed': lamN, 'x': dict(zip(B, x)), 'err': err,
            'beta': beta, 'min_lower_basis': min(lows.values()), 'rank_GP': len(B), 'nP': len(P)}


def exact_motion(sq, rows, P, Z, dfloat, tol=1e-9):
    """exact first-order motion opening Z (see module doc).  Unknowns: the 3 coordinates of every square
    moved by the numerical motion dfloat; equations: (G d)_j = 0 for rows j in P touching them (exact, in K);
    free parameters are set to rational roundings of dfloat; the result is checked exactly by check_motion."""
    from kexact import K
    S = sorted({c // 3 for c in range(IL) if abs(dfloat[c]) > tol})
    cols = [3 * i + a for i in S for a in range(3)]
    eqs = []
    for j in P:
        r = rows[j][1]
        if any(c in r and sgn(r[c]) != 0 for c in cols):
            eqs.append([K.lift(r.get(c, 0)) for c in cols])
    # exact RREF over K
    M = [list(e) for e in eqs]
    pivcols = []
    rr = 0
    for ci in range(len(cols)):
        piv = None
        for i in range(rr, len(M)):
            if sgn(M[i][ci]) != 0:
                piv = i
                break
        if piv is None:
            continue
        M[rr], M[piv] = M[piv], M[rr]
        inv = M[rr][ci].inv()
        M[rr] = [x * inv for x in M[rr]]
        for i in range(len(M)):
            if i != rr and sgn(M[i][ci]) != 0:
                f = M[i][ci]
                M[i] = [x - f * y for x, y in zip(M[i], M[rr])]
        pivcols.append(ci)
        rr += 1
    free = [ci for ci in range(len(cols)) if ci not in pivcols]
    val = {}
    for ci in free:
        val[ci] = Fr(round(dfloat[cols[ci]] * 10 ** 9), 10 ** 9)
    for i, ci in enumerate(pivcols):
        s = K.c(0)
        for cf in free:
            if val[cf] != 0:
                s = s - M[i][cf] * val[cf]
        val[ci] = s
    d = {}
    for ci, v in val.items():
        if isinstance(v, K) and not any(v.n[1:]):
            v = Fr(v.n[0], v.d)
        d[cols[ci]] = v
    signs = check_motion(rows, Z, d)
    return d, signs
