"""xc_controls.py -- negative controls for the audit of T12-RC (own code; Fractions; never python -O).
(1) E1 (archive/legacy_workspace/candidate_data.json; decimals read as exact rationals) and Team B's exact
    rational packing at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json)
    are actual packings at L <= V.  T12-RC must not exclude them: we count the unsigned tilts > 1/64 rad
    exactly (tan(1/64) enclosed by the auditor's own series) and require the count to differ from 4
    (then they are not R-C and lie outside T12-RC's domain) -- and we report the largest tilt.
(2) For Team B's exact packing we additionally verify admissibility at L = V exactly in the weak sense
    needed here (containment of the four corners of each square in [0,V]^2), as a sanity check of the parse.
Expected output ends with XC_CONTROLS PASS."""
import json, os, subprocess
from fractions import Fraction as Fr
from xc_trig import V, sincos_bounds

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
slo, shi, clo, chi = sincos_bounds(Fr(1, 64))
TLO, THI = slo / chi, shi / clo                  # TLO <= tan(1/64) <= THI

def classify(sq):
    big = small = amb = 0; tmax = Fr(0)
    for q in sq:
        c = abs(Fr(q['cos'])); sn = abs(Fr(q['sin']))
        tt = min(sn / c, c / sn) if sn > 0 and c > 0 else Fr(0)
        tmax = max(tmax, tt)
        if tt > THI:
            big += 1
        elif tt < TLO:
            small += 1
        else:
            amb += 1
    return big, small, amb, tmax

J = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
b, sm, amb, tmax = classify(J['squares'])
print('E1 (legacy decimals): squares', len(J['squares']), 'tilts > 1/64 rad:', b, 'small:', sm, 'ambiguous:', amb,
      'max tan(tilt) ~', float(tmax))
assert len(J['squares']) == 17 and amb == 0 and b != 4
raw = subprocess.run([GIT, '-C', ROOT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                     capture_output=True, text=True, check=True).stdout
B = json.loads(raw)
assert Fr(B['L']) == V
b2, sm2, amb2, tmax2 = classify(B['squares'])
print('Team B rational packing at V: squares', len(B['squares']), 'tilts > 1/64 rad:', b2, 'small:', sm2,
      'ambiguous:', amb2)
assert len(B['squares']) == 17 and amb2 == 0 and b2 != 4
for q in B['squares']:
    x, y, c, sn = (Fr(q[k]) for k in ('x', 'y', 'cos', 'sin'))
    assert c * c + sn * sn == 1
    for ex, ey in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        px = x + (c * ex - sn * ey) / 2; py = y + (sn * ex + c * ey) / 2
        assert 0 <= px <= V and 0 <= py <= V
print('Both actual packings have', b, 'and', b2, 'tilts > 1/64 rad (R-C needs exactly 4): outside T12-RC, as required.')
print('XC_CONTROLS PASS')
