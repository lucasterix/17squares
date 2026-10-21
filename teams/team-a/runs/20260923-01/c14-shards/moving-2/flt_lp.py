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
    """rows: list of (a (list len n), b).  Returns (val, z, y)."""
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
        while True:
            it += 1
            if it > 5000:
                raise RuntimeError("simplex iteration limit")
            # reduced costs d_j = cost_j - sum_r cost_{basis r} T[r][j]
            cb = [cost[basis[r]] for r in range(R)]
            enter = -1
            for j in range(ncol):
                if not allowed[j] or j in basis:
                    continue
                dj = cost[j] - sum(cb[r] * T[r][j] for r in range(R))
                if dj > EPS:
                    enter = j
                    break                        # Bland: first improving column
            if enter < 0:
                return
            best, pr = None, -1
            for r in range(R):
                if T[r][enter] > EPS:
                    ratio = T[r][-1] / T[r][enter]
                    if best is None or ratio < best - 1e-15 or (abs(ratio - best) <= 1e-15 and basis[r] < basis[pr]):
                        best, pr = ratio, r
            if pr < 0:
                raise RuntimeError("unbounded dual (should not happen with bounded rows)")
            pivot(pr, enter)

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
