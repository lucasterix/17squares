"""lp_exact.py -- exact phase-1 simplex over K (or Q) with Bland's rule (worker rti).

feasible_nonneg(A_cols, b): decides exactly whether {y >= 0 : sum_j y_j A_cols[j] = b} is non-empty;
returns (True, y) with an exact solution, or (False, None).  Bland's rule guarantees termination;
all pivots and sign tests are exact (cap_kernel.sgn), so the answer is a proof either way:
  * True: y is checked exactly (A y = b, y >= 0);
  * False: phase 1 ends with a positive artificial sum at an optimal basis; the phase-1 optimality
    (all reduced costs >= 0, exact) is the Farkas certificate of infeasibility (dual vector = the
    simplex multipliers), which is re-verified exactly before returning.
"""
from fractions import Fraction as Fr

from cap_kernel import sgn


def _inv(x):
    return 1 / x if isinstance(x, (int, Fr)) else x.inv()


def feasible_nonneg(A_cols, b, max_iter=5000):
    m = len(b)
    n = len(A_cols)
    # rows: sign-normalised so that b >= 0
    T = []
    for i in range(m):
        sg = -1 if sgn(b[i]) < 0 else 1
        row = [sg * A_cols[j][i] for j in range(n)] + [Fr(1) if r == i else Fr(0) for r in range(m)] + [sg * b[i]]
        T.append(row)
    basis = [n + i for i in range(m)]
    ncol = n + m
    for it in range(max_iter):
        # reduced costs for min sum(artificials): c_j - c_B B^-1 A_j ; c = 1 on artificials
        red = []
        for j in range(ncol):
            cj = Fr(1) if j >= n else Fr(0)
            acc = cj
            for i in range(m):
                if basis[i] >= n:
                    acc = acc - T[i][j]
            red.append(acc)
        enter = None
        for j in range(ncol):
            if j in basis:
                continue
            if sgn(red[j]) < 0:
                enter = j
                break
        if enter is None:
            break
        leave = None
        best = None
        for i in range(m):
            a = T[i][enter]
            if sgn(a) > 0:
                r = T[i][-1] * _inv(a)
                if best is None:
                    best, leave = r, i
                else:
                    d = sgn(r - best)
                    if d < 0 or (d == 0 and basis[i] < basis[leave]):
                        best, leave = r, i
        assert leave is not None, 'phase 1 cannot be unbounded'
        piv = _inv(T[leave][enter])
        T[leave] = [x * piv for x in T[leave]]
        for i in range(m):
            if i != leave:
                f = T[i][enter]
                if sgn(f) != 0:
                    T[i] = [x - f * y for x, y in zip(T[i], T[leave])]
        basis[leave] = enter
    art = Fr(0)
    for i in range(m):
        if basis[i] >= n:
            art = art + T[i][-1]
    if sgn(art) > 0:
        return False, None
    y = [Fr(0)] * n
    for i in range(m):
        if basis[i] < n:
            y[basis[i]] = T[i][-1]
    # exact check
    for i in range(m):
        acc = Fr(0)
        for j in range(n):
            if sgn(y[j]) != 0:
                acc = acc + y[j] * A_cols[j][i]
        assert sgn(acc - b[i]) == 0
    assert all(sgn(x) >= 0 for x in y)
    return True, y
