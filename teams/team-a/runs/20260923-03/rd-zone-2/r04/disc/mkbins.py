"""Discovery helper (run 04): bins file from a float curve scan (curve.py log lines 't=..: min I_W = ..').
Plateau part [0, x] gets theta_x = floor((min over scanned t <= x) - margin_x, 1/1000); each later bin
[a, b] gets floor(min(scan(a), scan(b)) - margin, 1/1000).  A bin whose certificate FAILS is re-run with a
lower theta; failure is safe.  Not evidence."""
import sys, re, math
from fractions import Fraction as Fr
log, x, mx, mg, edges, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
vals = {}
for line in open(log):
    mm = re.search(r't=([0-9.]+): min I_W = ([0-9.]+)', line)
    if mm: vals[float(mm.group(1))] = float(mm.group(2))
E = [Fr(e) for e in edges.split(',')]
th_x = math.floor((min(v for t, v in vals.items() if t <= x) - mx) * 1000) / 1000
lines = []
for a, b in zip(E, E[1:]):
    if float(b) <= x:
        th = th_x
    else:
        th = math.floor((min(vals[float(a)], vals[float(b)]) - mg) * 1000) / 1000
        th = min(th, th_x)
    lines.append(f"{a} {b} {Fr(th).limit_denominator(1000)}")
open(out, 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
