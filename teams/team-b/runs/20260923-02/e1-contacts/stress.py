"""stress.py -- first-order constraint rows of E1 and equilibrium-stress analysis (worker e1-contacts).

Variables z = (x_i, y_i, theta_i)_{i=0..16} (column 3i, 3i+1, 3i+2) and L (column 51).
Active constraints g >= 0 at E1 (all exactly zero at E1, from the exact inventory):
  wall rows  (square i, vertex k, wall):  x=0: g = P_x;  y=0: g = P_y;  x=L: g = L - P_x;  y=L: g = L - P_y;
  pair rows  (owner o, face F, other q, vertex k): g = n_{o,F} . (P_{q,k} - a_o) - 1/2, one row per tight
             vertex of the SELECTED active face of each closed-contact pair.
Gradients (exact, entries in K):  with J(x, y) = (-y, x), w = P - a_q, r = P - a_o,
  d/da_q = n, d/da_o = -n, d/dtheta_q = n . J w, d/dtheta_o = (J n) . r;
  wall x=0: d/dx_i = 1, d/dtheta_i = -w_y;  y=0: d/dy_i = 1, d/dtheta_i = w_x;
  x=L: d/dL = 1, d/dx_i = -1, d/dtheta_i = w_y;  y=L: d/dL = 1, d/dy_i = -1, d/dtheta_i = -w_x.
Selection: one active face per closed-contact pair (the local feasible set is the UNION over selections).
Options whose row sets are exactly equal (as vectors over K) are merged ('first-order distinct').
A stress for a selection: lambda >= 0 with sum_k lambda_k grad g_k = e_L (Farkas certificate that no
first-order motion with all selected rows >= 0 decreases L).
Discovery LPs here are floating point (lpfloat.py) and are LABELLED numerical; certificates are in
stress_cert.py.
"""
import itertools
import geom

NV = 52
IL = 51


