"""flt_lp.py -- FLOAT discovery engine (labelled discovery only; certifies nothing).

Small dense simplex for the Farkas / min-max-violation problem
    min_z max_i (a_i . z - b_i)
solved through its dual   max -b.y  s.t.  A^T y = 0, 1.y = 1, y >= 0
(two-phase tableau simplex, Bland's rule).  Returns (value, z, y):
value > 0  => rows infeasible, y is a Farkas vector (A^T y = 0, b.y < 0);
value <= 0 => z satisfies every row (up to rounding).
"""
EPS = 1e-10


def solve(rows, n):
    """rows: list of (a (list len n), b).  Returns (val, z, y), or None on numerical failure
    ([c14-orbit20 change]: a RuntimeError of the simplex is returned as None = 'open')."""
    global BLAND_AFTER
    import random as _r
    rr = _r.Random(12345)
    for attempt, ba in enumerate((3000, 0, 3000, 3000)):
        BLAND_AFTER = ba
        rw = rows
        if attempt >= 2:
            # tiny deterministic perturbation of the right-hand sides against degeneracy
            rw = [(a, b + rr.uniform(0, 1e-11)) for a, b in rows]
        try:
            return _solve(rw, n)
        except RuntimeError:
            continue
    return None


BLAND_AFTER = 3000


def _solve(rows, n):
    m = len(rows)
    R = n + 1                                   # equality rows: A^T y = 0 (n), sum y = 1
    # tableau columns: m structural + R artificial ; plus rhs
    # row r: sum_i M[r][i] y_i + art_r = rhs_r
    T = []
    for r in range(R):
        row = [0.0] * (m + R + 1)
        for i, (a, b) in enumerate(rows):
            row[i] = a[r] if r < n else 1.0
        rhs = 0.0 if r < n else 1.0
        row[m + r] = 1.0
        row[-1] = rhs
        T.append(row)
    basis = [m + r for r in range(R)]
    ncol = m + R

    def pivot(pr, pc):
        prow = T[pr]
        pv = prow[pc]
        inv = 1.0 / pv
        for j in range(ncol + 1):
            prow[j] *= inv
        for r in range(R):
            if r != pr:
                row = T[r]
                f = row[pc]
                if f != 0.0:
                    for j in range(ncol + 1):
                        row[j] -= f * prow[j]
        basis[pr] = pc

    def run(cost, allowed):
        # maximise cost.x over the tableau; cost is a list over ncol
        it = 0
        # [c14-orbit20 change] Dantzig pricing (largest reduced cost) for the first 3000
        # iterations, then Bland's rule (anti-cycling); limit 30000.  Discovery only: the
        # multipliers are re-checked exactly by farkas_exact and by the verifiers.
        inb = set(basis)
        while True:
            it += 1
            if it > 30000:
                raise RuntimeError("simplex iteration limit")
            cb = [cost[basis[r]] for r in range(R)]
            nzr = [r for r in range(R) if cb[r] != 0.0]
            enter = -1
            bestd = EPS
            for j in range(ncol):
                if not allowed[j] or j in inb:
                    continue
                dj = cost[j] - sum(cb[r] * T[r][j] for r in nzr)
                if dj > bestd:
                    enter = j
                    if it > BLAND_AFTER:
                        break                    # Bland: first improving column
                    bestd = dj
            if enter < 0:
                return
            best, pr = None, -1
            for r in range(R):
                if T[r][enter] > 1e-12:
                    ratio = T[r][-1] / T[r][enter]
                    if best is None or ratio < best - 1e-15 or (abs(ratio - best) <= 1e-15 and basis[r] < basis[pr]):
                        best, pr = ratio, r
            if pr < 0:
                raise RuntimeError("unbounded dual (should not happen with bounded rows)")
            inb.discard(basis[pr])
            pivot(pr, enter)
            inb.add(enter)

    # phase 1: maximise -sum(artificials)
    cost1 = [0.0] * m + [-1.0] * R
    allowed = [True] * ncol
    run(cost1, allowed)
    art = sum(T[r][-1] for r in range(R) if basis[r] >= m)
    if art > 1e-8:
        return None                               # 0 not in conv{a_i}: problem unbounded, treat as feasible
    # drive artificials out of the basis where possible
    for r in range(R):
        if basis[r] >= m:
            for j in range(m):
                if abs(T[r][j]) > 1e-9:
                    pivot(r, j)
                    break
    allowed = [j < m for j in range(ncol)]
    cost2 = [-b for (a, b) in rows] + [0.0] * R
    run(cost2, allowed)
    y = [0.0] * m
    for r in range(R):
        if basis[r] < m:
            y[basis[r]] = T[r][-1]
    val = sum(-rows[i][1] * y[i] for i in range(m))
    # primal from simplex multipliers pi: solve pi^T B = c_B  ->  pi_r = -cost2 of art column reduced
    # reduced cost of artificial column m+r equals 0 - pi_r, so pi_r = -(d_{m+r})
    cb = [cost2[basis[r]] for r in range(R)]
    pi = []
    for r in range(R):
        j = m + r
        dj = 0.0 - sum(cb[q] * T[q][j] for q in range(R))
        pi.append(-dj)
    z = [-pi[r] for r in range(n)]
    return val, z, y


def maxviol(rows, z):
    return max(sum(ai * zi for ai, zi in zip(a, z)) - b for a, b in rows)


