r"""wall_table.py -- exact areas of the uncertified part of a square vs its wall gap (worker dtl-wall).

Usage: python wall_table.py [--float | --tip | --folds]

For the E1-class tilts theta_B = 2 atan(38167/81487), theta_C = 2 atan(31041/93794) (both signs give
mirror-image numbers), and a single wall (right) at gap g, prints the exact area of
    Q \ (O u Z u D)             (container-free pieces of R_off), and
    Q \ (O u Cert_wall(g))      (container-aware certified set of WALL.tex Thm 3, plus O),
computed by exact polygon subtraction (Fractions; areas printed as decimals), and the same for
a corner (right + top walls at equal gap g).  The uncovered region is the set of points of the square
that no container-aware <= 2-line rule certifies.
"""
import sys
from fractions import Fraction as F
import wall_core as W


def subtract(regions, P):
    """list of convex polygons minus convex polygon P (closed), as a list of convex polygons."""
    H = W.halfplanes_of(P)
    out = []
    for R in regions:
        rest = R
        for (a, b, c) in H:
            if len(rest) < 3:
                break
            outside = W.clip(rest, -a, -b, -c)        # a x + b y >= c
            if len(outside) >= 3 and W.area2(outside) > 0:
                out.append(outside)
            rest = W.clip(rest, a, b, c)
    return out


def uncovered_area(sq, pieces):
    reg = [sq.rel_vertices()]
    for P in pieces:
        reg = subtract(reg, P)
    return sum(W.area2(R) for R in reg) / 2, reg


def tilt(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def main():
    fl = '--float' in sys.argv
    L = F(10)
    for name, (C, S) in (('B (39.81 deg)', tilt(F(38167, 81487))), ('C (36.61 deg)', tilt(F(31041, 93794)))):
        if fl:
            C, S = float(C), float(S)
            L = 10.0
        sq0 = W.Sq(L / 2, L / 2, C, S)
        base = [W.piece_O(sq0), W.piece_Z(sq0), W.piece_D(sq0)]
        a0, _ = uncovered_area(sq0, base)
        print('tilt %s: container-free uncovered area |Q \\ (O u Z u D)| = %.6f' % (name, float(a0)))
        print('   gap g    one wall: uncovered   corner (g,g): uncovered')
        for g in ('0', '1/1000', '1/100', '3/100', '6/100', '1/10', '15/100', '2/10', '3/10', '4/10', '5/10',
                  '6/10', '7/10', '8/10', '9/10', '1', '11/10', '12/10', '13/10', '3/2'):
            gg = F(g) if not fl else float(F(g))
            w = abs(C) + abs(S)
            sq1 = W.Sq(L - w / 2 - gg, L / 2, C, S)
            p1 = [W.piece_O(sq1)] + [W.shift(P, (-sq1.cx, -sq1.cy)) for (_, P) in W.wall_pieces(sq1, L)]
            a1, _ = uncovered_area(sq1, p1)
            sq2 = W.Sq(L - w / 2 - gg, L - w / 2 - gg, C, S)
            p2 = [W.piece_O(sq2)] + [W.shift(P, (-sq2.cx, -sq2.cy)) for (_, P) in W.wall_pieces(sq2, L)]
            a2, _ = uncovered_area(sq2, p2)
            print('   %-7s  %.6f              %.6f' % (g, float(a1), float(a2)))


def facing_tip(G_list):
    """exact: for the right wall at gap G, every uncertified point of Q (relative, closure of the
    uncovered region) satisfies x <= xmax(G); the facing tip is {v in Q : v_x >= rho}-type region beyond
    the container-free cut.  By monotonicity (WALL.tex Cor. 4) the statement holds for all g <= G."""
    for name, (C, S) in (('B', tilt(F(38167, 81487))), ('C', tilt(F(31041, 93794)))):
        L = F(10)
        w = C + S
        sq0 = W.Sq(L / 2, L / 2, C, S)
        _, reg0 = uncovered_area(sq0, [W.piece_O(sq0), W.piece_Z(sq0), W.piece_D(sq0)])
        # container-free tips: the uncovered region splits by the sign pattern of the vertex it touches
        xs0 = sorted(float(max(v[0] for v in R)) for R in reg0)
        print('tilt %s: container-free uncovered pieces: %d, max x over them %.6f' % (name, len(reg0), xs0[-1]))
        for G in G_list:
            sq1 = W.Sq(L - w / 2 - G, L / 2, C, S)
            p1 = [W.piece_O(sq1)] + [W.shift(P, (-sq1.cx, -sq1.cy)) for (_, P) in W.wall_pieces(sq1, L)]
            a1, reg1 = uncovered_area(sq1, p1)
            xmax = max(max(v[0] for v in R) for R in reg1) if reg1 else None
            # facing vertex of Q: the vertex with the largest x; its tip starts at x = min x of the
            # container-free uncovered piece containing that vertex
            vmax = max(sq0.rel_vertices(), key=lambda v: v[0])
            tip = [R for R in reg0 if any(v == vmax for v in R)]
            tipx = min(min(v[0] for v in R) for R in tip)
            print('  G = %-6s uncovered area %.6f; max x of uncovered points %s; facing tip lies in x >= %.6f: %s'
                  % (G, float(a1), ('%.6f' % float(xmax)) if xmax is not None else '-', float(tipx),
                     'FACING TIP FULLY CERTIFIED' if (xmax is None or xmax <= tipx) else 'partly uncertified'))


def tip_threshold_scan():
    """exact: for rational tilts near several folds, the largest gap on a grid at which the whole facing tip
    is certified (single wall; monotonicity extends it to all smaller gaps)."""
    import math
    grid = (F(8, 10), F(9, 10), F(1), F(21, 20), F(11, 10), F(23, 20), F(6, 5), F(5, 4))
    for deg in (35.0, 36.0, 36.61, 37.5, 39.0, 39.81, 40.5, 42.0):
        t = F(math.tan(math.radians(deg) / 2)).limit_denominator(10 ** 6)
        C, S = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        L = F(10)
        w = C + S
        sq0 = W.Sq(L / 2, L / 2, C, S)
        _, reg0 = uncovered_area(sq0, [W.piece_O(sq0), W.piece_Z(sq0), W.piece_D(sq0)])
        vmax = max(sq0.rel_vertices(), key=lambda v: v[0])
        tipx = min(min(v[0] for v in R) for R in reg0 if any(v == vmax for v in R))
        best = None
        for G in grid:
            sq1 = W.Sq(L - w / 2 - G, L / 2, C, S)
            p1 = [W.piece_O(sq1)] + [W.shift(P, (-sq1.cx, -sq1.cy)) for (_, P) in W.wall_pieces(sq1, L)]
            _, reg1 = uncovered_area(sq1, p1)
            xmax = max(max(v[0] for v in R) for R in reg1) if reg1 else None
            if xmax is None or xmax <= tipx:
                best = G
        print('fold ~%.2f deg (half-angle tangent %s): facing tip fully certified at gap %s (largest grid value)'
              % (deg, t, best))


if __name__ == '__main__':
    if '--folds' in sys.argv:
        tip_threshold_scan()
    elif '--tip' in sys.argv:
        facing_tip([F(1), F(21, 20), F(11, 10), F(115, 100), F(12, 10), F(13, 10)])
    else:
        main()
