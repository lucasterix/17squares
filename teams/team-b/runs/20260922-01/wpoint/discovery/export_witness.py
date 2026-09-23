#!/usr/bin/env python3
"""DISCOVERY helper: rationalise the support of a (pack-side) discovery state into a
witness JSON for ../nu_depth_check.py.  Nothing here is a proof; the checker decides.

usage: python export_witness.py STATE.json L0 OUT.json [--qbits 16] [--cbits 30] [--mden 10**12]
  L0 is a rational string such as 1184/256.
Each support placement (cx, cy, theta, x) becomes a representative with tau = p/q,
q = 2^qbits, p = round(tan(theta/2) q); centre rounded to 2^-cbits and clamped exactly
into the admissible range; mass per distinct D4 image = floor(x/|orbit| * mden)/mden.
"""
import json, sys, math, argparse
from fractions import Fraction as F

ap = argparse.ArgumentParser()
ap.add_argument('state'); ap.add_argument('L0'); ap.add_argument('out')
ap.add_argument('--qbits', type=int, default=16)
ap.add_argument('--cbits', type=int, default=30)
ap.add_argument('--mden', type=int, default=10 ** 12)
ap.add_argument('--D', default='auto')
ap.add_argument('--nlat', type=int, default=None, help='lattice for nu_lattice_check.py')
ap.add_argument('--h', default=None, help='rational h for nu_lattice_check.py, e.g. 5007/10000')
a = ap.parse_args()
st = json.load(open(a.state))
L0 = F(a.L0)
q = 1 << a.qbits
cden = 1 << a.cbits
reps = []
Ttot = F(0)
for (cx, cy, th, x) in st['support']:
    # normalise angle to [0, pi/2)
    t = th % (math.pi / 2)
    p = round(math.tan(t / 2) * q)
    den = q * q + p * p
    c, s = F(q * q - p * p, den), F(2 * p * q, den)
    r = (abs(c) + abs(s)) / 2
    X = F(round(cx * cden), cden)
    Y = F(round(cy * cden), cden)
    def clamp(V):
        if V < r:
            V = F(math.ceil(r * cden), cden)
        if V > L0 - r:
            V = F(math.floor((L0 - r) * cden), cden)
        return V
    X, Y = clamp(X), clamp(Y)
    # exact orbit size under D4
    imgs = [(X, Y, c, s), (L0 - X, Y, c, -s), (X, L0 - Y, c, -s), (L0 - X, L0 - Y, c, s),
            (Y, X, c, -s), (L0 - Y, X, c, s), (Y, L0 - X, c, s), (L0 - Y, L0 - X, c, -s)]
    keys = set()
    for (x0, y0, cc, ss) in imgs:
        dirs = [(cc, ss), (-ss, cc), (-cc, -ss), (ss, -cc)]
        cd = [d for d in dirs if d[0] > 0 and d[1] >= 0][0]
        keys.add((x0, y0, cd[0], cd[1]))
    k = len(keys)
    m = F(math.floor(x / k * a.mden), a.mden)
    if m <= 0:
        continue
    reps.append([str(X), str(Y), p, q, str(m)])
    Ttot += m * k
out = {"L0": str(L0), "D": a.D, "reps": reps,
       **({"nlat": a.nlat, "h": a.h} if a.nlat else {}),
       "note": "exported by discovery/export_witness.py from %s (float discovery; exact check by nu_depth_check.py)" % a.state.split('/')[-1]}
json.dump(out, open(a.out, 'w', newline=chr(10)), indent=0)
print(f"representatives {len(reps)}, total mass (per-image masses x orbit sizes) = {float(Ttot):.9f}")
