#!/opt/homebrew/bin/python3
"""Negative and positive controls for the geometry routine of e1_exact_verify.py.

Each mutation perturbs the exact E1 data in K and reruns the exact geometry
check (containment + 136 pairs x 8 directed edge normals).  Expected outcomes
are fixed in advance (column 'expect').  A verifier that passes E1 but also
passes a mutation expected to FAIL would be defective.
Replay: /opt/homebrew/bin/python3 mutation_tests.py
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1_exact_verify as E  # noqa: E402


def run():
    orc, _ = E.make_oracle()
    base = E.build_data()
    L, sq, t = base['L'], base['sq'], base['t']
    T, D = base['T'], base['D']
    h = Fr(1, 2)
    eps = Fr(1, 10 ** 30)

    def mutate(i, dx=0, dy=0):
        m = dict(sq)
        x, y, cs = m[i]
        m[i] = (x + dx, y + dy, cs)
        return m

    def poly(cs):
        r = E.K.of(0)
        for c in cs:
            r = r * t + c
        return r

    # transcription-error control: flip the sign of the -948 t coefficient of x13
    x13_bad = poly([151, -1052, -2151, 0, -2651, 948, -349]) / (250 * T * T * D)
    m_bad = dict(sq)
    m_bad[13] = (x13_bad, sq[13][1], sq[13][2])
    # rotation control: square 7 at the angle of the six tilted squares
    m_rot = dict(sq)
    m_rot[7] = (sq[7][0], sq[7][1], sq[0][2])

    cases = [
        ('E1 unmodified', sq, L, 'PASS'),
        ('sq5 moved right by 1e-30 (wall contact x<=L)', mutate(5, dx=eps), L, 'FAIL'),
        ('sq7 moved left by 1e-30 (vertex contact with sq15)', mutate(7, dx=-eps), L, 'FAIL'),
        ('sq0 moved down-left by 1e-30 (edge contact with sq8)', mutate(0, dx=-eps, dy=-eps), L, 'FAIL'),
        ('side L replaced by L - 1e-40', sq, L - Fr(1, 10 ** 40), 'FAIL'),
        ('x13 with sign error (-948t -> +948t)', m_bad, L, 'FAIL'),
        ('sq7 given the common tilt of sq0', m_rot, L, 'FAIL'),
        ('rattler sq9 moved right by 1e-6 (still admissible)', mutate(9, dx=Fr(1, 10 ** 6)), L, 'PASS'),
        ('side L replaced by L + 1e-6 (still admissible)', sq, L + Fr(1, 10 ** 6), 'PASS'),
    ]
    allok = True
    for name, data, side, expect in cases:
        try:
            fails, res = E.geometry(orc, data, side, h, verbose=False)
            got = 'PASS' if not fails else 'FAIL'
            detail = '%d failures, first: %s' % (len(fails), fails[0]) if fails else \
                '%d contact pairs' % len(res['pairs']['contact_pairs'])
        except RuntimeError as ex:        # undecided sign counts as not certified
            got, detail = 'FAIL', 'undecided: %s' % ex
        good = got == expect
        allok &= good
        print('%-55s expect %s got %s  [%s]  %s' % (name, expect, got, 'ok' if good else 'MISMATCH', detail))
    print('ALL CONTROLS BEHAVE AS EXPECTED' if allok else 'CONTROL MISMATCH')
    return 0 if allok else 1


if __name__ == '__main__':
    sys.exit(run())
