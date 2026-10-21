#!/usr/bin/env python3
"""ext461-analytic: exact proof that NO pair or triple capture rectangle is ever
degenerate or empty, in any catalogue row and for any core orientation.

Lemma: if a finite site set T has Euclidean diameter d < B, then for every core
orientation theta the core-frame coordinate spans of T in both axes are <= d < B,
so the intersection of the capture squares (side B, axis-parallel in the core
frame) is a rectangle with side lengths B - span >= B - d > 0.
Hence it suffices that max over triples of diam^2 < (min_rows B)^2.
Replay: /opt/homebrew/bin/python3 degeneracy_check.py <certificate>
"""
from fractions import Fraction as Fr
import json, sys, hashlib

def d4(x, y, Z):
    s = set()
    for u, v in ((x, y), (y, x)):
        for X in (u, Z - u):
            for Y in (v, Z - v):
                s.add((X, Y))
    return sorted(s)

raw = open(sys.argv[1], 'rb').read()
assert hashlib.sha256(raw).hexdigest() == '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
c = json.loads(raw); L = Fr(c['L']); D = c['coordinate_denominator']; Z = int(L * D)
sites = [p for x, y, w in c['point_orbits'] for p in d4(x, y, Z)]
Bmin = min(Fr(r[3]) for r in c['entries'])
dmax2 = 0
for g in c['threshold_orbits']:
    for t in g['triples']:
        P = [sites[i] for i in t]
        for i in range(3):
            for j in range(i + 1, 3):
                d2 = (P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2
                dmax2 = max(dmax2, d2)
dmax2 = Fr(dmax2, D * D)
ok = dmax2 < Bmin * Bmin
print(json.dumps({'status': 'PASS_NO_DEGENERATE_THRESHOLD_RECTANGLES' if ok else 'NOT_PROVED',
                  'min_B': str(Bmin), 'max_triple_diameter_squared': str(dmax2),
                  'max_triple_diameter_float_label_only': float(dmax2) ** 0.5, 'min_B_float_label_only': float(Bmin)}, indent=1))
sys.exit(0 if ok else 1)
