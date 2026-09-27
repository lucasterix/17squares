"""Float LP layer (HiGHS) for the primary certifier: builds the relaxed sub-word LP at a float point,
solves it, returns value, primal/dual solution and the vertex basis (row names of the nonbasic = tight rows).
FLOAT only: it proposes bases; nothing here is used as a bound."""
import math
import numpy as np
import highspy
import geom

INF = highspy.kHighsInf


def float_rows(sub, branch, p_rad):
    ang = geom.angles_from_params(sub, p_rad)
    return geom.build_rows(sub, branch, ang, math.cos, math.sin, 0.5, 1.0, float(geom.KAPPA_BB), float(geom.KAPPA_FF))


def to_matrix(sub, rows):
    n = geom.nvars(sub)
    m = len(rows)
    A = np.zeros((m, n))
    r = np.zeros(m)
    names = []
    for i, (nm, co, rhs) in enumerate(rows):
        for j, v in co.items():
            A[i, j] = v
        r[i] = rhs
        names.append(nm)
    return A, r, names


def solve_lp(A, r):
    """min L (last variable) s.t. A z <= r, z free.  Returns dict(status, value, x, lam, nonbasic_rows)."""
    m, n = A.shape
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    h.setOptionValue('primal_feasibility_tolerance', 1e-10)
    h.setOptionValue('dual_feasibility_tolerance', 1e-10)
    lp = highspy.HighsLp()
    lp.num_col_ = n
    lp.num_row_ = m
    c = np.zeros(n); c[-1] = 1.0
    lp.col_cost_ = c
    lp.col_lower_ = np.full(n, -INF)
    lp.col_upper_ = np.full(n, INF)
    lp.row_lower_ = np.full(m, -INF)
    lp.row_upper_ = r.astype(float)
    Acsc = A.T.copy()  # column-wise: column j = A[:, j]
    starts, idx, vals = [0], [], []
    for j in range(n):
        nz = np.nonzero(A[:, j])[0]
        idx.extend(nz.tolist()); vals.extend(A[nz, j].tolist()); starts.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32)
    lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(vals, dtype=float)
    lp.a_matrix_.num_col_ = n
    lp.a_matrix_.num_row_ = m
    h.passModel(lp)
    h.run()
    st = h.getModelStatus()
    if st != highspy.HighsModelStatus.kOptimal:
        return dict(status=str(st), value=None)
    sol = h.getSolution()
    bas = h.getBasis()
    x = np.array(sol.col_value)
    lam = -np.array(sol.row_dual)
    nb = [i for i in range(m) if bas.row_status[i] != highspy.HighsBasisStatus.kBasic]
    ncol_nb = sum(1 for j in range(n) if bas.col_status[j] != highspy.HighsBasisStatus.kBasic)
    return dict(status='optimal', value=float(x[-1]), x=x, lam=lam, nonbasic_rows=nb, ncol_nonbasic=ncol_nb)


def pick_basis(A, r, res, tol_slack=1e-9):
    """vertex basis: HiGHS nonbasic rows if they give a nonsingular n x n matrix, else a fallback
    (positive duals first, then tight rows, rank-checked)."""
    m, n = A.shape
    rows = res['nonbasic_rows']
    if len(rows) == n and np.linalg.matrix_rank(A[rows]) == n:
        return list(rows)
    lam = res['lam']; x = res['x']
    slack = r - A @ x
    rows = []
    for i in np.argsort(-lam):
        if lam[i] <= 1e-12:
            break
        if np.linalg.matrix_rank(A[rows + [int(i)]], tol=1e-10) == len(rows) + 1:
            rows.append(int(i))
    for i in np.argsort(slack):
        if len(rows) == n or slack[i] > 1e-7:
            break
        if int(i) in rows:
            continue
        if np.linalg.matrix_rank(A[rows + [int(i)]], tol=1e-10) == len(rows) + 1:
            rows.append(int(i))
    return rows if len(rows) == n else None


def lp_at(sub, branch, p_rad):
    rows = float_rows(sub, branch, p_rad)
    A, r, names = to_matrix(sub, rows)
    res = solve_lp(A, r)
    res['A'] = A; res['r'] = r; res['names'] = names
    return res