if __name__ == "__main__":
    # tiny self-test: x <= 1, -x <= -2 infeasible; x <= 1, -x <= 0 feasible
    r = solve([([1.0], 1.0), ([-1.0], -2.0)], 1)
    print("infeasible test val", r[0], "y", r[2])
    r = solve([([1.0], 1.0), ([-1.0], 0.0)], 1)
    print("feasible test val", r[0], "z", r[1])
    import random
    random.seed(1)
    for trial in range(200):
        n = 3
        rows = []
        for i in range(12):
            a = [random.uniform(-1, 1) for _ in range(n)]
            rows.append((a, random.uniform(-1, 1)))
        for j in range(n):
            e = [0.0] * n
            e[j] = 1.0
            rows.append((e, 5.0))
            e = [0.0] * n
            e[j] = -1.0
            rows.append((e, 5.0))
        val, z, y = solve(rows, n)
        mv = maxviol(rows, z)
        assert abs(mv - val) < 1e-7, (mv, val)
        # Farkas identity
        for j in range(n):
            assert abs(sum(y[i] * rows[i][0][j] for i in range(len(rows)))) < 1e-8
    print("FLT_LP SELFTEST PASS")


# ---------------------------------------------------------------- [c14-orbit20 change]
# A second float solver for the same dual problem that starts phase 2 directly from the
# feasible basis {+e_0,...,+e_{n-1}, -e_0} of the box rows (no artificial phase 1), with
# Dantzig pricing, Bland fallback and a relative ratio-test tolerance.  Discovery only.
def _solve_boxbasis(rows, n, bland_after=2000, maxit=40000):
    m = len(rows)
    pos, neg = {}, {}
    for i, (a, b) in enumerate(rows):
        nz = [j for j in range(n) if a[j] != 0.0]
        if len(nz) == 1:
            j = nz[0]
            if a[j] == 1.0 and j not in pos:
                pos[j] = i
            elif a[j] == -1.0 and j not in neg:
                neg[j] = i
    if len(pos) < n or 0 not in neg:
        raise RuntimeError("no box basis")
    R = n + 1
    ncol = m + R
    T = []
    for r in range(R):
        row = [0.0] * (ncol + 1)
        for i, (a, b) in enumerate(rows):
            row[i] = a[r] if r < n else 1.0
        row[m + r] = 1.0
        row[-1] = 0.0 if r < n else 1.0
        T.append(row)
    basis = [-1] * R

    def pivot(pr, pc):
        prow = T[pr]
        inv = 1.0 / prow[pc]
        for j in range(ncol + 1):
            prow[j] *= inv
        for r in range(R):
            if r != pr:
                row = T[r]
                f = row[pc]
                if f != 0.0:
                    for j in range(ncol + 1):
                        row[j] -= f * prow[j]
        basis[pr] = pc
    init = [pos[j] for j in range(n)] + [neg[0]]
    for r, c in enumerate(init):
        # choose the row with the largest |entry| among rows without a basic column yet
        cand = [q for q in range(R) if basis[q] < 0]
        pr = max(cand, key=lambda q: abs(T[q][c]))
        if abs(T[pr][c]) < 1e-12:
            raise RuntimeError("singular box basis")
        pivot(pr, c)
    for r in range(R):
        if T[r][-1] < -1e-12:
            raise RuntimeError("box basis infeasible")
    cost = [-b for (a, b) in rows] + [0.0] * R
    inb = set(basis)
    it = 0
    while True:
        it += 1
        if it > maxit:
            raise RuntimeError("iteration limit")
        cb = [cost[basis[r]] for r in range(R)]
        nzr = [r for r in range(R) if cb[r] != 0.0]
        enter, bestd = -1, 1e-11
        for j in range(m):
            if j in inb:
                continue
            dj = cost[j] - sum(cb[r] * T[r][j] for r in nzr)
            if dj > bestd:
                enter = j
                if it > bland_after:
                    break
                bestd = dj
        if enter < 0:
            break
        colmax = max(abs(T[r][enter]) for r in range(R))
        tol = 1e-11 * max(1.0, colmax)
        best, pr = None, -1
        for r in range(R):
            if T[r][enter] > tol:
                ratio = max(T[r][-1], 0.0) / T[r][enter]
                if best is None or ratio < best - 1e-14 or (abs(ratio - best) <= 1e-14 and basis[r] < basis[pr]):
                    best, pr = ratio, r
        if pr < 0:
            raise RuntimeError("unbounded")
        inb.discard(basis[pr])
        pivot(pr, enter)
        inb.add(enter)
    y = [0.0] * m
    for r in range(R):
        y[basis[r]] = max(T[r][-1], 0.0)
    val = sum(-rows[i][1] * y[i] for i in range(m))
    cb = [cost[basis[r]] for r in range(R)]
    pi = [sum(cb[q] * T[q][m + r] for q in range(R)) for r in range(R)]
    z = [-pi[r] for r in range(n)]
    return val, z, y


_orig_solve = solve


def solve(rows, n):   # noqa: F811  (the c14-orbit20 entry point: box-basis solver first)
    for ba in (2000, 0):
        try:
            return _solve_boxbasis(rows, n, bland_after=ba)
        except RuntimeError:
            continue
    return _orig_solve(rows, n)
