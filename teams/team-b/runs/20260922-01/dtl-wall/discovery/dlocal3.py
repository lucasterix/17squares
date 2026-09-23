# DISCOVERY ONLY (floats).  Refined first-order analysis of E1 (tilts fixed, translations free) for
# the relaxations  packing / R_off / R_wall.
#
# Contacts from Minkowski differences: squares i, j touch iff c_j - c_i lies on the boundary of
# M_ij = Q_i^0 - Q_j^0; at a point interior to an edge of M_ij with outward normal nu the local
# condition is <d_j - d_i, nu> >= 0; at a vertex of M_ij it is a disjunction of two such conditions
# (all branch choices are enumerated).  For a relaxation with piece sets K_i (union of convex pieces,
# depending on the wall gaps), the contact survives iff the pieces still touch along nu:
#     h_{K_i}(nu) + h_{K_j}(-nu) = <c_j - c_i, nu>     (supports of the unions),
# and its first-order form is  <d_j - d_i, nu> >= dh_{K_i}(nu) + dh_{K_j}(-nu), where dh is the
# derivative of the support with respect to the gaps (one-sided, numerically), which matters for a
# square touching a wall (gap 0, gap can only grow: dg = dL - d_x or d_x etc.).
# Walls: g >= 0 linear.  Lock test: Farkas stress (dlocal.simplex_phase1).
import sys, math, itertools
import dlocal as DL, dwall as D
sys.path.insert(0, '..')
import wall_core as W

EPS_G = 1e-6


def support(polys, nu):
    return max(v[0] * nu[0] + v[1] * nu[1] for P in polys for v in P)


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 1e-15:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 1e-15:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def minkowski_contacts(sq, tol=1e-9):
    """list of (i, j, [normals]) : one normal = edge contact, two = vertex of M (disjunction)."""
    out = []
    n = len(sq)
    for i in range(n):
        for j in range(i + 1, n):
            d0 = (sq[j].cx - sq[i].cx, sq[j].cy - sq[i].cy)
            if d0[0] ** 2 + d0[1] ** 2 > 2.01:
                continue
            A = sq[i].rel_vertices()
            B = sq[j].rel_vertices()
            M = hull([(a[0] - b[0], a[1] - b[1]) for a in A for b in B])
            k = len(M)
            active = []
            inside = True
            for e in range(k):
                P, R = M[e], M[(e + 1) % k]
                ex, ey = R[0] - P[0], R[1] - P[1]
                ln = math.hypot(ex, ey)
                nu = (ey / ln, -ex / ln)
                s = (d0[0] - P[0]) * nu[0] + (d0[1] - P[1]) * nu[1]
                if s < -tol:
                    continue
                inside = False
                if abs(s) <= tol:
                    # on the edge line: check within the segment (with tolerance)
                    t = ((d0[0] - P[0]) * ex + (d0[1] - P[1]) * ey) / (ln * ln)
                    if -1e-7 <= t <= 1 + 1e-7:
                        active.append(nu)
            if active:
                # dedupe
                act = []
                for nu in active:
                    if all(abs(nu[0] - a[0]) + abs(nu[1] - a[1]) > 1e-9 for a in act):
                        act.append(nu)
                out.append((i, j, act))
    return out


def wall_contacts(L, sq, tol=1e-9):
    out = []
    for j, s in enumerate(sq):
        g = s.gaps(L)
        for key, (axis, sgn) in (('L', (0, 1)), ('R', (0, -1)), ('B', (1, 1)), ('T', (1, -1))):
            if abs(g[key]) < tol:
                out.append((j, axis, sgn, key))
    return out


def pieces_rel(s, L, mode, gaps=None):
    if s.sa < 1e-12:
        return [s.rel_vertices()]
    if mode == 'packing':
        return [s.rel_vertices()]
    if mode == 'roff':
        return [W.piece_O(s), W.piece_Z(s), W.piece_D(s)]
    sv = W.Sq(0.0, 0.0, s.C, s.S)
    g0 = gaps if gaps is not None else s.gaps(L)
    sv.gaps = lambda L_, g0=g0: dict(g0)
    return [W.piece_O(sv)] + [P for (_, P) in W.wall_pieces(sv, 10.0)]


