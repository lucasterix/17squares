"""Soundness control (consistency test, NOT a certificate): the relaxation R_perp must be
satisfied by the actual packing E1 at L = U, since R_perp (and the anchoring
condition R4) are implied by admissibility.

E1 data are 60-digit decimals (archive/legacy_workspace/candidate_data.json), read as
exact Fractions; the true coordinates are algebraic, so exact contacts show up as
violations of size ~1e-55.  We therefore check each constraint up to TOL = 1e-40.

    python control_e1.py
"""
import json
import os
import sys
from fractions import Fraction as F

import exact_geom as G

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
DATA = os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')
TOL = F(1, 10 ** 40)


def main():
    d = json.load(open(DATA))
    L = F(d['L'])
    sq = [(F(q['x']), F(q['y']), F(q['cos']), F(q['sin'])) for q in d['squares']]
    print('E1 control: N =', len(sq), 'L =', float(L))
    dev = max(abs(c * c + s * s - 1) for (_, _, c, s) in sq)
    print('  max |c^2+s^2-1| =', float(dev))
    ok = True
    r1, w1 = G.containment_check(sq, L)
    print('  (R1) containment worst %.3e  -> %s' % (float(w1), 'ok' if w1 <= TOL else 'VIOLATED'))
    ok &= w1 <= TOL
    r2, w2, where = G.line_budget_check(sq, L)
    print('  (R2) line budgets worst %.3e at %s -> %s' % (float(w2), (where[0], float(where[1]), where[2]),
                                                        'ok' if w2 <= TOL else 'VIOLATED'))
    ok &= w2 <= TOL
    octs = [G.octagon(q) for q in sq]
    worst = None
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            axes = G.octagon_normals(sq[i]) + G.octagon_normals(sq[j])
            best = None
            for n in axes:
                a0, a1 = G.proj(octs[i], n)
                b0, b1 = G.proj(octs[j], n)
                ovl = min(a1, b1) - max(a0, b0)
                if best is None or ovl < best:
                    best = ovl
            if worst is None or best > worst:
                worst = best
    print('  (R3) octagon cores: worst min-axis overlap %.3e -> %s' % (float(worst), 'ok' if worst <= TOL else 'VIOLATED'))
    ok &= worst <= TOL
    r4, w4, where4 = G.anchored_check(sq, L)
    print('  (R4) anchored chords: min slack %.3e -> %s' % (float(w4), 'ok' if w4 >= -TOL else 'VIOLATED'))
    ok &= w4 >= -TOL
    print('CONTROL:', 'E1 satisfies R_perp up to 1e-40 (consistent with soundness)' if ok else 'INCONSISTENT')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main() else 1)
