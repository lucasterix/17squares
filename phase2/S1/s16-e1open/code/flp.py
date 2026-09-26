"""Float LP layer (HiGHS) for the E1 word LP.  FLOAT only: proposes values/bases; never used as a bound."""
import math
import numpy as np
import highspy
import word

INF = highspy.kHighsInf


def float_rows(branch, ang, links=None, squares=word.SQUARES, vmode='exact', merge=()):
    return word.build_rows(branch, ang, math.cos, math.sin, 0.5, 1.0, None, links=links, squares=squares,
                           vmode=vmode, merge=merge)


def to_matrix(rows, n):
    m = len(rows)
    A = np.zeros((m, n)); r = np.zeros(m); names = []
    for i, (nm, co, rs, vc, va) in enumerate(rows):
        for j, v in co.items():
            A[i, j] = v
        r[i] = rs + (vc*abs(math.sin(va)) if vc else 0.0)
        names.append(nm)
    return A, r, names


def solve_lp(A, r, obj=None, want_basis=True):
    """min obj.z (default: last variable L) s.t. A z <= r, z free."""
    m, n = A.shape
    h = highspy.Highs()
    h.setOptionValue('output_flag', False)
    h.setOptionValue('threads', 1)
    h.setOptionValue('primal_feasibility_tolerance', 1e-10)
    h.setOptionValue('dual_feasibility_tolerance', 1e-10)
    lp = highspy.HighsLp()
    lp.num_col_ = n; lp.num_row_ = m
    c = np.zeros(n)
    if obj is None:
        c[-1] = 1.0
    else:
        c[:] = obj
    lp.col_cost_ = c
    lp.col_lower_ = np.full(n, -INF); lp.col_upper_ = np.full(n, INF)
    lp.row_lower_ = np.full(m, -INF); lp.row_upper_ = r.astype(float)
    starts, idx, vals = [0], [], []
    for j in range(n):
        nz = np.nonzero(A[:, j])[0]
        idx.extend(nz.tolist()); vals.extend(A[nz, j].tolist()); starts.append(len(idx))
    lp.a_matrix_.format_ = highspy.MatrixFormat.kColwise
    lp.a_matrix_.start_ = np.array(starts, dtype=np.int32)
    lp.a_matrix_.index_ = np.array(idx, dtype=np.int32)
    lp.a_matrix_.value_ = np.array(vals, dtype=float)
    lp.a_matrix_.num_col_ = n; lp.a_matrix_.num_row_ = m
    h.passModel(lp)
    h.run()
    st = h.getModelStatus()
    if st != highspy.HighsModelStatus.kOptimal:
        return dict(status=str(st), value=None)
    sol = h.getSolution()
    x = np.array(sol.col_value)
    lam = -np.array(sol.row_dual)
    out = dict(status='optimal', value=float(c @ x), x=x, lam=lam)
    if want_basis:
        bas = h.getBasis()
        out['nonbasic_rows'] = [i for i in range(m) if bas.row_status[i] != highspy.HighsBasisStatus.kBasic]
    return out


def pick_basis(A, r, res):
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


def lp_at(branch, p, links=None, squares=word.SQUARES, vmode='exact', merge=()):
    ang = word.angles_from_params(p)
    rows = float_rows(branch, ang, links, squares, vmode, merge)
    A, r, names = to_matrix(rows, 2*len(squares) + 1)
    res = solve_lp(A, r)
    res['A'] = A; res['r'] = r; res['names'] = names; res['rows'] = rows
    return res


def G(p, links=None, squares=word.SQUARES, pp=None, return_all=False, vmode='exact', merge=()):
    if pp is None:
        pp = tuple(j for j in word.PP if j not in merge)
    best = None; allv = []
    for br in word.branches(pp):
        res = lp_at(br, p, links, squares, vmode, merge)
        v = res['value'] if res['status'] == 'optimal' else math.inf
        allv.append(v)
        if best is None or v < best[0]:
            best = (v, br, res)
    return (best, allv) if return_all else best
