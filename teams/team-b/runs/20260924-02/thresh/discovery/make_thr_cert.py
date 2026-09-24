#!/usr/bin/env python3
"""DISCOVERY helper (not a proof): turn an mdisc.js / tdisc.js state (float LP duals y on point
orbits 'P' and 2-of-3 triple orbits 'T') into an integer THR1 certificate for ../thr_verify.py.

usage: python make_thr_cert.py STATE.json OUT.txt [--K 14] [--hint 8192] [--margin 0.004]
                               [--W0 1000000000] [--ymin 1e-9] [--notri]
Sites are lattice points (X,Y)/LAT of the state, mapped to the 2^-K grid (2^K/LAT must be an
integer).  All D4 images are generated in integers, so D4 invariance holds by construction (and
is re-checked by the verifier).  Weights: w = ceil(y * W0 * (1 + margin)) for point orbits and
W = ceil(y * W0 * (1 + margin)) for every triple of a triple orbit (feature 2-of-3, capacity 1).
--notri drops all triple features (point-only restriction of the same state).
"""
import json, math, argparse
from fractions import Fraction as F

ap = argparse.ArgumentParser()
ap.add_argument('state'); ap.add_argument('out')
ap.add_argument('--K', type=int, default=14)
ap.add_argument('--hint', type=int, default=None, help='core half side h = hint/2^K (default 1/2)')
ap.add_argument('--margin', type=float, default=0.004)
ap.add_argument('--W0', type=int, default=10 ** 9)
ap.add_argument('--ymin', type=float, default=1e-9)
ap.add_argument('--notri', action='store_true')
a = ap.parse_args()
st = json.load(open(a.state))
L = F(st['L'])
LAT = int(st['LAT'])
if (1 << a.K) % LAT:
    raise SystemExit('2^K must be a multiple of LAT')
sc = (1 << a.K) // LAT
Lint = L * (1 << a.K)
if Lint.denominator != 1:
    raise SystemExit('L must lie on the 2^-K grid')
Lint = int(Lint)
MLAT = L * LAT
if MLAT.denominator != 1:
    raise SystemExit('L*LAT must be an integer')
MLAT = int(MLAT)
hint = (1 << (a.K - 1)) if a.hint is None else a.hint


def images(X, Y):
    M = MLAT
    return [(X, Y), (M - X, Y), (X, M - Y), (M - X, M - Y), (Y, X), (M - Y, X), (Y, M - X), (M - Y, M - X)]


site_w = {}
feats = {}          # frozenset of 3 lattice sites -> W
npo = nto = 0
for r in st['rows']:
    y = r['y']
    if not (y > a.ymin):
        continue
    w = int(math.ceil(y * a.W0 * (1 + a.margin)))
    if r['type'] == 'P':
        npo += 1
        for q in set(images(*r['rep'])):
            site_w[q] = site_w.get(q, 0) + w
    elif r['type'] == 'T':
        if a.notri:
            continue
        nto += 1
        P = [tuple(p) for p in r['rep']]
        imgs = set()
        for g in range(8):
            imgs.add(frozenset(images(*p)[g] for p in P))
        for t in imgs:
            if len(t) != 3:
                raise SystemExit('degenerate triple image')
            feats[t] = feats.get(t, 0) + w
            for q in t:
                site_w.setdefault(q, 0)
    else:
        raise SystemExit('unknown row type ' + str(r['type']))
keys = sorted(site_w)
idx = {q: i for i, q in enumerate(keys)}
ptot = sum(site_w.values())
ftot = sum(feats.values())
flist = sorted((sorted(idx[q] for q in t), W) for t, W in feats.items())
with open(a.out, 'w', encoding='ascii', newline='\n') as f:
    f.write('THR1\n%d %d %d %d %d %d\n' % (a.K, Lint, hint, a.W0, len(keys), len(flist)))
    for (X, Y) in keys:
        f.write('%d %d %d\n' % (X * sc, Y * sc, site_w[(X, Y)]))
    for mem, W in flist:
        f.write('2 %d 3 %d %d %d\n' % (W, mem[0], mem[1], mem[2]))
print(f"L = {st['L']}, point orbits {npo}, triple orbits {nto}, sites {len(keys)}, features {len(flist)}; "
      f"budget points {ptot / a.W0:.6f} + triples {ftot / a.W0:.6f} = {(ptot + ftot) / a.W0:.6f} W0 (need < 17); "
      f"h = {hint}/2^{a.K}; margin {a.margin}")
