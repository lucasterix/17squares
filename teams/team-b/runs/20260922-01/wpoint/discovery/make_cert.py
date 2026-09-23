#!/usr/bin/env python3
"""DISCOVERY helper: turn a discovery state (float LP duals u on point orbits) into an
integer certificate file in the myverify/wp_verify format.  Nothing here is a proof;
the output is checked by ../wp_verify.py.

usage: python make_cert.py STATE.json OUT.txt --L 1176/256 [--K 14] [--margin 0.005]
                           [--W0 1000000000] [--umin 1e-9]
Orbit representatives are rounded to the grid 2^-K (L must lie on it); the D4 images are
generated in integers, so the invariance is exact by construction (and re-checked by the
verifier).  Weights w = ceil(u * W0 * (1 + margin)).
"""
import json, math, argparse
from fractions import Fraction as F

ap = argparse.ArgumentParser()
ap.add_argument('state'); ap.add_argument('out')
ap.add_argument('--L', required=True)
ap.add_argument('--K', type=int, default=14)
ap.add_argument('--margin', type=float, default=0.005)
ap.add_argument('--W0', type=int, default=10 ** 9)
ap.add_argument('--umin', type=float, default=1e-9)
a = ap.parse_args()
st = json.load(open(a.state))
if 'coverVal' in st and 'lpObj' in st and abs(st['coverVal'] - st['lpObj']) > 1e-4 * st['lpObj']:
    print(f"WARNING: LP primal {st['lpObj']} and dual {st['coverVal']} disagree (numerically broken LP basis)")
L = F(a.L)
Lint = L * (1 << a.K)
assert Lint.denominator == 1, "L must lie on the 2^-K grid"
Lint = int(Lint)
pts = {}
nor = 0
for o in st['orbits']:
    if st.get('fpts'):
        x, y, n, u = o
    else:
        X0, Y0, n, u = o
        x, y = X0 / st['N'], Y0 / st['N']
    if u <= a.umin:
        continue
    nor += 1
    X = round(x * (1 << a.K))
    Y = round(y * (1 << a.K))
    w = int(math.ceil(u * a.W0 * (1 + a.margin)))
    M = Lint
    im = {(X, Y), (M - X, Y), (X, M - Y), (M - X, M - Y), (Y, X), (M - Y, X), (Y, M - X), (M - Y, M - X)}
    for q in im:
        pts[q] = pts.get(q, 0) + w
tot = sum(pts.values())
print(f"L = {a.L} = {float(L)}, orbits used {nor}, points {len(pts)}, total/W0 = {tot / a.W0:.6f} (need < 17)")
with open(a.out, 'w', newline=chr(10)) as f:
    f.write(f"{a.K} {Lint} {a.W0} {len(pts)}\n")
    for (x, y) in sorted(pts):
        f.write(f"{x} {y} {pts[(x, y)]}\n")
