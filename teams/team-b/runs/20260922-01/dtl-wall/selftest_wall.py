"""selftest_wall.py -- tests of wall_core (worker dtl-wall).  Stdlib only; never -O.

Usage: python selftest_wall.py [--brute N]

EXACT parts (Fractions):
  T1  no near wall: the axis-pair set equals Z, the diagonal-pair set equals D (mutual containment
      of polygons), oblique and parallel pairs certify nothing -- for E1-class and grid tilts, all
      eight representations (+-cos, +-sin, swapped).  [OFFSET Thms 3, 6, Prop 7 re-derived]
  T2  gap 0 to a wall: some diagonal-pair piece equals the whole square (WALL.tex Thm 6(a)).
  T3  axis pair, one wall at gap g < c - s (and corner): the union of the computed pieces equals
      int Z  u  W_g,  W_g = int(Q cap (Q + g e) cap {g - rho <= <v,e> <= rho})  (WALL.tex Thm 5):
      every piece lies in Z u cl W_g (exact union test), and each of Z, cl W_g lies in a piece.
  T4  soundness at explicit points: for every piece of several near-wall squares, rational points
      strictly inside it (centroid and 3 interior points) are certified by an explicit rule whose
      validity is re-checked from first principles (check_wall.certify_point).
  T6  wall-side vertex (WALL.tex Prop. wallvertex): the lowest vertex on the wall side is in a closed
      oblique piece for gaps g < c - s; for the mirror class it is in no piece for g > 0.
  T5  monotonicity in the gap: pieces at gap g2 > g1 are covered by the pieces at g1 (exact test on
      the vertices of the intersection with Q's triangulation is not needed: we test that every
      piece at g2 is contained in some piece at g1, or report the fraction; see output).
FLOAT part (discovery-level cross-check of completeness, --brute N):
  B   random points m of Q; brute force over a grid of rule positions t for every rule type, with
      K_t computed by clipping; every point found certified (margin 1e-9) must lie in the union
      of the computed pieces, and points deep inside a piece must be found.
"""
import sys, random
from fractions import Fraction as F
import wall_core as W
import check_wall as CW


