"""lpfloat.py -- small dense two-phase simplex in floating point (DISCOVERY ONLY; worker e1-contacts).

Nothing proved here is used as a certificate: every classification found with this LP is re-certified
exactly / rigorously in stress_cert.py.

solve(c, A_ub, b_ub, A_eq, b_eq, free) maximises c.x subject to A_ub x <= b_ub, A_eq x = b_eq,
x_i >= 0 for i not in free (free variables are split).  Bland's rule (no cycling).  Returns
(status, x, value) with status in {'optimal', 'infeasible', 'unbounded'}.
"""
EPS = 1e-10


def _pivot(T, basis, r, c):
    row = T[r]
    p = row[c]
    inv = 1.0 / p
    for k in range(len(row)):
        row[k] *= inv
    for i, other in enumerate(T):
        if i != r:
            f = other[c]
            if f != 0.0:
                for k in range(len(row)):
                    if row[k] != 0.0:
                        other[k] -= f * row[k]
    basis[r] = c


def _simplex(T, basis, ncols_allowed, obj_row):
    """maximise: objective row stores reduced costs as (-c) style: we pick entering with obj[j] < -EPS."""
    m = len(T) - 1
    while True:
        obj = T[obj_row]
        enter = -1
        for j in range(ncols_allowed):
            if obj[j] < -EPS:
                enter = j
                break
        if enter < 0:
            return 'optimal'
        best, leave = None, -1
        for i in range(m):
            a = T[i][enter]
            if a > EPS:
                ratio = T[i][-1] / a
                if best is None or ratio < best - 1e-12 or (abs(ratio - best) <= 1e-12 and basis[i] < basis[leave]):
                    best, leave = ratio, i
        if leave < 0:
            return 'unbounded'
        _pivot(T, basis, leave, enter)


def solve(c, A_ub=(), b_ub=(), A_eq=(), b_eq=(), free=()):
    n0 = len(c)
    free = set(free)
    # variable map: original i -> column(s)
    cols = []
    for i in range(n0):
        cols.append((i, 1.0))
        if i in free:
            cols.append((i, -1.0))
    nx = len(cols)

    def expand(row):
        return [row[i] * sg for i, sg in cols]

    rows, rhs, kinds = [], [], []
    for a, b in zip(A_ub, b_ub):
        rows.append(expand(a)); rhs.append(float(b)); kinds.append('ub')
    for a, b in zip(A_eq, b_eq):
        rows.append(expand(a)); rhs.append(float(b)); kinds.append('eq')
    m = len(rows)
    nslack = sum(1 for k in kinds if k == 'ub')
    ncol = nx + nslack + m        # + artificials
    T = []
    basis = []
    si = 0
    for r in range(m):
        row = rows[r] + [0.0] * (nslack + m) + [rhs[r]]
        if kinds[r] == 'ub':
            row[nx + si] = 1.0
            si += 1
        if row[-1] < 0:
            row = [-x for x in row]
        row[nx + nslack + r] = 1.0
        T.append(row)
        basis.append(nx + nslack + r)
    # phase 1: maximise -sum(artificials)
    obj = [0.0] * (ncol + 1)
    for r in range(m):
        for k in range(ncol + 1):
            obj[k] -= T[r][k]
    for r in range(m):
        obj[nx + nslack + r] = 0.0
    T.append(obj)
    _simplex(T, basis, nx + nslack, m)
    if T[m][-1] < -1e-7:
        return 'infeasible', None, None
    # drive artificials out of the basis where possible
    for r in range(m):
        if basis[r] >= nx + nslack:
            for j in range(nx + nslack):
                if abs(T[r][j]) > 1e-9:
                    _pivot(T, basis, r, j)
                    break
    # phase 2 objective
    cc = expand(list(c)) + [0.0] * (nslack + m)
    obj = [-x for x in cc] + [0.0]
    for r in range(m):
        b = basis[r]
        if b < ncol and cc[b] != 0.0:
            f = obj[b]
            for k in range(ncol + 1):
                obj[k] -= f * T[r][k]
    T[m] = obj
    st = _simplex(T, basis, nx + nslack, m)
    if st != 'optimal':
        return st, None, None
    xs = [0.0] * (ncol)
    for r in range(m):
        xs[basis[r]] = T[r][-1]
    x = [0.0] * n0
    for k, (i, sg) in enumerate(cols):
        x[i] += sg * xs[k]
    return 'optimal', x, sum(ci * xi for ci, xi in zip(c, x))


if __name__ == '__main__':
    # tiny self-test: max x+y s.t. x+2y<=4, 3x+y<=6 -> (1.6, 1.2), 2.8
    st, x, v = solve([1, 1], [[1, 2], [3, 1]], [4, 6])
    assert st == 'optimal' and abs(v - 2.8) < 1e-9, (st, x, v)
    # equality + free: max -x s.t. x - y = -1, y <= 3, x free -> x = -1, y = 0
    st, x, v = solve([-1, 0], [[0, 1]], [3], [[1, -1]], [-1], free=[0])
    assert st == 'optimal' and abs(v - 1) < 1e-9, (st, x, v)
    print('lpfloat self-test OK')
