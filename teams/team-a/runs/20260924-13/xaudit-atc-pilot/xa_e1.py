"""xa_e1.py -- mandatory negative control (WORKER_RULES rule 7) for ATCBOX77 (xaudit-atc-pilot).

Reads Team B's exact rational E1 packing at L = V with read-only git:
  git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json   (sha256 80517f41...)
Checks exactly: 17 unit squares (cos^2 + sin^2 = 1), inside [0,V]^2, pairwise disjoint interiors (SAT); counts the
unsigned tilts > 1/64 using sin(1/64) in [e - e^3/6, e], e = 1/64.  E1 has k = 7 such tilts, so it is outside C14
(exactly three) and hence outside the domain of ATCBOX77; the exclusion cannot contain it.
Usage: /opt/homebrew/bin/python3 xa_e1.py     -> XA E1 PASS
"""
import hashlib
import json
import subprocess
import sys
from fractions import Fraction as Fr

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
raw = subprocess.run([GIT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                     capture_output=True, check=True, cwd=sys.path[0]).stdout
print("sha256", hashlib.sha256(raw).hexdigest())
d = json.loads(raw)
V = Fr(11689, 2500)
assert Fr(d['L']) == V
sq = []
for q in d['squares']:
    c, s = Fr(q['cos']), Fr(q['sin'])
    assert c * c + s * s == 1
    sq.append(((Fr(q['x']), Fr(q['y'])), c, s))
assert len(sq) == 17


def hw(c, s, n):
    return (abs(n[0] * c + n[1] * s) + abs(-n[0] * s + n[1] * c)) / 2


for (z, c, s) in sq:
    for e1 in (1, -1):
        for e2 in (1, -1):
            vx = z[0] + (e1 * c - e2 * s) / 2
            vy = z[1] + (e1 * s + e2 * c) / 2
            assert 0 <= vx <= V and 0 <= vy <= V
for i in range(17):
    for j in range(i + 1, 17):
        (zi, ci, si), (zj, cj, sj) = sq[i], sq[j]
        D = (zj[0] - zi[0], zj[1] - zi[1])
        ok = False
        for (c, s) in ((ci, si), (cj, sj)):
            for n in ((c, s), (-s, c)):
                if abs(n[0] * D[0] + n[1] * D[1]) >= hw(ci, si, n) + hw(cj, sj, n):
                    ok = True
        assert ok, (i, j)
e = Fr(1, 64)
lo_sin = e - e ** 3 / 6
big = small = 0
for (_, c, s) in sq:
    m = min(abs(c), abs(s))
    if m > e:
        big += 1
    elif m < lo_sin:
        small += 1
    else:
        raise SystemExit("undecided tilt class")
print("E1 at V: 17 squares, exact containment and disjoint interiors; unsigned tilts > 1/64: %d, <= 1/64: %d" % (big, small))
assert big == 7
print("E1 has k = 7 > 3: outside C14, outside the domain of ATCBOX77 (not excluded)")
print("XA E1 PASS")
