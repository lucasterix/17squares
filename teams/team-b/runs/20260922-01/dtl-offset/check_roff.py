"""Exact checker for the relaxation R_off (worker dtl-offset).  Stdlib only; never use python -O.

Usage:
    python check_roff.py CONFIG.json [--keys OZD] [--signs] [--expect-packing] [--anchor]

CONFIG.json: {"L": "p/q", "squares": [{"x","y","cos","sin"} ...]} (rationals as strings),
or the E1V format {"V", "squares_E1V": [{"cx","cy","half_angle_tangent"}]}.

Checks (OFFSET.tex, Definition of R_off and Section 'Exact obstruction below U'):
  (R1) every square inside [0,L]^2;
  (R2) for every real line with normal (1,0),(0,1),(1,1),(1,-1): sum of interior chords <= section
       (continuum, via exact one-sided limits at all vertex projections);
  (R3) octagon cores O_i pairwise interior-disjoint;
  (R5) all pieces {O,Z,D} of different squares pairwise interior-disjoint (weak separating axis
       among the edge normals, exact);
  overlaps: the list of pairs of squares with a common interior point (exact rational point).
  --anchor: additionally (R4') anchoring on every line of the four directions (OFFSET.tex, Section on
  anchoring): reports the minimal greedy placement slack (>= 0 iff R4' holds) and where.
A configuration is an R_off WITNESS below U if R1, R2, R3, R5 hold, L < 4.6755 < U, and at least one
pair of squares overlaps (so it is not a packing).
"""
import sys, json
from fractions import Fraction as F
import roff_exact as X


def load_any(path):
    W = json.load(open(path, encoding='utf-8'))
    if 'squares_E1V' in W:
        L = F(W['V'])
        sq = []
        for q in W['squares_E1V']:
            t = F(q['half_angle_tangent'])
            c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
            sq.append((F(q['cx']), F(q['cy']), c, s))
        return L, sq
    return X.load(path)


def main():
    path = sys.argv[1]
    keys = 'OZD'
    if '--keys' in sys.argv:
        keys = sys.argv[sys.argv.index('--keys') + 1]
    keys = tuple(keys)
    L, sq = load_any(path)
    print('config:', path)
    print('L =', L, '~', float(L), ' squares:', len(sq), ' pieces:', ''.join(keys))
    ok1, w1 = X.check_R1(L, sq)
    print('R1 containment:', ok1, ' min wall clearance =', float(w1))
    ok2, w2, wh = X.check_R2(L, sq)
    print('R2 line budgets (continuum, 4 directions):', ok2, ' max(sum chi - S) [u-units] =', float(w2),
          ' at n =', wh[0], ' t ~', float(wh[1]))
    ok3, bad3, n3 = X.check_pieces(sq, ('O',))
    print('R3 octagon cores pairwise interior-disjoint:', ok3, bad3[:3])
    ok5, bad5, n5 = X.check_pieces(sq, keys)
    print('R5 pieces %s pairwise interior-disjoint:' % ''.join(keys), ok5, ' (piece pairs tested: %d)' % n5,
          [(i, j, a, b, float(ar)) for (i, j, a, b, ar) in bad5[:6]])
    ov = X.overlapping_pairs(sq)
    print('overlapping pairs of squares (exact common interior point):', [(i, j) for (i, j, p) in ov])
    if '--signs' in sys.argv:
        import itertools
        tilted = [i for i, q in enumerate(sq) if q[2] != 0 and q[3] != 0]
        allbad = True
        for mask in itertools.product([1, -1], repeat=len(tilted)):
            v = list(sq)
            for sg, i in zip(mask, tilted):
                x, y, c, s = sq[i]
                v[i] = (x, y, c, sg * s)
            found = None
            for i in range(len(v)):
                for j in range(i + 1, len(v)):
                    if X.overlap_point(v, i, j) is not None:
                        found = (i, j)
                        break
                if found:
                    break
            allbad = allbad and found is not None
        print('sign variants: %d, every variant has two overlapping squares: %s' % (2 ** len(tilted), allbad))
    if '--anchor' in sys.argv:
        ok4, w4, wh4 = X.check_R4(L, sq, keys)
        if w4 is None:
            print("R4' anchoring:", ok4, wh4)
        else:
            print("R4' anchoring (pieces %s):" % ''.join(keys), ok4, ' min slack =', w4, '~', float(w4),
                  ' at n =', wh4[0], ' t =', wh4[1], '~', float(wh4[1]))
    relax = ok1 and ok2 and ok3 and ok5
    if '--expect-packing' in sys.argv:
        verdict = relax and not ov
        print('CONTROL VERDICT:', 'PACKING SATISFIES R_off (as it must)' if verdict else 'FAIL')
    else:
        verdict = relax and bool(ov)
        print('VERDICT:', 'R_off WITNESS VALID (not a packing)' if verdict else
              ('R_off FEASIBLE BUT NO OVERLAP' if relax else 'NOT AN R_off CONFIGURATION'))


if __name__ == '__main__':
    main()
