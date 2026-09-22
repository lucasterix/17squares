"""Core LP / dual machinery for packing n unit squares in [0,L]^2.

Variables z = (x_1,y_1,...,x_n,y_n, L)  in R^{2n+1}.
Constraints, all of the form A z >= b (rows):
  WALL  (4 per square i):
     x_i            >=  w_i/2
    -x_i +      L   >=  w_i/2
     y_i            >=  w_i/2
    -y_i +      L   >=  w_i/2
  PAIR  (1 per pair {i<j}, given a branch choice sigma_p in 0..7):
     d . (a_j - a_i) >= (1 + w_ij)/2 ,  d in D_p = {+-u_i,+-v_i,+-u_j,+-v_j}
Objective: min L, i.e. c = e_L.
"""
import numpy as np, itertools

def w(t):
    return abs(np.cos(t)) + abs(np.sin(t))

def uvec(t):
    return np.array([np.cos(t), np.sin(t)])

def vvec(t):
    return np.array([-np.sin(t), np.cos(t)])

def pair_dirs(ti, tj):
    """The 8 branch directions d for the pair, applied to (a_j - a_i).
    Branch b:   0,1,2,3 -> owner i, normals +u_i,-u_i,+v_i,-v_i
                4,5,6,7 -> owner j, normals applied to (a_i-a_j) i.e. negated here.
    Every branch reads  d . (a_j - a_i) >= (1+w_ij)/2 .
    """
    ui, vi = uvec(ti), vvec(ti)
    uj, vj = uvec(tj), vvec(tj)
    # owner i, normal n: need n.(a_j-a_i) >= r  -> d = n
    # owner j, normal n: need n.(a_i-a_j) >= r  -> d = -n
    return [ui, -ui, vi, -vi, -uj, uj, -vj, vj]

def pair_r(ti, tj):
    return 0.5*(1.0 + w(ti-tj))

def pairs_of(n):
    return [(i,j) for i in range(n) for j in range(i+1,n)]

# ---------------------------------------------------------------- primal LP
def build_LP(thetas, sigma):
    """Return (A, b) with A z >= b for the given angle vector and branch assignment.
    sigma: dict (i,j)->branch index 0..7, or list aligned with pairs_of(n)."""
    th = np.asarray(thetas, float); n = len(th)
    P = pairs_of(n)
    if not isinstance(sigma, dict):
        sigma = {p: s for p, s in zip(P, sigma)}
    m = 4*n + len(P)
    A = np.zeros((m, 2*n+1)); b = np.zeros(m)
    row = 0
    for i in range(n):
        wi = w(th[i])
        A[row, 2*i] = 1.0;                      b[row] = wi/2; row += 1
        A[row, 2*i] = -1.0; A[row, 2*n] = 1.0;  b[row] = wi/2; row += 1
        A[row, 2*i+1] = 1.0;                    b[row] = wi/2; row += 1
        A[row, 2*i+1] = -1.0; A[row, 2*n] = 1.0;b[row] = wi/2; row += 1
    for (i,j) in P:
        d = pair_dirs(th[i], th[j])[sigma[(i,j)]]
        A[row, 2*i] = -d[0]; A[row, 2*i+1] = -d[1]
        A[row, 2*j] =  d[0]; A[row, 2*j+1] =  d[1]
        b[row] = pair_r(th[i], th[j]); row += 1
    return A, b

def solve_LP(thetas, sigma, Lmax=50.0):
    """v(theta,sigma) = min L.  Returns (value, z).  Asserts solver success."""
    from scipy.optimize import linprog
    A, b = build_LP(thetas, sigma)
    n = len(thetas)
    c = np.zeros(2*n+1); c[2*n] = 1.0
    bounds = [(0, Lmax)]*(2*n) + [(0, Lmax)]
    res = linprog(c, A_ub=-A, b_ub=-b, bounds=bounds, method="highs")
    assert res.status == 0, f"LP not optimal: status={res.status} {res.message}"
    assert res.x is not None
    return float(res.fun), res.x

# ---------------------------------------------- closed-form dual certificate
def cert_value(lam, thetas, sigma):
    """Val(lambda; theta, sigma) from the optimal wall-multiplier completion.

        G_i = sum_{j>i} lam_ij*(-d_ij) + sum_{j<i} lam_ji*(+d_ji)
        Val = ( sum_i w_i*||G_i||_1 + sum_p lam_p*(1+w_p) ) / ( sum_i ||G_i||_1 )

    Returns (value, y) where y = (alpha,beta,gamma,delta,lam_normalised) is an
    explicit dual-feasible point.  Value is  +inf-free: returns max_i w_i if lam=0.
    """
    th = np.asarray(thetas, float); n = len(th)
    P = pairs_of(n)
    if not isinstance(lam, dict):
        lam = {p: float(l) for p, l in zip(P, lam)}
    if not isinstance(sigma, dict):
        sigma = {p: s for p, s in zip(P, sigma)}
    G = np.zeros((n,2))
    C = 0.0
    for (i,j) in P:
        l = lam[(i,j)]
        if l == 0.0: continue
        d = pair_dirs(th[i], th[j])[sigma[(i,j)]]
        G[i] -= l*d; G[j] += l*d
        C += l*(1.0 + w(th[i]-th[j]))
    g1 = np.abs(G).sum(axis=1)                      # ||G_i||_1
    D = g1.sum()
    if D <= 1e-14:
        return max(w(t) for t in th), None
    wv = np.array([w(t) for t in th])
    val = (float((wv*g1).sum()) + C)/D
    # explicit normalised dual vector (scale so sum(beta+delta)=1, i.e. divide by D/2)
    s = D/2.0
    alpha = np.maximum(0.0, -G[:,0])/s; beta  = np.maximum(0.0, G[:,0])/s
    gamma = np.maximum(0.0, -G[:,1])/s; delta = np.maximum(0.0, G[:,1])/s
    lam_n = {p: lam[p]/s for p in P}
    return val, (alpha, beta, gamma, delta, lam_n)

