# SUPERSEDED (kept for provenance): vertex-based contact detection over-constrains at vertex-vertex
# contacts; use dlocal3.py (Minkowski-difference contacts) and dlocal4.py (tilts free).  dlocal.py still
# provides simplex_phase1 and dist_poly used by dlocal3/dlocal4.
# DISCOVERY ONLY (floats).  First-order (translation-only, tilts fixed) analysis of E1 at U for R_wall
# and R_off:  E1 is first-order locked for a relaxation if there is a nonnegative "stress" on its
# LOCKED contacts (contacts at which the relaxation still forbids interpenetration) balancing the
# derivative of L:  lambda >= 0,  sum lambda_k grad_x g_k = 0,  sum lambda_k d_L g_k = 1  (Farkas).
# A contact (vertex v of square j on the boundary of square i, or a wall contact) is LOCKED for a
# relaxation with piece sets P_i if v lies in the closure of a piece of i and of a piece of j
# (walls: always).  Floats, tolerances; nothing here is a certificate.
import json, math, os, sys
import dwall as D
sys.path.insert(0, '..')
import wall_core as W


def simplex_phase1(A, b, tol=1e-11, maxit=20000):
    """feasibility of A lam = b, lam >= 0 (dense, Bland's rule).  Returns lam or None."""
    m, n = len(A), len(A[0])
    A = [row[:] for row in A]
    b = b[:]
    for i in range(m):
        if b[i] < 0:
            A[i] = [-x for x in A[i]]
            b[i] = -b[i]
    # tableau with artificials
    T = [A[i] + [1.0 if k == i else 0.0 for k in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    N = n + m
    # objective: minimise sum of artificials -> reduced costs
    cost = [0.0] * n + [1.0] * m
    for it in range(maxit):
        # reduced costs r_j = c_j - c_B B^-1 A_j  (tableau already B^-1 A)
        cb = [cost[k] for k in basis]
        best = None
        for j in range(N):
            if j in basis:
                continue
            r = cost[j] - sum(cb[i] * T[i][j] for i in range(m))
            if r < -tol:
                best = j
                break                      # Bland: first improving column
        if best is None:
            break
        j = best
        piv, ratio = None, None
        for i in range(m):
            if T[i][j] > tol:
                q = T[i][N] / T[i][j]
                if ratio is None or q < ratio - 1e-15 or (abs(q - ratio) <= 1e-15 and basis[i] < basis[piv]):
                    piv, ratio = i, q
        if piv is None:
            return None                    # unbounded (cannot happen in phase 1)
        pv = T[piv][j]
        T[piv] = [x / pv for x in T[piv]]
        for i in range(m):
            if i != piv and abs(T[i][j]) > 0:
                f = T[i][j]
                T[i] = [x - f * y for x, y in zip(T[i], T[piv])]
        basis[piv] = j
    obj = sum(T[i][N] for i in range(m) if basis[i] >= n)
    if obj > 1e-8:
        return None
    lam = [0.0] * n
    for i in range(m):
        if basis[i] < n:
            lam[basis[i]] = T[i][N]
    return lam


def dist_poly(p, P):
    inside = True
    best = 1e9
    k = len(P)
    for e in range(k):
        A, B = P[e], P[(e + 1) % k]
        ex, ey = B[0] - A[0], B[1] - A[1]
        ln2 = ex * ex + ey * ey
        if ln2 < 1e-30:
            continue
        cr = ex * (p[1] - A[1]) - ey * (p[0] - A[0])
        if cr < -1e-13:
            inside = False
        t = max(0.0, min(1.0, ((p[0] - A[0]) * ex + (p[1] - A[1]) * ey) / ln2))
        best = min(best, math.hypot(p[0] - A[0] - t * ex, p[1] - A[1] - t * ey))
    return 0.0 if inside else best


def contacts(L, sq, tol=1e-9):
    out = []
    n = len(sq)
    for j in range(n):
        for v in sq[j].vertices():
            for (axis, val, sgn) in ((0, 0.0, 1), (0, L, -1), (1, 0.0, 1), (1, L, -1)):
                if abs(v[axis] - val) < tol:
                    out.append(('wall', j, axis, sgn, v))
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            si = sq[i]
            for v in sq[j].vertices():
                vals = [((v[0] - si.cx) * nn[0] + (v[1] - si.cy) * nn[1]) for nn in (si.n1, si.n2)]
                if max(abs(x) for x in vals) > 0.5 + tol:
                    continue
                for k, nn in enumerate((si.n1, si.n2)):
                    for sg in (1, -1):
                        if abs(sg * vals[k] - 0.5) < tol:
                            out.append(('pair', i, (sg * nn[0], sg * nn[1]), j, v))
    return out


def analyse(L, sq, pieces, label):
    C = contacts(L, sq)
    locked = []
    for c in C:
        if c[0] == 'wall':
            locked.append(c)
            continue
        _, i, nrm, j, v = c
        di = min(dist_poly(v, P) for P in pieces[i])
        dj = min(dist_poly(v, P) for P in pieces[j])
        if di < 1e-8 and dj < 1e-8:
            locked.append(c)
    n = len(sq)
    # constraint g >= 0; columns = locked constraints; rows = 2n translation equations + 1 (L)
    cols = []
    for c in locked:
        col = [0.0] * (2 * n + 1)
        if c[0] == 'wall':
            _, j, axis, sgn, v = c
            col[2 * j + axis] = float(sgn)          # g = v_axis (sgn=+1)  or  L - v_axis (sgn=-1)
            col[2 * n] = 1.0 if sgn < 0 else 0.0
        else:
            _, i, nrm, j, v = c
            # non-overlap: g = <v_j - c_i, nrm> - 1/2 >= 0:  d/dc_i = -nrm, d/dc_j = +nrm
            col[2 * i] -= nrm[0]
            col[2 * i + 1] -= nrm[1]
            col[2 * j] += nrm[0]
            col[2 * j + 1] += nrm[1]
        cols.append(col)
    A = [[cols[k][r] for k in range(len(cols))] for r in range(2 * n + 1)]
    b = [0.0] * (2 * n) + [1.0]
    lam = simplex_phase1(A, b)
    npair = sum(1 for c in C if c[0] == 'pair')
    nlp = sum(1 for c in locked if c[0] == 'pair')
    print('%s: contacts %d (pairs %d, walls %d); locked pair contacts %d'
          % (label, len(C), npair, len(C) - npair, nlp))
    if lam is None:
        print('   NO nonnegative stress on the locked contacts: first-order descent of L may exist')
    else:
        sup = [(locked[k], lam[k]) for k in range(len(lam)) if lam[k] > 1e-9]
        print('   first-order LOCKED: stress with %d nonzero multipliers' % len(sup))
        for (c, l) in sup:
            if c[0] == 'pair':
                print('      pair (%d <- %d) lam %.4f' % (c[1], c[3], l))
            else:
                print('      wall sq %d axis %d side %d lam %.4f' % (c[1], c[2], c[3], l))
    return lam


def main():
    Ld, sqd = D.load_e1()
    tilts = D.tilts_sharp() if '--sharp' in sys.argv else None
    sq = []
    for k, (x, y, c, s) in enumerate(sqd):
        if tilts:
            from fractions import Fraction as F
            c, s = float(F(tilts[k][0])), float(F(tilts[k][1]))
        sq.append(W.Sq(x, y, c, s))
    L = Ld
    # R_wall pieces (O u Cert), R_off pieces (O, Z, D), packing (whole squares)
    Pw, Po, Pq = [], [], []
    for s in sq:
        if s.sa < 1e-12:
            Pw.append([s.vertices()])
            Po.append([s.vertices()])
        else:
            Pw.append([W.shift(W.piece_O(s), (s.cx, s.cy))] + [P for (_, P) in W.wall_pieces(s, L)])
            Po.append([W.shift(f(s), (s.cx, s.cy)) for f in (W.piece_O, W.piece_Z, W.piece_D)])
        Pq.append([s.vertices()])
    analyse(L, sq, Pq, 'packing (whole squares)')
    analyse(L, sq, Po, 'R_off (O, Z, D)')
    analyse(L, sq, Pw, 'R_wall (O u container-aware Cert)')


if __name__ == '__main__':
    main()
