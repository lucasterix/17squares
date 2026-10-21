"""xa_check_prod_tangents.py -- checks the producer's stored tangent enclosures [m1, m2] of every bin in its
run-04 certificate files with the auditor's own atan/pi brackets:  m1 <= tan(a deg)  and  m2 >= tan(b deg),
i.e.  atan(m1) <= a*pi/180 <= b*pi/180 <= atan(m2)  (atan increasing; brackets rigorous).  Data only."""
import json, glob, os
from fractions import Fraction as Fr
from xa_kernel import atan_bracket, PI_LO, PI_HI
PROD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '20260923-03', 'rd-zone-2', 'r04', 'certs')
n = 0; bad = []
for fn in sorted(glob.glob(os.path.join(PROD, '*.json'))):
    for b in json.load(open(fn))['bins']:
        a, bb, m1, m2 = Fr(b['a']), Fr(b['b']), Fr(b['m1']), Fr(b['m2'])
        ok1 = (m1 == 0 and a == 0) or atan_bracket(m1)[1] <= a * PI_LO / 180
        ok2 = atan_bracket(m2)[0] >= bb * PI_HI / 180
        n += 1
        if not (ok1 and ok2): bad.append((os.path.basename(fn), b['a'], b['b']))
print(f'{n} producer bins: tangent enclosures outward: {"ALL OK" if not bad else bad}')
