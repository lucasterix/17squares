# DISCOVERY ONLY (floats).  First-order analysis of E1 with centres AND tilts free.
#   contact (i,j) with separating unit normal nu (edge of M_ij = Q_i - Q_j):
#     sep = <c_j - c_i, nu> - h_i(nu) - h_j(-nu) >= 0,  h_i(nu) = max_x <R_{th_i} x0, nu>.
#   Danskin: directional derivative  <dc_j - dc_i, nu> - max_x <J x, nu> dth_i - max_y <J y, -nu> dth_j
#   (x, y over the active support vertices), i.e. the CONJUNCTION over active (x, y) of linear
#   constraints; several optimal nu (vertex of M) give a DISJUNCTION (all branches enumerated).
#   walls: c_x + max_x <x, e1> <= L etc., conjunction over active vertices.
# A contact can be dropped (relaxed) via --drop i,j.  Lock test: Farkas stress (dlocal.simplex_phase1).
import sys, math, itertools
import dlocal as DL, dlocal3 as L3, dwall as D
sys.path.insert(0, '..')
import wall_core as W


def active_vertices(s, nu, tol=1e-9):
    V = s.rel_vertices()
    vals = [v[0] * nu[0] + v[1] * nu[1] for v in V]
    m = max(vals)
    return [V[k] for k in range(4) if vals[k] > m - tol]


def build(L, sq, drop=(), tilts_free=True):
    n = len(sq)
    NV = 3 * n + 1          # dc (2n), dth (n), dL
    rows = []
    MC = L3.minkowski_contacts(sq)
    for (i, j, nus) in MC:
        if (i, j) in drop or (j, i) in drop:
            continue
        alts = []
        for nu in nus:
            XA = active_vertices(sq[i], nu)
            YA = active_vertices(sq[j], (-nu[0], -nu[1]))
            branch = []
            for x in XA:
                for y in YA:
                    col = [0.0] * NV
                    col[2 * i] -= nu[0]
                    col[2 * i + 1] -= nu[1]
                    col[2 * j] += nu[0]
                    col[2 * j + 1] += nu[1]
                    if tilts_free:
                        # - <J x, nu> dth_i - <J y, -nu> dth_j ;  J(a,b) = (-b, a)
                        col[2 * n + i] -= (-x[1] * nu[0] + x[0] * nu[1])
                        col[2 * n + j] -= (-y[1] * (-nu[0]) + y[0] * (-nu[1]))
                    branch.append(col)
            alts.append(branch)
        rows.append((('pair', i, j), alts))
    for j, s in enumerate(sq):
        g = s.gaps(L)
        for key, (e, isL) in (('L', ((-1, 0), False)), ('R', ((1, 0), True)), ('B', ((0, -1), False)),
                              ('T', ((0, 1), True))):
            if abs(g[key]) < 1e-9:
                branch = []
                for x in active_vertices(s, e):
                    # constraint: (L if isL else 0) - <c + x, e> * (+1 if isL else ...)  >= 0
                    # write as  g = (L)*isL - <c,e> - h(e)  with e outward; for L-side walls the wall is at 0:
                    col = [0.0] * NV
                    col[2 * j] -= e[0]
                    col[2 * j + 1] -= e[1]
                    if tilts_free:
                        col[2 * n + j] -= (-x[1] * e[0] + x[0] * e[1])
                    col[3 * n] = 1.0 if isL else 0.0
                    branch.append(col)
                rows.append((('wall', j, key), [branch]))
    return rows, NV


def locked(rows, NV, n):
    disj = [r for r in rows if len(r[1]) > 1]
    single = [r for r in rows if len(r[1]) == 1]
    for choice in itertools.product(*[range(len(r[1])) for r in disj]):
        cols = []
        for r in single:
            cols += r[1][0]
        for r, c in zip(disj, choice):
            cols += r[1][c]
        A = [[cols[k][rr] for k in range(len(cols))] for rr in range(NV)]
        b = [0.0] * (NV - 1) + [1.0]
        lam = DL.simplex_phase1(A, b)
        if lam is None:
            return False, choice
    return True, None


def main():
    Ld, sqd = D.load_e1()
    sq = [W.Sq(x, y, c, s) for (x, y, c, s) in sqd]
    n = len(sq)
    for tf in (False, True):
        for drop, lab in (((), 'packing'), (((7, 8),), 'R_wall (drop (7,8))'),
                          (((7, 8), (5, 16)), 'R_off (drop (7,8),(5,16))')):
            rows, NV = build(Ld, sq, drop, tilts_free=tf)
            ok, ch = locked(rows, NV, n)
            print('tilts %-5s %-28s: %s' % ('free' if tf else 'fixed', lab,
                                           'FIRST-ORDER LOCKED' if ok else 'NOT locked (descent direction exists)'))


if __name__ == '__main__':
    main()