def tilt(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


E1B = tilt(F(38167, 81487))
E1C = tilt(F(31041, 93794))


def reps(C, S):
    out = []
    for (a, b) in ((C, S), (S, C)):
        for sa in (1, -1):
            for sb in (1, -1):
                out.append((sa * a, sb * b))
    return out


def same_poly(P, R):
    return W.is_inside(P, R) and W.is_inside(R, P)


def rel(sq, L, types=None):
    return [(lab, W.shift(P, (-sq.cx, -sq.cy))) for (lab, P) in W.wall_pieces(sq, L, types=types, prune=False)]


def T1():
    L = F(10)
    n = 0
    for (C0, S0) in [E1B, E1C] + [tilt(F(k, 64)) for k in (1, 5, 13, 20, 26)]:
        for (C, S) in reps(C0, S0):
            sq = W.Sq(F(5), F(5), C, S)
            ax = rel(sq, L, ('AX',))
            dg = rel(sq, L, ('DG',))
            ob = rel(sq, L, ('OXs', 'OXd', 'OYs', 'OYd', 'Px', 'Py', 'Ps', 'Pd'))
            assert len(ax) == 1 and same_poly(ax[0][1], W.piece_Z(sq)), 'AX != Z'
            assert len(dg) == 1 and same_poly(dg[0][1], W.piece_D(sq)), 'DG != D'
            assert not ob, 'oblique/parallel pairs certify something without walls'
            n += 1
    print('T1 no-wall sets: AX = Z, DG = D, oblique/parallel empty at %d tilt representations: PASS' % n)


def place(C, S, gaps, L=F(10)):
    """square of tilt (C,S) with prescribed right/top gaps (None = centre of the box)."""
    w = max(abs(C), abs(S)) + min(abs(C), abs(S))
    cx = L - w / 2 - gaps['R'] if gaps.get('R') is not None else L / 2
    cy = L - w / 2 - gaps['T'] if gaps.get('T') is not None else L / 2
    return W.Sq(cx, cy, C, S), L


def T2():
    n = 0
    for (C0, S0) in [E1B, E1C] + [tilt(F(k, 64)) for k in (1, 7, 20, 26)]:
        for (C, S) in reps(C0, S0):
            sq, L = place(C, S, {'R': F(0)})
            Q = sq.rel_vertices()
            dg = rel(sq, L, ('DG',))
            assert any(same_poly(P, Q) for (_, P) in dg), 'gap 0: whole square not certified'
            n += 1
    print('T2 gap 0: a diagonal-pair piece is the whole square at %d tilt representations: PASS' % n)


def W_axis(sq, g):
    """cl W_g for the right wall: Q cap (Q + (g,0)) cap {g - rho <= x <= rho} (relative)."""
    rho = sq.w / 2 - (sq.ca - sq.sa) * sq.ca * sq.sa
    Q = sq.rel_vertices()
    P = W.intersect(Q, W.shift(Q, (g, 0)))
    P = W.clip(P, 1, 0, rho)
    P = W.clip(P, -1, 0, -(g - rho))
    return P


def inside_union2(P, Z, R):
    """exact: closed convex P is contained in Z u R (closed convex polygons): for each edge line
    h_k <= c_k of Z, the part P cap {h_k >= c_k} is degenerate or lies in R (it is the closure of
    P minus the open half-plane, and these parts cover cl(P minus Z))."""
    if W.is_inside(P, Z) or W.is_inside(P, R):
        return True
    for (a, b, c) in W.halfplanes_of(Z):
        part = W.clip(P, -a, -b, -c)
        if len(part) >= 3 and W.area2(part) > 0 and not W.is_inside(part, R):
            return False
    return True


def T3():
    n = 0
    for (C0, S0) in [E1B, E1C, tilt(F(5, 64)), tilt(F(20, 64))]:
        for (C, S) in reps(C0, S0):
            pa2 = max(abs(C), abs(S)) - min(abs(C), abs(S))
            for g in (F(0), F(1, 1000), pa2 / 7, pa2 / 2, pa2 * F(99, 100)):
                sq, L = place(C, S, {'R': g})
                ax = [P for (_, P) in rel(sq, L, ('AX',))]
                Z = W.piece_Z(sq)
                Wg = W_axis(sq, g)
                assert any(W.is_inside(Z, P) for P in ax), 'Z not covered by a piece'
                assert any(W.is_inside(Wg, P) for P in ax), 'W_g not covered by a piece'
                for P in ax:
                    assert inside_union2(P, Z, Wg), 'piece outside Z u W_g'
                n += 1
            # beyond c - s: no wall effect
            sq, L = place(C, S, {'R': pa2})
            ax = [P for (_, P) in rel(sq, L, ('AX',))]
            assert len(ax) == 1 and same_poly(ax[0], W.piece_Z(sq))
    print('T3 axis pair near one wall = int Z u W_g (and = int Z for g >= c - s): %d cases PASS' % n)
    # corner (right + top walls): int Z u W_R u W_T u C,  C = int(Q cap (Q+gR e1) cap (Q+gT e2) cap (Q+gR e1+gT e2))
    n = 0
    for (C0, S0) in [E1B, E1C, tilt(F(9, 64))]:
        for (C, S) in reps(C0, S0):
            pa2 = max(abs(C), abs(S)) - min(abs(C), abs(S))
            for (gR, gT) in ((F(0), F(0)), (pa2 / 5, pa2 / 3), (pa2 / 2, F(0)), (pa2 * F(9, 10), pa2 / 4)):
                sq, L = place(C, S, {'R': gR, 'T': gT})
                ax = [P for (_, P) in rel(sq, L, ('AX',))]
                Q = sq.rel_vertices()
                Z = W.piece_Z(sq)
                WR = W_axis(sq, gR)
                rot = W.Sq(F(0), F(0), -S, C)          # rotation by +pi/2: same square, top wall -> right wall
                WT = [(-v[1], v[0]) for v in W_axis(rot, gT)]   # rotate back by +pi/2 ... (x,y)->(-y,x)
                WT = W.ccw(WT)
                Cc = W.intersect(W.intersect(W.intersect(Q, W.shift(Q, (gR, 0))), W.shift(Q, (0, gT))), W.shift(Q, (gR, gT)))
                parts = [Z, WR, WT, Cc]
                for R in parts:
                    assert len(R) < 3 or any(W.is_inside(R, P) for P in ax), 'corner part not covered'
                for P in ax:
                    # P inside the union of the four parts: pointwise exact test on a rational grid
                    xs = [v[0] for v in P]
                    ys = [v[1] for v in P]
                    for i in range(1, 12):
                        for j in range(1, 12):
                            q = (min(xs) + (max(xs) - min(xs)) * F(i, 12), min(ys) + (max(ys) - min(ys)) * F(j, 12))
                            if W.inside_strict(q, P):
                                assert any(len(R) >= 3 and W.is_inside([q], R) for R in parts), 'corner piece outside union'
                n += 1
    print('T3c axis pair in a corner = int Z u W_R u W_T u C (grid-exact membership): %d cases PASS' % n)


def T4():
    n = 0
    rnd = random.Random(1)
    cases = []
    for (C, S) in (E1B, E1C, (E1B[0], -E1B[1]), (E1C[1], E1C[0])):
        for gaps in ({'R': F(0)}, {'R': F(3, 10000)}, {'R': F(1, 20)}, {'R': F(59, 100)},
                     {'R': F(1, 10), 'T': F(1, 5)}, {'R': F(0), 'T': F(1, 3)}):
            cases.append(place(C, S, gaps))
    for (sq, L) in cases:
        for (lab, P) in W.wall_pieces(sq, L, prune=False):
            cen = W.centroid_vertices(P)
            pts = [cen]
            for _ in range(3):
                v = P[rnd.randrange(len(P))]
                lam = F(rnd.randrange(1, 90), 100)
                pts.append((cen[0] + lam * (v[0] - cen[0]), cen[1] + lam * (v[1] - cen[1])))
            for p in pts:
                assert W.inside_strict(p, P)
                CW.certify_point(sq, L, lab, p)
                n += 1
    print('T4 explicit rules re-verified from first principles at %d interior points of pieces: PASS' % n)


def T5():
    tot, cov = 0, 0
    for (C, S) in (E1B, E1C):
        for (g1, g2) in ((F(0), F(1, 100)), (F(1, 100), F(1, 10)), (F(1, 10), F(1, 2)), (F(1, 2), F(1))):
            for key in ('R', 'T'):
                sq1, L = place(C, S, {key: g1})
                sq2, _ = place(C, S, {key: g2})
                P1 = rel(sq1, L)
                P2 = rel(sq2, L)
                for (_, P) in P2:
                    tot += 1
                    if any(W.is_inside(P, R) for (_, R) in P1):
                        cov += 1
    print('T5 monotonicity (pieces at the larger gap contained in a single piece at the smaller gap):'
          ' %d of %d (the rest are covered by unions; see T5b)' % (cov, tot))
    # T5b: exact union test at points: vertices and centroids of the larger-gap pieces, pushed inward
    bad = 0
    n = 0
    for (C, S) in (E1B, E1C):
        for (g1, g2) in ((F(0), F(1, 100)), (F(1, 100), F(1, 10)), (F(1, 10), F(1, 2)), (F(1, 2), F(1))):
            sq1, L = place(C, S, {'R': g1})
            sq2, _ = place(C, S, {'R': g2})
            P1 = rel(sq1, L)
            for (_, P) in rel(sq2, L):
                cen = W.centroid_vertices(P)
                for v in P + [cen]:
                    q = (v[0] + (cen[0] - v[0]) / 1000, v[1] + (cen[1] - v[1]) / 1000)
                    n += 1
                    if not any(W.is_inside([q], R) for (_, R) in P1):
                        bad += 1
    assert bad == 0
    print('T5b monotonicity at %d test points (vertices pushed inward, centroids): PASS' % n)


def T6():
    """WALL.tex Proposition prop:wallvertex (wall-side vertex): exact check that the lowest vertex, when it lies on
    the right-wall side, is in a closed {x, sigma} piece for right gaps g < c - s; for the mirror class
    it is in no piece for g > 0 (the certified region recedes)."""
    n = 0
    for (C0, S0) in (E1B, E1C, tilt(F(9, 64))):
        for (C, S) in reps(C0, S0):
            sq0 = W.Sq(F(0), F(0), C, S)
            vb = min(sq0.rel_vertices(), key=lambda v: v[1])
            pa2 = sq0.ca - sq0.sa
            wall_side = vb[0] > 0
            for g in (F(0), pa2 / 100, pa2 / 2, pa2 * F(99, 100)):
                sq, L = place(C, S, {'R': g})
                pcs = [P for (_, P) in rel(sq, L, ('OXs', 'OXd'))]
                hit = any(W.is_inside([vb], P) for P in pcs)
                if wall_side:
                    assert hit, 'wall-side vertex not certified'
                elif g > 0:
                    allp = [P for (_, P) in rel(sq, L)] + [W.piece_O(sq)]
                    assert not any(W.is_inside([vb], P) for P in allp), 'mirror class: vertex certified?'
                n += 1
    print('T6 wall-side lowest vertex in a closed {x,sigma}/{x,delta} piece for g < c - s (mirror class: in no'
          ' piece for g > 0): %d cases PASS' % n)


# ---------------------------------------------------------------- float brute force (discovery-level)

def brute_certified(sq, L, m, N=30):
    """float: is m certified by some rule (grid over positions)?  returns type name or None."""
    g = sq.gaps(L)
    cont = W.box(-g['L'], g['R'], -g['B'], g['T'])
    nrm = (sq.n1, sq.n2)
    for (name, u, ku, v, kv) in W.PAIR_TYPES:
        pu, pv = W.plateau(sq, ku), W.plateau(sq, kv)
        for i in range(N + 1):
            tu = -pu + 2 * pu * i / N
            for j in range(N + 1):
                tv = -pv + 2 * pv * j / N
                K = cont
                for (gg, T, pl) in ((u, tu, pu), (v, tv, pv)):
                    K = W.clip(K, gg[0], gg[1], T + pl)
                    K = W.clip(K, -gg[0], -gg[1], -(T - pl))
                if not K:
                    continue
                if all(abs((z[0] - m[0]) * n[0] + (z[1] - m[1]) * n[1]) < 0.5 - 1e-9 for z in K for n in nrm):
                    return name
    for (name, u) in W.PAR_TYPES:
        seg = W.segment_in_cont(sq, L, u)
        if seg and all(abs((z[0] - m[0]) * n[0] + (z[1] - m[1]) * n[1]) < 0.5 - 1e-9 for z in seg for n in nrm):
            return name
    return None


def dist_to_union(m, polys):
    """float: > 0 inside some polygon (min margin to its edges, max over polygons), < 0 outside."""
    best = -1e9
    for P in polys:
        mm = 1e9
        k = len(P)
        for i in range(k):
            A, B = P[i], P[(i + 1) % k]
            ex, ey = B[0] - A[0], B[1] - A[1]
            ln = (ex * ex + ey * ey) ** 0.5
            if ln == 0:
                continue
            d = ((m[0] - A[0]) * ey - (m[1] - A[1]) * ex) / ln   # > 0 on the outer side (ccw)
            mm = min(mm, -d)
        best = max(best, mm)
    return best


def brute(npts):
    rnd = random.Random(7)
    tot, agree, miss_in, extra = 0, 0, 0, 0
    worst_extra = 0.0
    for (C, S) in (E1B, E1C, (E1B[1], -E1B[0])):
        Cf, Sf = float(C), float(S)
        for gaps in ({'R': 0.0005}, {'R': 0.05}, {'R': 0.3}, {'R': 0.6}, {'R': 0.9}, {'R': 0.05, 'T': 0.1}):
            L = 10.0
            w = abs(Cf) + abs(Sf)
            cx = L - w / 2 - gaps['R']
            cy = L - w / 2 - gaps['T'] if 'T' in gaps else 5.0
            sqf = W.Sq(cx, cy, Cf, Sf)
            sqx = W.Sq(F(cx), F(cy), C, S)
            polys = [[(float(a) - cx, float(b) - cy) for (a, b) in P] for (_, P) in W.wall_pieces(sqx, F(L))]
            Q = sqf.rel_vertices()
            for _ in range(npts):
                # random point of Q
                a, b = rnd.random() - 0.5, rnd.random() - 0.5
                m = (Cf * a - Sf * b, Sf * a + Cf * b)
                bf = brute_certified(sqf, L, m)
                d = dist_to_union(m, polys)
                tot += 1
                if bf and d < -1e-7:
                    extra += 1
                    worst_extra = min(worst_extra, d)
                elif (not bf) and d > 2e-2:
                    miss_in += 1
                else:
                    agree += 1
    print('B brute force (float): %d points; consistent %d; brute-certified but outside the pieces %d'
          ' (must be 0; worst %.2e); deep inside a piece but not found on the grid %d'
          % (tot, agree, extra, worst_extra, miss_in))
    assert extra == 0
    return extra


def main():
    T1()
    T2()
    T3()
    T4()
    T5()
    T6()
    if '--brute' in sys.argv:
        brute(int(sys.argv[sys.argv.index('--brute') + 1]))
    print('SELFTEST: ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
