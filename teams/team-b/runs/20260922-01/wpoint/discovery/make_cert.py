#!/usr/bin/env python3
"""DISCOVERY helper: turn a discovery state (float LP duals u on point orbits) into an
integer certificate file in the myverify/wp_verify format.  Nothing here is a proof;
the output is checked by ../wp_verify.py.

usage: python make_cert.py STATE.json OUT.txt [--margin 0.002] [--W0 1000000000] [--umin 1e-7]
"""
import json, sys, math, argparse

ap = argparse.ArgumentParser()
ap.add_argument('state'); ap.add_argument('out')
ap.add_argument('--margin', type=float, default=0.002)
ap.add_argument('--W0', type=int, default=10 ** 9)
ap.add_argument('--umin', type=float, default=1e-7)
ap.add_argument('--K', type=int, default=None)
a = ap.parse_args()
st = json.load(open(a.state))
M, N = st['M'], st['N']
K = int(round(math.log2(N)))
assert 1 << K == N
pts = {}
for (X, Y, n, u) in st['orbits']:
    if u <= a.umin:
        continue
    w = int(math.ceil(u * a.W0 * (1 + a.margin)))
    im = [(X, Y), (M - X, Y), (X, M - Y), (M - X, M - Y), (Y, X), (M - Y, X), (Y, M - X), (M - Y, M - X)]
    for q in set(im):
        pts[q] = pts.get(q, 0) + w
tot = sum(pts.values())
print(f"L = {M}/{N} = {M / N}, points {len(pts)}, total/W0 = {tot / a.W0:.6f} (need < 17)")
with open(a.out, 'w') as f:
    f.write(f"{K} {M} {a.W0} {len(pts)}\n")
    for (x, y) in sorted(pts):
        f.write(f"{x} {y} {pts[(x, y)]}\n")
