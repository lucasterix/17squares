"""Exact verifier for R_perp witnesses (Theorem W in COUPLED.tex).  Fraction only.

    python check_witness.py <witness.json> [--signs] [--anchored]

Verifies, with exact rational arithmetic:
  (R0) every rotation is exactly orthogonal (c^2 + s^2 = 1);
  (R1) containment Q_i subset [0,L]^2  (centre in [w/2, L-w/2]^2, w = |c|+|s|);
  (R2) line budgets: for every line x = t, y = t, x + y = t, x - y = t (all real t),
       sum of interior chords of the Q_i <= interior chord of [0,L]^2;
  (R3) octagon cores O_i = Q_i cap sigma(Q_i) have pairwise disjoint interiors
       (a separating axis is exhibited for every pair);
  (R4) with --anchored: on every line in the four directions, the squares whose octagon
       interior meets the line admit disjoint intervals of their chord lengths inside the
       section, each containing its octagon chord (anchoring at certified points);
  (NP) with --signs: for EVERY choice of signs (each tilted square may be replaced by
       its mirror image, which has the same unsigned tilt, the same chords in the four
       directions and the same octagon), some pair of actual squares has an exact
       common interior point -- so the witness is not an admissible packing.
Prints PASS/FAIL per item and a final verdict line.
"""
import json
import sys
from fractions import Fraction as F

import exact_geom as G


def load(path):
    d = json.load(open(path))
    L = F(d['L'])
    sq = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
    return L, sq


def main():
    path = sys.argv[1]
    do_signs = '--signs' in sys.argv
    do_anch = '--anchored' in sys.argv
    L, sq = load(path)
    print('witness', path, ': N =', len(sq), ', L =', L, '=', float(L))
    ok = True
    for (_, _, c, s) in sq:
        G.check_unit(c, s)
    print('  (R0) exact orthogonality: PASS')
    r1, w1 = G.containment_check(sq, L)
    print('  (R1) containment: %s (max violation %s)' % ('PASS' if r1 else 'FAIL', w1))
    ok &= r1
    r2, w2, where = G.line_budget_check(sq, L)
    print('  (R2) line budgets, 4 directions, all lines: %s (max of sum-chords minus section, '
          'in |n|-scaled units: %s = %.3e at %s)' % ('PASS' if r2 else 'FAIL', w2, float(w2), where))
    ok &= r2
    r3, bad = G.octagon_disjointness_check(sq)
    print('  (R3) octagon cores pairwise interior-disjoint: %s (%d pairs; failures %s)'
          % ('PASS' if r3 else 'FAIL', len(sq) * (len(sq) - 1) // 2, bad))
    ok &= r3
    if do_anch:
        r4, w4, where4 = G.anchored_check(sq, L)
        print('  (R4) anchored chord positions, 4 directions, all lines: %s (min slack %s = %.3e at %s)'
              % ('PASS' if r4 else 'FAIL', w4, float(w4), where4))
        ok &= r4
    if do_signs:
        tilted = [i for i, q in enumerate(sq) if q[3] != 0 and q[2] != 0]
        allfail, nas, first_ok, ov = G.sign_assignment_analysis(sq, tilted)
        n_ov_pairs = sum(1 for tab in ov.values() if any(v is not None for v in tab.values()))
        print('  (NP) %d tilted squares, %d sign assignments; pairs overlapping for some signs: %d'
              % (len(tilted), nas, n_ov_pairs))
        if allfail:
            print('  (NP) every sign assignment has an exact common interior point: NOT a packing: PASS')
        else:
            print('  (NP) assignment mask %s has NO overlapping pair: candidate genuine packing!' % first_ok)
        ok &= allfail
    print('VERDICT:', 'WITNESS VALID' if ok else 'WITNESS INVALID')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