def check_dual_feasible(y, thetas, sigma, tol=1e-9):
    """Verify A^T y = c, y >= 0, and b^T y equals the reported value."""
    alpha, beta, gamma, delta, lam = y
    th = np.asarray(thetas, float); n = len(th); P = pairs_of(n)
    if not isinstance(sigma, dict):
        sigma = {p: s for p, s in zip(P, sigma)}
    yv = np.concatenate([np.stack([alpha,beta,gamma,delta],axis=1).ravel(),
                         np.array([lam[p] for p in P])])
    assert yv.min() >= -tol, "y has a negative entry"
    A, b = build_LP(th, sigma)
    c = np.zeros(2*n+1); c[2*n] = 1.0
    resid = A.T @ yv - c
    return float(np.abs(resid).max()), float(b @ yv)

# ------------------------------------------------------- MILP over branches
def solve_MILP(thetas, Lmax=12.0, time_limit=600.0, pairs_subset=None, mip_gap=0.0):
    """v(theta) = min over branch assignments sigma of v(theta,sigma), by big-M MILP.

    Big-M form (SIGN CHECKED):  for each pair p and branch b with indicator z_pb,
        d_pb . (a_j - a_i)  >=  r_p - M (1 - z_pb)
    rewritten as             d_pb . (a_j - a_i) - M z_pb >= r_p - M .
    z_pb = 1 => the branch constraint is enforced.   z_pb = 0 => LHS >= r_p - M,
    which is slack because |d.(a_j-a_i)| <= sqrt2 * Lmax and M = sqrt2*Lmax + 2 > r_p + sqrt2*Lmax.
    Side constraint sum_b z_pb >= 1 forces at least one branch per pair.
    """
    from scipy.optimize import milp, LinearConstraint, Bounds
    th = np.asarray(thetas, float); n = len(th)
    P = pairs_of(n) if pairs_subset is None else list(pairs_subset)
    nv = 2*n+1; nz = 8*len(P); N = nv+nz
    M = np.sqrt(2.0)*Lmax + 2.0
    INF = np.inf
    rows = []; lo = []; hi = []
    for i in range(n):
        wi = w(th[i])
        r = np.zeros(N); r[2*i]=1.0;   rows.append(r); lo.append(wi/2); hi.append(INF)
        r = np.zeros(N); r[2*i]=-1.0;  r[2*n]=1.0; rows.append(r); lo.append(wi/2); hi.append(INF)
        r = np.zeros(N); r[2*i+1]=1.0; rows.append(r); lo.append(wi/2); hi.append(INF)
        r = np.zeros(N); r[2*i+1]=-1.0;r[2*n]=1.0; rows.append(r); lo.append(wi/2); hi.append(INF)
    for k,(i,j) in enumerate(P):
        dirs = pair_dirs(th[i], th[j]); rr = pair_r(th[i], th[j])
        for bidx in range(8):
            d = dirs[bidx]
            r = np.zeros(N)
            r[2*i]=-d[0]; r[2*i+1]=-d[1]; r[2*j]=d[0]; r[2*j+1]=d[1]
            r[nv+8*k+bidx] = -M
            rows.append(r); lo.append(rr - M); hi.append(INF)
        r = np.zeros(N); r[nv+8*k:nv+8*k+8] = 1.0
        rows.append(r); lo.append(1.0); hi.append(8.0)
    A = np.array(rows)
    con = LinearConstraint(A, np.array(lo), np.array(hi))
    c = np.zeros(N); c[2*n] = 1.0
    integrality = np.concatenate([np.zeros(nv), np.ones(nz)])
    bounds = Bounds(np.zeros(N), np.concatenate([np.full(nv, Lmax), np.ones(nz)]))
    res = milp(c=c, constraints=con, integrality=integrality, bounds=bounds,
               options={"time_limit": time_limit, "mip_rel_gap": mip_gap})
    assert res.status == 0, f"MILP not optimal: status={res.status} {res.message}"
    assert res.x is not None, "MILP returned no solution"
    x = res.x
    sig = {}
    for k,(i,j) in enumerate(P):
        zz = x[nv+8*k:nv+8*k+8]
        sig[(i,j)] = int(np.argmax(zz))
    return float(res.fun), x[:nv], sig


def brute_min_over_sigma(thetas, Lmax=50.0):
    """Exact min over all 8^{n(n-1)/2} branch assignments by enumeration (tiny n only)."""
    th = list(thetas); n = len(th); P = pairs_of(n)
    best = (np.inf, None, None)
    for sig in itertools.product(range(8), repeat=len(P)):
        try:
            val, z = solve_LP(th, list(sig), Lmax=Lmax)
        except AssertionError:
            continue
        if val < best[0]:
            best = (val, z, dict(zip(P, sig)))
    return best
