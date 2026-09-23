"""Explicit certified counterexample to 'the producer tests cover rotated exact contacts'.

Usage: /opt/homebrew/bin/python3 explicit_counterexample.py
Writes counterexample/X_11_14_id.json and counterexample/base_id.json, prints the
exact certificates, then runs (as subprocesses, for information) the variants
O (producer verbatim) and O_M2limden on both files. Exit 0 iff:
  - base_id is certified admissible (all vertices in [0,6]^2, every pair has an axis
    with gap >= 0) and X_11_14_id has an exact common interior point of squares 11, 14;
  - O answers exit 0 on base_id and exit 1 on X_11_14_id (correct);
  - O_M2limden answers exit 0 on BOTH (false admission), although O_M2limden passes
    the producer's test_verifier.py (see logs/matrix.json).
"""
from fractions import Fraction as F
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rotated_contacts as rc  # noqa: E402

PY = '/opt/homebrew/bin/python3'


def main():
    out = os.path.join(HERE, 'counterexample')
    os.makedirs(out, exist_ok=True)
    fx = {n: (sq, e) for n, sq, e in rc.all_fixtures()}
    base, _ = fx['base_id']
    bad, exp = fx['X_11_14_id']
    ok = True
    cb = rc.certify(base, rc.L)
    ok &= (not cb['wall_bad'] and not cb['sep_fail'])
    cx = rc.certify(bad, rc.L)
    ok &= (not cx['wall_bad'] and cx['sep_fail'] == [(11, 14)])
    z = rc.overlap_point(bad[11], bad[14])
    ok &= z is not None
    print('X_11_14_id: square 11 moved by 10^-30*(4/5,3/5) from its exact edge-edge contact with 14')
    print('  square 11 centre:', bad[11][0], ',', bad[11][1])
    if z is not None:
        for k in (11, 14):
            a, u, v = rc.frame(bad[k])
            d = rc.sub(z, a)
            du, dv = rc.dot(d, u), rc.dot(d, v)
            print('  square %d: 1/2-|(z-a).u| = %.3e > 0: %s ; 1/2-|(z-a).v| = %.3e > 0: %s'
                  % (k, float(F(1, 2)-abs(du)), F(1, 2)-abs(du) > 0,
                     float(F(1, 2)-abs(dv)), F(1, 2)-abs(dv) > 0))
        print('  common interior point z has denominators', z[0].denominator.bit_length(), 'and',
              z[1].denominator.bit_length(), 'bits')
    for name, sq in (('base_id', base), ('X_11_14_id', bad)):
        with open(os.path.join(out, name + '.json'), 'w') as fh:
            json.dump(rc.to_json(sq, rc.L, 'rotated exact-contact fixture ' + name), fh)
    want = {('O', 'base_id'): 0, ('O', 'X_11_14_id'): 1,
            ('O_M2limden', 'base_id'): 0, ('O_M2limden', 'X_11_14_id'): 0}
    for (var, name), w in want.items():
        prog = os.path.join(HERE, 'variants', var, 'verify_rational_packing.py')
        r = subprocess.run([PY, '-B', prog, os.path.join(out, name + '.json')],
                           capture_output=True, timeout=120)
        geom = json.loads(r.stdout).get('geometry') if r.stdout else None
        print('  %-11s on %-11s exit %d (%s), expected exit %d' % (var, name, r.returncode, geom, w))
        ok &= (r.returncode == w)
    print('COUNTEREXAMPLE CERTIFIED' if ok else 'COUNTEREXAMPLE NOT CONFIRMED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
