"""controls_wall.py -- negative/positive controls for R_wall (worker dtl-wall).  Stdlib; never -O.

Usage: python controls_wall.py

1. Reproduces the dtl-offset-adv counterexample (AUDIT.md, 'Finding'): the exact rule
   x = t1, y = t2 (plateau thresholds) and point p printed there for square 5 of
   witness_roff_tight_L467085.json is re-verified with THIS worker's code (hypothesis polygon
   H = window box cap Cont, validity at the vertices of H, direct chords of square 5), and the axis
   square 16 contains p in its interior (cross rule).  Also the gap of square 5 is recomputed.
2. For every dtl-offset witness, lists the explicit container-aware certifications found by
   check_wall (pairs (3,6) and (5,16)) -- delegated to check_wall.main.
3. The exact packings at L = V pass R_wall (check_wall --expect-packing).
"""
import sys
from fractions import Fraction as F
import wall_core as W
import check_wall as CW


def adversary_rule():
    L, sq = CW.load_any('../dtl-offset/witness_roff_tight_L467085.json')
    s5, s16 = sq[5], sq[16]
    assert L == F(93417, 20000)
    gap = s5.gaps(L)['R']
    print('square 5: right gap =', gap, '~ %.4g' % float(gap))
    t1 = F(509894383234117, 126513297781250)
    t2 = F(10599915790915403, 4048425529000000)
    p = (F(8158330373873517, 2024212764500000), F(8048694406205403, 4048425529000000))
    dirs = ((1, 0), s5.pa(), (0, 1), s5.pa())
    H = CW.verify_pair_rule(s5, L, (t1, t2), dirs, p)
    print('adversary rule (x = t1, y = t2, plateau thresholds 1/cos a) re-verified: valid for all contained'
          ' centres (hypothesis polygon with %d vertices), square 5 satisfies it' % len(H))
    assert s5.contains_strict(p) and s16.contains_strict(p) and s16.sa == 0
    print('p = (%.9f, %.9f) is interior to squares 5 and 16; square 16 (axis) is certified at p by the'
          ' cross rule (x = p_x, y = p_y, chords >= 1)' % (float(p[0]), float(p[1])))
    # p outside the container-free pieces of square 5
    rel = (p[0] - s5.cx, p[1] - s5.cy)
    for name, P in (('O', W.piece_O(s5)), ('Z', W.piece_Z(s5)), ('D', W.piece_D(s5))):
        assert not W.inside_strict(rel, P)
    print('p lies outside int O_5, int Z_5, int D_5 (so R_off does not see it): REPRODUCED')


def main():
    adversary_rule()
    print()
    for f in ('witness_roff_tight_L467085.json', 'witness_roff_L4671.json', 'witness_roffA_L46731.json',
              'witness_roffA_L4675163.json'):
        sys.argv = ['check_wall.py', '../dtl-offset/' + f, '--list', '2']
        CW.main()
        print()
    for f in ('../lp-branch/e1_rational_at_V.json', '../struct-extremal/e1v_certificate.json'):
        sys.argv = ['check_wall.py', f, '--expect-packing']
        r = CW.main()
        assert r == 0
        print()
    print('CONTROLS: ALL AS EXPECTED')


if __name__ == '__main__':
    main()