def _J(v):
    return (-v[1], v[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def wall_row(sq, V, i, k, wall):
    a = sq[i]
    P = V[i][k]
    w = (P[0] - a[0], P[1] - a[1])
    if wall == 'x=0':
        return {3 * i: 1, 3 * i + 2: -w[1]}
    if wall == 'y=0':
        return {3 * i + 1: 1, 3 * i + 2: w[0]}
    if wall == 'x=L':
        return {IL: 1, 3 * i: -1, 3 * i + 2: w[1]}
    if wall == 'y=L':
        return {IL: 1, 3 * i + 1: -1, 3 * i + 2: -w[0]}
    raise ValueError(wall)


def pair_row(sq, V, o, F, q, k):
    n = geom.normals(sq[o])[F]
    P = V[q][k]
    w = (P[0] - sq[q][0], P[1] - sq[q][1])
    r = (P[0] - sq[o][0], P[1] - sq[o][1])
    row = {3 * q: n[0], 3 * q + 1: n[1], 3 * o: -n[0], 3 * o + 1: -n[1],
           3 * q + 2: _dot(n, _J(w)), 3 * o + 2: _dot(_J(n), r)}
    return row


def rows_equal(r1, r2):
    keys = set(r1) | set(r2)
    for c in keys:
        a = r1.get(c, 0)
        b = r2.get(c, 0)
        if geom.sgn(a - b) != 0:
            return False
    return True


def build(sq, inv):
    """returns (wall_rows, options): wall_rows = [(name, row)], options = [(pair, [option...])] where an
    option = dict(faces=[(o, F)], rows=[(name, row)])."""
    V = inv['V']
    walls = [(f"wall {w['wall']} sq{w['square']} v{w['vertex']}", wall_row(sq, V, w['square'], w['vertex'], w['wall']))
             for w in inv['walls']]
    options = []
    for p in inv['pairs']:
        if p['gamma_sign'] != 0:
            continue
        opts = []
        for a in p['active']:
            rows = [(f"F{a['face']}(sq{a['owner']})<-sq{a['other']} v{k}",
                     pair_row(sq, V, a['owner'], a['face'], a['other'], k)) for k in a['tight_vertices']]
            merged = False
            for ex in opts:
                if len(ex['rows']) == len(rows) and all(any(rows_equal(r, e) for _, e in ex['rows']) for _, r in rows) \
                        and all(any(rows_equal(r, e) for _, e in rows) for _, r in ex['rows']):
                    ex['faces'].append((a['owner'], a['face']))
                    merged = True
                    break
            if not merged:
                opts.append({'faces': [(a['owner'], a['face'])], 'rows': rows})
        options.append((p['pair'], opts))
    return walls, options


def selections(options):
    """all first-order distinct selections (tuples of option indices)."""
    return list(itertools.product(*[range(len(o)) for _, o in options]))


def selection_rows(walls, options, sel):
    rows = list(walls)
    for (pair, opts), ci in zip(options, sel):
        rows += opts[ci]['rows']
    return rows


def to_float(rows):
    out = []
    for _, r in rows:
        v = [0.0] * NV
        for c, x in r.items():
            v[c] = float(x)
        out.append(v)
    return out


# ----------------------------------------------------------------------------- numerical LPs (discovery)
def lp_zero_set(G, free_cols=None, tol=1e-8):
    """max sum s_j s.t. G d >= s, 0 <= s <= 1, d_L = 0 (d over columns free_cols, default 0..50).
    Returns (Z, d, s): rows that some first-order L-preserving motion strictly opens (numerical)."""
    import lpfloat
    cols = list(range(IL)) if free_cols is None else list(free_cols)
    m, nc = len(G), len(cols)
    c = [0.0] * nc + [1.0] * m
    A, b = [], []
    for j in range(m):
        a = [-G[j][col] for col in cols] + [0.0] * m
        a[nc + j] = 1.0
        A.append(a); b.append(0.0)
    for j in range(m):
        a = [0.0] * (nc + m)
        a[nc + j] = 1.0
        A.append(a); b.append(1.0)
    st, x, val = lpfloat.solve(c, A, b, free=range(nc))
    assert st == 'optimal', st
    d = [0.0] * NV
    for k, col in enumerate(cols):
        d[col] = x[k]
    s = x[nc:]
    return [j for j in range(m) if s[j] > tol], d, s


def lp_max_min_stress(G, P):
    """max tau s.t. sum_{j in P} lambda_j G_j = e_L, lambda_j >= tau, tau <= 1 (numerical)."""
    import lpfloat
    p = len(P)
    c = [0.0] * p + [1.0]
    Aeq, beq = [], []
    for col in range(NV):
        Aeq.append([G[j][col] for j in P] + [0.0])
        beq.append(1.0 if col == IL else 0.0)
    A, b = [], []
    for k in range(p):
        a = [0.0] * (p + 1)
        a[k] = -1.0
        a[p] = 1.0
        A.append(a); b.append(0.0)
    a = [0.0] * (p + 1)
    a[p] = 1.0
    A.append(a); b.append(1.0)
    st, x, val = lpfloat.solve(c, A, b, Aeq, beq)
    if st != 'optimal':
        return st, None, None
    return st, x[:p], x[p]


def num_rank(G, rows, tol=1e-9):
    M = [list(G[j]) for j in rows]
    r = 0
    ncol = len(M[0]) if M else 0
    for col in range(ncol):
        piv = max(range(r, len(M)), key=lambda i: abs(M[i][col]), default=None)
        if piv is None or abs(M[piv][col]) < tol:
            continue
        M[r], M[piv] = M[piv], M[r]
        for i in range(r + 1, len(M)):
            f = M[i][col] / M[r][col]
            if f:
                for k in range(col, ncol):
                    M[i][k] -= f * M[r][k]
        r += 1
    return r


def lp_zero_set_restricted(G, squares, tol=1e-8):
    """as lp_zero_set but the motion d is restricted to the coordinates of `squares` (others and L fixed):
    only rows touching those coordinates enter.  Gives Z_small (a subset of Z); numerical."""
    import lpfloat
    cols = [3 * i + a for i in squares for a in range(3)]
    rws = [j for j in range(len(G)) if any(G[j][c] != 0.0 for c in cols)]
    m, nc = len(rws), len(cols)
    c = [0.0] * nc + [1.0] * m
    A, b = [], []
    for k, j in enumerate(rws):
        a = [-G[j][col] for col in cols] + [0.0] * m
        a[nc + k] = 1.0
        A.append(a); b.append(0.0)
        a = [0.0] * (nc + m)
        a[nc + k] = 1.0
        A.append(a); b.append(1.0)
    st, x, val = lpfloat.solve(c, A, b, free=range(nc))
    assert st == 'optimal', st
    d = [0.0] * NV
    for k, col in enumerate(cols):
        d[col] = x[k]
    Z = [j for k, j in enumerate(rws) if x[nc + k] > tol]
    return Z, d


def lp_max_min_stress_reduced(G, P, drop_cols):
    """max tau s.t. sum_{j in P} (mu_j + tau) G_j = e_L on the kept columns, mu >= 0, 0 <= tau <= 1.
    Returns (status, lambda list aligned with P, tau).  Numerical."""
    import lpfloat
    keep = [c for c in range(NV) if c not in drop_cols]
    p = len(P)
    c = [0.0] * p + [1.0]
    Aeq, beq = [], []
    for col in keep:
        row = [G[j][col] for j in P]
        Aeq.append(row + [sum(row)])
        beq.append(1.0 if col == IL else 0.0)
    A = [[0.0] * p + [1.0]]
    b = [1.0]
    st, x, val = lpfloat.solve(c, A, b, Aeq, beq)
    if st != 'optimal':
        return st, None, None
    tau = x[p]
    return st, [x[k] + tau for k in range(p)], tau
