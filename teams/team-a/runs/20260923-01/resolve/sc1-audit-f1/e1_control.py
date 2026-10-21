"""Resolver sc1-audit-f1: mandatory E1 negative control (own code, exact rationals).
Every statement of this resolver is about the SC1 relaxation of the fifteen-near-axis class (>= 15 squares of unsigned
tilt <= 1/64) in one cell; none is an exclusion of an actual packing outside that class.  We check that E1 (at U, 60-digit
decimals read as exact rationals) and Team B's exact rational packing at L = V are OUTSIDE the class, so nothing here can
exclude them.  Tilt t in [0,pi/4] of a frame (c,s): sin t = min(|c|,|s|)/sqrt(c^2+s^2); sin(1/64) < 1/64, so
min(|c|,|s|)^2 > (1/64)^2 (c^2+s^2) certifies t > 1/64.
Replay: /opt/homebrew/bin/python3 e1_control.py   (uses git show read-only)   Expected: E1 CONTROL: PASS"""
import json, os, subprocess
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, *(['..'] * 6)))
V = Fr(11689, 2500)
def n_large(sq):
    n = 0
    for q in sq:
        c, s = abs(Fr(q['cos'])), abs(Fr(q['sin'])); m = min(c, s)
        n += m * m > Fr(1, 64 ** 2) * (c * c + s * s)
    return n
e1 = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
tb = json.loads(subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/git', '-C', ROOT, 'show',
                                '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                               capture_output=True, text=True, check=True).stdout)
a, b = n_large(e1['squares']), n_large(tb['squares'])
print('E1 (L=%s..., L<V: %s): %d of 17 squares certified tilt > 1/64 -> near-axis at most %d' % (e1['L'][:12], Fr(e1['L']) < V, a, 17 - a))
print('Team B rational packing (L==V: %s): %d of 17 certified tilt > 1/64 -> near-axis at most %d' % (Fr(tb['L']) == V, b, 17 - b))
ok = Fr(e1['L']) < V and Fr(tb['L']) == V and 17 - a < 15 and 17 - b < 15
json.dump({'E1_certified_large_tilts': a, 'TeamB_certified_large_tilts': b, 'pass': ok},
          open(os.path.join(HERE, 'out', 'e1_control.json'), 'w'), indent=1)
print('E1 CONTROL:', 'PASS (both outside the fifteen-near-axis class; no statement here applies to them)' if ok else 'FAIL')
