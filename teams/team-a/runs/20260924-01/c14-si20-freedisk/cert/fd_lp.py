"""fd_lp.py -- FLOAT bounded-variable primal simplex (discovery only; it proposes Farkas multipliers, the exact
verifier fd_verify.py decides).  Problem: rows sum_j A[i][j] v_j <= b[i], box L <= v <= U.
Solves  min t  s.t.  A v - nrm*t <= b,  v in box,  t >= 0   (dictionary form, bounded variables, incremental
basic values).  Returns ('feas', v) or ('infeas', y, tstar) with y >= 0, sum y_i nrm_i = 1 and
   min_{v in box} (y^T A) v - y^T b = tstar > 0."""
INF = float('inf')


def solve(A, b, L, U, tol=1e-11, maxit=5000):
    m = len(A); n = len(L)
    if m == 0:
        return ("feas", [(L[j] + U[j]) / 2 for j in range(n)])
    nrm = [max(1e-9, sum(abs(x) for x in row)) for row in A]
    ub = [U[j] - L[j] for j in range(n)]
    bp = [b[i] - sum(A[i][j] * L[j] for j in range(n)) for i in range(m)]
    upper = ub + [INF] + [INF] * m          # vars: x_0..x_{n-1}, t = n, slacks n+1..n+m
    istar = max(range(m), key=lambda i: -bp[i] / nrm[i])
    if -bp[istar] / nrm[istar] <= tol:
        return ("feas", L[:])
    N = list(range(n + 1))
    B = [n + 1 + i for i in range(m)]
    T = [[-A[i][j] for j in range(n)] + [nrm[i]] for i in range(m)]
    D0 = bp[:]
    val = [0.0] * (n + 1 + m)               # values of nonbasic variables (0 or upper)
    pivot(T, D0, B, N, istar, n)
    bval = [D0[i] + sum(T[i][k] * val[N[k]] for k in range(len(N))) for i in range(m)]
    degen = 0
    for it in range(maxit):
        r = B.index(n)
        obj = bval[r]
        if obj <= tol:
            return ("feas", _point(L, B, bval, N, val, n))
        Tr = T[r]
        best = None; bestv = 0.0
        use_bland = degen > 50
        for k, var in enumerate(N):
            c = Tr[k]
            if val[var] <= 0.0 and c < -1e-13:
                score = c; d = 1
            elif upper[var] < INF and val[var] >= upper[var] and c > 1e-13:
                score = -c; d = -1
            else:
                continue
            if use_bland:
                if best is None or var < N[best[0]]:
                    best = (k, d)
            elif score < bestv:
                bestv = score; best = (k, d)
        if best is None:
            y = [0.0] * m
            for k, var in enumerate(N):
                if var > n:
                    y[var - n - 1] = max(0.0, Tr[k])
            return ("infeas", y, obj)
        k, d = best
        var = N[k]
        lim = upper[var]
        leave = None
        for i in range(m):
            coef = T[i][k] * d
            if coef < -1e-13:
                room = bval[i] / (-coef)
                if room < lim - 1e-15:
                    lim = room; leave = (i, 0.0)
            elif coef > 1e-13:
                ubv = upper[B[i]]
                if ubv < INF:
                    room = (ubv - bval[i]) / coef
                    if room < lim - 1e-15:
                        lim = room; leave = (i, ubv)
        if lim == INF:
            raise RuntimeError("unbounded (impossible)")
        degen = degen + 1 if lim <= 1e-13 else 0
        step = d * lim
        # update basic values for the move of the entering variable
        for i in range(m):
            bval[i] += T[i][k] * step
        if leave is None:
            val[var] = upper[var] if d == 1 else 0.0
            continue
        i, newval = leave
        leaving = B[i]
        enter_val = val[var] + step
        pivot(T, D0, B, N, i, k)
        val[leaving] = newval
        bval[i] = enter_val
        val[var] = 0.0
        if leaving == n:
            return ("feas", _point(L, B, bval, N, val, n))
    raise RuntimeError("iteration limit")


def _point(L, B, bval, N, val, n):
    x = [None] * n
    for i, bv in enumerate(B):
        if bv < n:
            x[bv] = bval[i]
    for var in N:
        if var < n:
            x[var] = val[var]
    return [L[j] + x[j] for j in range(n)]


def pivot(T, D0, B, N, r, k):
    """basic B[r] <-> nonbasic N[k]; dictionary B_i = D0_i + sum T_ik N_k."""
    piv = T[r][k]
    row = T[r]
    newrow = [-x / piv for x in row]
    newrow[k] = 1.0 / piv
    newd = -D0[r] / piv
    nk = newrow[k]
    for i in range(len(B)):
        if i == r:
            continue
        Ti = T[i]
        a = Ti[k]
        if a != 0.0:
            for j in range(len(Ti)):
                Ti[j] += a * newrow[j]
            Ti[k] = a * nk
            D0[i] += a * newd
    T[r] = newrow
    D0[r] = newd
    B[r], N[k] = N[k], B[r]


if __name__ == "__main__":
    import random
    rng = random.Random(1)
    for trial in range(500):
        n = rng.randint(2, 7); m = rng.randint(1, 12)
        A = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(m)]
        x0 = [rng.uniform(-1, 1) for _ in range(n)]
        b = [sum(A[i][j] * x0[j] for j in range(n)) + rng.uniform(-0.3, 0.5) for i in range(m)]
        L = [-1.0] * n; U = [1.0] * n
        res = solve(A, b, L, U)
        if res[0] == "feas":
            v = res[1]
            assert all(L[j] - 1e-9 <= v[j] <= U[j] + 1e-9 for j in range(n)), trial
            assert all(sum(A[i][j] * v[j] for j in range(n)) <= b[i] + 1e-7 for i in range(m)), trial
        else:
            y = res[1]
            S = [sum(y[i] * A[i][j] for i in range(m)) for j in range(n)]
            mn = sum(min(S[j] * L[j], S[j] * U[j]) for j in range(n)) - sum(y[i] * b[i] for i in range(m))
            assert mn > 0 and all(v >= 0 for v in y), (trial, mn)
    print("fd_lp selftest OK")
