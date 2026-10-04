#!/usr/bin/env python3
"""DISCOVERY helper (not a proof).  Build an mdisc.js state whose rows are the POINT orbits of
ALL sites of a THR1 certificate (weights and features ignored) and whose placement pool is the
union of the pools of the given mdisc states.  Used for the point-only control LP on the
identical site set of a mixed certificate (mdisc.js --resume OUT --noscan 1 --freezep 1).

usage: python sites2state.py CERT OUT.json --L 1180/256 --lat 1024 STATE1.json [STATE2.json ...]
"""
import sys, json, argparse
from fractions import Fraction as F

ap = argparse.ArgumentParser()
ap.add_argument('cert'); ap.add_argument('out')
ap.add_argument('--L', required=True)
ap.add_argument('--lat', type=int, default=1024)
ap.add_argument('states', nargs='*')
a = ap.parse_args()
toks = open(a.cert, 'rb').read().decode('ascii').split()
if toks[0] != 'THR1':
    raise SystemExit('not THR1')
K, Lint, Hint, W0, n, nf = (int(t) for t in toks[1:7])
if F(Lint, 1 << K) != F(a.L):
    raise SystemExit('L mismatch')
sc = (1 << K) // a.lat
if sc * a.lat != (1 << K):
    raise SystemExit('lattice mismatch')
MLAT = int(F(a.L) * a.lat)
reps = set()
for i in range(n):
    X, Y = int(toks[7 + 3 * i]), int(toks[8 + 3 * i])
    if X % sc or Y % sc:
        raise SystemExit('site off the 1/LAT lattice')
    X //= sc; Y //= sc
    u, v = min(X, MLAT - X), min(Y, MLAT - Y)
    if u > v:
        u, v = v, u
    reps.add((u, v))
rows = [{'type': 'P', 'rep': [u, v], 'y': 0, 'last': 0} for (u, v) in sorted(reps)]
pls = []
seen = set()
nid = 0
for s in a.states:
    st = json.load(open(s))
    if st['L'] != a.L:
        raise SystemExit('state L mismatch ' + s)
    for p in st['placements']:
        key = (round(p[0] * 1e9), round(p[1] * 1e9), round(p[2] * 1e9))
        if key in seen:
            continue
        seen.add(key)
        pls.append([p[0], p[1], p[2], nid, 0]); nid += 1
st = {'L': a.L, 'LAT': a.lat, 'HD': None, 'TRI': False, 'round': 0, 'nextPid': nid,
      'rows': rows, 'placements': pls}
with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(st, f)
print(f'point orbits {len(rows)} (from {n} sites), placements {len(pls)} -> {a.out}')