def analyse(L, sq, mode, verbose=True):
    n = len(sq)
    K = [pieces_rel(s, L, mode) for s in sq]
    MC = minkowski_contacts(sq)
    WC = wall_contacts(L, sq)
    rows = []           # list of alternatives; each alternative = gradient vector over 2n+1
    info = []
    for (i, j, nus) in MC:
        alts = []
        for nu in nus:
            d0 = (sq[j].cx - sq[i].cx) * nu[0] + (sq[j].cy - sq[i].cy) * nu[1]
            hi = support(K[i], nu)
            hj = support(K[j], (-nu[0], -nu[1]))
            slack = d0 - hi - hj
            if slack > 1e-9:
                continue             # pieces separated along nu with slack: no first-order constraint
            col = [0.0] * (2 * n + 1)
            col[2 * i] -= nu[0]
            col[2 * i + 1] -= nu[1]
            col[2 * j] += nu[0]
            col[2 * j + 1] += nu[1]
            # gap derivatives (only for gaps that are 0: they can only grow)
            for (sidx, dirn) in ((i, nu), (j, (-nu[0], -nu[1]))):
                s = sq[sidx]
                if mode != 'wall' or s.sa < 1e-12:
                    continue
                g0 = s.gaps(L)
                for key in ('L', 'R', 'B', 'T'):
                    if abs(g0[key]) < 1e-9:
                        g1 = dict(g0)
                        g1[key] = g0[key] + EPS_G
                        h0 = support(pieces_rel(s, L, mode, g0), dirn)
                        h1 = support(pieces_rel(s, L, mode, g1), dirn)
                        kap = (h0 - h1) / EPS_G           # support decreases by kap * dgap
                        if kap > 1e-6:
                            # constraint <dd,nu> >= h' : h' = -kap * dgap ; dgap = dL - d_x (R), d_x (L), ...
                            # move to the gradient side: <dd,nu> + kap*dgap >= 0
                            if key == 'R':
                                col[2 * sidx] -= kap
                                col[2 * n] += kap
                            elif key == 'L':
                                col[2 * sidx] += kap
                            elif key == 'T':
                                col[2 * sidx + 1] -= kap
                                col[2 * n] += kap
                            else:
                                col[2 * sidx + 1] += kap
                            info.append(('gap-coupled', i, j, nu, sidx, key, kap))
            alts.append(col)
        if alts:
            rows.append((('pair', i, j), alts))
    for (j, axis, sgn, key) in WC:
        col = [0.0] * (2 * n + 1)
        col[2 * j + axis] = float(sgn)
        col[2 * n] = 1.0 if sgn < 0 else 0.0
        rows.append((('wall', j, key), [col]))
    # enumerate disjunctions (vertex contacts of M): all branch choices must admit a stress
    disj = [r for r in rows if len(r[1]) > 1]
    single = [r for r in rows if len(r[1]) == 1]
    nbranch = 1
    for r in disj:
        nbranch *= len(r[1])
    worst = None
    locked_all = True
    for choice in itertools.product(*[range(len(r[1])) for r in disj]):
        cols = [r[1][0] for r in single] + [r[1][c] for r, c in zip(disj, choice)]
        labs = [r[0] for r in single] + [r[0] for r in disj]
        A = [[cols[k][rr] for k in range(len(cols))] for rr in range(2 * n + 1)]
        b = [0.0] * (2 * n) + [1.0]
        lam = DL.simplex_phase1(A, b)
        if lam is None:
            locked_all = False
            worst = choice
            break
    if verbose:
        npair = sum(1 for r in rows if r[0][0] == 'pair')
        print('%-8s: pair contacts surviving %d (of %d touching pairs), wall contacts %d, vertex-disjunctions %d'
              ' (%d branch choices)' % (mode, npair, len(MC), len(WC), len(disj), nbranch))
        for x in info:
            print('    gap-coupled contact (%d,%d) nu=(%.3f,%.3f): square %d, wall %s, kappa = %.4f'
                  % (x[1], x[2], x[3][0], x[3][1], x[4], x[5], x[6]))
        print('    ->', 'FIRST-ORDER LOCKED (a stress exists for every branch choice)' if locked_all
              else 'NOT locked: first-order descent direction exists (branch %s)' % (worst,))
    return locked_all


def main():
    Ld, sqd = D.load_e1()
    sq = [W.Sq(x, y, c, s) for (x, y, c, s) in sqd]
    for mode in ('packing', 'roff', 'wall'):
        analyse(Ld, sq, mode)


if __name__ == '__main__':
    main()
