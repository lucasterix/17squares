"""Small dense float linear algebra for DISCOVERY/ANALYSIS only (standard library).

Householder least squares, Lawson-Hanson NNLS, numerical rank/null space via
column-pivoted QR.  Floats: results are numerical evidence, never certificates.
"""
import math


def lstsq(A, b):
    """min ||A x - b|| for dense A (list of rows, m x n, m >= n assumed full column rank)."""
    m = len(A)
    n = len(A[0]) if m else 0
    R = [row[:] for row in A]
    y = b[:]
    for k in range(n):
        norm = math.sqrt(sum(R[i][k] ** 2 for i in range(k, m)))
        if norm == 0.0:
            continue
        alpha = -norm if R[k][k] > 0 else norm
        v = [0.0] * m
        v[k] = R[k][k] - alpha
        for i in range(k + 1, m):
            v[i] = R[i][k]
        vv = sum(v[i] ** 2 for i in range(k, m))
        if vv == 0.0:
            continue
        for j in range(k, n):
            s = sum(v[i] * R[i][j] for i in range(k, m)) * 2.0 / vv
            if s:
                for i in range(k, m):
                    R[i][j] -= s * v[i]
        s = sum(v[i] * y[i] for i in range(k, m)) * 2.0 / vv
        for i in range(k, m):
            y[i] -= s * v[i]
    x = [0.0] * n
    for k in range(n - 1, -1, -1):
        s = y[k] - sum(R[k][j] * x[j] for j in range(k + 1, n))
        x[k] = s / R[k][k] if R[k][k] != 0.0 else 0.0
    return x


def matvec(A, x):
    return [sum(a * b for a, b in zip(row, x)) for row in A]


def nnls(A, b, tol=1e-12, maxit=2000):
    """Lawson-Hanson: min ||A lam - b||, lam >= 0.  A: m x n (list of rows)."""
    m = len(A)
    n = len(A[0])
    cols = [[A[i][j] for i in range(m)] for j in range(n)]
    x = [0.0] * n
    P = []
    Pset = set()

    def resid(xv):
        r = b[:]
        for j in range(n):
            if xv[j]:
                cj = cols[j]
                for i in range(m):
                    r[i] -= cj[i] * xv[j]
        return r

    def solveP(P):
        sub = [[cols[j][i] for j in P] for i in range(m)]
        s = lstsq(sub, b)
        return s

    it = 0
    while True:
        r = resid(x)
        w = [sum(cols[j][i] * r[i] for i in range(m)) for j in range(n)]
        cand = [(w[j], j) for j in range(n) if j not in Pset]
        if not cand:
            break
        wmax, jmax = max(cand)
        if wmax <= tol:
            break
        P.append(jmax)
        Pset.add(jmax)
        while True:
            it += 1
            if it > maxit:
                raise RuntimeError('nnls: too many iterations')
            s = solveP(P)
            if min(s) > 0:
                for idx, j in enumerate(P):
                    x[j] = s[idx]
                break
            alpha = min(x[j] / (x[j] - s[idx]) for idx, j in enumerate(P) if s[idx] <= 0)
            for idx, j in enumerate(P):
                x[j] = x[j] + alpha * (s[idx] - x[j])
            newP = [j for j in P if x[j] > 1e-15]
            for j in P:
                if j not in newP:
                    x[j] = 0.0
            P = newP
            Pset = set(P)
            if not P:
                break
    r = resid(x)
    return x, math.sqrt(sum(t * t for t in r)), r


def null_space(A, n, tol=1e-9):
    """Orthonormal basis of {x in R^n : A x = 0} (A list of rows).  Column-pivoted QR of A^T."""
    # Gram-Schmidt on rows of A to get row-space basis, then complement.
    basis = []
    for row in A:
        v = row[:]
        for _ in range(2):
            for q in basis:
                d = sum(a * b for a, b in zip(v, q))
                v = [a - d * b for a, b in zip(v, q)]
        nv = math.sqrt(sum(a * a for a in v))
        if nv > tol * max(1.0, math.sqrt(sum(a * a for a in row))):
            basis.append([a / nv for a in v])
    rank = len(basis)
    ns = []
    for k in range(n):
        v = [0.0] * n
        v[k] = 1.0
        for _ in range(2):
            for q in basis + ns:
                d = sum(a * b for a, b in zip(v, q))
                v = [a - d * b for a, b in zip(v, q)]
        nv = math.sqrt(sum(a * a for a in v))
        if nv > 1e-6:
            ns.append([a / nv for a in v])
    return rank, ns
